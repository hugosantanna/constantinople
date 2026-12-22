"""Prepare this checkout's playable sword, without overwriting an existing import."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
DISTRICT = HERE.parents[1]
MASTER = DISTRICT / 'Art/Original/Studies/Longsword/Rosette.blend'
KIT = DISTRICT / 'Checks/RosetteUE'
ARMS = DISTRICT / 'Content/Arms/Rosette'


def verify_sources(delivery, master):
    manifest = delivery / 'Rosette.json'
    data = json.loads(manifest.read_bytes())
    if data['source_sha256'] != hashlib.sha256(master.read_bytes()).hexdigest():
        raise ValueError('Rosette.blend changed. Preserve the old kit and export the current master.')
    record = data['variants']['Regia']
    expected = {'Grip_R': [0, 0, 0], 'Grip_L': [0, 0, -25.5], 'Tip': [0, 0, 105.2]}
    if data['units'] != 'centimetres' or any(record['sockets'][k] != v for k, v in expected.items()):
        raise ValueError('Regia grip or tip disagrees with YardPose and YardForge')
    if len(record['lods']) != 3 or set(data['textures']) != {'BaseColor', 'NormalDX', 'ORM'}:
        raise ValueError('Expected three detail levels and the three Rosette texture maps')
    return data


def verify_assets(data, arms):
    # Compare the importer metadata, including the two independently authored
    # lower LODs. The material also carries the packed Blender source digest.
    expected = {'M_Rosette': [data['source_sha256']],
                'SM_Rosette_Regia': [lod['sha256'] for lod in data['variants']['Regia']['lods']]}
    expected.update({'T_Rosette_' + key: [digest] for key, digest in data['textures'].items()})
    for name, tags in expected.items():
        path = arms / (name + '.uasset')
        if not path.is_file():
            raise ValueError('Incomplete Rosette import. Missing ' + str(path))
        asset = path.read_bytes()
        if any(len(tag) != 64 or tag.encode('ascii') not in asset for tag in tags):
            raise ValueError('Stale Rosette import. Check ' + str(path))


def blender():
    if os.getenv('BLENDER'):
        return os.environ['BLENDER']
    if shutil.which('blender'):
        return 'blender'
    for base, relative in [('ProgramFiles', 'Blender Foundation/Blender 5.3/blender.exe'),
                           ('LOCALAPPDATA', 'Programs/Blender/blender-5.3.1-windows-x64/blender.exe')]:
        if os.getenv(base) and (path := Path(os.environ[base]) / relative).is_file():
            return str(path)
    raise FileNotFoundError('Set BLENDER to the Blender 5.3 executable for the first Rosette export.')


def install(engine, delivery):
    editor = engine / 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
    env = {k: v for k, v in os.environ.items() if not k.startswith('REGIA_ROSETTE_')}
    env['REGIA_ROSETTE_DIR'] = str(delivery)
    log = KIT / 'Install.log'
    command = [editor, DISTRICT / 'Regia.uproject', '-ExecutePythonScript=' + str(HERE / 'unreal_import.py'),
               '-unattended', '-nullrhi', '-NoSound', '-NoP4', '-NoSplash', '-NoLiveCoding', '-NoZenAutoLaunch',
               '-DDC=(InstalledEnginePak,Local)', '-LocalDataCachePath=' + str(DISTRICT / 'DerivedDataCache'),
               '-NoAssetRegistryCache', '-stdout', '-FullStdOutLogOutput', '-corelimit=3',
               '-DisablePlugins=AndroidFileServer,ModelContextProtocol',
               # A prop import needs no district level. Keep the full city out
               # of memory and leave the developer's startup map unchanged.
               '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry,'
               '[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=0,'
               '[ConsoleVariables]:Interchange.FeatureFlags.Import.PNG=0']
    with log.open('wb') as stream:
        status = subprocess.run(command, cwd=DISTRICT, env=env, stdout=stream, stderr=subprocess.STDOUT)
    if status.returncode or b'ROSETTE SUCCESS' not in log.read_bytes():
        raise RuntimeError('Rosette import failed. See ' + str(log))


def prepare(engine):
    delivery = KIT / 'Delivery'
    installed = ARMS.exists() and any(ARMS.iterdir())
    if not (delivery / 'Rosette.json').is_file():
        if not engine or KIT.exists() or installed:
            raise FileNotFoundError('Missing Checks/RosetteUE/Delivery/Rosette.json. Restore the matching '
                                    'kit or export in an empty workspace. Existing files were left intact.')
        subprocess.run([sys.executable, '-B', '-X', 'utf8', HERE / 'build.py', KIT,
                        '--blender', blender()], cwd=DISTRICT, check=True)
    data = verify_sources(delivery, MASTER)
    if not installed and engine:
        install(engine, delivery)
    verify_assets(data, ARMS)
    print('PASS Rosette Regia master, grip, point, three LODs, material and texture source tags')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine', type=Path, help='Build missing files with this Unreal installation')
    args = parser.parse_args()
    prepare(args.engine.resolve() if args.engine else None)
