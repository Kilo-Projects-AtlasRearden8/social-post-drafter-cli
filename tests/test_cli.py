"""End-to-end CLI tests against the mock endpoint."""

import contextlib
import io
import os
import tempfile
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
            rc = main(args)
        return rc, out.getvalue(), err.getvalue()

    def test_platforms(self):
        rc, out, _ = self._run(["platforms"])
        self.assertEqual(rc, 0)
        self.assertIn("x", out)
        self.assertIn("280", out)

    def test_config(self):
        rc, out, _ = self._run(["config"])
        self.assertEqual(rc, 0)
        self.assertIn("localhost:11434/v1", out)
        self.assertIn("llama3.2", out)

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
                self.assertIn("warning", err)
                self.assertIn("exceeds", err)
        finally:
            long_server.shutdown()

    def test_missing_required_args(self):
        with self.assertRaises(SystemExit):
            self._run(["draft", "--topic", "only topic"])
