"""In-memory evidence and layout checks. No game launch, fixtures or writes."""
from io import BytesIO
import unittest

from PIL import Image, ImageDraw

import yard_collection_review as review


class TestCollectionReview(unittest.TestCase):
    def setUp(self):
        self.root = review.district_root()
        self.ids = review.catalogue(self.root)
        self.report = '\n'.join(f'piece {i} {name} triangles=275 extent=X=1.125 Y=2.500 Z=4.880'
                                for i, name in enumerate(self.ids))
        self.report += f'\nPASS turntable {len(self.ids)}\ncomplete=1\n'

    def test_record(self):
        result = review.capture_record(self.report, self.ids)
        self.assertEqual(len(result), 44)
        self.assertEqual(result[0]['dimensions_cm'], [2.25, 5., 9.76])
        self.assertEqual(result[-1]['name'], 'boltcase')

    def test_launcher(self):
        flags = ('-YardFilm=Collection\n-YardGroup=Harbour\n-UseFixedTimeStep\n-fps=30\n'
                 '-YardFrames=1056\n-YardStep=12\n-ResX=1920\n-ResY=1080\n-UserDir=André')
        for encoding in ['utf-16', 'utf-8-sig', 'utf-8', 'cp1252']:
            args = review.launcher_flags(flags.encode(encoding), 'Harbour', 1056)
            self.assertEqual(args, (12, (1920, 1080)))
        for old, new in [('Harbour', 'Port'), ('-UseFixedTimeStep', ''), ('1056', '900'),
                         ('=12', '=9'), ('=1920', '=0'), ('-fps=30', '-FPS=25\n-fps=30')]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                review.launcher_flags(flags.replace(old, new).encode(), 'Harbour', 1056)

    def test_stale_or_missing_evidence(self):
        for old, new in (('complete=1', 'complete=0'), ('PASS turntable 44','PASS turntable 37'),
                         ('PASS turntable 44', 'FAILED\nPASS turntable 44'),
                         ('piece 1 axe', 'piece 0 sword'), ('piece 1 axe', 'piece 1 sword'),
                         ('piece 0 sword', 'duplicate 0 sword'), ('triangles=275','triangles=0'),
                         ('X=1.125','X=NaN'), ('Y=2.500','Y=-1.25'), ('Z=4.880','Z=4e999')):
            with self.subTest(old=old, new=new), self.assertRaises(ValueError):
                review.capture_record(self.report.replace(old, new, 1), self.ids)

    def image(self, subject):
        f = BytesIO()
        f.name = 'memory.png'
        img = Image.new('RGB', (960, 540), (23, 38, 50))
        draw = ImageDraw.Draw(img)
        draw.rectangle((60, 8, 420, 60), fill=(218, 192, 122))
        draw.rectangle((270, 487, 890, 514), fill=(190, 209, 178))
        if subject:
            draw.ellipse((310, 128, 645, 418), fill=(61, 120, 128), outline=(251, 190, 117), width=10)
        img.save(f, format='PNG')
        f.seek(0)
        return f

    def test_empty_stage_with_visible_hud(self):
        with self.assertRaises(ValueError):
            review.portrait(self.image(False), (960, 540))

    def test_portrait_and_sheet(self):
        img, edges = review.portrait(self.image(True), (960, 540))
        self.assertGreater(edges, 300)
        result = review.capture_record(self.report, self.ids)
        page = review.proof_sheet(self.root, [img]*len(result), result, range(8), 'Arms', 'Memory', 'Front')
        self.assertEqual(page.size, (1846, 1144))


if __name__ == '__main__':
    unittest.main()
