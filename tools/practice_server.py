"""A tiny stand-in for the practice mail server (Resend API shape), so Mailroom can be tried locally.

Run: uv run python tools/practice_server.py [port]
It never sends anything. It only remembers the emails it was given, in memory.
"""
import json
import sys
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

EMAILS: dict[str, dict[str, Any]] = {}
KEYS: dict[str, tuple[str, str]] = {}


class Handler(BaseHTTPRequestHandler):
    def reply(self, status: int, body: dict[str, Any]) -> None:
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        if self.path == "/emails":
            self.reply(200, {"data": list(EMAILS.values())})
        elif self.path.startswith("/emails/") and self.path[8:] in EMAILS:
            self.reply(200, EMAILS[self.path[8:]])
        else:
            self.reply(404, {"statusCode": 404, "name": "not_found", "message": "Email not found"})

    def do_POST(self) -> None:
        payload = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        if self.path != "/emails":
            return self.reply(404, {"statusCode": 404, "name": "not_found", "message": "Route not found"})
        if not payload.get("subject"):
            return self.reply(422, {"statusCode": 422, "name": "missing_required_field",
                                    "message": "Missing subject field."})
        key = self.headers.get("Idempotency-Key")
        fingerprint = json.dumps([payload["to"][0], payload["subject"]])
        if key and key in KEYS:
            known_id, known = KEYS[key]
            if known != fingerprint:
                return self.reply(409, {"statusCode": 409, "name": "invalid_idempotent_request",
                                        "message": "Same key, different request."})
            return self.reply(200, {"id": known_id})
        email_id = str(uuid.uuid4())
        EMAILS[email_id] = {"id": email_id, "to": payload["to"], "subject": payload["subject"],
                            "from": payload.get("from")}
        if key:
            KEYS[key] = (email_id, fingerprint)
        self.reply(200, {"id": email_id})

    def log_message(self, format: str, *args: Any) -> None:
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
    print(f"practice server on http://localhost:{port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
