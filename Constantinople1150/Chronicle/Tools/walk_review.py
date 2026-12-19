"""Check the local inspector with two actual Regia timings and their native reports."""
import argparse
import csv
import json
from pathlib import Path
from views import WORK, browser_page
from walk_book import book


def compare(path, report):
    full = json.loads(path.with_name('summary.json').read_text(encoding='utf-8-sig'))['Full']
    assert full['frames'] == report['frames']
    assert full['hitch33'] == report['slow']
    for key in ('fps', 'p95', 'p99', 'max'):
        expected = full[key] if key == 'fps' else full['frame_ms'][key]
        assert abs(report[key] - expected) < .00051, (report[key], expected)
    selected = report['sample']
    with path.open(encoding='utf-8-sig', newline='') as file:
        actual = next(row for i, row in enumerate(csv.DictReader(file), 2) if i == selected['row'])
    for key in selected.keys() & actual.keys():
        assert float(actual[key]) == selected[key], key
    return selected


def verify(page, lang, paths, output):
    def click(key):
        page.locator('#' + key).click()

    def capture(name):
        page.screenshot(path=output / f'{name}-{lang}.png', full_page=True)
        assert page.evaluate('''()=> document.documentElement.scrollWidth<=innerWidth+1'''),name

    def download(name):
        with page.expect_download() as task:
            click('report')
        dest = output / (name + '-' + lang + '.json')
        task.value.save_as(dest)
        return json.loads(dest.read_text(encoding='utf-8'))

    page.set_default_timeout(16000)
    page.goto('/Tools/walk.html?lang=' + lang)
    page.evaluate('document.fonts.ready')
    capture('start')
    page.locator('#fileA').set_input_files(paths[0])
    page.wait_for_selector('#desk:visible')
    page.locator('#fileB').set_input_files(paths[1])
    page.wait_for_selector('#swap:visible')
    click('worst')
    capture('slow')
    report = download('walk')
    worst = compare(paths[0], report['selected'])
    compare(paths[1], report['reference'])
    assert worst['frame_ms'] == report['selected']['max']
    if page.locator('#retract').is_enabled():
        click('retract')
        capture('pull')
        change = download('turn')
        frame = compare(paths[0], change['selected'])
        delta = frame['previousArmCm'] - frame['arm_cm']
        assert abs(change['selected']['retract']['amount'] - delta) < 1e-6
        click('close')
        assert page.locator('#chart').input_value() == 'arm_cm'
    page.locator('#leg').select_option(str(worst['leg']))
    click('worst')
    assert int(page.locator('#cursor').input_value()) == worst['row'] - 2
    click('swap')
    click('swap')
    assert page.locator('#leg').input_value() == str(worst['leg'])
    page.locator('#plot').click(position={'x': 62, 'y': 50})
    page.wait_for_timeout(90)
    page.locator('#target').select_option('16.6667')
    page.locator('#map').click(position={'x': 100, 'y': 100})
    page.wait_for_timeout(90)
    page.locator('#cursor').press('Home')
    first = int(page.locator('#cursor').input_value())
    click('next')
    assert int(page.locator('#cursor').input_value()) == first + 1
    click('prev')
    assert int(page.locator('#cursor').input_value()) == first
    capture('leg')
    intact = page.locator('#sample').inner_text()
    page.locator('#fileA').set_input_files({'name': 'invalid.csv', 'mimeType': 'text/csv',
                                          'buffer': b'x,y,z\n1,2,3\n2,3,4\n3,4,5'})
    page.wait_for_selector('#status.error')
    assert page.locator('#sample').inner_text() == intact
    print(lang, report['selected']['frames'], 'frames. Worst', worst['seconds'], 's',
          'reference within', round(report['distanceMetres'], 3), 'm')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('walk', nargs=2, type=Path, help='Two frames.csv on the same route, each with summary.json')
    parser.add_argument('--label', default='Walk')
    args = parser.parse_args()
    if not args.label.isalnum():
        parser.error('Use a short alphanumeric label')
    out = WORK / 'Chronicle' / 'Walk' / args.label
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    with browser_page(1380, 960, software=True, errors=errors) as page:
        paths = [p.resolve(strict=True) for p in args.walk]
        for w, h, lang in [(1380, 960, 'en'), (360, 760, 'pt')]:
            page.set_viewport_size({'width': w, 'height': h})
            try:
                verify(page, lang, paths, out)
            except Exception:
                page.screenshot(path=out / f'failed-{lang}.png', full_page=True)
                raise
        offline = out / 'pair.html'
        offline.write_text(book(*paths),encoding='utf8')
        page.context.set_offline(True)
        page.goto(offline.as_uri())
        page.locator('#swap').wait_for(state='visible')
        page.locator('#lang').click()
        page.locator('#desk').wait_for(state='visible')
        assert page.locator('html').get_attribute('lang') == 'pt-BR'
        page.locator('#worst').click()
        print('Verified offline pair', flush=True)
    if errors:
        raise RuntimeError(errors[:4])


if __name__ == '__main__':
    main()
