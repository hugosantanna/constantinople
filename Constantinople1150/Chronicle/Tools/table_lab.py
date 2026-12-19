"""Exercise the tabletop author tool, URL round trips and optional cast on a private server."""
import argparse
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import expect

from trial_cast import capture_argument, cast_argument, trial_cast
from views import WORK, browser_page


def check_hands(page, args):
    """Match each live object to its line and inspect the hold in all three framings."""
    takes = [
        ('witness', 'changer', 'witness', 'show_purse', 'purse_light'),
        ('pay', 'changer', 'hands.offer.turn.cloak', 'rub_coin', 'coin'),
        ('caught', 'maria', 'step.held.chase.caught', 'show_purse', 'purse_heavy'),
        ('pass', 'maria', 'step.held.chase.caught.listen', 'return_purse', 'purse_heavy'),
    ]
    if page.evaluate("async()=>!!(await (await fetch('/assets/characters/manifest.json')).json()).assets.coin_bowl"):
        takes.extend([
            ('wages', 'leon', 'hands', 'hold_bowl', 'coin_bowl'),
            ('signal', 'leon', 'step.held', 'point_bowl', 'coin_bowl'),
        ])
    for name, actor, path, gesture, prop in takes:
        page.goto('/Tools/rehearsal.html?node=table&lang=pt&profile=light&inspect=1&t=2.07&path=' + path,
                  wait_until='domcontentloaded')
        page.wait_for_function('id => window.take?.actor.id === id', arg=actor)
        for view in ['portrait', 'hands', 'street']:
            page.locator(f'[data-action="{view}"]').click()
            facts = page.evaluate("""async () => {
                await document.fonts.ready
                for (let i = 0; i < 3; i++) await new Promise(requestAnimationFrame)
                const { actor, stage, state } = window.take
                const camera = stage.camera
                const point = actor.prop?.getWorldPosition(camera.position.clone()).project(camera)
                return { gesture:actor.current, visible:actor.prop?.visible,
                    expected:state.conversation.prop, same:actor.items.get(state.conversation.prop) === actor.prop,
                    ndc:point?.toArray() }
            }""")
            assert facts['gesture'] == gesture and facts.get('visible'), (name, view, facts)
            assert facts['same'] and facts['expected'] == prop, (name, view, facts)
            if actor=='leon':
                assert page.evaluate('!!take.actor.pouch?.visible')==(name=='wages')
            # Portrait deliberately crops below the neckline. Hands must centre
            # the object and Street must keep the same object in the frame.
            x, y, z = facts['ndc']
            assert -1 < z < 1, (name, view, facts)
            if view != 'portrait':
                assert max(abs(x), abs(y)) < (.08 if view == 'hands' else .95), (name, view, facts)
            if args.captures:
                page.screenshot(path=args.output / f'table-reading-{name}-{view}.png', animations='disabled')
    print(len(takes),'object holds matched their lines and camera positions.', flush=True)


