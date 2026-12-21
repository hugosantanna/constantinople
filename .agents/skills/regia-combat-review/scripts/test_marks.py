"""Synthetic screen captures for the label-motion checks. No Unreal dependency."""
import unittest

from marks import measure


class Motion(unittest.TestCase):
    events = {0: [dict(serial=1, target=3, kind='crit', amount=34),
                  dict(serial=2, target=4, kind='crit', amount=48)], 1: [], 2: []}
    first = 'mark 0 1 crit 3 34 0 400 300 412 290 34 21 1'
    # With a 100 px camera pan and 27 px tilt, only the rise remains.
    next_mark = 'mark 1 1 Crit 3 34 .5 500 327 512 271 34 21 1'

    def run_marks(self, *lines):
        return measure(lines, self.events, 1351, 760)[0]

    def test_camera(self):
        result = self.run_marks(self.first, self.next_mark)
        self.assertGreater(result['largest'][0]['screen'], 100)
        self.assertEqual(result['largest'][0]['residual'], 0)
        result = self.run_marks(self.first, self.next_mark.replace('512 271', '522 299'))
        self.assertEqual(result['largest'][0]['residual'], 29.73)

    def test_fast_pan_and_motion_beyond_follow_limit(self):
        # During a 50 ms step the camera jumps by 60 and 40 px. A number
        # follows by 12.25 and 2.7 px and climbs 5.14 px over that time.
        quick = 'mark 1 1 Crit 3 34 .05 460 340 424.25 287.56 34 21 1'
        result = self.run_marks(self.first, quick)
        self.assertGreater(result['largest'][0]['residual'], 60)
        self.assertEqual(result['p95_adjustment'], 0.)
        self.assertEqual(result['p95_screen'], 12.49)
        result = self.run_marks(self.first, quick.replace('424.25', '400.25'))
        self.assertEqual(result['adjusted'][0]['adjustment'], 24.)
        self.assertIsNone(self.run_marks(self.first)['p95_screen'])

    def test_overlap_and_gap(self):
        result = self.run_marks(self.first, self.first.replace('1 crit 3 34', '2 crit 4 48'),
                                self.next_mark.replace('mark 1', 'mark 2'))
        self.assertEqual((result['overlap_count'], result['gap_count'], result['visible_steps']), (1, 1, 0))

    def test_reject_broken_identity(self):
        for sample in ('', self.first + '\n' + self.first, self.first.replace(' 34 ', ' 19 '),
                       self.first.replace(' 300', ' inf'), self.first.replace(' 412', ' 10000'),
                       self.first.replace('mark 0', 'mark 3'), self.first.replace('crit', 'spell')):
            with self.subTest(sample=sample), self.assertRaises(ValueError):
                self.run_marks(*sample.splitlines())


if __name__ == '__main__':
    unittest.main()
