"""Tests for the LLM client against a mock endpoint."""

import unittest

from social_post_drafter.client import (
    ChatMessage,
    DrafterError,
    OpenAICompatibleClient,
)
from mock_endpoint import MockEndpoint


class ClientTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = MockEndpoint(responder=lambda body: {
            "choices": [{"message": {"content": "Hello from the mock."}}]
        })

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_chat_returns_content(self):
        client = OpenAICompatibleClient(self.server.url, "mock-model")
        text = client.chat([ChatMessage("user", "Say hi")])
        self.assertEqual(text, "Hello from the mock.")
        self.assertEqual(self.server.last_request["model"], "mock-model")

    def test_unreachable_endpoint(self):
        client = OpenAICompatibleClient("http://127.0.0.1:1", "mock", timeout=2.0)
        with self.assertRaises(DrafterError):
            client.chat([ChatMessage("user", "hi")])

    def test_malformed_response(self):
        bad = MockEndpoint(responder=lambda body: {"not": "choices"})
        try:
            client = OpenAICompatibleClient(bad.url, "mock")
            with self.assertRaises(DrafterError):
                client.chat([ChatMessage("user", "hi")])
        finally:
            bad.shutdown()
