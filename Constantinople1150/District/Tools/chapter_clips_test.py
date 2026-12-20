"""Exercise the action evidence and edit boundaries without a game process."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import chapter_clips as clips


class ChapterClips(unittest.TestCase):
    def test_clocks_and_markers(self):
        for shot, frames, fps in [('Valley', 816, 30), ('TestPause', 456, 15)]:
            for pt in (False, True):
                rows, metadata = clips.markers(shot, pt)
                self.assertEqual(rows[0][0], 0)
                self.assertEqual(rows[-1][1], frames)
                self.assertEqual([a for a, _, _ in rows[1:]], [b for _, b, _ in rows[:-1]])
                self.assertEqual(metadata.count('TIMEBASE=1/' + str(fps)), len(rows))
                self.assertTrue(all(a < b and 'title=' + title in metadata for a, b, title in rows))
        self.assertIn((22, 348, 'Wait for dusk'), clips.markers('Valley', False)[0])
        self.assertIn('Guia de comandos', clips.markers('TestPause', True)[1])

    def test_capture_guards(self):
        with TemporaryDirectory() as temp, patch.object(clips.reel, 'DISTRICT', Path(temp)):
            base = Path(temp)/'Checks/Yard/Test/TestPause'
            folder = base/'Saved/DistrictReview/Yard/Test/TestPause'
            folder.mkdir(parents=True)
            args = base/'arguments.txt'
            flags = '-YardStep=1\n-YardGroup=Test\n-YardFilm=TestPause\n-YardFrames=456\n-fps=30\n-UseFixedTimeStep\n'
            for extra in ('-PT', '-nullrhi', '-YardClean'):
                args.write_text(flags+extra, encoding='utf-8')
                with self.assertRaisesRegex(ValueError, 'flags'):
                    clips.capture('TestPause', 'Test')
            args.write_text(flags, encoding='utf-16')
            result = folder/'result.txt'
            result.write_text('FAILED probe\ncomplete=1\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'successfully'):
                clips.capture('TestPause', 'Test')
            result.write_text('PASS pause controls\ncomplete=1\n', encoding='utf-8')
            stamp = folder/'stamps.tsv'
            stamp.write_text('TestPause\t120\t455\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'clock'):
                clips.capture('TestPause', 'Test')
            stamp.write_text('TestPause\t120\t456\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Incomplete control'):
                clips.capture('TestPause', 'Test')

    def test_protect_existing_export(self):
        with TemporaryDirectory() as temp:
            path = Path(temp)/'review.mp4'
            path.write_bytes(b'previous')
            with self.assertRaisesRegex(ValueError, 'new MP4'):
                clips.export('Valley', 'Missing', path)
            self.assertEqual(path.read_bytes(), b'previous')


if __name__ == '__main__':
    unittest.main()
