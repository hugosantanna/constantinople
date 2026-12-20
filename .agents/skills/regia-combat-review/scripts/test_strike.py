"""Synthetic Bell Vault lead events, including recovery, guard and multiple victims."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

import contact
import strike


def fixture(weapon='sword', guard=False):
    role, event = ('shield', 'guard') if guard else ('chest', 'crit')
    rows = ['participant 0 1 keeper', 'participant 0 2 hound']
    for f in range(5):
        if f == 1:
            rows.extend(['event 1 5 swing cut 0 0 1', f'event 1 6 {event} cut 0 1 10',
                         'event 1 7 hit cut 0 2 5', 'event 1 8 kill cut 0 2 5'])
        rows.append(f'vault {f} 1 {f/30:.3f} {weapon} Light 100 90 60 {15 if f else 0} 1 0 0 0 0 -54')
    for f in range(5):
        chest = '40 3 14' if f <= 1 else '40 0 10'
        rows.append(f'blade {f} {weapon} Light {f/30:.4f} .0333 .2 1 0 0 0 0 0 10 100 0 10 '
                    f'0 0 9 1 2 3 35 170 100 0 0 {chest} 100 0 170')
        if f:
            mark = '150 0 10' if guard else chest
            rows.append(f'edge {f} 6 1 {role} {mark} 40 0 10')
    return rows + ['PASS vault encounter', 'complete=1']


def measure(rows, serial=None):
    states, events = contact.timeline(rows, 5)
    return strike.measure(rows, states, events, serial)


class Strike(unittest.TestCase):
    def test_grip_on_shield_uses_wood_instead_of_axe_bit(self):
        for weapon, tip in [('axe', '67.2 19 10'), ('mace', '62.8 0 10')]:
            rows = []
            for row in fixture(weapon, guard=True):
                if row.startswith('blade '):
                    fields = row.split()
                    fields[14:17] = tip.split()
                    fields[20:23] = ('18 0 10' if fields[1] == '1' else '-2 3 14').split()
                    row = ' '.join(fields)
                if row.startswith('edge '):
                    f = row.split()[1]
                    rows.append(f'board {f} 6 1 0 0 10 30 0 10 0 30 10 0 0 40 0 30 10')
                rows.append(row)
            report = measure(rows, 6)
            first, second = report['track'][:2]
            self.assertEqual((first['grip_slide_cm'], first['grip_off_cm']), (18, 0))
            self.assertEqual((second['grip_slide_cm'], second['grip_off_cm']), (-2, 5))
            self.assertEqual(report['contacts'][0]['grip_slide_cm'], 18)
            self.assertNotIn('grip_slide_cm', measure(fixture(weapon, guard=True))['contacts'][0])
            with self.assertRaises(ValueError):
                measure([r.replace('0 0 40 0 30 10', '0 0 40 0 0 10') for r in rows])

    def test_broken_guard_needs_same_board_pulse_and_keeps_damage_kind(self):
        rows = []
        for row in fixture(guard=True):
            if row.startswith('edge '):
                f = row.split()[1]
                rows.append(f'board {f} 6 1 0 0 10 30 0 10 0 30 10 0 0 40 0 30 10')
            rows.append(row.replace('keeper', 'sentinel').replace(' guard ', ' crit ').replace(' shield ', ' breach '))
        for kind in ('crit', 'hit'):
            result = measure([r.replace(' crit ', f' {kind} ') for r in rows])
            lead, = result['contacts']
            self.assertEqual((lead['kind'], lead['target'], lead['samples']), (kind, 'breach', 4))
            self.assertEqual(result['groups'][0]['target'], 'breach')
        for old, new in [('board 1 6', 'board 1 5'), ('board 1 6 1', 'board 1 6 2'),
                         ('board 2 ', 'missing 2 '), ('board 2 ', 'board 1 '),
                         ('sentinel', 'keeper'), ('crit', 'guard'),
                         ('board 1 6 1 0', 'board 1 6 1 nan'),
                         ('edge 2 6 1 breach 150 0 10', 'edge 2 6 1 chest 40 0 10')]:
            with self.subTest(old=old, new=new), self.assertRaises(ValueError):
                measure([r.replace(old, new) for r in rows])

    def test_roles_and_weapons_stay_separate_in_a_mixed_take(self):
        lines = []
        for index, clip in enumerate((fixture(), fixture(guard=True), fixture('axe'))):
            for raw in clip:
                words = raw.split()
                tag = words[0]
                if tag in ('blade', 'edge', 'vault', 'event'):
                    words[1] = str(int(words[1]) + index*5)
                    if tag in ('event', 'edge'):
                        words[2] = str(int(words[2]) + index*10)
                    if tag == 'vault':
                        words[3] = f'{int(words[1])/30:.3f}'
                        words[9] = str(int(words[9]) + index*15)
                    lines.append(' '.join(words))
                elif index == 0 and tag == 'participant':
                    lines.append(raw)
        lines.extend(('PASS vault encounter', 'complete=1'))
        states, events = contact.timeline(lines, 15)
        report = strike.measure(lines, states, events, 16)
        self.assertEqual([(g['weapon'], g['target'], g['n']) for g in report['groups']],
                         [('axe', 'chest', 1), ('sword', 'chest', 1), ('sword', 'shield', 1)])
        self.assertEqual([c['frame'] for c in report['contacts']], [1, 6, 11])
        self.assertEqual(report['groups'][1]['peak_serial']['edge_mark_cm'], 6)
        self.assertEqual(report['contacts'][1]['creature'], 'keeper')
        report['identity'] = dict(group='test', shot='VaultPack', target='fixture', binary='a'*64)
        text = '\n'.join(strike.summary(report))
        self.assertIn('shield', text)
        self.assertNotIn('chest', text)

    def test_recoil_changes_mark_but_does_not_move_spark(self):
        data = measure(fixture(), 6)
        row, = data['contacts']
        self.assertEqual((row['frame'], row['serial'], row['foe'], row['target']), (1, 6, 1, 'chest'))
        self.assertEqual((row['edge_mark_cm'], row['flash_edge_cm'], row['flash_mark_cm']), (5, 0, 5))
        self.assertEqual((row['drift_cm'], row['samples'], row['gaps']), (0, 4, 0))
        self.assertEqual(data['track'][1]['flash_mark_cm'], 0)
        self.assertEqual(data['missing_contact_serials'], [])  # second victim has no lead spark

    def test_closed_segment_and_tip_only_weapons(self):
        sword, = measure(fixture(guard=True))['groups']
        self.assertEqual((sword['target'], sword['peak']['edge_mark_cm']), ('shield', 50))
        for weapon in ('axe', 'mace'):
            row, = measure(fixture(weapon))['contacts']
            self.assertEqual((row['edge'], row['edge_mark_cm'], row['flash_edge_cm']), ('tip', 60.21, 60))
        row, = measure(fixture('froststaff'))['contacts']
        self.assertEqual((row['edge'], row['edge_mark_cm']), ('segment', 5))

    def test_projection_exposes_shield_behind_hand_or_beyond_tip(self):
        for axis, gap in ((-38, 38), (40, 0), (150, 50)):
            rows = [r.replace('shield 150 ', f'shield {axis} ') for r in fixture(guard=True)]
            row, = measure(rows)['contacts']
            self.assertEqual((row['axis_cm'], row['length_cm'], row['edge_mark_cm']), (axis, 100, gap))

    def test_drift_from_original_flash_and_gap(self):
        lines = ['edge 4 6 1 chest 40 0 10 43 4 10' if r.startswith('edge 4 ') else r
                 for r in fixture() if not r.startswith('edge 3 ')]
        data = measure(lines)
        row, = data['contacts']
        self.assertEqual((row['drift_cm'], row['drift_frame'], row['gaps']), (5, 4, 1))
        self.assertEqual(data['groups'][0]['max_drift_cm'], 5)

    def test_missing_origin_is_not_reconstructed(self):
        lines = fixture()
        old = measure([r for r in lines if not r.startswith('edge ')])
        self.assertIn('unavailable', old)
        self.assertEqual((old['groups'], old['contacts'], old['missing_contact_serials']), ([], [], [6]))
        partial = measure([r for r in lines if not r.startswith('edge 1 ')])
        self.assertFalse(partial['contacts'][0]['at_contact'])
        self.assertFalse(partial['groups'])
        self.assertEqual(partial['missing_contact_serials'], [6])
        one = measure([r for r in lines if not r.startswith(('edge 2 ', 'edge 3 ', 'edge 4 '))])
        self.assertIsNone(one['contacts'][0]['drift_cm'])
        for k in (*strike.GAPS, 'drift_cm'):
            self.assertIsNone(partial['contacts'][0][k])
        with self.assertRaisesRegex(ValueError, 'No recorded'):
            measure(lines, 7)
        longbow = [line for line in fixture('longbow') if not line.startswith(('blade ', 'edge '))]
        self.assertIn('No outgoing', measure(longbow)['unavailable'])

    def test_wrong_serial_target_role_socket_order_or_kind(self):
        lines = fixture()
        edge = 'edge 1 6 1 chest 40 3 14 40 0 10'
        for bad in (edge.replace(' 6 ', ' 7 '), edge.replace(' 6 ', ' 8 '), edge.replace(' 6 ', ' 99 '),
                    edge.replace(' 6 1', ' 6 2'), edge.replace('chest', 'shield'), edge.replace('chest', 'hand'),
                    edge.replace(' 14 ', ' 15 '), edge.replace(' 14 ', ' nan '), edge[:-3],
                    edge.replace('edge 1', 'edge 0'), edge.replace('edge 1', 'edge 4')):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                measure([bad if row == edge else row for row in lines])
        for changes in [('event 1 5 swing', 'event 1 5 shot'), ('event 1 5 swing cut 0 0', 'event 1 5 swing cut 2 0'),
                        ('blade 4 sword Light 0.1333', 'blade 4 sword Light .0300'),
                        ('blade 3 sword Light 0.1000 .0333 .2 1', 'blade 3 sword Light 0.1000 .0333 .2 2')]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                measure([row.replace(*changes) for row in lines])
        with self.assertRaises(ValueError):
            measure([row for row in lines if not row.startswith('blade 1 ')])
        with self.assertRaises(ValueError):
            measure(lines + [edge])
        for bad in ('edge', 'blade'):
            with self.assertRaises(ValueError):
                measure(lines + [bad])
        with self.assertRaisesRegex(ValueError, 'clock'):
            measure([r.replace('vault 1 1 0.033', 'vault 1 1 nan') for r in lines])

    def test_receipt_hash_and_text(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'run.json'
            rel = contact.RECEIPT.format('Study', 'VaultPack')
            trace = path.parent / rel
            trace.parent.mkdir(parents=True)
            trace.write_text('\n'.join(fixture()), encoding='utf-8')
            run = dict(schema=1, status='passed', exit_code=0, group='Study', shot='VaultPack',
                       language='en', target='packaged', renderer='offscreen',
                       request=dict(fps=30, frames=5, width=1280, height=720),
                       build=dict(stamp='verified', git_commit='a'*40, shipping_sha256='b'*64),
                       evidence=dict(result=rel, result_sha256=sha256(trace.read_bytes()).hexdigest()))
            path.write_text(json.dumps(run), encoding='utf-8')
            self.assertIn('chest', '\n'.join(strike.summary(strike.inspect(path))))
            run['renderer'] = 'nullrhi'
            path.write_text(json.dumps(run), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'headless'):
                strike.inspect(path)
            trace.write_text('altered', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Changed result'):
                strike.inspect(path)


if __name__ == '__main__':
    unittest.main()
