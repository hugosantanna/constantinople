"""Use lessons in the live character menu and check a specialist after reload."""
import argparse

from views import browser_page, WORK


def run(lang, profile):
    out = WORK / 'Chronicle' / 'Training' / lang
    out.mkdir(exist_ok=True,parents=True)
    errors = []
    with browser_page(1380,790,errors=errors) as page:
        page.set_default_timeout(17000)
        def click(action):
            page.locator(f'[data-action="{action}"]:visible').first.click()
        def state(screen):
            page.locator(f'body[data-screen="{screen}"]').wait_for(state='attached',timeout=60000)
        def talents():
            return page.evaluate('window.chronicle.c.game.talents')
        def capture(name):
            page.evaluate('document.fonts.ready')
            page.wait_for_timeout(270)
            page.screenshot(path=out / f'{name}.png', animations='disabled')
            bad = page.evaluate("""() => [...document.querySelectorAll(
            '#interface,.lesson-paper,.teaching-tree,.lesson-body,.lesson-head,.lesson-node,.lesson-detail,.lesson-actions,.skill-body'
            )].filter(e=>e.scrollWidth>e.clientWidth+2).map(e=>[e.className,e.scrollWidth-e.clientWidth])""")
            assert not bad, bad
        def grant():
            # Stand-in for a paid bakery order in a disposable profile.
            assert page.evaluate("""window.chronicle.c.action({
              type:'grant',xp:50,key:'check-lessons'
            }).ok""")
        def chosen():
            return page.locator('[aria-pressed=true].lesson-node').get_attribute('data-action')
        try:
            page.goto(f'/?inspect=1&lang={lang}&profile={profile}', wait_until='domcontentloaded')
            click('new')
            click('enter')
            state('play')
            page.keyboard.press('k')
            state('character')
            capture('character')
            click('lessons')
            state('lessons')
            assert talents() == []
            assert chosen() == 'lesson-road'
            capture('first')
            click('lesson-yard')
            assert not page.locator('[data-action=learn]').count()
            capture('locked')
            page.keyboard.press('ArrowLeft')
            assert chosen() == 'lesson-road'
            click('learn')
            assert talents() == ['road']
            page.keyboard.press('ArrowDown')
            assert chosen() == 'lesson-relay'
            assert not page.locator('[data-action=learn]').count()
            capture('xp')
            page.keyboard.press('Escape')
            state('character')
            grant()
            click('lessons')
            click('lesson-slip')
            click('learn')
            assert talents() == ['road','slip']
            capture('learnt')
            for width,height in [(1060,640),(920,692),(640,740),(390,844),(320,568)]:
                page.set_viewport_size(dict(width=width,height=height))
                capture(f'tree-{width}')
                if width==390:
                    page.keyboard.press('ArrowUp')
                    assert chosen() == 'lesson-grip'
                    click('lesson-slip')
            page.reload(wait_until='domcontentloaded')
            click('continue')
            state('play')
            assert talents()==['road','slip']
            page.keyboard.press('k')
            click('lessons')
            assert chosen()=='lesson-slip'
            click('unlearn')
            assert talents()==[]
            click('lesson-road')
            click('learn')
            click('lesson-relay')
            click('learn')
            assert talents()==['road','relay']
            click('language')
            assert chosen()=='lesson-relay'
            page.set_viewport_size(dict(width=1380,height=790))
            capture('alternate')
            print('Two paths, lock, rank, save, reset and keyboard passed', lang, flush=True)
        except Exception:
            page.screenshot(path=out / 'failure.png')
            raise
    assert not errors, errors[:2]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=['en', 'pt'], default='en')
    parser.add_argument('--profile', choices=['light','high','study'], default='high')
    options = parser.parse_args()
    run(options.lang, options.profile)
