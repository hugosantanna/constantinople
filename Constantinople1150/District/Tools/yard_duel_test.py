"""Test the offline Duel encoder without launching Unreal. Add --movie for FFmpeg."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import wave

import numpy as np
from PIL import Image

import yard_duel as duel

MOVIE = '--movie' in sys.argv
HEADER = 'frame\tkind\tactor\tweapon\tspell\tframes\n'
CUES = ('6\tSwing\t1\tlongsword\tNone\t5760\n'
        '18\tDown\t1\tlongsword\tNone\t26240\n'
        '18\tWin\t0\tsword\tNone\t63360\n')


class Take(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.status()

    def status(self, score=31, extra=0):
        self.count = score + duel.HOLD + extra
        (self.home/'stamps.tsv').write_text(f'Duel\t120\t{self.count}\n')
        lines = [f'PASS rehearsal frames={score+1} hits=3/2 parries=1/0']
        for i in range(self.count):
            phase = 'Ready' if i < 4 else 'fight' if i < 18 else 'Finish' if i < score else 'OVER'
            page = 'Arena' if i < score else 'Result'
            lines.append(f'{i} {page} Sword idle 0.000 10.0 longsword Down 1.000 0.0 94.0 {phase}')
        lines.insert(-1, 'PASS trainer duel')
        (self.home/'result.txt').write_text('\n'.join(lines+['mixed=1', 'complete=1'])+'\n')

    def audio(self, cues=CUES, missing=0, silence=False):
        (self.home/'Yard.tsv').write_text(HEADER+cues)
        count = round(self.count*32000/30)-missing
        tone = (0 if silence else 2900)*np.sin(np.arange(count)*np.pi/40)
        with wave.open(str(self.home/'Yard.wav'), 'wb') as wav:
            wav.setparams((2, 2, 32000, 0, 'NONE', ''))
            wav.writeframes(np.column_stack([tone, .5*tone]).astype('<i2').tobytes())

    def test_variable_length_and_remainders(self):
        for score in (31, 32, 33):
            self.status(score)
            self.audio()
            take = duel.timeline(self.home)
            self.assertEqual(take, (self.count, score, self.count))
            sound, evidence = duel.soundtrack(self.home, *take)
            self.assertEqual(sound.shape, (self.count*1600, 2))
            self.assertEqual(evidence['outcome'], 'win')

    def test_only_static_tail_is_trimmed(self):
        self.status(extra=9)
        self.assertEqual(duel.timeline(self.home), (109, 31, 100))
        log = self.home/'result.txt'
        log.write_text(log.read_text().replace('32 Result Sword idle', '32 Result Sword Hit'))
        self.assertEqual(duel.timeline(self.home), (109, 31, 102))

    def test_incomplete_or_inconsistent_take(self):
        log = self.home/'result.txt'
        for old, new in [('PASS trainer duel', ''), ('complete=1', ''), ('frames=32', 'frames=31'),
                         ('0 Arena', '1 Arena'), ('7 Arena', '7 bad Arena'), ('Ready', 'fight'),
                         ('OVER', 'Finish'), ('8 Arena', '8 Result'), ('94.0', 'nan')]:
            with self.subTest(old=old):
                self.status()
                log.write_text(log.read_text().replace(old, new))
                with self.assertRaises(ValueError):
                    duel.timeline(self.home)
        self.status(extra=-1)
        with self.assertRaises(ValueError):
            duel.timeline(self.home)

    def test_sound_must_come_from_this_take(self):
        for opts in ({'missing': 1}, {'cues': CUES.replace('Swing', 'Step')},
                     {'cues': CUES.replace('Down', 'Step')}, {'silence': True}):
            with self.subTest(opts=opts):
                self.audio(**opts)
                with self.assertRaises(ValueError):
                    duel.soundtrack(self.home, *duel.timeline(self.home))

    def test_reject_bad_frames_without_overwriting(self):
        output = self.home/'prior.mp4'
        output.write_bytes(b'preserve')
        with self.assertRaises(ValueError):
            duel.encode(self.home, output)
        self.assertEqual(output.read_bytes(), b'preserve')
        path = self.home/'Duel_00000.png'
        Image.new('RGB', (64, 36)).save(path)
        with self.assertRaisesRegex(ValueError, '1920'):
            duel.footage(self.home, 1, 1)
        path.write_bytes(path.read_bytes()[:-4])
        with self.assertRaisesRegex(ValueError, 'Incomplete'):
            duel.footage(self.home, 1, 1)

    @unittest.skipUnless(MOVIE, 'Pass --movie to run the 1080p delivery round trip')
    def test_movie(self):
        self.status(extra=8)
        self.audio()
        for i in range(self.count):
            value = 32 if i < 4 else 128 if i < 31 else 222
            Image.new('RGB', duel.reel.FRAME, (value,)*3).save(self.home/f'Duel_{i:05d}.png')
        path = self.home/'Take.mp4'
        duel.main(['--take', str(self.home), '--output', str(path), '--threads', '2'])
        ledger = json.loads(path.with_suffix('.json').read_text())
        self.assertEqual(ledger['movie']['frames'], 100)
        self.assertTrue(ledger['movie']['fully_decoded'])
        self.assertEqual(ledger['movie']['sha256'], duel.reel.digest(path))
        raw = subprocess.check_output([
            duel.reel.tool('ffmpeg'), '-v', 'error', '-nostdin', '-i', str(path), '-map', '0:v:0',
            '-vf', 'scale=2:2', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'])
        measured = np.frombuffer(raw, np.uint8).reshape(-1, 12).mean(axis=1)
        np.testing.assert_allclose(measured, [32]*4+[128]*27+[222]*69, atol=5)


if __name__ == '__main__':
    unittest.main(argv=[a for a in sys.argv if a != '--movie'])
