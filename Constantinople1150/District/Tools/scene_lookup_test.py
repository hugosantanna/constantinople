"""Run with python -B -X utf8 scene_lookup_test.py.

The synthetic cases need no bake. Set REGIA_SCENE_TEST_WORLD to exercise
an existing world.json from another worktree without writing to either tree.
"""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

import scene_lookup as cli


def fixture():
    def row(name, x, limit=12, static=True, tag=''):
        return [name, x, 2, 3, 90, -2, 3, 1, limit, static, tag]

    keys = ['MockArch', 'Propontis', 'KastellionPair', 'MockCup', 'NoPlacement']
    meshes = {name: dict(materials=['Panel_Amber'], bbox=[[1, -1, 0], [3, 1, 1]]) for name in keys}
    actors = [row('MockArch', 1), row('MockArch', 3, 25), row('MockArch', 5, tag='Wick'),
              row('MockArch', 6, static=False), row('MockArch', 10), row('MockArch', 13, 25),
              row('MockArch', 14, 78), row('Propontis', 17, tag='Replaced'),
              row('KastellionPair', 20), row('KastellionPair', 25)]
    return dict(meshes=meshes, actors=actors, start=[2, 3, 4], aim=[0, 23],
                lights=[[3, 4, 5, 'Vesper', 100, 200, 3000]], people=[{}], population=4,
                wares=dict(types={'Cup': dict(mesh='MockCup')},
                           places=[dict(id='Quay_3', kind='Cup', at=[8, 9, 5], yaw=3)]))


def query(scene, *argv):
    return cli.lookup(scene, cli.arguments(argv))


class LookupTest(unittest.TestCase):
    def setUp(self):
        self.scene = fixture()
        # Avoid scanning the whole source tree in fixture-only unit tests.
        fake = patch.object(cli, 'recipe_hints', lambda names, tools: {k: [] for k in names})
        fake.start()
        self.addCleanup(fake.stop)

    def find(self, *argv):
        return query(self.scene, *argv)

    def test_rows_are_separated_by_cull_and_keep_placement_order(self):
        data = self.find('--actor', 'MockArch x 2', '--instance', '1')
        self.assertEqual((data['generated_actors'], data['matched']), (2, 2))
        self.assertIn('Ambiguous', data['warnings'][0])
        self.assertEqual([(r['row'], r['group_first_row'], r['instance'], r['cull_m'])
                          for r in data['results']], [(4, 0, 1, 12), (5, 1, 1, 25)])
        self.assertEqual(self.find('--actor', 'MockArch × 2', '--row', '0')['matched'], 1)
        self.assertEqual(self.find('--actor', 'MockArch × 2', '--instance', '2')['matched'], 0)

    def test_singles_and_installer_tag_overrides(self):
        hits = self.find('--actor', 'mockarch')['results']
        self.assertEqual([r['row'] for r in hits], [2, 3, 6])
        self.assertEqual(hits[0]['tags'], ['Regia', 'ChurchGlass', 'Wick'])
        self.assertEqual(hits[0]['cull_m'], 112)
        self.assertTrue(hits[1]['movable'])
        self.assertFalse(hits[2]['movable'])
        self.assertEqual(self.find('--tag', 'straitwater')['results'][0]['row'], 7)
        self.assertFalse(self.find('--tag', 'Replaced')['matched'])
        chain = self.find('--tag', 'ChainPairs')
        self.assertEqual(chain['generated_actors'], 1)
        self.assertEqual(chain['results'][1]['tags'], ['Regia', 'ChainPairs'])

    def test_bounds_respect_yaw_negative_scale_and_source_units(self):
        # At yaw 90 the reflected local +X becomes -Y. The pivot at (1,2,3)
        # produces world bounds [-2,4] x [-4,0] x [3,4].
        filters = ['--row', '0', '--radius-m', '0.751']
        m = self.find(*filters, '--near-m', '1', '-4.75', '3.5')
        cm = self.find(*filters, '--near-cm', '100', '-475', '350')
        self.assertEqual(m, cm)
        self.assertEqual(cm['results'][0]['distance_m'], .75)
        self.assertEqual(cm['results'][0]['bounds_centre_m'], [1., -2., 3.5])
        self.assertEqual(self.find(*filters, '--near-m', '1', '-4.75', '5')['matched'], 0)
        self.assertEqual(self.find(*filters, '--near-m', '1', '-4.75')['matched'], 1)
        del self.scene['meshes']['MockArch']['bbox']
        result = self.find('--near-cm', '100', '200', '300', '--row', '0')
        self.assertEqual(result['results'][0]['distance_to'], 'origin')

    def test_asset_paths_and_unplaced_meshes(self):
        key = "/Script/Engine.StaticMesh'/Game/Architecture/MockArch.MockArch'"
        data = self.find('--mesh', key, '--limit', '2')
        self.assertEqual((data['matched'], len(data['results']), data['truncated']), (7, 2, True))
        self.assertEqual(self.find('--mesh', 'NoPlacement')['results'][0]['kind'], 'catalogue')
        self.assertFalse(self.find('--mesh', 'NoPlacement', '--near-m', '0', '0')['matched'])
        self.assertFalse(self.find('--mesh', 'Mock')['matched'])

    def test_runtime_ensemble_wares_lights_and_start(self):
        self.assertEqual(self.find('--actor', 'Inhabitants')['results'][0]['population'], 4)
        self.assertFalse(self.find('--actor', 'Inhabitants', '--near-m', '0', '0')['matched'])
        market = self.find('--actor', 'Market wares')['results'][0]
        self.assertEqual((market['ware'], market['mesh']), ('Quay_3', 'MockCup'))
        self.assertEqual(self.find('--tag', 'Vesper')['results'][0]['lumens'], 100)
        self.assertAlmostEqual(self.find('--actor', 'Arrival')['results'][0]['position_m'][2], 4.94)

    def test_selection_never_guesses_internal_ids(self):
        data = dict(project='Regia', revision=11, actors=[
            '/Game/OldCity/HagiaSophia.HagiaSophia:PersistentLevel.RegiaRow_1',
            '/Game/OldCity/HagiaSophia.HagiaSophia:PersistentLevel.StaticMeshActor_0'])
        with patch('sys.stdin', StringIO(json.dumps(data))):
            report = self.find('--selection', '-')
            self.assertFalse(report['matched'])
            self.assertIn('2 editor path', report['warnings'][0])
        data['actors'].append({'label': 'MockArch × 2'})
        with patch('sys.stdin', StringIO(json.dumps(data))):
            self.assertEqual(self.find('--selection', '-')['matched'], 4)

    def test_limits_and_invalid_inputs(self):
        for args in ([], ['--near-m', 'nan', '0'], ['--near-m', '0'], ['--near-cm', '0', '1', '--radius-m', '-1'],
                     ['--mesh', 'A', '--limit', '51'], ['--instance', '2'], ['--row', '-1']):
            with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
                cli.arguments(args)
        self.scene['actors'][0].pop()
        with self.assertRaisesRegex(ValueError, r'actors\[0\]'):
            self.find('--row', '0')

    def test_main_json_and_exit_codes(self):
        with patch.object(Path, 'read_bytes', return_value=json.dumps(self.scene).encode()):
            out = StringIO()
            with redirect_stdout(out):
                self.assertEqual(cli.main(['--row', '4', '--json']), 0)
            self.assertEqual(json.loads(out.getvalue())['results'][0]['instance'], 1)
            with redirect_stdout(StringIO()):
                self.assertEqual(cli.main(['--actor', 'Absent']), 1)
        with patch.object(Path, 'read_bytes', return_value=b'{'), redirect_stdout(StringIO()) as out:
            self.assertEqual(cli.main(['--actor', 'MockArch', '--json']), 2)
            self.assertIn('error', json.loads(out.getvalue()))


