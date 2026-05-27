"""Simple server for Nox web interface"""
import http.server
import socketserver
import os

PORT = 9999
DIR = "/Users/aj/nox-voice/web"

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR, **kwargs)

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        super().end_headers()

socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"Nox web: http://localhost:{PORT}")
    httpd.serve_forever()