def review(page, args):
    page.set_default_timeout(12000)
    page.add_init_script("""Object.defineProperty(navigator,'clipboard',
      { value: { writeText: async url => window.copied = url } })""")
    page.on('request', lambda r: cast.append(r.url) if '/assets/characters/' in r.url else None)
    cast = []
    find = page.locator

    def check(name, full=False):
        page.evaluate("async () => {await document.fonts.ready; await new Promise(requestAnimationFrame)}")
        gap = page.evaluate("""() => [document.documentElement.scrollWidth - innerWidth,
            ...Array.from(document.querySelectorAll('main button,main select,main p, #bar h1'))
              .filter(e => e.getBoundingClientRect().width > 0)
              .map(e=>e.scrollWidth-e.clientWidth)]""")
        assert max(gap) <= 2, (name, max(gap))
        if args.captures:
            page.screenshot(path=args.output / f'table-lab-{name}.png', full_page=full, animations='disabled')

    def replies(*ids):
        for key in ids:
            find(f'[data-reply="{key}"]').click()

    def outcome(key):
        expect(find('body')).to_have_attribute('data-result', key)

    def phase(key):
        expect(find('body')).to_have_attribute('data-phase', key)

    page.goto('/Story/table-lab.html')
    phase('offer')
    check('first')
    replies('witness', 'step')
    check('rush')
    replies('reload')
    phase('offer')
    replies('step', 'held', 'chase', 'caught', 'listen')
    link = find('.direct').get_attribute('href')
    assert parse_qs(urlparse(link).query)['node'] == ['table']
    heard = find('blockquote').inner_text()
    replies('return', 'name')
    outcome('name')
    ending = page.evaluate("async () => (await import('/Story/table-data.mjs')).settlements.name")
    assert find('blockquote').inner_text() == ending['close']['en']
    assert find('.settled .recall').inner_text() == ending['result']['en']
    find('#pin').click()
    phase('reckoning')
    replies('cords')
    outcome('cords')
    check('compare', True)
    find('#copy').click()
    copied = page.evaluate('window.copied')
    assert 'pin=' in copied
    page.goto(copied)
    outcome('cords')
    find('#swap').click()
    outcome('name')
    find('#locale').click()
    expect(find('html')).to_have_attribute('lang', 'pt-BR')
    check('compare-pt')
    find('#retry').click()
    phase('held')
    find('#release').click()
    replies('stay')
    find('#empty').check()
    expect(find('[data-reply="escort"]')).to_be_disabled()
    replies('offer', 'turn', 'away', 'hired')
    outcome('hired')
    for width, height in [(1120, 688), (860, 660), (740, 640), (390, 844), (320, 568)]:
        page.set_viewport_size({'width': width, 'height': height})
        find('#start').click()
        find('#favor').select_option('pair')
        check(str(width) + '-first')
        replies('hands')
        check(str(width) + '-choices')
        replies('knots')
        outcome('knots')
        find('#pin').click()
        for key in ['cords', 'hired', 'name', 'escort', 'knots', 'oven', 'pail']:
            find(f'[data-ending="{key}"]').click()
            outcome(key)
            check(str(width) + '-' + key, key == 'oven')
    page.goto('/Story/table-lab.html?favor=pair&path=hands.oven&pin=<img>')
    phase('truce')
    expect(find('#notice')).not_to_be_empty()
    assert page.evaluate('localStorage.length') == 0
    assert not cast, cast
    print('Table desk passed, both languages, seven endings, share and narrow layouts.', flush=True)
    if args.editor:
        for width, height in [(1440, 900), (1280, 720), (1241, 720), (1060, 668),
                              (1001, 668), (390, 844), (320, 568)]:
            page.set_viewport_size({'width': width, 'height': height})
            page.goto('/Story/editor.html?lang=pt')
            if width <= 1000:
                find('[data-panel="stage"]').click()
            expect(find('#telling')).to_be_visible()
            expect(find('#telling')).to_have_attribute('href', './table-lab.html?lang=pt')
            assert find('.modes').evaluate('e => e.scrollWidth - e.clientWidth') <= 1, width
            if args.captures:
                page.screenshot(path=args.output / f'table-editor-{width}.png')
        print('Story desk entry fits desktop and mobile.', flush=True)
    if args.cast or args.legacy:
        page.set_viewport_size({'width': 1280, 'height': 720})
        page.set_default_timeout(85000)
        page.goto('/Tools/rehearsal.html?lang=pt&node=table&path=hands&profile=light&inspect=1',
                  wait_until='domcontentloaded')
        page.wait_for_function('window.take?.actor.id === "leon"')
        assert page.evaluate('take.state.conversation.node.startsWith("table.truce.leon.")')
        assert page.evaluate('!take.stage.cast.actors.maria')
        assert not any('maria' in url.lower() for url in cast)
        if args.captures:
            page.screenshot(path=args.output / 'table-reading-leon.png')
        page.goto(link + '&profile=light&inspect=1', wait_until='domcontentloaded')
        if args.legacy:
            expect(find('#status')).to_contain_text('Develop.cmd PrepareRPG', timeout=85000)
            find('#telling').click()
            phase('promise')
            print('Legacy cast can rehearse Leon and return to the same Maria line.', flush=True)
            return
        page.wait_for_function('window.take?.actor.id === "maria"')
        assert page.evaluate('take.state.conversation.text.en') == heard
        page.locator('[data-action=share]').click()
        copied = page.evaluate('window.copied')
        assert 'node=table' in copied and 'listen' in copied and 'inspect=' not in copied
        if args.captures:
            page.screenshot(path=args.output / 'table-reading-maria.png')
        page.locator('[data-action=lang]').click()
        page.locator('#telling').click()
        phase('promise')
        expect(find('html')).to_have_attribute('lang', 'pt-BR')
        assert page.evaluate('localStorage.length') == 0
        print('Optional cast, take link and return to the same decision passed.', flush=True)
        check_hands(page, args)


def run(args):
    args.output.mkdir(exist_ok=True, parents=True)
    errors = []
    with trial_cast(args.library), browser_page(1440, 870, errors=errors) as page:
        try:
            review(page, args)
        except Exception:
            page.screenshot(path=args.output / 'table-lab-failure.png', full_page=True)
            print(page.locator('body').inner_text()[:600], flush=True)
            raise
    if errors:
        raise RuntimeError(errors[:3])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', action='store_true')
    parser.add_argument('--editor', action='store_true', help='Check entry links in the story editor')
    cast = parser.add_mutually_exclusive_group()
    cast.add_argument('--cast', action='store_true', help='Check the optional cast, both purses and the coin')
    cast.add_argument('--legacy', action='store_true', help='Test the fallback with a cast missing Maria')
    cast_argument(parser)
    capture_argument(parser, WORK / 'Story' / 'QA' / 'Table')
    run(parser.parse_args())
