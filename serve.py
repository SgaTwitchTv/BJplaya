"""Serve the built React table and its stateless analysis API on localhost."""
import argparse
import json
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "Blackjack_Mathematical_Model" / "Python"))
from table import replay


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / "ui" / "dist"), **kwargs)

    def do_POST(self):
        if self.path != "/api/round":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 8192:
                raise ValueError("Nieprawidłowa długość żądania.")
            data = replay(json.loads(self.rfile.read(size)))
            status = 200
        except ValueError as exc:
            status, data = 400, {"error": str(exc)}
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    port = parser.parse_args().port
    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        print(f"BJplaya: http://127.0.0.1:{port}", flush=True)
        server.serve_forever()
