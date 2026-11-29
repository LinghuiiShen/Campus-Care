"""Run with: python3 -m app.server --port 8765"""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import urlparse

from .model import load_env
from .retrieval import ROOT
from .service import ChatService
from .summary import build_summary
from .vision import MAX_PHOTO_REQUEST_BYTES

STATIC = Path(__file__).parent / 'static'


def make_handler(service):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            # Do not log user questions or model credentials.
            pass

        def send(self, status, body, content_type='application/json; charset=utf-8'):
            if isinstance(body, dict):
                body = json.dumps(body, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = urlparse(self.path).path
            if path == '/api/status':
                return self.send(200, service.status())
            files = {'/': ('index.html', 'text/html; charset=utf-8'),
                     '/app.js': ('app.js', 'text/javascript; charset=utf-8'),
                     '/styles.css': ('styles.css', 'text/css; charset=utf-8')}
            if path in files:
                name, mime = files[path]
                return self.send(200, (STATIC / name).read_bytes(), mime)
            self.send(404, {'error': 'Not found'})

        def do_POST(self):
            if self.path not in {'/api/ask', '/api/summary'}:
                return self.send(404, {'error': 'Not found'})
            expected_hosts = {f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}'}
            if self.headers.get('Host') not in expected_hosts:
                return self.send(403, {'error': 'Use the local server address'})
            origin = self.headers.get('Origin')
            if origin and (urlparse(origin).netloc not in expected_hosts or urlparse(origin).scheme != 'http'):
                return self.send(403, {'error': 'Cross-origin request rejected'})
            if self.headers.get('Content-Type', '').split(';')[0] != 'application/json':
                return self.send(415, {'error': 'JSON request required'})
            try:
                length = int(self.headers.get('Content-Length', '0'))
                limit = MAX_PHOTO_REQUEST_BYTES if self.path == '/api/ask' else 64000
                if not 0 < length <= limit:
                    return self.send(413, {'error': 'Request is empty or too large'})
                data = json.loads(self.rfile.read(length))
                if not isinstance(data, dict):
                    raise ValueError('Expected a JSON object')
                if length > 64000 and data.get('image') is None:
                    return self.send(413, {'error': 'Text request is too large'})
                if self.path == '/api/summary':
                    response = build_summary(data.get('context'), data.get('context_questions'),
                                             data.get('language', 'en'), data.get('reviewed_facts'))
                else:
                    response = service.ask(data.get('question'), data.get('answer_language', 'auto'),
                                           data.get('source_language'), data.get('context'), data.get('context_questions'), data.get('image'),
                                           data.get('reviewed_facts'))
                self.send(200, response)
            except (ValueError, TypeError, UnicodeError) as exc:
                self.send(400, {'error': str(exc)})

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    load_env(ROOT / '.env')
    service = ChatService()
    server = ThreadingHTTPServer(('127.0.0.1', args.port), make_handler(service))
    print(f'Open http://127.0.0.1:{server.server_port} ({service.status()["mode"]} mode)', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
