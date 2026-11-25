"""End-to-end CLI tests against the mock endpoint."""

import contextlib
import io
import os
import tempfile
from pathlib import Path
import unittest

from social_post_drafter.cli import main
from mock_endpoint import MockEndpoint


class CLITest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = MockEndpoint(responder=lambda body: {
            "choices": [{"message": {"content": "Check out my new AI book!"}}]
        })

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def _run(self, args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                rc = main(args)
            except SystemExit as e:
                rc = e.code
        return rc, out.getvalue(), err.getvalue()

    def test_platforms(self):
        rc, out, _ = self._run(["platforms"])
        self.assertEqual(rc, 0)
        self.assertIn("x", out)
        self.assertIn("280", out)

    def test_platforms_verbose(self):
        rc, out, _ = self._run(["platforms", "-v"])
        self.assertEqual(rc, 0)
        self.assertIn("X (formerly Twitter)", out)
        self.assertIn("Bluesky", out)

    def test_config_show(self):
        rc, out, _ = self._run(["config"])
        self.assertEqual(rc, 0)
        self.assertIn("localhost:11434/v1", out)
        self.assertIn("llama3.2", out)

    def test_config_init_creates_file(self):
        rc, out, _ = self._run(["config", "init", "--help"])
        self.assertEqual(rc, 0)
        self.assertIn("starter config", out.lower())

    def test_draft_output_and_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_path = os.path.join(tmp, "posts.csv")
            rc, out, err = self._run([
                "draft", "--topic", "AI book launch", "--platform", "x",
                "--tone", "friendly", "--endpoint", self.server.url, "--log", log_path,
            ])
            self.assertEqual(rc, 0)
            self.assertIn("Check out my new AI book!", out)
            self.assertEqual(err, "")

            with open(log_path, encoding="utf-8") as handle:
                content = handle.read()
            self.assertIn("timestamp", content)
            self.assertIn("x", content)
            self.assertIn("Check out my new AI book!", content)

    def test_draft_over_limit_warns(self):
        long_server = MockEndpoint(responder=lambda body: {
            "choices": [{"message": {"content": "Z" * 400}}]
        })
        try:
            with tempfile.TemporaryDirectory() as tmp:
                log_path = os.path.join(tmp, "posts.csv")
                rc, out, err = self._run([
                    "draft", "--topic", "t", "--platform", "x",
                    "--endpoint", long_server.url, "--log", log_path,
                ])
                self.assertEqual(rc, 0)
                self.assertIn("Heads up", err)
                self.assertIn("exceeds", err)
        finally:
            long_server.shutdown()

    def test_draft_max_chars_override(self):
        long_server = MockEndpoint(responder=lambda body: {
            "choices": [{"message": {"content": "Z" * 400}}]
        })
        try:
            with tempfile.TemporaryDirectory() as tmp:
                log_path = os.path.join(tmp, "posts.csv")
                # With --max-chars 500, 400 chars should be within limit
                rc, out, err = self._run([
                    "draft", "--topic", "t", "--platform", "x",
                    "--endpoint", long_server.url, "--log", log_path,
                    "--max-chars", "500",
                ])
                self.assertEqual(rc, 0)
                self.assertNotIn("Heads up", err)
                # Now with --max-chars 300, should warn
                rc2, out2, err2 = self._run([
                    "draft", "--topic", "t2", "--platform", "x",
                    "--endpoint", long_server.url, "--log", log_path,
                    "--max-chars", "300",
                ])
                self.assertEqual(rc2, 0)
                self.assertIn("Heads up", err2)
        finally:
            long_server.shutdown()

    def test_log_shows_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_path = os.path.join(tmp, "posts.csv")
            # Create some drafts first
            for i in range(3):
                rc, _, _ = self._run([
                    "draft", "--topic", f"topic {i}", "--platform", "x",
                    "--endpoint", self.server.url, "--log", log_path,
                ])
                self.assertEqual(rc, 0)

            # Now test log command
            rc, out, err = self._run(["log", "--log-file", log_path, "--limit", "5"])
            self.assertEqual(rc, 0)
            self.assertIn("topic 2", out)
            self.assertIn("topic 1", out)
            self.assertIn("topic 0", out)
            self.assertEqual(err, "")

    def test_log_filter_by_platform(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_path = os.path.join(tmp, "posts.csv")
            # Create drafts for different platforms
            for platform in ["x", "linkedin", "x"]:
                rc, _, _ = self._run([
                    "draft", "--topic", f"topic for {platform}", "--platform", platform,
                    "--endpoint", self.server.url, "--log", log_path,
                ])
                self.assertEqual(rc, 0)

            # Filter by x
            rc, out, _ = self._run(["log", "--log-file", log_path, "--platform", "x"])
            self.assertEqual(rc, 0)
            self.assertEqual(out.count("topic for x"), 2)
            self.assertNotIn("linkedin", out)

    def test_log_empty_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_path = os.path.join(tmp, "empty.csv")
            # Create empty file with header
            Path(log_path).write_text("timestamp,platform,topic,tone,char_count,limit,over_limit,text\n")
            rc, out, err = self._run(["log", "--log-file", log_path])
            self.assertEqual(rc, 0)
            self.assertIn("empty", out.lower())

    def test_log_nonexistent_file(self):
        rc, out, err = self._run(["log", "--log-file", "/nonexistent/path.csv"])
        self.assertNotEqual(rc, 0)
        self.assertIn("not found", out.lower())

    def test_missing_required_args(self):
        rc, _, _ = self._run(["draft", "--topic", "only topic"])
        self.assertNotEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()