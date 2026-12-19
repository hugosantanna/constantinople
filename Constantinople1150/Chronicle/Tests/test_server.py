"""Exercise the actual loopback handler without a district bake or browser."""
import gzip
import http.client
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import serve


class StaticGame(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / 'Interface').mkdir()
        (root / 'Interface/entry.mjs').write_text('export {}')
        (root / 'index.html').write_text('<title>Test</title>')
        (root / 'workshop.html').write_text('<title>Cast</title>')
        (root / 'book.bin').write_bytes(b'0123456789')
        (root / 'world.json.gz').write_bytes(gzip.compress(b'{"test":42}'))
        (root / 'private.local.json').write_text('private')
        (root / 'private.py').write_text('private')
        replace = patch.dict(serve.MOUNTS, {'assets/district/': root, '': root})
        replace.start()
        cls.addClassCleanup(replace.stop)
        cls.httpd = serve.server()
        cls.addClassCleanup(cls.httpd.server_close)
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.httpd.shutdown)

    def request(self, name, method='GET', **headers):
        conn = http.client.HTTPConnection('127.0.0.1', self.httpd.server_port, timeout=5)
        try:
            conn.request(method, name, headers=headers)
            reply = conn.getresponse()
            return reply.status, reply.headers, reply.read()
        finally:
            conn.close()

    def test_ranges(self):
        for spec, want in [('3-7', b'34567'), ('-4', b'6789'), ('8-', b'89'), ('8-999', b'89')]:
            status, headers, body = self.request('/book.bin', Range='bytes='+spec)
            self.assertEqual((status, body, int(headers['Content-Length'])), (206, want, len(want)))
        for bad in ['8-3', '10-', '0-1,3-6', '-', '-0']:
            status, headers, _ = self.request('/book.bin', Range='bytes='+bad)
            self.assertEqual((status, headers['Content-Range']), (416, 'bytes */10'))

    def test_revalidation(self):
        path = '/assets/district/world.json?version=1'
        status, headers, body = self.request(path, **{'Accept-Encoding': 'br, gzip, deflate'})
        self.assertEqual((status, headers['Content-Encoding'], gzip.decompress(body)), (200, 'gzip', b'{"test":42}'))
        args = {'If-None-Match': headers['ETag'], 'Accept-Encoding': 'gzip'}
        self.assertEqual(self.request(path, **args)[0], 304)
        for encoding in ['identity', 'gzip;q=0', 'gzip; q=0.000, br']:
            args['Accept-Encoding'] = encoding
            status, headers, body = self.request(path, **args)
            self.assertEqual((status, body), (200, b'{"test":42}'))
            self.assertNotIn('Content-Encoding', headers)
        self.assertEqual(self.request(path, 'HEAD')[2], b'')

    def test_launch_reuses_one_origin_without_stopping_the_game(self):
        port = self.httpd.server_port
        for page in ('/', '/?practice=staff', '/workshop.html'):
            self.assertTrue(serve.serving_here(port, page))
        self.assertFalse(serve.serving_here(port, '/Story/editor.html'))
        with patch.object(sys, 'argv', ['serve.py', '--open', '--port', str(port), '--page', 'staff']), \
             patch.object(serve.webbrowser, 'open') as opened:
            serve.main()
            opened.assert_called_once_with(f'http://127.0.0.1:{port}/?practice=staff')
        self.assertEqual(self.request('/book.bin')[2], b'0123456789')

    def test_other_checkout_or_redirect_is_not_opened(self):
        port = self.httpd.server_port
        origin = serve.resolve_file
        with tempfile.TemporaryDirectory() as tmp:
            different = Path(tmp) / 'entry.mjs'
            different.write_text('export const other = true')
            def candidate(route, *args):
                if route == '/Interface/entry.mjs' and not args:
                    return different, serve.TYPES['.mjs'], False
                return origin(route, *args)
            with patch.object(serve, 'resolve_file', candidate):
                self.assertFalse(serve.serving_here(port, '/'))
        def redirect(handler):
            handler.send_response(302)
            handler.send_header('Location', '/workshop.html')
            handler.send_header('Content-Length', '0')
            handler.end_headers()
        with patch.object(serve.Handler, 'do_HEAD', redirect), \
             patch.object(sys, 'argv', ['serve.py', '--port', str(port), '--open']), \
             patch.object(serve.webbrowser, 'open') as opened:
            with self.assertRaisesRegex(SystemExit, 'Cannot serve'):
                serve.main()
            opened.assert_not_called()

    def test_boundaries(self):
        for name in ['/%2e%2e/book.bin', '/.secret.json', '/book.bin%00', '/private.py',
                     '/private.local.json', '/.%5Cbook.bin', '/C:/book.bin', '/book.bin:foo.json',
                     '/assets/district/../book.bin', '/assets/district/', '/assets/district/world.json.gz']:
            self.assertEqual(self.request(name)[0], 404, name)
        self.assertEqual(self.request('/book.bin', Host='other.invalid')[0], 403)
        self.assertEqual(self.request('/book.bin', 'POST')[0], 501)


if __name__ == '__main__':
    unittest.main()
