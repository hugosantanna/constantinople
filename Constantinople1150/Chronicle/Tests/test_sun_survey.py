"""Check repeatability of saved sun surveys without a GPU or district cache."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Tools'))
from sun_survey import compare, save


class Survey(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.labels = ['a', 'b', 'b2', 'a2']
        for i, label in enumerate(self.labels):
            path = self.root / label / 'high'
            path.mkdir(parents=True)
            contact = label.startswith('b')
            setup = dict(source='same', manifest='prepared', size=[2, 1], gpu='test', panel='panel', contact=contact)
            shot = dict(stop='WalkFilm.Road', correction=dict(pitch=3), spread=1., cascades=[],
                        calls=60, triangles=50, timing=dict(samples=72, medianMs=[8, 15, 11, 10][i], p90Ms=20+i),
                        motion=dict(box=[0, 0, 2, 1], across=dict(rms=i), along=dict(rms=4)))
            samples = [dict(distanceM=.12, widthM=.024 if contact else .051),
                       dict(distanceM=.04, widthM=.028 if contact else None)]
            cases = [dict(turn=.5, slope=.6, packed=flag, samples=samples) for flag in (False, True)]
            save(path/'panel.json', dict(contact=contact, pitch=.002, cases=cases))
            image = Image.new('RGB', (2, 1))
            image.putpixel((0, 0), (6 if contact else 0, 0, i == 3))
            image.save(path/'Road-dawn.png')
            shot['imageDigest'] = sha256((path/'Road-dawn.png').read_bytes()).hexdigest()
            setup['panelDigest'] = sha256((path/'panel.json').read_bytes()).hexdigest()
            save(path/'dawn.json', dict(hour='dawn', setup=setup, weather='clear', shots=dict(Road=shot)))

    def test_pair_and_reversed_repeat(self):
        pair = compare(self.root, self.labels[:2], 'high', 'dawn')
        self.assertEqual(pair['meanMs'], [8, 15])
        self.assertEqual(pair['shots']['Road']['changedPixels'], 1)
        self.assertEqual(pair['shots']['Road']['meanRgbDelta'], 1.)
        self.assertEqual(pair['widthMm']['cutout']['0.12'], [51, 24])
        self.assertEqual(pair['widthMm']['solid']['0.04'], [None, 28])
        repeat = compare(self.root, self.labels, 'high', 'dawn')
        self.assertEqual(repeat['meanMs'], [9, 13])
        self.assertEqual(repeat['shots']['Road']['p90Ms'], [21.5, 21.5])
        self.assertEqual(repeat['shots']['Road']['acrossRms'], [1.5, 1.5])
        self.assertEqual(repeat['shots']['Road']['repeatChangedPixels'], [1, 0])

    def test_reject_mismatches(self):
        path = self.root/'b'/'high'/'dawn.json'
        original = path.read_bytes()
        for route, field, value in [(('setup',), 'manifest', 'different'), ((), 'weather', 'rain'),
                                    (('setup',), 'gpu', 'other'), (('shots', 'Road'), 'correction', {})]:
            data = json.loads(original)
            target = data
            for part in route:
                target = target[part]
            target[field] = value
            save(path, data)
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                compare(self.root, self.labels[:2], 'high', 'dawn')

    def test_reject_duplicate_or_unsafe_series_and_unpaired_mode(self):
        for labels in [['a', 'a'], ['a', '../b'], ['a', 'b', 'a2', 'b2']]:
            with self.subTest(labels=labels), self.assertRaises(ValueError):
                compare(self.root, labels, 'high', 'dawn')

    def test_reject_stale_files_after_incomplete_capture(self):
        path = self.root/'a'/'high'
        for name in ['Road-dawn.png', 'panel.json']:
            file = path/name
            original = file.read_bytes()
            file.write_bytes(original + b' ')
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'Stale'):
                compare(self.root, self.labels[:2], 'high', 'dawn')
            file.write_bytes(original)


if __name__ == '__main__':
    unittest.main()
