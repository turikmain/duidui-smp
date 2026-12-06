from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Local lab is running!")

    def do_POST(self):
        size = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(size)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Received: " + data)

HTTPServer(("127.0.0.1", 8080), Handler).serve_forever()