class ReferenceTest(unittest.TestCase):
    def test_source_leads_are_literal_and_never_executed(self):
        example = '''raise RuntimeError("a recipe must never be imported")
def harbour():
    parts = exposed_pair("MockPier")
    tables = [("Cup", "Clay")]
    place("Cup", (3, 4, 5))
    Piece("Computed" + suffix)
'''
        with patch.object(Path, 'glob', return_value=[Path('harbour.py')]), \
             patch.object(Path, 'read_text', return_value=example):
            hits = cli.recipe_hints({'MockPierCollision', 'Cup', 'Computed01'}, Path('Tools'))
        proxy = hits['MockPierCollision'][0]
        self.assertEqual((proxy['file'], proxy['function'], proxy['line']), ('Tools/harbour.py', 'harbour', 3))
        self.assertEqual([r['reference'] for r in hits['Cup']], ['table key', 'place'])
        self.assertEqual(hits['Computed01'], [])


WORLD = Path(os.environ.get('REGIA_SCENE_TEST_WORLD', cli.WORLD))


@unittest.skipUnless('REGIA_SCENE_TEST_WORLD' in os.environ or WORLD.is_file(), 'no baked scene available')
class BakeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scene = json.loads(WORLD.read_bytes())

    def test_installed_groups_and_chain(self):
        chain = [r for r in self.scene['actors'] if r[0] == 'KastellionPair']
        data = query(self.scene, '--tag', 'ChainPairs', '--limit', '3')
        self.assertEqual((data['generated_actors'], data['matched']), (1, len(chain)))
        self.assertTrue(data['truncated'])
        self.assertEqual(data['results'][1]['position_m'], chain[1][1:4])
        self.assertEqual(data['results'][2]['actor'], f'KastellionPair × {len(chain)}')
        self.assertEqual(data['results'][2]['instance'], 2)
        self.assertEqual(query(self.scene, '--tag', 'StraitWater')['results'][0]['mesh'], 'Propontis')

    def test_pier_query_uses_mesh_bounds_and_recipe(self):
        data = query(self.scene, '--near-m', '481', '-412', '-32', '--radius-m', '1', '--mesh', 'TimberPier')
        self.assertEqual(data['matched'], 1)
        self.assertEqual(data['results'][0]['distance_to'], 'bounds')
        self.assertIn(('Tools/wharf.py', 'wharf'), [(r['file'], r['function'])
                      for r in data['meshes']['TimberPier']['references']])


if __name__ == '__main__':
    unittest.main()
