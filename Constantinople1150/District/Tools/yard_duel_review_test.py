"""Offline checks for One hit point. No engine process or previous capture needed."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

import yard_duel_review as review
import yard_duel_review_art as art
from yard_duel_review_data import make_lesson, read_take


def sample(offset=0):
    """Small in-memory status fixture. No captured images or audio are embedded."""
    events = []

    def cue(t, kind, side):
        events.append(dict(frame=str(t+offset), actor=str(side), kind=kind,
                           weapon=('Sword', 'LongSword')[side], spell='None'))

    def change(start, stop, field, value):
        for row in rows[start+offset:stop+offset]:
            row[field] = value

    rows = [f'{n} arena sword idle 0 160 longsword idle 0 140 125 fight'.split()
            for n in range(515+offset)]
    change(-offset, 76, -1, 'ready')
    change(396, 446, -1, 'finish')
    change(446, 515, -1, 'over')
    change(446, 515, 1, 'result')
    # Start, contact, attacker, attack, result, defender's remaining HP.
    for wind, hit, side, attack, result, remaining in [
        (94, 103, 0, 'light', 'impact', 120.9), (91, 106, 1, 'light', 'impact', 125.0),
        (116, 125, 0, 'light', 'parry', 120.9), (139, 167, 1, 'heavy', 'bLock', 120.2),
        (168, 177, 0, 'light', 'impact', 101.7), (190, 199, 0, 'light', 'impact', 82.6),
        (207, 222, 1, 'light', 'Parry', 120.2), (223, 241, 0, 'heavy', 'impact', 29.9),
        (255, 269, 1, 'light', 'impact', 85.1), (255, 273, 0, 'heavy', 'impact', .8),
        (302, 330, 1, 'heavy', 'Break', 44.6), (368, 396, 1, 'heavy', 'break', 0.0),
    ]:
        cue(wind, 'Wind', side)
        cue(hit, 'swing', side)
        cue(hit, result, side)
        change(wind, hit+1, 3+side*4, attack)
        change(hit, 515, 9-side*4, str(remaining))
    change(125, 139, 3, 'stagger')
    change(125, 130, 7, 'block')
    change(222, 254, 7, 'stagger')
    for start, stop in [(154, 168), (218, 223), (316, 330), (383, 396)]:
        change(start, stop, 3, 'block')
    change(330, 362, 3, 'stagger')
    change(362, 383, 3, 'move')
    change(396, 515, 3, 'down')
    change(396, 515, 7, 'idle')
    cue(350, 'Step', 1)
    cue(396, 'Down', 0)
    cue(396, 'lose', 1)
    events.sort(key=lambda event: int(event['frame']))
    return rows, events, 446+offset


class Timing(unittest.TestCase):
    def test_two_parries_and_block(self):
        lesson = make_lesson(*sample())
        self.assertEqual(lesson.length, 1605)
        self.assertEqual([s.attacker for s in lesson.strikes if s.kind == 'parry'], [0, 1])
        self.assertEqual([s.lead for s in lesson.pair], [13, 4])
        self.assertEqual(lesson.moments[4].cues[-1], (222, 'Warden parries'))
        self.assertEqual(lesson.moments[1].cues[-1], (125, 'Leon parries'))
        self.assertEqual(lesson.replay(273), 717)
        self.assertEqual(lesson.freeze, 1371)

    def test_retake_moves_in_time_and_changes_damage(self):
        rows, events, score = sample(13)
        # Shift the plate timing and the start of the parry independently.
        rows[217+13][3] = 'block'
        for row in rows[241+13:273+13]:
            row[9] = '31.5'
        for row in rows[273+13:]:
            row[9] = '0.6'
        lesson = make_lesson(rows, events, score)
        self.assertEqual([s.frame for s in lesson.pair], [180, 235])
        self.assertEqual(lesson.pair[1].lead, 5)
        self.assertIn('Five frames', lesson.moments[4].lines[0])
        self.assertIn('51.1 HP', lesson.moments[5].lines[1])
        self.assertIn('0.6 HP', lesson.moments[6].lines[1])
        self.assertEqual(lesson.replay(235), 564)

    def test_different_script(self):
        for tick, kind, key, bad in [
                (125, 'parry', 'actor', '1'), (222, 'parry', 'kind', 'block'),
                (139, 'wind', 'weapon', 'staff'), (222, 'swing', 'frame', '221'),
                (167, 'swing', 'spell', 'mend'), (396, 'lose', 'kind', 'win')]:
            with self.subTest(tick=tick, kind=kind):
                rows, events, score = sample()
                e = next(e for e in events if e['frame'] == str(tick) and e['kind'].lower() == kind)
                e[key] = bad
                with self.assertRaisesRegex(ValueError, 'Incompatible Duel'):
                    make_lesson(rows, events, score)

    def test_contradictory_status(self):
        for tick, column, value in [
                (0, 5, '10'), (8, 7, 'move'), (82, 3, 'cast'), (85, 3, 'light'),
                (104, 2, 'axe'), (125, 3, 'move'), (167, 5, '125'),
                (222, 3, 'idle'), (238, 3, 'move'), (240, 7, 'idle'),
                (319, 9, '3.1'), (330, 3, 'idle'), (396, 3, 'move'), (513, 9, '0'),
                (514, 7, 'heavy')]:
            with self.subTest(tick=tick, column=column):
                rows, events, score = sample()
                rows[tick][column] = value
                with self.assertRaisesRegex(ValueError, 'Incompatible Duel'):
                    make_lesson(rows, events, score)

    def test_contact_alignment_and_silence(self):
        lesson = make_lesson(*sample())
        samples = np.zeros((len(lesson.health)*review.SPF, 2), np.float32)
        with patch.object(review.audio, 'native', return_value=np.zeros_like(samples)):
            with self.assertRaisesRegex(ValueError, 'Missing contact'):
                review.mix(lesson, samples)
            for hit in lesson.strikes:
                samples[hit.frame*review.SPF] = .1
            stereo = review.mix(lesson, samples)
        self.assertEqual(stereo.shape, (lesson.length*review.SPF, 2))
        for frame in [lesson.replay(h.frame) for h in lesson.strikes] + [lesson.freeze]:
            at = frame*review.SPF
            peak = np.argmax(abs(stereo[at-40:at+40, 0]))
            self.assertEqual(peak, 40)

    def test_every_source_frame_and_contact(self):
        lesson = make_lesson(*sample(6))
        files = range(len(lesson.health))
        # Replace only the artwork. Track input indices through the actual edit.
        with patch.multiple(art, fade=lambda image, amount: image, load=lambda path: path,
                            cover=lambda path, end=False: ('cover', path), panel=lambda lesson: None,
                            board=lambda path, base, lesson, n: ('replay', path),
                            compare=lambda files, lesson, n: tuple(h.frame-n for h in lesson.pair)):
            output = [image for image, repeat in art.pictures(files, lesson) for _ in range(repeat)]
        self.assertEqual(len(output), lesson.length)
        for n in range(lesson.fight, lesson.score):
            start = lesson.replay(n)
            self.assertEqual(output[start:start+3], [('replay', n)]*3)
        self.assertEqual(output[lesson.replay(lesson.score):lesson.study],
                         list(range(lesson.score, len(files))))
        self.assertEqual(output[lesson.freeze-1], (172, 227))
        self.assertEqual(output[lesson.freeze:lesson.end_card], [(173, 228)]*96)

    def test_each_plate_fits(self):
        lesson = make_lesson(*sample(7))
        base = art.panel(lesson)
        files = [None]*len(lesson.health)

        def blank(path, box=None, size=art.FRAME):
            return Image.new('RGB', size, '#436767')

        with patch.object(art, 'load', side_effect=blank):
            for m in lesson.moments:
                picture = art.board(None, base, lesson, m.start)
                self.assertEqual(picture.size, (1920, 1080))
            for image in [art.cover(None), art.cover(None, True), art.compare(files, lesson, 0),
                          art.compare(files, lesson, lesson.approach)]:
                self.assertEqual(image.size, (1920, 1080))

    def test_closeups_require_the_original_camera(self):
        with TemporaryDirectory() as temp, patch('yard_duel.timeline', return_value=(515, 446, None)):
            for angle in ('Ringside', 'Contact'):
                folder = Path(temp)
                (folder/'result.txt').write_text(f'camera={angle}\n', encoding='utf-8')
                with self.assertRaisesRegex(ValueError, 'player camera'):
                    read_take(folder)

    def test_reject_without_overwriting(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            prior = folder/'previous.mp4'
            prior.write_bytes(b'keep')
            (folder/'stamps.tsv').write_text('TestAI\t120\t210\n')
            with self.assertRaisesRegex(ValueError, 'Expected Duel'):
                review.review(folder, prior)
            self.assertEqual(prior.read_bytes(), b'keep')
            self.assertFalse(prior.with_suffix('.json').exists())


if __name__ == '__main__':
    unittest.main()
