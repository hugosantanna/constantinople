"""Offline checks for the shot schedule, telemetry and sparse rehearsal sampling."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import re
import unittest

import yard_arrival_review as review
import yard_landfall_film_test as footage


class ArrivalReview(unittest.TestCase):
    def test_capture_and_menu_unchanged(self):
        source = review.film.reel.DISTRICT / 'Source' / 'Regia'
        sequence = (source / 'ArrivalTest.cpp').read_text(encoding='utf-8')
        menu = (source / 'ArrivalDraw.cpp').read_text(encoding='utf-8')
        for line in ('Ask=Short?18:618', 'Start=Short?64:Ask', 'Span=Short?19:57',
                     'Accept=Short?182:958', 'Leave=Short?206:1040', 'F!=T+Span-6'):
            self.assertIn(line, ''.join(sequence.split()), 'Update the shot list for the new controller clock.')
        for key, (trade, _) in review.KITS.items():
            self.assertIn(f'{{TEXT("{key}"),TEXT("{trade}")', menu)

    def test_schedule(self):
        for name, length, samples in [('TestArrival', 300, 18), ('Landfall', 1140, 24)]:
            beats = list(review.plan(name))
            self.assertEqual(len(beats), samples)
            for step in [1, 3, 5]:
                frames = [b.select(range(0, length, step)) for b in beats]
                self.assertNotIn(None, frames)
                self.assertEqual(frames, sorted(set(frames)))
                self.assertTrue(all(b.first <= f <= b.last for b, f in zip(beats, frames)))
            self.assertEqual([b.target for b in beats if ' · ' in b.title],
                             list(range(77, 173, 19)) if length == 300 else list(range(669, 955, 57)))

    def test_gaps_never_borrow_the_wrong_outfit(self):
        beat = next(b for b in review.plan('TestArrival') if 'Lancer' in b.title)
        self.assertIsNone(beat.select([120, 141]))
        self.assertEqual(beat.select([120, 130, 135, 141]), 135)

    def test_incomplete_evidence(self):
        missing = review.evidence('Landfall', footage.SUCCESS, footage.STAMP)
        self.assertEqual(missing, ['two mooring lines', 'journal identity'])
        for bad in ('FAILED landing\n'+footage.SUCCESS, footage.SUCCESS.replace('PASS 783', 'PASS 782')):
            with self.assertRaises(ValueError):
                review.evidence('Landfall', bad, footage.STAMP)

    def test_interrupted_take_separate(self):
        # A header and a stubbed PNG reader exercise the file routing without
        # creating a synthetic game image or opening a renderer.
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            take = root / 'Landfall'
            take.mkdir()
            (take / 'Landfall_00000.png').touch()
            (root / 'arguments.txt').write_text(footage.FLAGS, encoding='utf8')
            with patch.object(review, 'find_group', return_value=(root, root/'Regia.log')), \
                    patch.object(review.Image, 'open') as image:
                plate = image.return_value.__enter__.return_value
                plate.format, plate.size = 'PNG', (1920, 1080)
                with self.assertRaises(FileNotFoundError):
                    review.review('Pier', 'Landfall', root)
                page = review.review('Pier', 'Landfall', root, partial=True)
                html = page.read_text(encoding='utf8')
                self.assertEqual(page.parent.name, 'Incomplete-Landfall')
                self.assertIn('Incomplete preview through F0', html)
                self.assertEqual(len(re.findall('No capture in frames', html)), 23)
                self.assertEqual(html.count('class="preview"'), 1)


if __name__ == '__main__':
    unittest.main()
