"""Offline contract tests. --movie passes a private synthetic clock through the real CPU encoder."""
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import wave

import numpy as np
from PIL import Image, ImageDraw
from yard_cards import face

import yard_crossing_film as film

MOVIE = '--movie' in sys.argv
GROUP = 'CrossingWide'
ROSTER = """
    {"keeper","mace","storm","fire","shock",
     TEXT("Bell Keeper"),TEXT("Guardiã do Sino"),TEXT("Revenant")},
    {"lion","mace","frost","crush","frost",
     TEXT("Porphyry Lion"),TEXT("Leão de Pórfiro"),TEXT("Beast")}
"""
LABELS = film.catalogue(ROSTER, 'en')
PHASE = 181


def arguments(group, shot, view='ringside'):
    angle = '-YardView=Ringside\n' if view == 'ringside' else ''
    return (f'-UseFixedTimeStep\n-FPS=30\n-ResX=1920\n-ResY=1080\n-YardFilm={shot}\n'
            f'-YardGroup={group}\n-YardStep=1\n-YardFrames=360\n-YardClean\n-ReviewMix\n'
            '-DeterministicAudio\n-ForceSound\n'+angle)


def report(shot, view='ringside'):
    lines = ['camera=Ringside'] if view == 'ringside' else []
    for i in range(360):
        hp = 231 if i < PHASE else 108
        lines.append(f'{i} arena sword idle 0.000 160.0 mace heavy 0.230 {hp}.0 177.0 fight')
    lines += [f'creature={shot.lower()} parts=85 moves=3 hits=1/0 parries=1/0 awakenFrame={PHASE}',
              f'PASS hunt {shot.lower()}', 'mixed=1', 'complete=1']
    return '\n'.join(lines)


def sound(folder, view='ringside'):
    (folder/'Yard.tsv').write_text('frame\tkind\tactor\tweapon\tspell\tframes\n'
                                   '80\twind\t1\tmace\tNone\t11072\n'
                                   '109\tparry\t0\tsword\tNone\t24960\n'
                                   '181\timpact\t0\tsword\tNone\t14720\n'
                                   '181\tawaken\t1\tmace\tNone\t33280\n', encoding='utf-8')
    # Deliberately different alternate audio so audio leakage is detectable.
    hz = 220 if view == 'ringside' else 1010
    signal = np.rint(1200*np.sin(2*np.pi*np.arange(12*32000)*hz/32000)).astype('<i2')
    with wave.open(str(folder/'Yard.wav'), 'wb') as out:
        out.setparams((2, 2, 32000, 0, 'NONE', ''))
        out.writeframes(signal.repeat(2).tobytes())


def code(shot, view, frame):
    return 2048 + (view == 'player')*1024 + (shot == 'Lion')*512 + frame


def fixture(root, group, shot, view):
    """A 12-bit ruler identifies every input frame, boss index and camera."""
    home = root/'Checks'/'Yard'/group/shot
    folder = home/'Saved'/'DistrictReview'/'Yard'/group/shot
    folder.mkdir(parents=True)
    (home/'arguments.txt').write_text(arguments(group, shot, view), encoding='utf-16')
    (folder/'stamps.tsv').write_text(f'{shot}\t120\t360', encoding='utf-8')
    (folder/'result.txt').write_text(report(shot, view), encoding='utf-8')
    sound(folder, view)
    image = Image.new('L', film.FRAME, 39 if view == 'ringside' else 92)
    d = ImageDraw.Draw(image)
    for x in (400, 1180):
        d.text((x, 470), 'SYNTHETIC CLOCK', 232, font=face(62, 640), anchor='mm')
        d.text((x, 556), 'NO GAME FOOTAGE', 232, font=face(44, 640), anchor='mm')
    for f in range(360):
        bits = code(shot, view, f)
        for i in range(12):
            left = 64+i*16
            d.rectangle((left, 64, left+15, 79), fill=238 if bits & (1 << i) else 19)
        raw = BytesIO()
        image.save(raw, 'PNG', compress_level=1)
        (folder/f'{shot}_{f:05d}.png').write_bytes(raw.getvalue())


