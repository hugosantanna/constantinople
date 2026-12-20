"""Frame and source checks without an Unreal session or player."""
import unittest

import numpy as np

import yard_reel_audit as qa


class Audit(unittest.TestCase):
    def setUp(self):
        self.row = dict(take='Guard', frames=60, at=42, group='Sample',
                        audio=dict(native_mix='Yard.wav', yard_rms=.003))
        self.light = np.broadcast_to(np.arange(10, 70, dtype=np.uint8)[:, None, None], (60, 2, 4)).copy()
        self.signal = np.full(60, .004)

    def scan(self):
        return qa.inspect(self.row, self.light, self.signal)

    def test_picture(self):
        self.assertEqual(self.scan()['longest_still'], 0)
        self.light[:2] = 0
        with self.assertRaisesRegex(ValueError, 'black'):
            self.scan()
        self.row['take'] = 'Arrival'
        self.assertEqual(self.scan()['black'], 2)
        self.light[30] = 0
        with self.assertRaisesRegex(ValueError, 'black'):
            self.scan()
        self.light[:] = 150
        with self.assertRaisesRegex(ValueError, 'frozen'):
            self.scan()
        self.row['take'] = 'Map'
        self.assertEqual(self.scan()['longest_still'], 59)

    def test_silence(self):
        self.signal[10:14] = 0
        with self.assertRaisesRegex(ValueError, 'silent'):
            self.scan()
        self.signal = self.signal[:-1]
        with self.assertRaisesRegex(ValueError, 'truncated'):
            self.scan()

    def test_menu(self):
        audio = self.row['audio']
        audio.update(native_mix='Room.wav', events=[{}], menu_cues=[dict(delay_ms=-12, correlation=.61)])
        with self.assertRaisesRegex(ValueError, 'unverified'):
            self.scan()
        self.row['take'] = 'Fitting'
        self.assertEqual(self.scan()['source'], 'Room.wav')
        audio['menu_cues'][0]['delay_ms'] = 34
        with self.assertRaisesRegex(ValueError, 'unverified'):
            self.scan()

    def test_index(self):
        self.assertEqual(set(qa.NAMES), set(qa.LENGTHS))
        cut = dict(movie='city.mp4', frames=4830, shots={'Fitting':self.scan()})
        fast = dict(movie='play.mp4', frames=2850, shots={})
        self.assertIn('2:41', qa.index(cut, fast))
        self.assertIn('1:35', qa.index(cut, fast, pt=True))
        self.assertIn('Examine', qa.index(cut, fast, pt=True))
        fast['shots']['Fitting'] = dict(frame=0, group='Different')
        with self.assertRaisesRegex(ValueError, 'different capture'):
            qa.index(cut, fast)


if __name__ == '__main__':
    unittest.main()
