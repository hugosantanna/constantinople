"""Render repeatable cameras from a fresh browser and record real draw counts."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import sys
import threading
import time
from urllib.parse import urlencode

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from serve import server, WORK


@contextmanager
def browser_page(width=1152, height=648, software=False, errors=None):
    with server() as listener, sync_playwright() as driver:
        thread = threading.Thread(target=listener.serve_forever, daemon=True)
        thread.start()
        try:
            flags = ['--enable-unsafe-swiftshader', '--disable-background-networking']
            if software:
                flags += ['--use-gl=angle', '--use-angle=swiftshader']
            else:
                flags += ['--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=d3d11']
            browser = driver.chromium.launch(channel='chrome', args=flags)
            try:
                url = f'http://127.0.0.1:{listener.server_port}'
                page = browser.new_page(viewport={'width': width, 'height': height},
                                        base_url=url, device_scale_factor=1)
                def record(message):
                    print('Browser:', message, flush=True)
                    if errors is not None:
                        errors.append(str(message))
                def console(message):
                    if message.type == 'error':
                        record(message.text)
                    elif message.type in ['warning', 'log'] and 'GPU stall' not in message.text:
                        print(message.type, message.text[:240], flush=True)
                page.on('console', console)
                page.on('pageerror', lambda error: record(error.stack or str(error)))
                page.set_default_timeout(120000)
                yield page
            finally:
                browser.close()
        finally:
            listener.shutdown()
            thread.join()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stops', nargs='*')
    parser.add_argument('--profile', choices=['light', 'high', 'study'], default='high')
    parser.add_argument('--hour', choices=['dawn', 'day', 'dusk', 'night'], default='dawn')
    parser.add_argument('--width', type=int, default=1152)
    parser.add_argument('--height', type=int, default=648)
    parser.add_argument('--software', action='store_true')
    args = parser.parse_args()
    stops = args.stops or ['WalkFilm.Road', 'Bread.Door', 'Bread.Inside', 'Exchange.Stalls']
    out = WORK / 'Chronicle' / 'Views' / args.profile
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    with browser_page(args.width, args.height, args.software, errors) as page:
        start = time.perf_counter()
        query = urlencode(dict(profile=args.profile, hour=args.hour, view=stops[0]))
        page.goto('/Tools/views.html?' + query, wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        print('GPU', page.evaluate("""() => {
            const gl = document.querySelector('canvas').getContext('webgl2')
            const ext = gl.getExtension('WEBGL_debug_renderer_info')
            return gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL || gl.RENDERER)
        }"""), flush=True)
        for i, name in enumerate(stops):
            status = page.evaluate('([key, hour]) => window.view(key, hour)', [name, args.hour]) if i else page.evaluate('window.initial')
            print(name, status, round(time.perf_counter() - start, 2), 's', flush=True)
            path = out / (name + '-' + args.hour + '.png')
            if path.resolve().parent != out.resolve():
                raise ValueError('Invalid capture name')
            page.screenshot(path=path)
            start = time.perf_counter()
    if errors:
        raise RuntimeError(f'{len(errors)} browser errors. Check the log.')


if __name__ == '__main__':
    main()
