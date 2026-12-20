"""Offline hunt checks. --movie also times a private 1080p colour ruler through the encoder."""
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import wave

import numpy as np
from PIL import Image

import yard_hunt_film as film

MOVIE = '--movie' in sys.argv
GROUP = 'HuntTest'
SHOTS = film.catalogue(film.SOURCE.read_text(encoding='utf-8-sig'), 'en', six=True)


def flags(group, shot, view='Ringside'):
    return (f'-UseFixedTimeStep\n-fps=30\n-ResX=1920\n-ResY=1080\n-YardFilm={shot}\n'
            f'-YardGroup={group}\n-YardStep=1\n-YardFrames=240\n-YardClean\n-ReviewMix\n'
            '-DeterministicAudio\n-ForceSound\n' + (f'-YardView={view}\n' if view else ''))


def report(shot, view='Ringside'):
    weapon = SHOTS[shot]['weapon']
    lines = [f'camera={view}'] if view else []
    for i in range(240):
        health = 125 if i < 133 else 106
        lines.append(f'{i} arena sword idle 0.000 160.0 {weapon} light 0.230 {health}.0 174.0 fight')
    lines += [f'creature={shot.lower()} parts=27 moves=3 hits=1/0 parries=1/0',
              f'PASS hunt {shot.lower()}', 'mixed=1', 'complete=1']
    return '\n'.join(lines)


def fake_take(shot, view='Ringside'):
    angle = view.lower() or 'player'
    rows, stats = film.timeline(SHOTS[shot], report(shot, view), f'{shot}\t120\t240', angle)
    cues = [(123, 'wind', '1'), (133, 'impact', '0')]
    return film.Take(None, shot, angle, False, rows, cues, None, {'stats': stats})


def image(color):
    buf = BytesIO()
    Image.new('RGB', film.FRAME, (color,)*3).save(buf, 'PNG', compress_level=1)
    return buf.getvalue()


def fixture(root, group, shot, view, gray):
    directory = root/'Checks'/'Yard'/group/shot
    home = directory/'Saved'/'DistrictReview'/'Yard'/group/shot
    home.mkdir(parents=True)
    (directory/'arguments.txt').write_text(flags(group, shot, view), encoding='utf-16')
    (home/'stamps.tsv').write_text(f'{shot}\t120\t240', encoding='utf-8')
    (home/'result.txt').write_text(report(shot, view), encoding='utf-8')
    (home/'Yard.tsv').write_text(
        'frame\tkind\tactor\tweapon\tspell\tframes\n'
        f"123\twind\t1\t{SHOTS[shot]['weapon']}\tNone\t11157\n"
        '133\tImpact\t0\tsword\tNone\t14720\n', encoding='utf-8')
    with wave.open(str(home/'Yard.wav'), 'wb') as out:
        out.setparams((2, 2, 32000, 0, 'NONE', ''))
        samples = np.arange(8*32000)
        data = np.rint(1200*np.sin(samples*.07)).astype('<i2')
        out.writeframes(data.repeat(2).tobytes())
    base = image(gray)
    marks = {119: 16, 120: -16, 173: 10, 174: -12}
    for i in range(240):
        # Known frames at the handoff. A duplicated or omitted frame
        # still fails even if the overall movie length looks correct.
        raw = image(gray+marks[i]) if i in marks else base
        (home/f'{shot}_{i:05d}.png').write_bytes(raw)
    return home


def portrait_pass(root, group, step=3):
    take = root/'Checks'/'Yard'/group/'TestHunt'
    home = take/'Saved'/'DistrictReview'/'Yard'/group/'TestHunt'
    home.mkdir(parents=True)
    args = flags(group, 'TestHunt', '').replace('240', '546').replace('-YardStep=1', f'-YardStep={step}')
    (take/'arguments.txt').write_text(args, encoding='utf-16')
    (home/'stamps.tsv').write_text('TestHunt\t120\t546', encoding='utf-8')
    lines = []
    for i, shot in enumerate(film.SIX_TIPS):
        lines.append(f"PASS {81+42*i} {SHOTS[shot]['name'].lower()} portrait")
        (home/f'TestHunt_{78+42*i:05d}.png').write_bytes(image(40+i*28))
    (home/'result.txt').write_text('\n'.join(lines+['PASS 543 leave hunt on foot', 'complete=1']),
                                   encoding='utf-8')
    return home


