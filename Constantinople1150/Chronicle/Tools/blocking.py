"""Inspect dialogue framing, locomotion, combat and the hand camera."""
from pathlib import Path
import argparse
from views import browser_page, WORK

SHOTS = {
    'start': ('start', {}),
    'anna': ('anna', {}),
    'irene': ('irene', {'node': 'loom'}),
    'leon': ('leon', {'node': 'staff'}),
    'first': ('duel', {'first': True, 'attack': 'guard', 'time': .1}),
    'strike': ('duel', {'attack': 'attack', 'time': .32}),
    'strong': ('duel', {'attack': 'heavy', 'time': .6}),
    'guard': ('duel', {'attack': 'guard', 'time': .1}),
    'counter': ('counter', {}),
    'well': ('well', {}),
    'shutter': ('well', {'node': 'shutter', 'time': .84}),
    'message': ('well', {'node': 'message', 'time': 1.2}),
    'board': ('well', {'node': 'wax', 'time': 1.15}),
    'pay': ('well', {'node': 'rope', 'time': 1.67}),
    'rope': ('well', {'node': 'rope', 'time': 4.25}),
    'catch': ('well', {'node': 'catch', 'time': .76}),
    'arch': ('milion', {'node': 'arch', 'time': .91}),
    'proof': ('milion', {'node': 'proof', 'time': 1.1}),
    'lift': ('scale', {}),
    'hands': ('duel', {'first': True, 'attack': 'heavy', 'time': .43}),
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--width', type=int, default=1024)
    p.add_argument('--height', type=int, default=576)
    p.add_argument('--profile', choices=['light', 'high', 'study'], default='high')
    p.add_argument('--hour', choices=['dawn', 'day', 'dusk', 'night'], default='dawn')
    p.add_argument('names', nargs='*')
    args = p.parse_args()
    errors = []
    out = WORK / 'Chronicle' / 'Blocking' / args.hour
    out.mkdir(parents=True, exist_ok=True)
    with browser_page(args.width, args.height, errors=errors) as page:
        page.goto(f'/Tools/blocking.html?profile={args.profile}&hour={args.hour}', wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        for name in args.names or SHOTS:
            target, options = SHOTS[name]
            stats = page.evaluate('([key, opts]) => window.shot(key, opts)', (target, options))
            assert not stats['errors'] and not stats['missing'], stats
            print(name, stats.get('pose'), stats['triangles'], flush=True)
            page.screenshot(path=out / (name + '.png'))
    if errors:
        raise RuntimeError(f'{len(errors)} browser errors')


if __name__ == '__main__':
    main()
