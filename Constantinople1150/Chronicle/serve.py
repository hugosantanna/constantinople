"""Read-only, loopback-only server for the game, tools and generated art."""
import argparse
import gzip
import http.client
import io
import os
import re
import shutil
import socket
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
WORK = PROJECT.parent / 'Work'
ART = PROJECT / 'District' / 'Art'
TYPES = {
    '.mjs': 'text/javascript; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
    '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
    '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png',
    '.ttf': 'font/ttf', '.jpg': 'image/jpeg', '.webp': 'image/webp',
    '.glb': 'model/gltf-binary', '.bin': 'application/octet-stream',
    '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.mp4': 'video/mp4',
    '.wasm': 'application/wasm', '.ico': 'image/x-icon',
}
MOUNTS = {
    'assets/characters/': WORK / 'Characters',
    'assets/district/': WORK / 'Chronicle' / 'District',
    'assets/fonts/': ART / 'Reference' / 'Fonts',
    'assets/sounds/': ART / 'Sound',
    'assets/guide/': ART / 'Guide',
    'assets/preview/': PROJECT / 'Preview',
    'assets/city/': PROJECT / 'City' / 'QA',
    '': HERE,
}
PAGES = {'game': '/', 'workshop': '/workshop.html', 'story': '/Story/editor.html',
         'systems': '/Systems/lab.html', 'grade': '/Tools/grade.html',
         'rehearse': '/Tools/rehearsal.html', 'basket': '/Tools/basket_review.html',
         'street': '/Tools/exchange.html', 'letters': '/Story/knock-lab.html',
         'courier': '/?practice=letter&desk=1', 'loom': '/Story/loom.html',
         'staff': '/?practice=staff', 'walk': '/Tools/walk.html',
         'faces': '/Characters/face.html', 'water': '/?practice=water&at=offer&hour=day'}


def resolve_file(url, gzip_ok=True):
    """Keep both decoded paths and directory junctions inside the chosen mount."""
    name = unquote(urlsplit(url).path).removeprefix('/') or 'index.html'
    if '\\' in name or ':' in name or any(ord(c) < 32 for c in name):
        return None
    if any(not part or part.startswith('.') or part.endswith((' ', '.')) for part in name.split('/')):
        return None
    ext = Path(name).suffix.lower()
    if ext not in TYPES or name.lower().endswith('.local.json'):
        return None
    for prefix, root in MOUNTS.items():
        if not name.startswith(prefix):
            continue
        tail = name[len(prefix):]
        if prefix == 'assets/characters/' and ('/' in tail or ext not in ('.glb', '.json', '.webp')):
            return None
        if ('node_modules' in name.lower().split('/') and
                not name.startswith(('node_modules/three/build/', 'node_modules/three/examples/jsm/')) and
                name != 'node_modules/meshoptimizer/meshopt_decoder.mjs'):
            return None
        if prefix.startswith('assets/') and ext in ('.mjs', '.js', '.html', '.css'):
            return None
        root = root.resolve()
        variants = [gzip_ok, not gzip_ok] if prefix == 'assets/district/' else [False]
        for compressed in variants:
            path = (root / (tail + ('.gz' if compressed else ''))).resolve()
            if path.is_relative_to(root) and path.is_file():
                return path, TYPES[ext], compressed
        break
    return None


