"""Tests for the drafting logic against a mock endpoint."""

import unittest

from social_post_drafter.client import OpenAICompatibleClient
from social_post_drafter.drafter import draft
from mock_endpoint import MockEndpoint


class DrafterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = MockEndpoint(responder=lambda body: {
            "choices": [{"message": {"content": "A" * 400}}]
        })

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_over_limit_flag(self):
        client = OpenAICompatibleClient(self.server.url, "mock")
        result = draft("my AI book", "x", "friendly", client)
        self.assertEqual(result.char_count, 400)
        self.assertEqual(result.limit, 280)
        self.assertTrue(result.over_limit)
        self.assertEqual(result.platform, "x")

    def test_within_limit(self):
        client = OpenAICompatibleClient(self.server.url, "mock")
        result = draft("my AI book", "linkedin", "professional", client)
        self.assertEqual(result.char_count, 400)
        self.assertEqual(result.limit, 3000)
        self.assertFalse(result.over_limit)

    def test_unknown_platform_has_no_limit(self):
        client = OpenAICompatibleClient(self.server.url, "mock")
        result = draft("my AI book", "nope", "friendly", client)
        self.assertIsNone(result.limit)
        self.assertFalse(result.over_limit)
