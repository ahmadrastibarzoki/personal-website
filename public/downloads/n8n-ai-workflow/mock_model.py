"""Local deterministic HTTP fixture. Never use as a real model or public service."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.reply(200, {"ok": True})
        else:
            self.reply(404, {"error": "not found"})
    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_POST(self):
        if self.path != "/v1/chat/completions":
            self.reply(404, {"error": "not found"})
            return
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 20000:
                raise ValueError()
            data = json.loads(self.rfile.read(n))
            msg = data["messages"][-1]["content"]
            if not isinstance(msg, str):
                raise ValueError()
        except (ValueError, KeyError, TypeError, IndexError):
            self.reply(400, {"error": "bad fixture input"})
            return
        if msg == "FIXTURE_HTTP_ERROR":
            self.reply(503, {"error": "fixture unavailable"})
            return
        if msg == "FIXTURE_BAD_JSON":
            content = "not json"
        else:
            category = "BILLING" if msg == "Synthetic billing question" else "OTHER" if msg == "Synthetic unclear question" else "PRODUCT"
            obj = {"category": category, "requires_human": msg == "FIXTURE_REVIEW", "summary": "Synthetic classification"}
            if msg == "FIXTURE_EXTRA_FIELD":
                obj["send_authorized"] = True
            if msg == "FIXTURE_WRONG_TYPE":
                obj["requires_human"] = "false"
            if msg == "FIXTURE_UNKNOWN_CATEGORY":
                obj["category"] = "UNKNOWN"
            content = json.dumps(obj)
        self.reply(200, {"choices": [{"message": {"content": content}}]})

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8766), Handler).serve_forever()