def byte_range(header, size):
    if not header:
        return 0, size - 1
    match = re.fullmatch(r'bytes=(\d*)-(\d*)', header)
    if not match or not any(match.groups()):
        raise ValueError('bad range')
    start, end = match.groups()
    if not start:
        return (max(0, size - int(end)), size - 1) if int(end) > 0 else (size, size - 1)
    return int(start), min(size - 1, int(end) if end else size - 1)


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def handle(self):
        try:
            super().handle()
        except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
            # A browser may close an idle keep-alive socket between requests.
            pass

    def log_request(self, code='-', size='-'):
        if self.server.verbose or (isinstance(code, int) and code >= 400):
            super().log_request(code, size)

    def do_HEAD(self):
        self.do_GET(head=True)

    def do_GET(self, head=False):
        host = self.headers.get('Host', '').lower().split(':', 1)[0]
        if host not in ('127.0.0.1', 'localhost'):
            self.send_error(403)
            return
        try:
            allow_gzip = bool(re.search(r'(?:^|,)\s*gzip\s*(?:;\s*q=(?:1(?:\.0*)?|0?\.\d*[1-9]\d*))?\s*(?:$|,)',
                                        self.headers.get('Accept-Encoding', ''), re.I))
            resolved = resolve_file(self.path, allow_gzip)
        except (OSError, ValueError, RuntimeError):
            resolved = None
        if not resolved:
            self.send_error(404)
            return
        path, mime, compressed = resolved
        try:
            handle = path.open('rb')
        except OSError:
            self.send_error(404)
            return
        with handle:
            stats = os.fstat(handle.fileno())
            size = stats.st_size
            encoded = compressed and allow_gzip
            etag = f'"{stats.st_mtime_ns:x}-{size:x}-{int(encoded)}"'
            if self.headers.get('If-None-Match') == etag:
                self.send_response(304)
                self.send_header('ETag', etag)
                self.send_header('Vary', 'Accept-Encoding')
                self.end_headers()
                return
            if compressed and not encoded:
                try:
                    data = gzip.decompress(handle.read())
                except (OSError, EOFError):
                    self.send_error(500, 'Corrupt district cache. Run preparation again.')
                    return
                handle = io.BytesIO(data)
                size = len(data)
            byte_header = None if encoded else self.headers.get('Range')
            try:
                start, end = byte_range(byte_header, size)
                if byte_header and (start >= size or end < start):
                    raise ValueError()
            except ValueError:
                self.send_response(416)
                self.send_header('Content-Range', f'bytes */{size}')
                self.send_header('Content-Length', '0')
                self.end_headers()
                return
            self.send_response(206 if byte_header else 200)
            self.send_header('Content-Type', mime)
            self.send_header('ETag', etag)
            self.send_header('Content-Length', str(end + 1 - start))
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Cross-Origin-Resource-Policy', 'same-origin')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('Vary', 'Accept-Encoding')
            if encoded:
                self.send_header('Content-Encoding', 'gzip')
            else:
                self.send_header('Accept-Ranges', 'bytes')
            if byte_header:
                self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
            self.end_headers()
            if head:
                return
            try:
                if not byte_header:
                    shutil.copyfileobj(handle, self.wfile, 256 * 1024)
                else:
                    handle.seek(start)
                    left = end + 1 - start
                    while left > 0:
                        block = handle.read(min(256 * 1024, left))
                        if not block:
                            break
                        self.wfile.write(block)
                        left -= len(block)
            except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
                pass


class LoopbackServer(ThreadingHTTPServer):
    # On Windows, SO_REUSEADDR can let two servers bind the same live
    # address. Leave a single owner for the save origin, even on a race.
    allow_reuse_address = os.name != 'nt'

    def server_bind(self):
        if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def server(port=0, verbose=False):
    listener = LoopbackServer(('127.0.0.1', port), Handler)
    listener.verbose = verbose
    return listener


def serving_here(port, page):
    """Recognize this checkout's live game. Never follow a local redirect."""
    if not 0 < port <= 65535:
        return False
    connection = http.client.HTTPConnection('127.0.0.1', port, timeout=1.5)
    try:
        for route in dict.fromkeys(('/', '/Interface/entry.mjs', urlsplit(page).path)):
            resolved = resolve_file(route)
            if not resolved:
                return False
            path, mime, _ = resolved
            stats = path.stat()
            tag = f'"{stats.st_mtime_ns:x}-{stats.st_size:x}-0"'
            connection.request('HEAD', route)
            with connection.getresponse() as reply:
                if (reply.status != 200 or reply.getheader('ETag') != tag or
                        reply.getheader('Content-Length') != str(stats.st_size) or
                        reply.getheader('Content-Type') != mime or
                        reply.getheader('Cross-Origin-Resource-Policy') != 'same-origin'):
                    return False
                reply.read()
        return True
    except (OSError, http.client.HTTPException, ValueError):
        return False
    finally:
        connection.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port', type=int, default=11500)
    p.add_argument('--page', choices=PAGES, default='game')
    p.add_argument('--open', action='store_true', help='Open the selected page in your browser')
    p.add_argument('--verbose', action='store_true')
    args = p.parse_args()
    try:
        listener = server(args.port, args.verbose)
    except OSError as error:
        if serving_here(args.port, PAGES[args.page]):
            url = f'http://127.0.0.1:{args.port}{PAGES[args.page]}'
            print(f'Constantinople 1150  {url}\nUsing the running local game.', flush=True)
            if args.open:
                webbrowser.open(url)
            return
        sys.exit(f'Cannot serve on 127.0.0.1:{args.port}. Check for another game window '
                 f'or pass --port 11501.\n{error}')
    with listener:
        url = f'http://127.0.0.1:{listener.server_port}{PAGES[args.page]}'
        print(f'Constantinople 1150  {url}\nUse Ctrl+C to stop the server.', flush=True)
        if args.open:
            webbrowser.open(url)
        try:
            listener.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
