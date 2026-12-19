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
SHOTS = film.catalogue(film.SOURCE.read_text(encoding='utf-8-sig'), 'en')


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
    for i in range(240):
        # Known frames at the handoff. A duplicated or omitted frame
        # still fails even if the overall movie length looks correct.
        raw = image(gray+16) if i == 119 else image(gray-16) if i == 120 else base
        (home/f'{shot}_{i:05d}.png').write_bytes(raw)
    return home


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
        for language in ('pt', 'en'):
            labels = film.catalogue(source, language)
            for i, name in enumerate(film.TIPS):
                art = film.art.lower(i, labels[name])
                self.assertEqual(art.mode, 'RGBA')
                for view in ('Ringside', 'Contact', 'Player'):
                    take = fake_take(name, '' if view == 'Player' else view)
                    _, *crop = film.choose_portrait(take)
                    film.art.portrait(Image.new('RGB', film.FRAME), crop, labels[name]['weak'])
            for end in (True, False):
                self.assertEqual(film.art.card(language, end).size, film.FRAME)
        with self.assertRaisesRegex(ValueError, 'crosses'):
            film.art.portrait(Image.new('RGB', film.FRAME), (1, 1, 520), 'shock')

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
            report.write_text('\n'.join(lines[1:]+['complete=1']), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Ferryman'):
                film.bestiary(GROUP)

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
        with TemporaryDirectory() as folder, patch.object(film.reel, 'DISTRICT', Path(folder)):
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
            passes = '+'.join(f'eq(n\\,{i})' for i in watch)
            checked = subprocess.check_output([
                film.reel.tool('ffmpeg'), '-loglevel', 'error', '-nostdin', '-threads', '2',
                '-i', str(out), '-vf', f'select={passes},crop=4:4:1560:240,format=rgb24', '-fps_mode',
                'passthrough', '-f', 'rawvideo', '-'])
            decoded = np.frombuffer(checked, 'uint8').reshape(len(watch), -1).mean(axis=1)
            np.testing.assert_allclose(decoded, wanted, atol=3)


if __name__ == '__main__':
    if MOVIE:
        sys.argv.remove('--movie')
    unittest.main()
