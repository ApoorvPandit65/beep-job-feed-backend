"""Minimal standard-library HTTP API for the job feed.

Run from the project directory:
    python -m jobfeed.server
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .feed import load, search

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


class JobFeedHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path != "/jobs":
            self._send(404, {"error": "Not found. Use GET /jobs."})
            return

        params = parse_qs(parsed.query)
        city = params.get("city", [None])[0]
        query = params.get("q", [None])[0]
        fresher_param = params.get("fresher_only", ["true"])[0].casefold()
        fresher_only = fresher_param not in {"0", "false", "no"}

        try:
            results = search(load(str(DATA_FILE)), city=city,
                             role_contains=query, fresher_only=fresher_only)
            self._send(200, {"count": len(results), "jobs": results})
        except (OSError, ValueError, TypeError) as exc:
            self._send(500, {"error": "Unable to load or search jobs.", "detail": str(exc)})

    def _send(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        # Keep the demo server output concise.
        print("%s - %s" % (self.address_string(), fmt % args))


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), JobFeedHandler)
    print("Job feed API running at http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server...")
    finally:
        server.server_close()
