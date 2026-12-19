"""Capture fixed review sheets from the game loader in headless Chromium.

Open /Characters/review.html?plate=cast directly on the Chronicle server for
manual review. This command starts a private instance on a free loopback port.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
from threading import Thread
from urllib.parse import urlencode

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import serve

SHEETS = ('cast', 'heads', 'profile', 'back', 'shoulders', 'acting', 'faces', 'activity', 'attack',
          'heavy', 'impact', 'reactions', 'grips', 'first', 'reach', 'tape', 'tools', 'loaf',
          'tablet', 'coin', 'board', 'dice', 'figs', 'presentation', 'passing', 'pinch',
          'staff', 'paired', 'staff_view', 'staff_arc', 'apron', 'shawl', 'witnesses', 'gallery', 'milion',
          'lowering', 'feeding', 'gear', 'layers', 'arms', 'wrapped_view', 'travel', 'kit',
          'brows', 'eyelids', 'hairline', 'whiskers', 'midshot', 'vowels', 'voice_profile',
          'carry', 'passing_basket', 'basket_view', 'basket_grip',
          'debate', 'indicate', 'remark')
EXTRA = {
    ('wraps','quilted'): ('handles',),
    ('petros',): ('petros','guard_face','guard_detail','warning','rush','shove',
                  'shove_contact','shove_pair','guard_exit'),
    ('changer',): ('changer','changer_face','coin_gesture'),
    ('maria',): ('maria','maria_face','catch_purse','payback'),
    ('changer','maria'): ('purse_hands',),
    ('purse_heavy','purse_light'): ('purses',),
    ('coin_bowl',): ('bowl',),
    ('letter','decoy'): ('packets',),
    ('watch_gate','watch_lane','watch_port'): ('watch','watch_face'),
}
MOVES = {
    ('player','staff_check',('leon','staff','player_view','quilted','wraps','wraps_view')): (
        'drill','drill_contact','drill_reverse','drill_view','drill_guard','drill_miss'),
    ('player','staff_close',('leon','staff')): ('drill_step',),
    ('player','brace',()): ('brace','sidestep','defence','defence_view'),
    ('player','brace',('petros',)): ('holding_line','parry','pushed'),
    ('leon','hold_bowl',('coin_bowl',)): ('bowl_hands','bowl_point','save_bowl','bowl_toss'),
    ('leon','hold_bowl',('coin_bowl','petros')): ('bowl_contact',),
    ('player','check_letter',('letter','decoy')): ('packet_hands','packet_pass','packet_view','packet_drop'),
    ('irene','show_letter',('letter','zoe','stranger')): ('readers',),
    ('player','pass_letter',('letter','irene','stranger')): ('packet_pair',),
    ('zoe','lift_letter',('letter','player')): ('haul','haul_transfer','haul_grip','haul_read'),
    ('player','catch_deflect',('watch_gate','watch_lane','watch_port','player_view')): (
        'catch_turn','catch_block','catch_drop','catch_contact','catch_camera','catch_wraps'),
    ('watch_gate','reach',('watch_lane','watch_port','player')): (
        'watch_gait','watch_signal','watch_cloth','watch_search','watch_reach',
        'watch_pair','watch_contact','watch_stagger'),
}


def render(browser, listener, plates, scale, output):
    for plate in plates:
        page = browser.new_page(viewport={'width': 1200, 'height': 850})
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('console', lambda msg: errors.append(msg.text)
                if msg.type == 'error' or 'THREE.' in msg.text and msg.type == 'warning' else None)
        query = urlencode({'plate': plate, 'scale': scale})
        page.goto(f'http://127.0.0.1:{listener.server_port}/Characters/review.html?{query}')
        page.wait_for_function('() => !!document.body.dataset.result', timeout=120000)
        if errors or page.locator('body').get_attribute('data-result') != 'ready':
            raise RuntimeError('\n'.join(errors) or page.locator('body').inner_text())
        dest = output / (plate + '.png')
        # Readers can keep the last complete sheet open while we render.
        temporary = dest.with_suffix(f'.png.{os.getpid()}.part')
        temporary.write_bytes(page.locator('main').screenshot(type='png'))
        temporary.replace(dest)
        print(dest, flush=True)
        page.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    options = (*SHEETS,*(v for group in (EXTRA,MOVES) for values in group.values() for v in values))
    p.add_argument('plates', nargs='*', help='all, or any of ' + ', '.join(options))
    p.add_argument('--scale', type=float, default=1.)
    p.add_argument('--channel', choices=('chrome', 'msedge', 'chromium'), default='chrome')
    p.add_argument('--output', type=Path, default=serve.WORK/'Characters'/'QA')
    p.add_argument('--library',type=Path,help='Preview an alternate generation under Work/Characters')
    args = p.parse_args()
    if not .25 <= args.scale <= 2.:
        p.error('Use a scale between .25 and 2.')
    plates = SHEETS if args.plates == ['all'] else (args.plates or ['cast', 'heads', 'attack', 'grips'])
    for plate in plates:
        if plate not in options:
            p.error('Unknown plate ' + plate)
    if args.library:
        folder = args.library.resolve()
        if (not folder.is_relative_to((serve.WORK/'Characters').resolve())
                or not (folder/'manifest.json').is_file()):
            p.error('Choose a generated library under Work/Characters')
        serve.MOUNTS['assets/characters/'] = folder
    if args.plates==['all']:
        manifest = serve.MOUNTS['assets/characters/']/'manifest.json'
        ids = json.loads(manifest.read_text('utf8'))['assets']
        plates = [*plates,*(shot for roles,names in EXTRA.items()
                            if set(roles)<=ids.keys() for shot in names),
                  *(shot for (role,action,props),names in MOVES.items()
                    if role in ids and action in ids[role]['clips'] and set(props)<=ids.keys()
                    for shot in names)]
    args.output.mkdir(parents=True, exist_ok=True)
    with serve.server() as listener, sync_playwright() as pw:
        thread = Thread(target=listener.serve_forever, daemon=True)
        thread.start()
        try:
            browser = pw.chromium.launch(channel=args.channel, headless=True)
            try:
                render(browser, listener, plates, args.scale, args.output)
            finally:
                browser.close()
        finally:
            listener.shutdown()
            thread.join()


if __name__ == '__main__':
    main()
