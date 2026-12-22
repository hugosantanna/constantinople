"""Package only the verified UE 5.9 editor assets with their reimport sources."""
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

DISTRICT = Path(__file__).resolve().parents[2]
KIT = DISTRICT / 'Checks' / 'RosetteUE'
ARMS = DISTRICT / 'Content' / 'Arms' / 'Rosette'
README = """# Rosette longsword · Unreal Engine 5.9

Extract to an empty staging directory first. For a UE 5.9 project that does
not already contain these folders, close its editor and copy the two folders
below into the matching locations beside the .uproject. Preserve their names.

* Content/Arms/Rosette contains the six native editor assets.
* Checks/RosetteUE/Delivery contains the original mesh and texture sources.

Open Content → Arms → Rosette → SM_Rosette_Regia for the two-handed variant.
SM_Rosette_Reference has the shorter grip shown in the concept views.
Double-click a mesh to inspect the three detail levels and five sockets.
The two meshes share M_Rosette and three 4K textures.

The material and sockets are already assigned. The Python importer under
Checks is included for a clean rebuild or for verification. Leave existing
assets intact when working in a project where Rosette is already installed.
See Checks/RosetteUE/Delivery/Import.md for manual setup and verification.
Regia's longsword equipment code selects SM_Rosette_Regia on builds with
the gameplay integration. This development kit contains the art and
reimport sources only. Build the game separately to play with the sword.
"""


def pack():
    destination = KIT / 'Rosette-UE5.9.zip'
    with ZipFile(KIT / 'Rosette-Unreal.zip') as source:
        manifest = json.loads(source.read('Rosette.json'))
        expected = {'M_Rosette': [manifest['source_sha256']]}
        expected.update({'T_Rosette_'+k: [v] for k, v in manifest['textures'].items()})
        for variant, record in manifest['variants'].items():
            expected['SM_Rosette_'+variant] = [lod['sha256'] for lod in record['lods']]
        assets = {}
        for name, tags in expected.items():
            file = ARMS / (name + '.uasset')
            data = file.read_bytes()
            if any(t.encode() not in data for t in tags):
                raise ValueError('Wrong source revision in ' + name)
            if any(path.encode() in data for path in (str(DISTRICT), DISTRICT.as_posix(),
                                                     str(Path.home()), Path.home().as_posix())):
                raise ValueError('Local path found in ' + name)
            assets[file.relative_to(DISTRICT).as_posix()] = data
        for key in source.namelist():
            file = KIT / 'Delivery' / key
            if not file.resolve().is_relative_to((KIT / 'Delivery').resolve()):
                raise ValueError(key)
            data = source.read(key)
            if file.read_bytes() != data:
                raise ValueError('Rebuild the portable package before packaging ' + key)
            assets[file.relative_to(DISTRICT).as_posix()] = data
    assets['Rosette.md'] = README.encode('utf8')
    with ZipFile(destination, 'x', ZIP_DEFLATED, compresslevel=3) as package:
        for name, data in assets.items():
            package.writestr(name, data)
    with ZipFile(destination) as package:
        for name, data in assets.items():
            if hashlib.sha256(package.read(name)).digest() != hashlib.sha256(data).digest():
                raise ValueError('Archive mismatch on ' + name)
    print('PASS', len(assets), 'files verified inside', destination)


if __name__ == '__main__':
    pack()
