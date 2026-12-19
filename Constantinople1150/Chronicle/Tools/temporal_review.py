"""Compare optional motion and tripod sampling against matched camera references."""
import argparse
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlencode

from filter_review import slug
from serve import MOUNTS
from views import WORK, browser_page


def studio(page, args, out):
    query = urlencode(dict(profile=args.profile, hour=args.hour, lang=args.lang,
                           weather=args.weather, temporal='motion', view='walk', compare=1, inspect=1))
    page.goto('/Tools/grade.html?'+query, wait_until='domcontentloaded')
    page.wait_for_function('window.gradeReview?.panel.active && !window.gradeReview.panel.pending')
    picker = page.locator('#sampling-mode')
    active = page.evaluate("gradeReview.stage.finish.enabled")
    if not active:
        assert not picker.count()
        page.screenshot(path=out/'studio-bypass.png')
        return {'bypass': True}
    assert picker.input_value() == 'split-motion'
    initial = page.evaluate('gradeReview.panel.serialize()')
    page.evaluate('gradeReview.panel.togglePlayback()')
    page.wait_for_function('gradeReview.stage.finish.temporal.frames >= 3')
    page.evaluate('gradeReview.panel.stopPlayback()')
    page.screenshot(path=out/'studio-playback.png')
    page.evaluate('gradeReview.panel.options.seek(28)')
    page.evaluate('gradeReview.panel.render()')
    assert page.evaluate('gradeReview.stage.finish.temporal.reason') == 'seek'
    samples = {}
    for mode in ['split-tripod', 'off', 'motion', 'split-motion']:
        picker.select_option(mode)
        page.wait_for_function('!gradeReview.panel.pending')
        result = page.evaluate("""() => {
          const {panel:p,stage:{finish:f}} = gradeReview
          const box = p.samplingInput.getBoundingClientRect()
          return { split:p.image.comparing, label:p.image.right.textContent, frames:f.temporal.frames,
            width:box.width, viewport:innerWidth, left:box.left, right:box.right }
        }""")
        assert result['split'] == mode.startswith('split-')
        assert result['width'] > 0 and result['left'] >= 0 and result['right'] <= result['viewport'] + 1
        if mode in ['split-tripod', 'off']:
            assert result['frames'] == 0
        page.screenshot(path=out/('studio-'+mode+'.png'))
        samples[mode] = result
    page.evaluate('gradeReview.panel.pin()')
    page.wait_for_function('!gradeReview.panel.pending')
    assert not page.evaluate('gradeReview.panel.image.comparing')
    page.evaluate('gradeReview.panel.toggleCompare()')
    page.wait_for_function('!gradeReview.panel.pending')
    assert page.evaluate('gradeReview.panel.image.comparing')
    assert initial == page.evaluate('gradeReview.panel.serialize()')
    return samples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label', type=slug)
    parser.add_argument('shots', nargs='*', type=slug)
    parser.add_argument('--width', type=int, default=640)
    parser.add_argument('--height', type=int, default=360)
    parser.add_argument('--hour', choices=['dawn','day','dusk','night'], default='dawn')
    parser.add_argument('--profile', choices=['light','high','study'], default='high')
    parser.add_argument('--weather', choices=['clear','rain','downpour','after'], default='clear')
    parser.add_argument('--lang', choices=['en','pt'], default='en')
    parser.add_argument('--steps', type=int, default=12)
    parser.add_argument('--trial', choices=['mixed','action','walk','turn','whip','eyes','tripod','cuts','studio','timing'], default='mixed')
    args = parser.parse_args()
    if not 4 <= args.steps <= 240:
        parser.error('Choose between 4 and 240 frames')
    out = WORK/'Chronicle'/'Temporal'/args.label
    out.mkdir(parents=True, exist_ok=True)
    paths = [Path('Engine')/(name+'.mjs') for name in ('temporal','temporal-actors','finish','stage')]
    if args.trial == 'studio':
        paths += [Path('Interface/filter-stage.mjs'),Path('Interface/filter-panel.mjs')]
    paths += [Path(__file__).with_suffix('.mjs'), MOUNTS['assets/district/']/'district.json.gz',
              MOUNTS['assets/characters/']/'manifest.json']
    errors = []
    report = dict(settings=vars(args), scenes={}, errors=errors,
                  source={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})
    with browser_page(args.width,args.height,errors=errors) as page:
        if args.trial == 'studio':
            report['studio'] = studio(page,args,out)
        else:
            query = urlencode(dict(profile=args.profile, hour=args.hour, shot='start',
                                   weather=args.weather, temporal='motion', inspect=1))
            page.goto('/Tools/blocking.html?'+query, wait_until='domcontentloaded')
            page.wait_for_function('window.initial !== undefined')
            for name in args.shots or ['leon','start','duel']:
                options = dict(vars(args),name=name)
                row = page.evaluate("async p => (await import('/Tools/temporal_review.mjs')).run(p)",options)
                for label, encoded in row.pop('images',{}).items():
                    (out/f'{name}-{label}.png').write_bytes(b64decode(encoded))
                report['scenes'][name] = row
                print(name,row['detail'],flush=True)
                (out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        (out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if errors:
        raise RuntimeError(str(errors)[:700])


if __name__ == '__main__':
    main()
