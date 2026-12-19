"""Offline checks for yard_armory. Add --movie to encode a synthetic 1080p frame ruler."""
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import wave

import numpy as np
from PIL import Image

import yard_armory as film
from yard_strikes_test import sample

FLAGS = ('-fps=30\n-UseFixedTimeStep\n-ResX=1920\n-ResY=1080\n-YardFilm=TestGear\n'
         '-YardGroup=ArmoryTest\n-YardFrames=660\n-YardStep=1\n-YardClean\n'
         '-ForceSound\n-DeterministicAudio\n-ReviewMix\n')
MOVIE = '--movie' in sys.argv


def png(value, size=film.reel.FRAME):
    buf = BytesIO()
    Image.new('RGB', size, (value,)*3).save(buf, 'PNG', compress_level=1)
    return buf.getvalue()


class Armory(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(prefix='Armory #')
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.folder = self.home/'TestGear'
        self.folder.mkdir()
        self.log, self.cues, self.stamp = sample()
        self.source = film.KIT.read_text(encoding='utf-8-sig')
        self.labels = film.weapon_labels(self.source, 'en')
        self.hp, self.rows = film.timeline(self.log, self.cues, self.stamp, self.labels)

    def test_original_arguments(self):
        for codec in ('utf-8', 'utf-16'):
            film.check_flags('ArmoryTest', FLAGS.encode(codec))
        for change in ['-YardClean', '-YardGroup=ArmoryTest', '-ReviewMix', '-ResY=1080', '-YardFrames=660']:
            with self.subTest(change=change), self.assertRaises(ValueError):
                film.check_flags('ArmoryTest', FLAGS.replace(change, '').encode())
        for extra in ['-YardStep=15', '-fps=24', '-NoSound', '-YardClean=0', '-ResX=640']:
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                film.check_flags('ArmoryTest', (FLAGS+extra).encode())

    def test_logged_hits_and_replay_limits(self):
        self.assertEqual(self.hp, 140)
        self.assertEqual((self.rows[9]['first_hp'], self.rows[9]['later_hp']), (20.5, 2.3))
        for offset, replay in [(-9, 0), (0, 3), (42, 30)]:
            hp, rows = film.timeline(*sample(offset), self.labels)
            self.assertEqual((rows[0]['delay'], rows[0]['replay']), (10+offset, replay))
            for c in rows:
                self.assertLessEqual(c['start'], c['replay'])
                self.assertTrue(c['replay'] <= c['impact'] < c['replay']+30 <= c['start']+60)
        other = film.timeline(self.log.replace('140.0', '150.0'), self.cues, self.stamp, self.labels)
        self.assertEqual((other[0], other[1][0]['first_hp']), (150, 30.5))

    def test_incomplete_proof(self):
        for old, new in [('mixed=1', 'mixed=0'), ('mixed=1', 'mixed=1\nmixed=0'),
                         ('complete=1', 'FAILED attack\ncomplete=1'), ('140.0', '139.0')]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                film.timeline(self.log.replace(old, new, 1), self.cues, self.stamp, self.labels)
        with self.assertRaisesRegex(ValueError, 'impact'):
            film.timeline(self.log, self.cues.replace('17\timpact', '16\timpact'), self.stamp, self.labels)

    def test_markers_and_language(self):
        for lang in ('en', 'pt'):
            labels = film.weapon_labels(self.source, lang)
            hp, rows = film.timeline(self.log, self.cues, self.stamp, labels)
            _, marks = film.chapter_metadata(rows, lang)
            self.assertEqual([(start, end) for start, end, _ in marks],
                             list(zip([0]+list(range(220, 1400, 120)), list(range(220, 1400, 120))+[1500])))
            self.assertEqual(marks[0][2], 'Espada de dois gumes' if lang == 'pt' else 'Double-edged sword')
            for i, c in enumerate(rows):
                for replay in (False, True):
                    plate = film.art.plate(c, i, replay, lang)
                    self.assertIsNone(plate.getchannel('A').crop((0, 190, 1920, 730)).getbbox())
            for end in (False, True):
                self.assertEqual(film.art.bookend(hp, end, lang).size, film.reel.FRAME)
        with self.assertRaises(ValueError):
            film.weapon_labels(self.source+self.source, 'en')
        with self.assertRaises(ValueError):
            film.weapon_labels('', 'pt')

    def test_png_sequence(self):
        with self.assertRaisesRegex(ValueError, '660'):
            film.footage(self.folder)
        data = png(80)
        for n in range(660):
            (self.folder/f'TestGear_{n:05d}.png').write_bytes(data)
        self.assertEqual(len(film.footage(self.folder)), 64)
        middle = self.folder/'TestGear_00300.png'
        for bad in (data[:-4], png(10, (1280, 720))):
            middle.write_bytes(bad)
            with self.assertRaises(ValueError):
                film.footage(self.folder)
        middle.rename(self.folder/'TestGear_00660.png')
        with self.assertRaisesRegex(ValueError, 'consecutive'):
            film.footage(self.folder)

    def write_audio(self, mute=None):
        (self.folder/'Yard.tsv').write_text(self.cues, encoding='utf-8')
        signal = np.zeros((22*32000, 2), dtype='<i2')
        for c in self.rows:
            if c['id'] != mute:
                start = round(c['impact']*32000/30)
                signal[start:start+3200] = (3500*np.sin(np.arange(3200)*.11))[:, None]
        with wave.open(str(self.folder/'Yard.wav'), 'wb') as stream:
            stream.setparams((2, 2, 32000, 0, 'NONE', ''))
            stream.writeframes(signal.tobytes())

    def test_no_silent_replacements(self):
        target = self.home/'mix.wav'
        with self.assertRaises(ValueError):
            film.soundtrack(self.folder, self.rows, target)
        self.write_audio('axe')
        with self.assertRaisesRegex(ValueError, 'axe'):
            film.soundtrack(self.folder, self.rows, target)
        self.assertFalse(target.exists())
        self.write_audio()
        self.assertEqual(film.soundtrack(self.folder, self.rows, target)['mix']['samples'], 2400000)

    def test_preserve_existing_files(self):
        for name in ('review.json', 'final.mp4'):
            prior = self.home/name
            prior.write_bytes(b'prior')
            with self.assertRaisesRegex(ValueError, 'new MP4'):
                film.encode('Missing', prior.with_suffix('.mp4'))
            self.assertEqual(prior.read_bytes(), b'prior')

    @unittest.skipUnless(MOVIE, 'Pass --movie for an FFmpeg round trip')
    def test_movie(self):
        for path, data in [('stamps.tsv', self.stamp), ('result.txt', self.log)]:
            (self.folder/path).write_text(data, encoding='utf-8')
        (self.home/'arguments.txt').write_text(FLAGS, encoding='utf-8')
        self.write_audio()
        # Every adjacent exposure differs, including across the 60-frame reset.
        grays = [png(2+4*i) for i in range(63)]
        for n in range(660):
            (self.folder/f'TestGear_{n:05d}.png').write_bytes(grays[n*17 % 63])
        view = self.home/'Armory test.mp4'
        with patch.object(film.reel, 'find_group', return_value=(self.home, self.home/'Regia.log')):
            film.main(['--group', 'ArmoryTest', '--output', str(view), '--lang', 'pt', '--threads', '2'])
        report = json.loads(view.with_suffix('.json').read_text(encoding='utf-8'))
        self.assertTrue(report['movie']['fully_decoded'])
        self.assertEqual(report['movie']['sha256'], film.reel.digest(view))
        raw = subprocess.check_output([film.reel.tool('ffmpeg'), '-v', 'error', '-threads', '2',
              '-filter_threads', '1', '-i', str(view), '-vf', 'crop=64:64:720:428,scale=2:2',
              '-pix_fmt', 'rgb24', '-f', 'rawvideo', 'pipe:1'])
        measured = np.frombuffer(raw, np.uint8).reshape(-1, 12).mean(axis=1)
        self.assertEqual(len(measured), 1500)
        for c in self.rows:
            order = np.r_[c['start']+np.arange(60), c['replay']+np.arange(60)//2]
            actual = measured[c['movie']:c['movie']+120]
            np.testing.assert_allclose(actual, 2+4*((order*17) % 63), atol=4)


if __name__ == '__main__':
    unittest.main(argv=[a for a in sys.argv if a != '--movie'])
