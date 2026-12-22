"""Build the Blender, Unreal and glTF deliverables into a NEW directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
MASTER = HERE.parents[1] / 'Art' / 'Original' / 'Studies' / 'Longsword' / 'Rosette.blend'
MAPS = ['BaseColor', 'NormalDX', 'ORM']


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def write_package(master, folder):
    textures = folder / 'Textures'
    # Derive the DirectX normal from the user's packed OpenGL map, including
    # hand-painted changes. Mirror the bitangent channel exactly once.
    with Image.open(textures / 'T_Rosette_NormalGL.png') as normal:
        if normal.mode != 'RGB' or normal.size != (4096, 4096):
            raise ValueError('Expected the packed 4K RGB normal map')
        red, green, blue = normal.split()
        directx = Image.merge('RGB', (red, ImageOps.invert(green), blue))
        directx.save(textures / 'T_Rosette_NormalDX.png', compress_level=4)
    manifest = folder / 'Rosette.json'
    record = json.loads(manifest.read_bytes())
    record['source_sha256'] = digest(master)
    record['textures'] = {key: digest(textures / ('T_Rosette_' + key + '.png')) for key in MAPS}
    manifest.write_bytes((json.dumps(record, indent=2)+'\n').encode())
    for name in ['unreal_import.py', 'Import.md']:
        shutil.copyfile(HERE / name, folder / name)
    files = [manifest, folder / 'unreal_import.py', folder / 'Import.md']
    files += [textures / ('T_Rosette_' + key + '.png') for key in MAPS]
    files += [folder / lod['file'] for sword in record['variants'].values() for lod in sword['lods']]
    return files


def package(folder, files):
    out = folder.parent / 'Rosette-Unreal.zip'
    with ZipFile(out, 'x', ZIP_DEFLATED, compresslevel=3) as archive:
        for source in files:
            archive.write(source, source.relative_to(folder).as_posix())
    with ZipFile(out, 'r') as archive:
        for source in files:
            if archive.read(source.relative_to(folder).as_posix()) != source.read_bytes():
                raise ValueError('Archive mismatch on ' + source.name)
    print('PASS', len(files), 'files verified inside', out, flush=True)


def main(args):
    out = args.out.resolve()
    blender = shutil.which(args.blender)
    if not blender:
        raise FileNotFoundError('Set --blender to the Blender 5.3 executable')
    master = args.master.resolve()
    if not args.rebuild and not master.is_file():
        raise FileNotFoundError(master)
    out.mkdir(parents=True, exist_ok=False)
    folder = out / 'Delivery'
    cmd = [blender, '-b', '--factory-startup', '--disable-autoexec', '-t', str(args.threads),
           '--python-exit-code', '1']
    def run(argv):
        subprocess.run(list(map(str, argv)), check=True, cwd=HERE)
    python = [sys.executable, '-B', '-X', 'utf8']
    run([*python, 'check_shape.py'])
    if args.rebuild:
        master = out / 'Rosette.blend'
        run([*python, 'surface.py', out / 'Textures'])
        run([*cmd, '-P', 'studio.py', '--', out])
    options = ['--probe'] if args.probe else []
    if args.viewer:
        options.append('--viewer')
    start = digest(master)
    run([*cmd, master, '-P', 'export.py', '--', folder, *options])
    files = write_package(master, folder)
    dx = Path('Textures', 'T_Rosette_NormalDX.png')
    if args.rebuild and digest(out / dx) != digest(folder / dx):
        raise ValueError('Exported and procedural normal maps disagree')
    run([*cmd, '-P', 'check_delivery.py', '--', folder])
    if digest(master) != start:
        raise RuntimeError('The source changed during export')
    package(folder, files)
    device = ['--optix'] if args.optix else []
    if args.stills:
        for scene in ('Regia', 'Reference'):
            run([*cmd, master, '-P', 'render.py', '--', '--scene', scene, '--out', out / 'Stills',
                 '--width', args.width, '--samples', args.samples, *device])
        run([*cmd, master, '-P', 'render.py', '--', '--scene', 'Reference', '--out', out / 'Stills',
             '--match', '--samples', args.samples, *device])
    if args.viewer:
        from orbit import write
        if not args.stills:
            run([*cmd, master, '-P', 'render.py', '--', '--scene', 'Reference', '--out', out / 'Orbit',
                 '--width', 1134, '--samples', 23, '--frames', 1, *device])
        write(out, out / ('Stills' if args.stills else 'Orbit') / 'Reference-1-Frompommel.png')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--master', type=Path, default=MASTER, help='Export an edited master')
    group.add_argument('--rebuild', action='store_true', help='Regenerate the model and all surface maps')
    parser.add_argument('--blender', default=os.getenv('BLENDER', 'blender'))
    parser.add_argument('--threads', type=int, default=4)
    parser.add_argument('--probe', action='store_true', help='Add an axis test outside the delivery')
    parser.add_argument('--stills', action='store_true', help='Render both scenes and five concept comparisons')
    parser.add_argument('--viewer', action='store_true', help='Build an offline 3D viewer for both grips')
    parser.add_argument('--width', type=int, default=2048)
    parser.add_argument('--samples', type=int, default=64)
    parser.add_argument('--optix', action='store_true')
    main(parser.parse_args())
