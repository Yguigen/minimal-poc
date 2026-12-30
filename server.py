import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("PORT", "8000"))

PAGES = {
    "/": ("go.html", "text/html; charset=utf-8"),
    "/go.html": ("go.html", "text/html; charset=utf-8"),
    "/attack.html": ("attack.html", "text/html; charset=utf-8"),
}


def emit(event, **kw):
    rec = {"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "event": event}
    rec.update(kw)
    print(json.dumps(rec, ensure_ascii=False), flush=True)


class Handler(BaseHTTPRequestHandler):
    server_version = "i64-min"

    def log_message(self, fmt, *args):
        pass

    def _reply(self, status, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _record(self, body=b""):
        emit(
            "request",
            client=self.client_address[0],
            method=self.command,
            path=self.path,
            headers=dict(self.headers),
            body=body.decode("utf-8", "replace"),
        )

    def do_GET(self):
        self._record()
        u = urlparse(self.path)

        if u.path == "/healthz":
            self._reply(200, '{"ok":true}')
            return

        if u.path == "/beacon":
            q = parse_qs(u.query)
            emit(
                "beacon",
                kind=q.get("kind", [""])[0],
                case=q.get("case", [""])[0],
                v=q.get("v", [""])[0],
            )
            self._reply(200, '{"ok":true}')
            return

        page = PAGES.get(u.path)
        if page:
            fn, ctype = page
            with open(os.path.join(HERE, fn), "rb") as f:
                self._reply(200, f.read(), ctype)
            return

        self._reply(404, '{"error":"not found"}')

    def do_HEAD(self):
        self._reply(200, b"")

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0

        body = self.rfile.read(n) if n > 0 else b""
        self._record(body)

        resp = {
            "code": 0,
            "msg": "mock-ok",
            "data": {
                "balance": "8888.00",
                "user": "victim-64",
                "note": "i64-min-response",
            },
        }
        self._reply(200, json.dumps(resp, ensure_ascii=False))


if __name__ == "__main__":
    emit("start", port=PORT, dir=HERE)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()