def decode_clock(path):
    raw = subprocess.check_output([
        film.reel.tool('ffmpeg'), '-v', 'error', '-nostdin', '-threads', '2', '-filter_threads', '1',
        '-i', str(path), '-vf', 'crop=192:16:64:64,format=gray', '-an', '-fps_mode', 'passthrough',
        '-f', 'rawvideo', '-'])
    bits = np.frombuffer(raw, 'uint8').reshape(-1, 16, 12, 16).mean(axis=(1, 3)) > 128
    return bits.astype(int) @ (1 << np.arange(12))


def take(shot, view='ringside'):
    label = next(s for s in LABELS if s['shot'] == shot)
    rows, stats = film.timeline(label, report(shot, view), f'{shot}\t120\t360', view)
    return film.Take(None, shot, view, False, rows, [(109, 'parry', '0')], None, {'stats': stats})


class Crossing(unittest.TestCase):
    def test_acquisition(self):
        args = arguments(GROUP, 'Keeper')
        for codec in ('utf-16', 'utf-8-sig'):
            self.assertFalse(film.settings(GROUP, 'Keeper', args.encode(codec), 'ringside'))
        for broken in (args+'-NoSound', args+'-YardView=Ringside', args.replace('360', '240'),
                       args.replace('Step=1', 'Step=2'), args.replace('YardClean', 'Other'),
                       args.replace('1920', '1600'), args.replace('FPS=30', 'FPS=60')):
            with self.assertRaises(ValueError):
                film.settings(GROUP, 'Keeper', broken.encode(), 'ringside')
        with self.assertRaises(ValueError):
            film.settings(GROUP, 'Keeper', args.encode(), 'player')

    def test_report(self):
        lines = report('Keeper')
        stamp = 'Keeper\t120\t360'
        rows, stats = film.timeline(LABELS[0], lines, stamp, 'ringside')
        self.assertEqual((len(rows), stats['awakenFrame']), (360, PHASE))
        for broken in (lines.replace('=181', '=-1'), lines.replace('=181', '=0'),
                       lines.replace('=181', '=179'), lines.replace('=181', '=360'),
                       lines.replace('108.0', '0.0'), lines.replace('moves=3', 'moves=0'),
                       lines.replace('parts=85', 'parts=7'), lines.replace('mace heavy', 'axe heavy'),
                       lines.replace('0.230', 'nan'), lines.replace('102 arena', '104 arena'),
                       lines.replace('mixed=1','mixed=0'), lines.replace('PASS', 'FAILED')):
            with self.subTest(broken=broken[-85:]), self.assertRaises(ValueError):
                film.timeline(LABELS[0], broken, stamp, 'ringside')
        with self.assertRaises(ValueError):
            film.timeline(LABELS[0], lines, 'Keeper\t120\t240', 'ringside')

    def test_phase_audio(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            sound(folder)
            log = folder/'Yard.tsv'
            original = log.read_text()
            for frame in (180, 181, 182):
                log.write_text(original.replace('181\t', f'{frame}\t'))
                self.assertEqual(film.audio(folder, PHASE)[2]['awakenFrame'], frame)
            for bad in (original.replace('181\tawaken', '183\tawaken'),
                        original.replace('awaken\t1', 'awaken\t0'), original.replace('33280', '500'),
                        original.replace('awaken', 'wind'), original+'181\tawaken\t1\tmace\tNone\t33280\n'):
                log.write_text(bad)
                with self.assertRaises(ValueError):
                    film.audio(folder, PHASE)
            log.write_text(original)
            with wave.open(str(folder/'Yard.wav'), 'wb') as out:
                out.setparams((2, 2, 32000, 0, 'NONE', ''))
                out.writeframes(bytes(12*32000*4))
            with self.assertRaises(ValueError):
                film.audio(folder, PHASE)

    def test_angle(self):
        main, player = take('Keeper'), take('Keeper', 'player')
        film.hunt.angle(main, player)
        for key in ('rows', 'cues', 'stats', 'light'):
            mismatch = take('Keeper', 'player')
            if key == 'rows':
                mismatch.rows[284][9] = '29.0'
            if key == 'cues':
                mismatch.cues.append((209, 'impact', '1'))
            if key == 'stats':
                mismatch.receipt['stats']['awakenFrame'] += 1
            if key == 'light':
                mismatch.night = True
            with self.assertRaises(ValueError):
                film.hunt.angle(main, mismatch)

    def test_camera_range(self):
        main, player = take('Lion'), take('Lion', 'player')
        fight = film.Fight(LABELS[1], main, film.art.choose(main), player, 81, 228)
        self.assertEqual([(t.view, a, b) for t, a, b in fight.segments()],
                         [('ringside', 0, 81), ('player', 81, 228), ('ringside', 228, 360)])
        for start, stop in ((0, 282), (120, 120), (210, 208), (132, 361)):
            fight.cut, fight.back = start, stop
            with self.assertRaises(ValueError):
                fight.segments()
        for frame in range(1, 360):
            main.receipt['stats']['awakenFrame'] = frame
            start, stop = film.insert(main)
            self.assertTrue(0 < start < stop < 360)
            self.assertTrue(stop <= frame-20 or start >= frame+45)
        main.receipt['stats']['awakenFrame'] = 116
        for row in main.rows[191:]:
            row[-1] = 'finish'
        first, end = film.insert(main)
        self.assertLess(end, 191)
        self.assertGreater(end, first)

    def test_plan_selection(self):
        with TemporaryDirectory() as folder, patch.object(film.reel, 'DISTRICT', Path(folder)):
            root = Path(folder)
            (root/'Checks'/'Yard'/'Player'/'Keeper').mkdir(parents=True)
            src = root/'YardHunt.cpp'
            src.write_text(ROSTER, encoding='utf-8')
            def load(_, label, view):
                item = take(label['shot'], view)
                item.receipt['png_sha256'] = view
                return item
            with patch.object(film, 'SOURCE', src), patch.object(film, 'load', load):
                first, second = film.plan(GROUP, 'Player', 'en', {}, {}, {})
                self.assertEqual(len(first.segments()), 3)
                self.assertEqual(len(second.segments()), 1)
                self.assertEqual(first.source_sha256, film.reel.digest(src))
                first, _ = film.plan(GROUP, 'Player', 'en', {}, {'Keeper': (103,)}, {})
                self.assertEqual(len(first.segments()), 2)
                self.assertEqual(first.segments()[-1][1:], (103,360))
                with self.assertRaisesRegex(ValueError, 'No matching'):
                    film.plan(GROUP, 'Player', 'pt', {}, {'Lion': (52,)}, {})
                with self.assertRaisesRegex(ValueError, 'return cut'):
                    film.plan(GROUP, 'Player', 'pt', {}, {}, {'Keeper': (360,)})
                with self.assertRaisesRegex(ValueError, 'portrait frame'):
                    film.plan(GROUP, None, 'en', {'Lion': (361,1040,510,530)}, {}, {})

    def test_cards(self):
        for lang in ('en', 'pt'):
            labels = film.catalogue(ROSTER, lang)
            fights = []
            for label in labels:
                main = take(label['shot'])
                main.still = lambda f: Image.new('RGBA', film.FRAME, (f, 132, 48, 255))
                fights.append(film.Fight(label, main, film.art.choose(main)))
            intro = film.art.card(fights, lang, False)
            outro = film.art.card(fights, lang, True)
            self.assertEqual(intro.size, film.FRAME)
            self.assertNotEqual(intro.tobytes(), outro.tobytes())
            meta, marks = film.metadata(fights, lang)
            self.assertIn(film.hunt.ARTIST, meta)
            self.assertIn(film.art.names(lang)[0], meta)
            self.assertEqual([m[:2] for m in marks], [(0, 90), (90, 450), (450, 810), (810, 900)])

    def test_art_and_roster(self):
        for change in (ROSTER.replace('fire','cut'), ROSTER.replace('frost','flame'), ROSTER*2):
            with self.assertRaises(ValueError):
                film.catalogue(change, 'pt')
        for lang in ('en', 'pt'):
            labels = film.catalogue(ROSTER, lang)
            self.assertEqual(labels[1]['name'], 'Leão de Pórfiro' if lang == 'pt' else 'Porphyry Lion')
            for i, entry in enumerate(labels):
                frame, *crop = film.art.choose(take(entry['shot']))
                self.assertTrue(0 <= frame < 360)
                self.assertGreater(film.art.box(*crop)[0], 0)
                for enabled in (True,False):
                    self.assertLess(film.art.lower(i, entry, enabled).height, 260)
        with self.assertRaises(ValueError):
            film.art.box(1770, 821, 630)

    def test_output_and_options(self):
        self.assertEqual(film.options(['Lion:218'],1), {'Lion':(218,)})
        for values in (['bad:120'], ['Keeper:00','keeper:01'], ['Lion:1:2']):
            with self.assertRaises(ValueError):
                film.options(values, 1)
        with TemporaryDirectory() as folder:
            out = Path(folder)/'ruler.mp4'
            out.with_suffix('.json').write_text('existing')
            with self.assertRaisesRegex(ValueError, 'already exists'):
                film.main(['--group', GROUP, '--output', str(out)])
            self.assertEqual(out.with_suffix('.json').read_text(), 'existing')
            self.assertFalse(out.exists())

    def test_png_verification(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            with self.assertRaises(ValueError):
                film.footage(folder, 'Keeper')
            for i in range(360):
                (folder/f'Keeper_{i:05d}.png').write_bytes(b'truncated')
            with self.assertRaisesRegex(ValueError, 'Truncated PNG'):
                film.footage(folder, 'Keeper')
            Image.new('RGB', (320,180)).save(folder/'Keeper_00000.png')
            with self.assertRaisesRegex(ValueError, '1920'):
                film.footage(folder, 'Keeper')

    @unittest.skipUnless(MOVIE, 'Use --movie for the throwaway 1080p timing ruler')
    def test_movie(self):
        with TemporaryDirectory(prefix='Crossing #') as folder, patch.object(film.reel, 'DISTRICT', Path(folder)):
            root = Path(folder)
            for shot in ('Keeper','Lion'):
                fixture(root, GROUP, shot, 'ringside')
            fixture(root, 'Player', 'Keeper', 'player')
            src = root/'YardHunt.cpp'
            src.write_text(ROSTER, encoding='utf-8')
            with patch.object(film, 'SOURCE', src):
                fights = film.plan(GROUP, 'Player', 'pt', {}, {'Keeper':(97,)}, {'Keeper':(237,)})
                film.proof(fights, 'pt', True, root/'proof.png')
                out = root/'synthetic-clock.mp4'
                receipt = film.encode(fights, 'pt', True, 2, out)
                self.assertEqual(receipt['movie']['sha256'], film.reel.digest(out))
                self.assertEqual(receipt['movie']['frames'], 900)
                self.assertEqual(receipt['chapters'][1]['awaken_movie_frame'], 450+PHASE)
                self.assertEqual(receipt['audio']['samples'], 30*48000)
                expected = [code(key, 'player' if key == 'Keeper' and 97 <= i < 237 else 'ringside', i)
                            for key in ('Keeper', 'Lion') for i in range(360)]
                np.testing.assert_equal(decode_clock(out)[90:810], expected)
                raw = subprocess.check_output([film.reel.tool('ffmpeg'), '-v', 'error', '-nostdin', '-i', str(out),
                                               '-ss', '7', '-t', '2', '-ac', '1', '-f', 's16le', '-'])
                spectrum = abs(np.fft.rfft(np.frombuffer(raw, '<i2')))
                self.assertGreater(spectrum[440], 100*spectrum[2020])


if __name__ == '__main__':
    if MOVIE:
        sys.argv.remove('--movie')
    unittest.main()
