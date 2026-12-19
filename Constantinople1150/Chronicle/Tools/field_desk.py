"""Exercise the lookouts editor, isolated preview, replay, pause and JSON export."""
import argparse
import json
from dispatch import SEED
from views import WORK, browser_page


def exercise(page, out, lang):
    click = lambda name: page.locator(f'[data-action={name}]').click()
    pick = lambda name, value: page.locator(f'select[name={name}]').select_option(value)
    desk = page.locator('dialog.field-desk[open]')
    wait, read, press = page.wait_for_function, page.evaluate, page.keyboard.press
    page.add_init_script(SEED)
    page.goto(f'/?inspect=1&practice=letter&desk=1&profile=light&lang={lang}', wait_until='domcontentloaded')
    storage = read('JSON.stringify(localStorage)')
    desk.wait_for(timeout=60000)
    page.set_default_timeout(25000)
    time = read('chronicle.c.trial.action.elapsed')
    assert read('chronicle.archive.medium===null')
    def capture(name):
        rect = desk.evaluate('(d)=>[d.clientWidth,d.scrollWidth,d.clientHeight,d.scrollHeight]')
        print(lang, name, rect, desk.locator('.field-take').inner_text(), flush=True)
        page.screenshot(path=out / (lang + '-' + name + '.png'))
        assert rect[0] >= rect[1]-1, rect
    capture('start')
    assert len(desk.locator('meter').all()) == 3
    pick('plan', 'relay')
    pick('ending', 'name')
    assert page.locator('select[name=plan]').input_value() == 'decoy'
    pick('to', 'well')
    pick('build', 'porter')
    pick('round', '2')
    pick('hour', 'night')
    slider = page.locator('input[name=chase]')
    slider.press('End')
    assert slider.input_value() == '5.95'
    click('reset-rules')
    assert slider.input_value() == '4.58'
    slider.press('ArrowLeft')
    assert slider.input_value() == '4.57'
    click('test-run')
    status = desk.locator('.field-status')
    wait('document.querySelector(".field-status").textContent.includes("30 Hz")')
    assert int(page.locator('.field-clock').get_attribute('max')) > 70
    desk.evaluate('(d)=>d.scrollTop=0')
    capture('forecast')
    page.locator('.field-log button').last.click()
    page.locator('.field-clock').press('Home')
    assert page.locator('.field-time').inner_text() == '0.0 s'
    page.locator('.field-clock').press('End')
    with page.expect_download() as save:
        click('route-data')
    path = out / (lang + '-run.json')
    save.value.save_as(path)
    trace = json.loads(path.read_text(encoding='utf-8'))
    assert trace['version'] == 1 and trace['config']['to'] == 'well'
    assert trace['config']['round'] == '2' and trace['policy'] == 'lure'
    assert trace['rules']['chase'] == 4.57 and len(trace['frames']) >= 70
    assert trace['events'] and all(len(f['watchers']) == 3 for f in trace['frames'])
    click('own-route')
    assert int(page.locator('.field-clock').get_attribute('max')) <= 1
    pick('policy', 'risk')
    click('test-run')
    wait('document.querySelector(".field-status").textContent.includes("30 Hz")')
    assert status.is_visible() and time == read('chronicle.c.trial.action.elapsed')
    page.set_viewport_size({'width': 390, 'height': 844})
    desk.evaluate('(d)=>d.scrollTop=0')
    capture('phone')
    desk.evaluate('(d)=>d.scrollTop=d.scrollHeight')
    capture('phone-controls')
    page.set_viewport_size({'width': 1280, 'height': 720})
    click('play-route')
    desk.wait_for(state='detached')
    wait('chronicle.screen==="play" && chronicle.c.trial?.config.build==="porter"')
    assert read('chronicle.c.trial.action.rules.chase') == 4.57
    assert read('chronicle.c.knock.round===2 && chronicle.c.trial.config.to==="well"')
    wait('chronicle.c.encounter?.running')
    page.keyboard.down('w')
    wait('chronicle.c.encounter.elapsed>3')
    page.keyboard.up('w')
    press('F4')
    desk.wait_for()
    capture('playback')
    assert int(page.locator('.field-clock').get_attribute('max')) >= 30
    press('F4')
    desk.wait_for(state='detached')
    press('Escape')
    page.locator('[data-action=restart]').wait_for()
    page.screenshot(path=out / (lang+'-pause.png'))
    assert storage == read('JSON.stringify(localStorage)')
    print(lang, 'Verified export, tuning, replay and untouched archives.', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=['en','pt'])
    args = parser.parse_args()
    out = WORK / 'Chronicle' / 'Post' / 'Lookouts'
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    with browser_page(1280, 720, errors=errors) as page:
        for lang in ([args.lang] if args.lang else ['en','pt']):
            try:
                exercise(page, out, lang)
            except Exception:
                page.screenshot(path=out / 'failure.png')
                print(page.locator('body').inner_text()[-650:], flush=True)
                raise
    if errors:
        raise RuntimeError(errors[:5])


if __name__ == '__main__':
    main()
