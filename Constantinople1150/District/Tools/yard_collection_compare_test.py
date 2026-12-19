"""In-memory tests for aligned portrait changes and proof sheets."""
import unittest

from PIL import Image

import yard_collection_compare as diff


class TestChanges(unittest.TestCase):
    def test_flat_or_below_threshold(self):
        raw = Image.new('RGB', (20, 20), (4, 99, 100))
        copy = raw.copy()
        self.assertEqual(diff.changes(raw, copy)[0]['rgb_mean_error'], 0.)
        copy.putpixel((3, 0), (0, 99 + diff.THRESHOLD, 98))
        metrics, heat = diff.changes(raw, copy)
        self.assertEqual(metrics['changed_fraction'], 0.)
        self.assertLess(heat.getpixel((3, 0))[0], 100)

    def test_difference_in_one_channel(self):
        a = Image.new('RGB', (20, 20), (255, 3, 0))
        b = a.copy()
        b.putpixel((0, 0), (0, 3, 0))
        metrics, heat = diff.changes(a, b)
        self.assertEqual(metrics['changed_fraction'], .0025)
        self.assertAlmostEqual(metrics['rgb_mean_error'], 255./1200, places=4)
        self.assertGreater(heat.getpixel((0, 0))[0], 180)
        self.assertEqual(metrics, diff.changes(b, a)[0])

    def test_mismatched_image(self):
        with self.assertRaises(ValueError):
            diff.changes(Image.new('RGB', (24, 25)), Image.new('RGB', (25, 25)))
        with self.assertRaises(ValueError):
            diff.changes(Image.new('RGBA', (24, 25)), Image.new('RGB', (24, 25)))

    def test_layout(self):
        a = Image.new('RGB', (180, 90), 'red')
        b = Image.new('RGB', (180, 90), 'green')
        metrics, heat = diff.changes(a, b)
        row = (dict(name='longsword', face='Front', triangles=[2991, 3940], **metrics), [a, b, heat])
        sheet = diff.sheet(diff.district_root(), ['Earlier', 'Current'], [row]*5)
        self.assertEqual(sheet.size, (1784, 1727))


if __name__ == '__main__':
    unittest.main()
