"""Inspect Zoe's basket on the actual rig at a repeatable phase."""
import argparse
from trial_cast import capture_argument, cast_argument, trial_cast
from views import WORK, browser_page


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', action='store_true')
    parser.add_argument('--software', action='store_true')
    parser.add_argument('actions', nargs='*')
    cast_argument(parser)
    capture_argument(parser, WORK / 'Story' / 'QA')
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    with trial_cast(args.library), browser_page(1280, 800, software=args.software, errors=errors) as page:
        page.goto('/Tools/basket_review.html', wait_until='domcontentloaded')
        page.wait_for_function('window.basketPreview', timeout=40000)
        actions = page.evaluate('window.basketPreview.actions')
        for name in args.actions or actions:
            if name not in actions:
                raise ValueError(name)
            at = {'roll': 1, 'tuck': .57, 'tie': 1, 'cut': 1, 'pick': .41, 'pass': .66}.get(name, .23)
            state = 'kept' if name in ['tie', 'walk', 'pass'] else 'full'
            result = page.evaluate('a => window.basketPreview.report(...a)', [name, state, at])
            print(name, result, flush=True)
            assert result['triangles'] > 28500 and result['calls'] > 0
            if not result['bench']:
                assert result['visible']
            if name == 'view':
                assert result['clip'] == 'carry_walk'
            if args.captures:
                page.screenshot(path=out / ('weave-' + name + '.png'))
        page.select_option('#action', 'walk')
        page.click('#play')
        page.wait_for_function('Number(document.querySelector("#time").value) < 200')
        page.click('#play')
        page.click('#lang')
        page.select_option('#action', 'still')
        page.select_option('#state', 'kept')
        page.click('#right')
        page.click('#left')
        for width, height in [(390, 844), (320, 640)]:
            page.set_viewport_size({'width': width, 'height': height})
            page.wait_for_timeout(180)
            assert page.evaluate('document.documentElement.lang') == 'pt-BR'
            assert page.evaluate('document.body.scrollWidth <= innerWidth')
            if args.captures:
                page.screenshot(path=out / ('weave-' + str(width) + '.png'), full_page=True)
    if errors:
        raise RuntimeError(errors)


if __name__ == '__main__':
    main()
