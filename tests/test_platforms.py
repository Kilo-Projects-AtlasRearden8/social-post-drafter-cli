"""Tests for platform limits."""

import unittest

from social_post_drafter.platforms import limit_for, normalize, platform_names


class PlatformsTest(unittest.TestCase):
    def test_known_limits(self):
        self.assertEqual(limit_for("x"), 280)
        self.assertEqual(limit_for("twitter"), 280)
        self.assertEqual(limit_for("bluesky"), 300)
        self.assertEqual(limit_for("threads"), 500)
        self.assertEqual(limit_for("linkedin"), 3000)

    def test_unknown_platform(self):
        self.assertIsNone(limit_for("does-not-exist"))

    def test_normalize(self):
        self.assertEqual(normalize("X"), "x")
        self.assertEqual(normalize("  LinkedIn "), "linkedin")

    def test_names_sorted(self):
        names = platform_names()
        self.assertEqual(names, sorted(names))
        self.assertIn("x", names)
        self.assertIn("reddit", names)
