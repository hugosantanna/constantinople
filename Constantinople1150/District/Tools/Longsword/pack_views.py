"""Pair the original references with matching Blender and Unreal studio views."""
import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
CONCEPT = HERE.parents[1] / 'Art' / 'Original' / 'Studies' / 'Longsword'
FRAMES = ['From pommel', 'Hilt', 'Rosette', 'Front', 'Edge', 'From point', 'Shoulders']
COMPARE = ['Hilt', 'Front', 'FromPommel', 'FromPoint', 'Edge']


def catalogue():
    master, engine = [], []
    for variant in ('Reference', 'Regia'):
        master.append([(label, f'Blender/{variant}-{i}-{label.replace(" ", "")}.png')
                       for i, label in enumerate(FRAMES, 1)])
        views = ['Full', 'Hilt'] + (['Rosette'] if variant == 'Reference' else ['FromPommel', 'FromPoint'])
        engine.append([(shot.replace('From', 'From '), f'Unreal/{variant}-{shot}.png') for shot in views])
    pair = [('Both lengths', 'Unreal/Regia-Comparison.png')]
    details = [(f'LOD 0 and {i}', f'Unreal/Reference-LOD{i}.png') for i in (1, 2)]
    comparisons = [(name.replace('From', 'From '), f'Blender/Compare-{name}.png') for name in COMPARE]
    return [master, engine, [pair], [details], [comparisons]]


def pack(kit, stills, unreal):
    target = kit / 'Rosette-Views.zip'
    sections = catalogue()
    sources = {'Rosette-3D.html': kit / 'Rosette-3D.html', 'Concept/Review.html': CONCEPT / 'Review.html'}
    for view in COMPARE:
        sources['Concept/' + view + '.png'] = CONCEPT / (view + '.png')
    for section in sections:
        for series in section:
            for label, path in series:
                group, filename = path.split('/')
                source = (stills if group == 'Blender' else unreal) / filename
                with Image.open(source) as frame:
                    if filename.startswith('Compare-'):
                        with Image.open(CONCEPT / filename.removeprefix('Compare-')) as original:
                            correct = frame.size == original.size
                    else:
                        correct = abs(frame.width / frame.height - 1.5) <= .005
                    if frame.format != 'PNG' or not correct:
                        raise ValueError(source)
                    if frame.info.get('File'):
                        raise ValueError('Use render.py to omit local paths from ' + str(source))
                    frame.verify()
                sources[path] = source
    if len(sources) != 36 or not all(p.is_file() for p in sources.values()):
        raise ValueError('Expected the 3D viewer, the five original references, their gallery and 29 renders')
    index = (HERE / 'views.html.in').read_text('utf-8').replace(
        '__PLATES__', json.dumps(sections, ensure_ascii=False)).encode('utf-8')
    with ZipFile(target, 'x', ZIP_DEFLATED, compresslevel=2) as gallery:
        gallery.writestr('Gallery.html', index)
        for name, path in sources.items():
            gallery.write(path, name)
    with ZipFile(target) as gallery:
        if gallery.read('Gallery.html') != index:
            raise ValueError('Gallery mismatch')
        for name, path in sources.items():
            if gallery.read(name) != path.read_bytes():
                raise ValueError(name)
    print('PASS', len(sources) + 1, 'files verified inside', target)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kit', type=Path)
    parser.add_argument('--stills', type=Path)
    parser.add_argument('--unreal', type=Path)
    args = parser.parse_args()
    pack(args.kit, args.stills or args.kit / 'Stills', args.unreal or args.kit / 'Unreal')
