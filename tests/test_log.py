"""Tests for the CSV log."""

import os
import tempfile
from pathlib import Path
import unittest

from social_post_drafter.drafter import Draft
from social_post_drafter.log import append


class LogTest(unittest.TestCase):
    def test_append_creates_file_with_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "posts.csv"
            draft = Draft("x", "topic", "friendly", "Hi", 2, 280, False)
            append(log_path, draft)
            append(log_path, draft)

            with open(log_path, encoding="utf-8") as handle:
                lines = handle.read().splitlines()

            self.assertEqual(lines[0], "timestamp,platform,topic,tone,char_count,limit,over_limit,text")
            self.assertEqual(len(lines), 3)
            self.assertIn("x", lines[1])
            self.assertIn("no", lines[1])
