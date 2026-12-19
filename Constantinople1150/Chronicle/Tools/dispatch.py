"""Exercise the actual letter rehearsal with visible controls and protected browser slots."""
import argparse
from urllib.parse import urlencode

from trial_cast import capture_argument, cast_argument, trial_cast
from views import WORK, browser_page

SEED = """if (location.protocol==='http:') {
    for (const name of ['campaign','rehearsal']) {
        const key='chronicle.'+name+'.v1.'
        localStorage.setItem(key+'latest','1')
        for (let i=0;i<3;i++) {
            localStorage.setItem(key+i,'untouched '+i)
            localStorage.setItem(key+i+'.previous','previous '+i)
        }
    }
}"""


def play(args, page):
    config = dict(practice='letter', inspect='1', to=args.to, profile=args.profile, lang=args.lang,
                  build=args.build, round=args.round, ending=args.ending, hour=args.hour, weather=args.weather)
    wait, read, key = page.wait_for_function, page.evaluate, page.keyboard.press
    page.add_init_script(SEED)
    page.goto('/?' + urlencode(config), wait_until='domcontentloaded')
    storage = read('JSON.stringify(localStorage)')
    wait('document.body.dataset.screen==="play"')
    page.set_default_timeout(32000)
    page.locator('[data-action="practice"]').wait_for(state='attached')
    assert read('chronicle.archive.medium===null && chronicle.c.knock.active')
    assert read('chronicle.c.game.build') == args.build
    assert read('chronicle.c.knock.round') == args.round

    def snap(name):
        page.screenshot(path=args.output / (name + '.png'))
        print(name, read("""() => {
          const a=chronicle, e=a.c.encounter
          return [a.screen,e?.elapsed,e?.phase,e?.hand?.action,e?.watchers.map(w=>w.mode),a.stage.district.stats.errors]
        }"""), flush=True)

    wait('chronicle.c.encounter?.pass?.time>.75 || chronicle.c.encounter?.elapsed>2.5')
    snap('01-pass')
    wait('chronicle.c.encounter?.running')
    key('q')
    wait('chronicle.c.encounter?.hand?.elapsed>.88')
    assert read('chronicle.stage.first && !chronicle.c.view.first')
    if args.require_cast:
        assert read('chronicle.stage.cast.arms.equipped') == 'letter'
        assert read('chronicle.stage.cast.arms.current') == 'check_letter'
    snap('02-check')
    key('q')
    wait('chronicle.c.encounter?.running')
    wait('!chronicle.stage.first && !chronicle.c.view.first')
    page.keyboard.down('w')
    page.keyboard.down('f')
    wait('chronicle.c.encounter?.watchers[0].gap<6')
    snap('03-road')
    key('e')
    wait('chronicle.c.encounter?.drops[0]?.age>.08')
    snap('04-throw')
    wait('chronicle.c.encounter?.drops[0]?.landed')
    snap('05-landing')
    assert read('chronicle.c.encounter.decoys') == 1
    if args.require_cast:
        assert read('chronicle.stage.cast.post.paper[0]?.visible')
    key('Escape')
    page.keyboard.up('w')
    page.keyboard.up('f')
    page.locator('[data-action=restart]').wait_for()
    snap('06-pause')
    assert storage == read('JSON.stringify(localStorage)')
    page.locator('[data-action=restart]').click()
    wait('chronicle.c.encounter?.phase==="collect" && chronicle.screen==="play"')
    assert read('chronicle.c.encounter.decoys') == 2
    assert storage == read('JSON.stringify(localStorage)')
    assert not read('chronicle.stage.district.stats.errors')
    print('Both sets of slots and backups unchanged, restarted with two decoys.', flush=True)


def run(args):
    args.output.mkdir(exist_ok=True, parents=True)
    errors = []
    with trial_cast(args.library), browser_page(args.width, args.height, errors=errors) as page:
        try:
            play(args, page)
        except Exception:
            page.screenshot(path=args.output / 'failure.png')
            print(page.locator('body').inner_text()[:650], flush=True)
            raise
    if errors:
        raise RuntimeError(errors[:4])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', choices=['light','high','study'], default='light')
    parser.add_argument('--to', choices=['milion','well'], default='milion')
    parser.add_argument('--build', choices=['runner','scribe','porter'], default='runner')
    parser.add_argument('--ending', choices=['name','hired','cords','escort','knots','oven','pail'], default='cords')
    parser.add_argument('--round', choices=[1,2,3], type=int, default=1)
    parser.add_argument('--hour', choices=['dawn','day','dusk','night'], default='dusk')
    parser.add_argument('--weather', choices=['clear','rain','downpour','after','passing'], default='clear')
    parser.add_argument('--lang', choices=['en','pt'], default='en')
    parser.add_argument('--width', type=int, default=1280)
    parser.add_argument('--height', type=int, default=720)
    parser.add_argument('--require-cast', action='store_true')
    cast_argument(parser)
    capture_argument(parser, WORK/'Chronicle'/'Post'/'Play')
    run(parser.parse_args())
