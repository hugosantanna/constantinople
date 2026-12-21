"""Optional pixel, pairing and provenance tests. Uses only a synthetic eight-frame take."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

try:
    from PIL import Image, ImageDraw
except ModuleNotFoundError:
    raise unittest.SkipTest('Motion strips need Pillow')

import contact
import motion_strip as strip
from test_motion import fixture


def take(root, angle=180, *, actor=2, omit=(), marked=True, weapon='sword', body=True, exit_early=False):
    rel = contact.RECEIPT.format('Practice', 'VaultPack')
    txt = root / rel
    txt.parent.mkdir(parents=True)
    rows = []
    for line in fixture(angle=angle, actor=actor, body=body):
        if exit_early and line.startswith(('blade 6 ', 'stride 6 ')):
            continue
        if line.startswith('vault '):
            fields = line.split()
            frame = int(fields[1])
            if exit_early and frame == 6:
                fields[5] = 'idle'
            if frame == 2:
                rows.extend(('event 2 1 swing cut 0 0 1', 'event 2 2 crit cut 0 1 17'))
                if marked:
                    rows.append('mark 2 2 crit 1 17 0 248 128 240 100 20 12 1')
            if frame >= 2:
                fields[9] = '17'
            line = ' '.join(fields)
        rows.append(line)
    txt.write_text('\n'.join(rows), encoding='utf-8')
    hashes = {}
    for f in range(8):
        if f in omit:
            continue
        im = Image.new('RGBA', (400, 300), (f*30, angle, 55, 180))
        draw = ImageDraw.Draw(im)
        draw.line((f, 0, 400-f, 299), fill='lime', width=3)
        draw.ellipse((128, 99, 138, 109), fill='yellow')
        path = txt.with_name(f'VaultPack_{f:05d}.png')
        im.save(path)
        hashes[str(f)] = sha256(path.read_bytes()).hexdigest()
    run = dict(schema=1, status='passed', exit_code=0, group='Practice', shot='VaultPack',
               language='en', target='packaged', renderer='offscreen',
               request=dict(fps=30, frames=8, width=400, height=300, vault_weapon=weapon,
                            step=1, samples='_'.join(hashes)),
               build=dict(stamp='verified', git_commit='a'*40, shipping_sha256='b'*64),
               evidence=dict(result=rel, result_sha256=sha256(txt.read_bytes()).hexdigest(),
                             image_sha256=hashes))
    path = root / 'run.json'
    path.write_text(json.dumps(run), encoding='utf-8')
    return strip.Take(path)


class Strip(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.base = take(self.root / 'base')

    def test_all_crops_identical_to_source_pixels(self):
        other = take(self.root / 'other', 40)
        pic, data = strip.build(self.base, other)
        self.assertEqual([x['kind'] for x in data['rows']], ['turn', 'release', 'impact'])
        turn = data['rows'][0]
        self.assertEqual([t['frame'] for t in turn['before']], [3, 4, 5])
        self.assertEqual(turn['before'][1]['step']['shoulders_deg'], 180)
        self.assertAlmostEqual(turn['after'][1]['step']['shoulders_deg'], 40, delta=.02)
        impact = data['rows'][2]
        self.assertEqual(impact['before'][1]['hits'][0]['amount'], 17)
        self.assertGreater(impact['crop'][0], 60)  # mark anchor biased right
        for item in data['rows']:
            for side, source in (('before', self.base), ('after', other)):
                for sample in item[side]:
                    self.assertTrue(sample['verified'])
                    x, y = sample['at']
                    with Image.open(source.folder / f"VaultPack_{sample['frame']:05d}.png") as src:
                        tile = src.crop(item['crop']).convert('RGB')
                    self.assertEqual(tile.tobytes(), pic.crop((x, y, x+tile.width, y+tile.height)).tobytes())

    def test_absent_labels_and_legacy_pose(self):
        old = take(self.root / 'old', marked=False, body=False)
        _, data = strip.build(old, old, frame=4)
        self.assertIn('Identical', data['notes'][0])
        self.assertEqual(data['rows'][0]['crop'], (60, 50, 340, 250))
        self.assertNotIn('shoulders_deg', data['rows'][0]['before'][1]['step'])

    def test_exit_and_timing(self):
        short = take(self.root / 'short', exit_early=True)
        _, data = strip.build(short, short, frame=6)
        self.assertEqual(data['rows'][0]['before'][0]['seconds'], round(5/30, 4))
        self.assertEqual(data['rows'][0]['before'][1]['step']['phase'], 'exit')
        self.assertEqual(data['rows'][0]['stroke'], 2)

    def test_incomplete_after_does_not_substitute_a_neighbour(self):
        sparse = take(self.root / 'sparse', omit=(3,))
        with self.assertRaisesRegex(ValueError, 'No matched'):
            strip.choose(self.base, sparse, frame=4)
        windows, notes = strip.choose(self.base, sparse)
        self.assertTrue(notes)
        self.assertFalse(any(row[0] == 'turn' for row in windows))
        self.assertTrue(all(3 not in range(g-1, g+2) for _, _, g in windows))

    def test_changed_shot_order_or_controls(self):
        with self.assertRaisesRegex(ValueError, 'No matched'):
            strip.choose(self.base, take(self.root / 'changed', actor=3), frame=4)
        with self.assertRaisesRegex(ValueError, 'switches'):
            strip.choose(self.base, take(self.root / 'weapon', weapon='axe'))

    def test_tampered_pixels(self):
        with (self.base.folder / 'VaultPack_00004.png').open('ab') as dst:
            dst.write(b'changed')
        with self.assertRaisesRegex(ValueError, 'Changed image'):
            strip.build(self.base, self.base, frame=4)


if __name__ == '__main__':
    unittest.main()