def read_clock(out, watch):
    passes = '+'.join(f'eq(n\\,{i})' for i in watch)
    decoded = subprocess.check_output([
        film.reel.tool('ffmpeg'), '-loglevel', 'error', '-nostdin', '-threads', '2',
        '-i', str(out), '-vf', f'select={passes},crop=4:4:1560:240,format=rgb24', '-fps_mode',
        'passthrough', '-f', 'rawvideo', '-'])
    return np.frombuffer(decoded, 'uint8').reshape(len(watch), -1).mean(axis=1)


class Hunt(unittest.TestCase):
    def test_recording_settings(self):
        original = flags(GROUP, 'Gryphon')
        for codec in ('utf-8-sig', 'utf-16'):
            self.assertEqual(film.flags(GROUP, 'Gryphon', original.encode(codec)), ('ringside', False))
        for changed in ('-YardClean', '-YardFrames=240', '-ReviewMix', '-ResY=1080', '-fps=30'):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                film.flags(GROUP, 'Gryphon', original.replace(changed, '').encode())
        for conflict in ('-NoSound', '-YardView=Player', '-ResX=640', '-YardGroup=Other'):
            with self.subTest(conflict=conflict), self.assertRaises(ValueError):
                film.flags(GROUP, 'Gryphon', (original+conflict).encode())

    def test_native_report(self):
        for name, entry in SHOTS.items():
            stamp = f'{name}\t120\t240'
            rows, stats = film.timeline(entry, report(name), stamp, 'ringside')
            self.assertEqual((len(rows), stats['parts']), (240, 27))
            for before, after in (('moves=3', 'moves=0'), ('parts=27', 'parts=12'),
                                  ('complete=1', 'FAILED\ncomplete=1'), ('PASS hunt', 'other hunt'),
                                  ('mixed=1', 'mixed=0\nmixed=1'), ('0.230', 'nan'),
                                  ('camera=Ringside', 'camera=Contact'), ('95 arena', '96 arena')):
                with self.subTest(name=name, field=before), self.assertRaises(ValueError):
                    film.timeline(entry, report(name).replace(before, after, 1), stamp, 'ringside')

    def test_alternate_camera(self):
        first, second = fake_take('Gryphon'), fake_take('Gryphon', 'Contact')
        self.assertEqual(film.angle(first, second), 120)
        with self.assertRaises(ValueError):
            film.angle(first, first)
        second.night = True
        with self.assertRaises(ValueError):
            film.angle(first, second)
        second.night = False
        for field, value in ((9, '124.0'), (3, 'heavy'), (7, 'stagger'), (4, '.500')):
            old = second.rows[53][field]
            second.rows[53][field] = value
            with self.assertRaisesRegex(ValueError, 'differ'):
                film.angle(first, second)
            second.rows[53][field] = old
        second.cues.pop()
        with self.assertRaisesRegex(ValueError, 'differ'):
            film.angle(first, second)

    def test_catalogue_and_graphics(self):
        source = film.SOURCE.read_text(encoding='utf-8-sig')
        with self.assertRaises(ValueError):
            film.catalogue(source.replace('"pierce"', '"fire"'), 'en')
        with self.assertRaisesRegex(ValueError, 'Archer'):
            film.catalogue(source.replace('"crush"', '"cut"'), 'en', six=True)
        with self.assertRaisesRegex(ValueError, 'Missing'):
            film.catalogue(source.replace('"hound"', '"mouse"'), 'en', six=True)
        self.assertEqual(SHOTS['Archer']['weapon'], 'bow')
        self.assertEqual(SHOTS['Hound']['weapon'], 'axe')
        self.assertEqual(set(film.art.ENAMEL), {e['weak'] for e in SHOTS.values()})
        for language in ('pt', 'en'):
            self.assertEqual(list(film.catalogue(source, language)), list(film.TIPS))
            labels = film.catalogue(source, language, six=True)
            for i, name in enumerate(film.SIX_TIPS):
                art = film.art.lower(i, labels[name])
                self.assertEqual(art.mode, 'RGBA')
            for six in (False, True):
                counters = tuple(e['weak'] for e in film.catalogue(source, language, six).values())
                for end in (True, False):
                    self.assertEqual(film.art.card(language, end, counters).size, film.FRAME)
        with self.assertRaisesRegex(ValueError, 'crosses'):
            film.art.portrait(Image.new('RGB', film.FRAME), (1, 1, 520), 'shock')

    def test_framing(self):
        blank = Image.new('RGB', film.FRAME)
        for six, names in ((False, film.TIPS), (True, film.SIX_TIPS)):
            for name in names:
                for view in ('Ringside', 'Contact', 'Player'):
                    take = fake_take(name, '' if view == 'Player' else view)
                    _, *crop = film.choose_portrait(take, six)
                    film.art.portrait(blank, crop, SHOTS[name]['weak'], six)

    def test_return_cut(self):
        shot = 'Hound'
        both = fake_take(shot), fake_take(shot, '')
        chapter = film.Chapter(SHOTS[shot], *both, 31, (1, 1100, 411, 220), return_cut=178)
        self.assertEqual([(s.view, a, b) for s, a, b in chapter.segments()],
                         [('ringside', 0, 31), ('player', 31, 178), ('ringside', 178, 240)])
        self.assertEqual(chapter.report(5)['return_cut'], 178)
        for bad in (0, 30, 31, 241):
            chapter.return_cut = bad
            with self.assertRaisesRegex(ValueError, 'camera'):
                chapter.segments()
        with self.assertRaisesRegex(ValueError, '--six'):
            film.plan(GROUP, None, 'en', {}, {}, returns={shot: (123,)})
        with self.assertRaisesRegex(ValueError, 'No alternate'):
            with patch.object(film, 'load', return_value=fake_take('Ferryman')):
                film.plan(GROUP, None, 'en', {}, {}, returns={'Ferryman': (130,)})
        self.assertEqual(film.options(['ARCHER:70', 'hound:30'], 1), {'Archer': (70,), 'Hound': (30,)})
        with self.assertRaises(ValueError):
            film.options(['Hound:60', 'hound:170'], 1)

    def test_bestiary(self):
        with TemporaryDirectory() as folder, patch.object(film.reel, 'DISTRICT', Path(folder)):
            take = Path(folder)/'Checks'/'Yard'/GROUP/'TestHunt'
            home = take/'Saved'/'DistrictReview'/'Yard'/GROUP/'TestHunt'
            home.mkdir(parents=True)
            args = flags(GROUP, 'TestHunt', '').replace('240', '432').replace('-YardStep=1', '-YardStep=6')
            (take/'arguments.txt').write_text(args, encoding='utf-16')
            (home/'stamps.tsv').write_text('TestHunt\t120\t432', encoding='utf-8')
            lines = []
            for i, shot in enumerate(film.TIPS):
                lines.append(f"PASS {81+42*i} {SHOTS[shot]['name'].lower()} portrait")
                (home/f'TestHunt_{78+42*i:05d}.png').write_bytes(image(i*55))
            report = home/'result.txt'
            report.write_text('\n'.join(lines+['complete=1']), encoding='utf-8')
            self.assertEqual([p[1][0] for p in film.bestiary(GROUP).values()], [78, 120, 162, 204])
            with self.assertRaisesRegex(ValueError, '546'):
                film.bestiary(GROUP, six=True)
            report.write_text('\n'.join(lines[1:]+['complete=1']), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Ferryman'):
                film.bestiary(GROUP)

    def test_expanded_bestiary(self):
        with TemporaryDirectory() as folder, patch.object(film.reel, 'DISTRICT', Path(folder)):
            home = portrait_pass(Path(folder), GROUP)
            args = home.parents[4]/'arguments.txt'
            args.write_text(args.read_text(encoding='utf-16').replace('546', '666'), encoding='utf-16')
            (home/'stamps.tsv').write_text('TestHunt\t120\t666', encoding='utf-8')
            path = home/'result.txt'
            extra = ('PASS 333 bell keeper portrait\nPASS 348 select both guardians\n'
                     'PASS 375 porphyry lion portrait\nPASS 405 return to solo\nPASS 663 leave')
            original = path.read_text(encoding='utf-8').replace('PASS 543 leave', extra)
            path.write_text(original, encoding='utf-8')
            self.assertEqual(list(film.bestiary(GROUP, six=True)), list(film.SIX_TIPS))
            self.assertEqual(list(film.bestiary(GROUP)), list(film.TIPS))
            for missing in ['PASS 333', 'PASS 348', 'PASS 375', 'PASS 405', 'PASS 663']:
                path.write_text(original.replace(missing, 'wrong'), encoding='utf-8')
                with self.assertRaises(ValueError):
                    film.bestiary(GROUP, six=True)

    def test_six_portraits(self):
        with TemporaryDirectory() as folder, patch.object(film.reel, 'DISTRICT', Path(folder)):
            home = portrait_pass(Path(folder), GROUP)
            profiles = film.bestiary(GROUP, six=True)
            self.assertEqual([p[1][0] for p in profiles.values()], [78, 120, 162, 204, 246, 288])
            self.assertEqual(list(film.bestiary(GROUP)), list(film.TIPS))
            for _, (_, x, y, width), _ in profiles.values():
                half = width*film.art.NARROW[1]/film.art.NARROW[0]/2
                self.assertGreater(y-half, 100)  # Tabs
                self.assertLess(y+half, 768)  # Name ribbon
            path = home/'result.txt'
            original = path.read_text(encoding='utf-8')
            for old, bad in (('249 ash archer', '249 ash hunter'), ('291 kiln hound', '291 old hound'),
                             ('543 leave', '429 leave'), ('PASS 291', 'PASS 291 kiln hound portrait\nPASS 291')):
                path.write_text(original.replace(old, bad), encoding='utf-8')
                with self.assertRaises(ValueError):
                    film.bestiary(GROUP, six=True)
            path.write_text(original, encoding='utf-8')
            (home/'stamps.tsv').write_text('TestHunt\t120\t432', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, '546'):
                film.bestiary(GROUP, six=True)

    def test_exclusive_output(self):
        with TemporaryDirectory() as folder:
            out = Path(folder)/'Moon.mp4'
            for suffix in ('.json', '.mp4'):
                existing = out.with_suffix(suffix)
                existing.write_bytes(b'prior review')
                with self.assertRaisesRegex(ValueError, 'exists'):
                    film.main(['--group', GROUP, '--output', str(out)])
                self.assertEqual(existing.read_bytes(), b'prior review')

    @unittest.skipUnless(MOVIE, 'Use --movie for the temporary timing ruler')
    def test_round_trip(self):
        with TemporaryDirectory(prefix='Hunt #') as folder, patch.object(film.reel, 'DISTRICT', Path(folder)):
            for i, shot in enumerate(film.TIPS):
                fixture(Path(folder), GROUP, shot, 'Ringside', 40+30*i)
            fixture(Path(folder), 'Angle', 'Sentinel', '', 220)
            fixture(Path(folder), 'Angle', 'Gryphon', '', 190)
            chapters = film.plan(GROUP, 'Angle', 'pt', {}, {'Gryphon': (121,)})
            film.proof(chapters, 'pt', Path(folder)/'proof.png')
            out = Path(folder)/'ruler.mp4'
            ledger = film.encode(chapters, 'pt', 2, out)
            self.assertEqual(ledger['movie']['frames'], 1140)
            self.assertEqual(ledger['movie']['sha256'], film.reel.digest(out))
            watch = [75, 314, 315, 433, 434, 435, 436, 554, 555, 674, 675, 676, 794, 795, 1034]
            wanted = [40, 40, 70, 70, 86, 204, 220, 220, 100, 116, 84, 190, 190, 130, 130]
            np.testing.assert_allclose(read_clock(out, watch), wanted, atol=3)

    @unittest.skipUnless(MOVIE, 'Use --movie for the six-fight timing ruler')
    def test_full_round_trip(self):
        with TemporaryDirectory() as folder, patch.object(film.reel, 'DISTRICT', Path(folder)):
            root = Path(folder)
            portrait_pass(root, GROUP)
            for i, shot in enumerate(film.SIX_TIPS):
                fixture(root, GROUP, shot, 'Ringside', 36+24*i)
            fixture(root, 'Angle', 'Ferryman', '', 214)
            fixture(root, 'Angle', 'Hound', '', 198)
            chapters = film.plan(GROUP, 'Angle', 'en', {}, {'Hound': (119,)}, GROUP,
                                 six=True, returns={'Ferryman': (174,), 'Hound': (175,)})
            film.proof(chapters, 'en', root/'proof.png')
            with Image.open(root/'proof.png') as proof:
                self.assertEqual(proof.size, (1920, 2160))
            out = root/'ruler.mp4'
            ledger = film.encode(chapters, 'en', 2, out)
            self.assertEqual(ledger['movie']['frames'], 1620)
            self.assertEqual(ledger['movie']['sha256'], film.reel.digest(out))
            self.assertEqual(ledger['chapters'][-1]['bestiary']['frame'], 288)
            self.assertEqual(ledger['chapters'][0]['return_cut'], 174)
            watch, wanted = [], []
            for i in range(6):
                for f in (0, 118, 119, 120, 121, 172, 173, 174, 175, 176, 239):
                    value = 36+24*i
                    if i == 0 and 120 <= f < 174:
                        value = 214
                    if i == 5 and 119 <= f < 175:
                        value = 198
                    watch.append(75+240*i+f)
                    wanted.append(value+{119: 16, 120: -16, 173: 10, 174: -12}.get(f, 0))
            np.testing.assert_allclose(read_clock(out, watch), wanted, atol=3)


if __name__ == '__main__':
    if MOVIE:
        sys.argv.remove('--movie')
    unittest.main()
