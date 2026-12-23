"""Catch a partial kit or a mismatched import before starting an Unreal cook."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import prepare


class RosetteInputs(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name)
        self.master = root / 'Rosette.blend'
        self.master.write_bytes(b'packed study')
        self.kit = root / 'Kit'
        self.delivery = self.kit / 'Delivery'
        self.delivery.mkdir(parents=True)
        self.arms = root / 'Arms'
        self.arms.mkdir()
        self.paths = patch.multiple(prepare, MASTER=self.master, KIT=self.kit, ARMS=self.arms)
        self.paths.start()
        self.addCleanup(self.paths.stop)
        self.source = hashlib.sha256(self.master.read_bytes()).hexdigest()
        self.variant = dict(sockets=dict(Grip_R=[0, 0, 0], Grip_L=[0, 0, -25.5], Tip=[0, 0, 105.2]),
                            lods=[dict(sha256=c*64) for c in 'abc'])
        self.data = dict(units='centimetres', source_sha256=self.source, variants=dict(Regia=self.variant),
                         textures=dict(BaseColor='1'*64, NormalDX='2'*64, ORM='3'*64))
        self.write_manifest()
        self.asset('M_Rosette', self.source)
        self.mesh = self.asset('SM_Rosette_Regia', ' '.join(c*64 for c in 'abc'))
        for name, tag in self.data['textures'].items():
            self.asset('T_Rosette_' + name, tag)

    def asset(self, name, tag):
        file = self.arms / (name + '.uasset')
        file.write_bytes(b'metadata:' + tag.encode())
        return file

    def write_manifest(self):
        (self.delivery / 'Rosette.json').write_text(json.dumps(self.data), encoding='utf-8')

    def test_existing_kit_needs_no_blender_or_editor(self):
        with patch.object(prepare, 'install') as install, patch.object(prepare, 'blender') as blender:
            prepare.prepare(Path('unused'))
            install.assert_not_called()
            blender.assert_not_called()

    def test_reference_cannot_substitute_for_regia(self):
        self.variant['sockets']['Grip_L'][2] = -10.4
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, 'grip or tip'):
            prepare.prepare(None)

    def test_master_and_import_are_bound(self):
        self.master.write_bytes(b'newer packed study')
        with self.assertRaisesRegex(ValueError, 'changed'):
            prepare.prepare(None)

    def test_unrelated_low_detail_mesh_is_rejected(self):
        self.asset('SM_Rosette_Regia', ' '.join(c*64 for c in 'abd'))
        with self.assertRaisesRegex(ValueError, 'Stale'):
            prepare.prepare(None)

    def test_preserve_partial_import(self):
        self.mesh.rename(self.arms / 'SM_Rosette_Reference.uasset')
        with patch.object(prepare, 'install') as install, self.assertRaisesRegex(ValueError, 'Incomplete'):
            prepare.prepare(Path('unused'))
        install.assert_not_called()
        self.assertFalse(self.mesh.exists())


if __name__ == '__main__':
    unittest.main()
