"""Local mock OpenAI-compatible endpoint for tests (no network beyond localhost)."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable


class _Handler(BaseHTTPRequestHandler):
    responder: Callable[[dict], dict] | None = None
    last_request: dict | None = None

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        body = json.loads(raw) if raw else {}
        _Handler.last_request = body
        if _Handler.responder is not None:
            payload = _Handler.responder(body)
        else:
            payload = {
                "choices": [
                    {"message": {"content": "This is a draft post about the topic."}}
                ]
            }
        body_bytes = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body_bytes)))
        self.end_headers()
        self.wfile.write(body_bytes)

    def log_message(self, *args) -> None:
        pass  # silence test-server noise


class MockEndpoint:
    """A throwaway ThreadingHTTPServer acting as an OpenAI-compatible endpoint."""

    def __init__(self, responder: Callable[[dict], dict] | None = None) -> None:
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.port = self.server.server_address[1]
        self.url = f"http://127.0.0.1:{self.port}/v1"
        _Handler.responder = responder
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    @property
    def last_request(self):
        return _Handler.last_request

    def shutdown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        _Handler.responder = None
        _Handler.last_request = None
