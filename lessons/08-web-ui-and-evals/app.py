"""Lesson 8, part 1: a web chat page for the RAG, with no web framework.

Run:  python app.py   then open http://localhost:8000
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from rag_core import ask

PAGE = (Path(__file__).parent / "index.html").read_bytes()

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # The browser asks for "/" and gets the chat page
        if self.path != "/":
            return self.send_error(404)
        self._send(200, "text/html; charset=utf-8", PAGE)

    def do_POST(self):
        # The page sends {"question": "..."} to /ask and gets the answer back as JSON
        if self.path != "/ask":
            return self.send_error(404)
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"{}")
        question = str(body.get("question", "")).strip()
        if not question:
            return self._send(400, "application/json", b'{"error": "Type a question first."}')
        try:
            result = ask(question)
        except Exception as e:                       # e.g. Ollama isn't running
            return self._send(500, "application/json", json.dumps({"error": str(e)}).encode())
        self._send(200, "application/json", json.dumps(result).encode())

    def _send(self, status, content_type, data):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        print(f"  {self.command} {self.path}")

if __name__ == "__main__":
    # 127.0.0.1 means only this Mac can open the page, not other machines on the network
    print("Handbook assistant running at http://localhost:8000  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
