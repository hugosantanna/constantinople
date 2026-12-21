"""Synthetic rendered receipts for dodge.py. All coordinates are centimetres."""
from pathlib import Path
import json
import tempfile
import unittest

import dodge
from test_motion import receipt


def rows(end=5, next_action='idle', phase_step=.2, hold=False, stationary=False):
    """Five visible frames. The boots rise at frame 3 while the root travels +Y."""
    trace = []
    for f in range(8):
        action = 'idle' if f == 0 else 'dodge' if f <= end else next_action
        if f == 1:
            trace.append('event 1 7 dodge recover 0 0 0')
        tick = f - int(hold and f >= 3)
        trace.append(f'vault {f} 1 {tick/30:.3f} sword {action} 10 80 100 0 2 0 0 0 0 -41')
        y = 0 if stationary else tick*20
        feet = f'0 {y} 0'
        shoulder, boot = (10, 80) if f == 3 else (110, 5)
        trace.append(f'motion {f} {feet} 0 {y} 120 20 {y} {shoulder+6} 0 {y} 50 '
                     f'12 {y} {shoulder} -12 {y} {shoulder+5} 15 {y} 70')
        if action == 'dodge':
            trace.append(f'stride {f} 4 {(tick-.5)*phase_step:.4f} {y} 0 {feet} '
                         f'7 {y} {boot+6} -7 {y} {boot+6} 7 {y} {boot} -7 {y} {boot}')
    return trace + ['PASS vault encounter', 'complete=1']


class Dodge(unittest.TestCase):
    def run_path(self, lines, **options):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        return receipt(Path(scratch.name), lines, **options)

    def segment(self, lines):
        item, = dodge.inspect(self.run_path(lines))['dodges']
        return item

    def test_translation_and_inversion(self):
        data = self.segment(rows())
        self.assertEqual(data['frames'], [1, 5])
        self.assertEqual(data['clock_s'], [.033, .167])
        self.assertEqual(data['event']['type'], 'recover')
        self.assertEqual(data['path'], {'net_xy_cm': 80, 'heading_deg': 90})
        self.assertEqual(data['heights']['tip']['min_cm'], 16)
        self.assertEqual(data['inverted_frames'], [3])
        self.assertEqual(data['exit'], 'near_expected_end')
        self.assertIsNone(data['entry'])
        peak = data['boot_peaks']['pose_cm']
        self.assertEqual((peak['world_cm'], peak['pose_cm'], peak['root_cm']), (77.62, 75, 20))

    def test_repeated_clock_and_early_change(self):
        item = self.segment(rows(hold=True))
        self.assertEqual(item['frozen_links'], 1)
        self.assertEqual(item['boot_peaks']['pose_cm']['clock_ms'], 0)
        self.assertEqual(item['exit'], 'early_change')

    def test_missing_stride_does_not_bridge_a_gap(self):
        data = self.segment([r for r in rows() if not r.startswith('stride 3 ')])
        self.assertEqual(data['coverage']['missing_stride'], [3])
        self.assertEqual(data['coverage']['boot_links'], 2)
        self.assertEqual(data['boot_peaks']['pose_cm']['pose_cm'], 0)
        self.assertEqual(data['exit'], 'unknown')

    def test_unknown_legs_and_stationary_heading(self):
        item = self.segment([r for r in rows() if not r.startswith('stride ')])
        self.assertIsNone(item['phase_bounds'])
        self.assertIsNone(item['boot_peaks']['pose_cm'])
        self.assertIsNone(item['heights']['toe_l'])
        self.assertIsNone(item['inverted_frames'])
        self.assertEqual(item['exit'], 'unknown')
        self.assertIsNone(self.segment(rows(stationary=True))['path']['heading_deg'])

    def test_no_paired_samples_is_unknown(self):
        data = self.segment([r for r in rows() if not r.startswith('motion ')])
        self.assertIsNone(data['heights']['tip'])
        self.assertIsNone(data['inverted_frames'])
        self.assertEqual(data['coverage']['paired'], 0)

    def test_interruption_and_end_of_recording(self):
        self.assertEqual(self.segment(rows(2, 'stagger'))['exit'], 'hurt_or_down')
        self.assertEqual(self.segment(rows(7, phase_step=.1))['exit'], 'end_of_recording')
        self.assertIsNone(self.segment(rows(1))['boot_peaks']['world_cm'])

    def test_dodge_without_visible_pose(self):
        data = dodge.read(self.run_path(rows(0)))
        self.assertEqual(data['dodges'], [])
        self.assertEqual(data['events_without_dodge_pose'], [1])

    def test_split_reset(self):
        lines = [r.replace('stride 5 4 0.9000', 'stride 5 4 0.1000') for r in rows()]
        a, b = dodge.read(self.run_path(lines))['dodges']
        self.assertEqual(a['exit'], 'new_dodge_or_phase_reset')
        self.assertEqual(b['frames'], [5, 5])
        self.assertIsNone(b['event'])

    def test_invalid_rows_and_mixed_origins(self):
        trace = rows()
        stride = next(r for r in trace if r.startswith('stride 2 '))
        for bad in [trace+[stride], trace+[trace[1]], trace+[stride.rsplit(' ', 1)[0]],
                    [r.replace('motion 2 0 40', 'motion 2 1 40') for r in trace],
                    [r.replace('motion 2 0 40', 'motion 2 nan 40') for r in trace]]:
            with self.assertRaises(ValueError):
                self.segment(bad)

    def test_verify_receipt_before_parsing(self):
        path = self.run_path(rows())
        run = json.loads(path.read_text())
        (path.parent / run['evidence']['result']).write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'Changed result'):
            dodge.read(path)

    def test_disabled_option_missing_from_prior_receipt(self):
        prior = self.run_path(rows())
        path = self.run_path(rows())
        run = json.loads(path.read_text())
        run['request']['vault_force'] = False
        path.write_text(json.dumps(run))
        self.assertEqual(dodge.inspect(path, prior)['before']['identity']['group'], 'Study')
        run['request']['vault_force'] = True
        path.write_text(json.dumps(run))
        with self.assertRaisesRegex(ValueError, 'Match shot'):
            dodge.inspect(path, prior)

    def test_logic_only_and_unmatched_controls(self):
        path = self.run_path(rows())
        self.assertEqual(dodge.inspect(path, path)['before']['identity']['group'], 'Study')
        with self.assertRaisesRegex(ValueError, 'Match shot'):
            dodge.inspect(path, self.run_path(rows(), weapon='axe'))
        run = json.loads(path.read_text())
        run['request']['logic_only'] = True
        path.write_text(json.dumps(run))
        with self.assertRaisesRegex(ValueError, 'rendered'):
            dodge.read(path)


if __name__ == '__main__':
    unittest.main()
