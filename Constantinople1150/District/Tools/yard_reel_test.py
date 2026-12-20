"""Small local tests. No Unreal or external sound device is needed."""
from argparse import ArgumentParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from textwrap import wrap
import unittest
from unittest.mock import patch
import wave

import numpy as np
from PIL import Image

import yard_reel as reel
from yard_reel_captions import NOTES
from yard_reel_proof import contact
from yard_reel_audio import export, read_wav, rms, source_mix, sounds

TEST_MOVIE = False
HEADER = 'frame\tkind\tactor\tweapon\tspell\tframes\n'


class Edit(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def pcm(self, path, n, rate=32000):
        t = 2*np.pi*410*np.arange(n)/rate
        stereo = np.stack([np.sin(t), .5*np.sin(t)], axis=1)
        with wave.open(str(self.home/path), 'wb') as w:
            w.setparams((2, 2, rate, 0, 'NONE', ''))
            w.writeframes(np.rint(stereo*2900).astype('<i2').tobytes())

    def sheet(self, rows):
        (self.home/'Yard.tsv').write_text(HEADER + rows, encoding='utf-8')

    def test_clock(self):
        self.sheet('0\tfire\t0\tbow\tNone\t15360\n')
        for n in (7, 8, 9, 99):
            # Includes both possible 32 kHz remainder cases.
            self.pcm('Yard.wav', round(n*32000/30))
            log = {}
            signal = source_mix(self.home, n, log)
            self.assertEqual(signal.shape, (1600*n, 2))
            self.assertAlmostEqual(rms(signal[:, 0])/rms(signal[:, 1]), 2., delta=.01)
            self.assertEqual(log['native_mix'], 'Yard.wav')
            self.assertEqual(log['events'][0]['kind'], 'fire')
            with self.assertRaises(ValueError):
                source_mix(self.home, n+1, {})

    def test_delivery_lengths(self):
        for short, court, expected, chapters in (
                (False, False, 161, 15), (False, True, 165, 15), (True, False, 95, 9)):
            windows = reel.companion.WINDOWS if short else reel.CUT
            names = list(windows) if short else reel.feature_order(court)
            self.assertEqual('Court' in names, court)
            if short:
                self.assertNotIn('Fitting', names)
            else:
                self.assertEqual(names[names.index('Arm')+1], 'Fitting')
            shots = [reel.Shot(name, self.home, [], None,
                               *windows.get(name, (0, reel.LENGTHS[name])), '', short=short)
                     for name in names]
            reel.sequence_cuts(shots)
            self.assertEqual(sum(s.length for s in shots), expected*reel.FPS)
            for lang in ('en', 'pt'):
                _, entries = reel.headings(shots, self.home, lang)
                self.assertEqual(len(entries), chapters)
                self.assertEqual(entries[0][0], 0)
                self.assertEqual(entries[-1][0], expected*reel.FPS-shots[-1].length)

    def test_combat_film(self):
        import yard_reel_combat as combat
        shots = [reel.Shot(name, self.home, [], None, 0, reel.LENGTHS[name], '')
                 for name in combat.CHAPTERS]
        self.assertEqual(sum(s.length for s in shots), 1130)
        for lang in ('en', 'pt'):
            _, entries = reel.headings(shots, self.home, lang, combat.CHAPTERS)
            self.assertEqual([n for n, _ in entries], [0, 210, 360, 540, 780, 990])
            self.assertEqual(entries[-1][1], combat.CHAPTERS['Result'][lang == 'pt'])
            plate = combat.credit(lang)
            self.assertEqual(plate.width, reel.FRAME[0])
            self.assertLess(plate.height, 229)
        for track in reel.captions(shots, self.home):
            self.assertEqual(track.read_text(encoding='utf-8').count(' --> '), 10)

    def test_corrupt_markers(self):
        self.pcm('Yard.wav', 32000)
        for rows in ('-121\twind\t0\tbow\tNone\t200\n', '30\tcast\t0\tstaff\tward\t200\n',
                     '1\tlearn\n', '7\tfire\t0\tbow\tNone\t0\n',
                     '3\tfire\t0\tbow\tNone\t200\n2\twind\t0\tbow\tNone\t250\n'):
            self.sheet(rows)
            with self.assertRaises(ValueError):
                source_mix(self.home, 30, {})

    def test_room_clock(self):
        self.pcm('Room.wav', 32000*5)
        self.assertEqual(source_mix(self.home, 30, {}).shape, (48000, 2))
        aside = {}
        self.assertIsNone(source_mix(self.home, 60, aside))
        self.assertIn('room_rejected', aside)
        self.pcm('Room.wav', 32000*2)
        self.assertEqual(source_mix(self.home, 60, {}).shape, (96000, 2))
        (self.home/'Room.wav').write_bytes(b'no header')
        self.assertIsNone(source_mix(self.home, 60, {}))

    def test_contact_alignment(self):
        marker = 15
        tone = np.random.default_rng(1150).normal(0, .08, (23000, 2))
        mix = np.zeros((42000, 2))
        n = marker*reel.SPF+720
        mix[n:] = tone[:len(mix)-n]
        aligned = contact(mix, tone, marker)
        self.assertTrue(aligned['matched'])
        self.assertAlmostEqual(aligned['delay_ms'], 15, delta=.1)
        self.assertFalse(contact(mix, tone, marker-2)['matched'])
        self.assertFalse(contact(mix*0, tone, marker)['matched'])

    def test_matching_menu(self):
        # An aperiodic take has a unique onset. A sustained sine can
        # match another cycle several frames away.
        with wave.open(str(self.home/'Yard.wav'), 'wb') as w:
            w.setparams((2, 2, 32000, 0, 'NONE', ''))
            w.writeframes(np.random.default_rng(1151).integers(-700, 701, 64000, dtype='<i2').tobytes())
        self.sheet('4\tlearn\t0\tsword\tNone\t12000\n')
        names = {}
        single = source_mix(self.home, 30, names, menu=True)
        self.assertEqual(names['native_mix'], 'Yard.wav')
        (self.home/'Room.wav').write_bytes((self.home/'Yard.wav').read_bytes())
        named = {}
        paired = source_mix(self.home, 30, named, menu=True)
        self.assertEqual(named['native_mix'], 'Room.wav')
        self.assertEqual(named['menu_cues'][0]['delay_ms'], 0)
        np.testing.assert_allclose(paired, single, atol=1e-6)
        # Reject even an exact copy when a frame and a half late.
        with wave.open(str(self.home/'Yard.wav'), 'rb') as w:
            source = w.readframes(32000)
        with wave.open(str(self.home/'Room.wav'), 'wb') as w:
            w.setparams((2, 2, 32000, 0, 'NONE', ''))
            w.writeframes(bytes(1600*4)+source[:-1600*4])
        late = {}
        np.testing.assert_array_equal(single, source_mix(self.home, 30, late, menu=True))
        self.assertEqual(late['native_mix'], 'Yard.wav')
        self.assertIn('room_rejected', late)
        with wave.open(str(self.home/'Room.wav'), 'wb') as w:
            w.setparams((2, 2, 32000, 0, 'NONE', ''))
            w.writeframes(np.random.default_rng(1150).integers(-500, 501, 64000, dtype='<i2').tobytes())
        rejected = {}
        np.testing.assert_array_equal(single, source_mix(self.home, 30, rejected, menu=True))
        self.assertEqual(rejected['native_mix'], 'Yard.wav')
        self.assertIn('room_rejected', rejected)
        self.assertNotIn('menu_cues', rejected)
        (self.home/'Room.wav').write_bytes(b'broken')
        np.testing.assert_array_equal(single, source_mix(self.home, 30, {}, menu=True))

    def test_one_combat_mix(self):
        # Offscreen acquisition can supply the live mix and the recorded
        # event track. Adding both would double every attack and impact.
        self.pcm('Yard.wav', 32000)
        self.sheet('0\tswing\t0\tsword\tNone\t5760\n')
        duel = reel.Shot('Guard', self.home, [None]*30, None, 0, 30, '')
        before, _ = sounds(duel, 0, 30, 0)
        self.pcm('Room.wav', 32000*5)
        both, log = sounds(duel, 0, 30, 0)
        self.assertEqual(log['native_mix'], 'Yard.wav')
        self.assertEqual(len(log['events']), 1)
        np.testing.assert_array_equal(both, before)
        self.sheet('')
        with wave.open(str(self.home/'Yard.wav'), 'wb') as w:
            w.setparams((2, 2, 32000, 0, 'NONE', ''))
            w.writeframes(bytes(32000*4))
        _, quiet = sounds(duel, 0, 30, 0)
        self.assertEqual(quiet['native_mix'], 'Room.wav')

    def test_assets_and_log(self):
        audio = []
        log = ('REGIA film clay broke frame=95 pieces=27\n'
               'REGIA film bakery frame=116 state=4 orders=1 coins=2 meals=0\n'
               'REGIA film bakery frame=189 state=8 orders=1 coins=2 meals=0\n')
        for name, frames in reel.LENGTHS.items():
            shot = reel.Shot(name, self.home, [None]*frames, None, 0, frames, '')
            data, ledger = sounds(shot, 0, 20, 0, log)
            self.assertEqual(data.shape, (32000, 2))
            self.assertGreater(ledger['rms'], .001)
            self.assertGreater(len(ledger['tracks']), 0)
            audio.append(data)
            if name == 'Pottery':
                self.assertEqual(ledger['effects'], [('ClayBreak.wav', 95)])
            if name == 'Bakery':
                self.assertEqual(ledger['effects'], [('SmallChange.wav', 14), ('Crust.wav', 203)])
        report = export(self.home/'Mix.wav', audio)
        self.assertEqual(report['samples'], 32000*len(reel.LENGTHS))
        self.assertLessEqual(report['peak'], .85)
        self.assertEqual(read_wav(self.home/'Mix.wav').shape, (report['samples'], 2))

    def test_sequence(self):
        folder = self.home/'Nave'
        folder.mkdir()
        png = Image.new('RGB', reel.FRAME, '#563b24')
        for i in (0, 2):
            png.save(folder/f'Nave_{i:04d}.png')
        with patch.dict(reel.LENGTHS, {'Nave': 3}):
            with self.assertRaisesRegex(ValueError, 'missing'):
                reel.shot_at(self.home, 'Nave')
            png.save(folder/'Nave_0001.png')
            shot = reel.shot_at(self.home, 'Nave')
            self.assertEqual(shot.sequence.name, 'Nave_%04d.png')
            self.assertEqual(shot.length, 3)
            Image.new('RGB', (800, 600)).save(folder/'Nave_0001.png')
            with self.assertRaisesRegex(ValueError, 'Expected'):
                reel.shot_at(self.home, 'Nave')

    def test_dialogue_reading_time(self):
        self.assertEqual(set(reel.LENGTHS), set(NOTES))
        self.assertEqual(set(reel.companion.WINDOWS), set(reel.companion.NOTES))
        self.check_reading_time(NOTES, reel.CUT)
        self.check_reading_time(reel.companion.NOTES, reel.companion.WINDOWS)

    def check_reading_time(self, guide, cuts):
        for name, cues in guide.items():
            first, end = cuts.get(name, (0, reel.LENGTHS[name]))
            self.assertTrue(0 <= first < end <= reel.LENGTHS[name])
            if name == 'Bakery':
                end = reel.BITE_CUT
            for i, (frame, en, pt) in enumerate(cues):
                begin = max(first, frame)
                finish = min(end, cues[i+1][0] if i+1 < len(cues) else end)-3
                self.assertGreaterEqual(finish-begin, 18, name)
                for words in (en, pt):
                    lines = [line for part in words.splitlines() for line in wrap(part, 43)]
                    self.assertLessEqual(len(lines), 2, (name, words))
                    self.assertLessEqual(len(words)*30/(finish-begin), 18, (name, words))

    def test_incomplete_purchase(self):
        shot = reel.Shot('Bakery', self.home, [None]*420, None, 75, 390, '')
        log = ('REGIA film bakery frame=-58 state=1 orders=0 coins=3 meals=0\n'
               'REGIA film coin frame=176\n'
               'REGIA film bakery frame=278 state=4 orders=1 coins=2 meals=0\n')
        with self.assertRaisesRegex(ValueError, 'bite'):
            reel.actions(shot, log, {}, True)
        expected = {'coin': 176, 'loaf': 278, 'bite': 369}
        complete = log+'REGIA film bite frame=369\n'
        self.assertEqual(reel.actions(shot, complete, {}, True), expected)
        shot.start = 180
        with self.assertRaisesRegex(ValueError, 'coin'):
            reel.actions(shot, complete, {}, True)

    def test_captioned_actions(self):
        shot = reel.Shot('Journal', self.home, [None]*150, None, 0, 150, '')
        with self.assertRaisesRegex(ValueError, 'confirmation'):
            reel.actions(shot, 'journal=5 focus=1 confirm=0', {}, True)
        reel.actions(shot, 'journal=5 focus=1 confirm=1\ncomplete=1', {}, True)
        shot.name = 'Fitting'
        fitting = dict(native_mix='Yard.wav', events=[dict(kind='equip', frame=str(i)) for i in (38, 115)])
        self.assertTrue(reel.actions(shot, 'PASS equipment focus\ncomplete=1', fitting, True)['equipment_focus'])
        fitting['events'].pop()
        with self.assertRaisesRegex(ValueError, 'equip'):
            reel.actions(shot, 'PASS equipment focus', fitting, True)
        for wrong in ('FAIL equipment focus', 'NOT PASS equipment focus', 'PASS equipment focusless'):
            with self.assertRaisesRegex(ValueError, 'inspection'):
                reel.actions(shot, wrong, {}, True)
        shot.name = 'Reading'
        plaque = 'REGIA film read frame=21 plaque=14\nREGIA film guide plaque=14'
        (self.home/'result.txt').write_text(plaque+'\ncomplete=1\n', encoding='utf-8')
        self.assertEqual(reel.actions(shot, shot.notes(), {}, True)['plaque'], 21)
        self.assertEqual(reel.actions(shot, shot.notes()+plaque, {}, True)['plaque'], 21)
        with self.assertRaisesRegex(ValueError, 'plaque'):
            reel.actions(shot, shot.notes()+'REGIA film guide plaque=-1', {}, True)
        for wrong in ('frame=146', 'frame=21 plaque=12'):
            with self.assertRaisesRegex(ValueError, 'plaque'):
                reel.actions(shot, plaque.replace('frame=21', wrong), {}, True)
        shot.name = 'Headland'
        clock = ('REGIA film street frame=0 evening=0 late=0\n'
                 'REGIA film street frame=52 evening=1 late=0\n'
                 'REGIA film street frame=124 evening=1 late=1')
        self.assertEqual(reel.actions(shot, clock, {}, True), dict(evening=52, late=124))
        for wrong in (clock.replace('late=1', 'late=0'), clock.replace('frame=52', 'frame=53')):
            with self.assertRaisesRegex(ValueError, 'clock'):
                reel.actions(shot, wrong, {}, True)
        shot.start = 55
        with self.assertRaisesRegex(ValueError, 'clock'):
            reel.actions(shot, clock, {}, True)
        shot.start = 0
        shot.name = 'Court'
        self.assertTrue(reel.actions(shot, 'PASS palace court\n', {}, True)['court_paved'])
        for log in ('complete=1', 'FAILED palace court', 'PASS palace court\nFAILED palace court'):
            with self.assertRaisesRegex(ValueError, 'paving'):
                reel.actions(shot, log, {}, True)
        for shot.name in ('Balance', 'Knot'):
            log = 'PASS 3D evidence '+shot.name.lower()+'\n'
            self.assertEqual(reel.actions(shot, log, {}, True)['settlement'], shot.name.lower())
            with self.assertRaisesRegex(ValueError, 'settlement'):
                reel.actions(shot, log.replace('PASS', 'FAILED'), {}, True)
        shot.name = 'TestAI'
        mix = {'native_mix': 'Yard.wav', 'events': [{'frame': '54', 'kind': 'Swing', 'actor': '1'}]}
        mix['events'][0]['actor'] = '0'
        with self.assertRaisesRegex(ValueError, 'trainer'):
            reel.actions(shot, '', mix, True)
        mix['events'] = [{'kind': kind, 'frame': str(at), 'actor': actor} for kind, at, actor in
                         [('dodge', 44, '0'), ('Swing', 47, '1'), ('miss', 47, '1')]]
        marked = reel.actions(shot, '', mix, True)
        self.assertEqual(marked['trainer_actions'], ['swing', 'miss'])
        self.assertEqual((marked['dodge'], marked['miss']), (44, 47))
        mix['events'][2]['actor'] = '0'
        with self.assertRaisesRegex(ValueError, 'dodge'):
            reel.actions(shot, '', mix, True)
        shot.name = 'Result'
        with self.assertRaisesRegex(ValueError, 'review'):
            reel.actions(shot, 'FAILED bout review', {}, True)
        shot.name = 'Bow'
        rows = [('fire', 4), ('impact', 10), ('reload', 30), ('fire', 87), ('impact', 95), ('cast', 129)]
        mix = {'native_mix': 'Yard.wav', 'events': [
            {'kind': kind.upper(), 'frame': str(at), 'spell': 'Frost' if kind == 'cast' else 'None'}
            for kind, at in rows]}
        beats = reel.actions(shot, '', mix, True)['beats']
        self.assertEqual(beats, [['fire', 4], ['impact', 10], ['fire', 87], ['impact', 95], ['cast.frost', 129]])
        shot.short = True
        self.assertEqual(reel.actions(shot, '', mix, True)['beats'], beats[:2])
        shot.short = False
        mix['events'][-1]['spell'] = 'Ward'
        with self.assertRaisesRegex(ValueError, 'cast.frost'):
            reel.actions(shot, '', mix, True)
        mix['events'].pop(1)
        with self.assertRaisesRegex(ValueError, 'fire'):
            reel.actions(shot, '', mix, True)
        mix['native_mix'] = 'Room.wav'
        with self.assertRaisesRegex(ValueError, 'native yard'):
            reel.actions(shot, '', mix, True)

    def test_sound_overlap(self):
        sale = reel.Shot('Bakery', self.home, [None]*420, None, 75, 390, '')
        clay = reel.Shot('Pottery', self.home, [None]*159, None, 0, 159, '')
        reel.sequence_cuts([sale])
        self.assertEqual(sale.tail, 0)
        reel.sequence_cuts([sale, clay])
        self.assertEqual((sale.stop, sale.tail), (370, 20))
        beats = ('REGIA film coin frame=176\n'
                 'REGIA film bakery frame=278 state=4 orders=1 coins=2 meals=0\n'
                 'REGIA film bite frame=370\n')
        self.assertEqual(reel.actions(sale, beats, {}, True)['bite'], sale.stop)
        with self.assertRaisesRegex(ValueError, 'Bite timing'):
            reel.actions(sale, beats.replace('370', '375'), {}, True)
        with self.assertRaisesRegex(ValueError, 'missing bite'):
            reel.actions(sale, beats.replace('370', '390'), {}, True)
        n = sale.tail*reel.SPF
        before = np.zeros((n, 2), dtype=np.float32)
        before[:, 0] = .3
        after = np.zeros((clay.length*reel.SPF, 2), dtype=np.float32)
        after[:, 1] = .3
        reel.blend(before, after)
        np.testing.assert_allclose(after[:reel.SPF*5], before[:reel.SPF*5])
        np.testing.assert_allclose(np.sum(after**2, axis=1), .09, atol=1e-7)
        np.testing.assert_allclose(after[n-1], after[-1], atol=1e-7)
        with self.assertRaisesRegex(ValueError, 'overlap'):
            reel.blend(before, after[:10])
        extended = reel.Shot('Bakery', self.home, [None]*420, None, 0, 420, '')
        reel.sequence_cuts([extended, clay])
        self.assertEqual((extended.stop, extended.tail), (420, 0))

    def test_three_cuts(self):
        if not TEST_MOVIE:
            self.skipTest('Use --movie for the CPU encoder test')
        # Synthetic clock targets stay in a temporary directory.
        with patch.dict(reel.LENGTHS, {'Nave': 65, 'Map': 23, 'Guard': 28}):
            for name in ('Nave', 'Map', 'Guard'):
                f = self.home/name
                f.mkdir()
                for i in range(reel.LENGTHS[name]):
                    image = Image.new('RGB', reel.FRAME, (27+i, 104, 58))
                    image.save(f/f'Frame_{i:05d}.png', compress_level=1)
            self.pcm('Guard/Yard.wav', round(32000*28/30))
            (self.home/'Guard/Yard.tsv').write_text(
                HEADER+'4\tparry\t1\tsword\tNone\t24960\n12\tblock\t1\tsword\tNone\t18880\n', encoding='utf-8')
            path = self.home/'diagnostic.mp4'
            self.assertEqual(reel.main(['--rushes', str(self.home), '--work', str(self.home),
                                        '--output', str(path), '--only', 'Nave', 'Map', 'Guard',
                                        '--lang', 'pt', '--require-events', '--decode']), 0)
            data = json.loads((self.home/'pt-test'/'reel.json').read_text(encoding='utf-8'))
            self.assertEqual(data['movie']['frames'], 116)
            self.assertEqual(len(data['chapters']), 3)
            self.assertEqual(data['audio']['captured_wavs'], 1)
            from yard_reel_audit import audit
            selected = ('Nave', 'Map', 'Guard')
            self.assertEqual(audit(path, data, selected)['frames'], 116)
            data['movie']['sha256'] = 'damaged'
            with self.assertRaisesRegex(ValueError, 'verified'):
                audit(path, data, selected)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--movie', action='store_true', help='Run a short FFmpeg calibration edit')
    options, rest = parser.parse_known_args()
    TEST_MOVIE = options.movie
    unittest.main(argv=['yard_reel_test.py', *rest])
