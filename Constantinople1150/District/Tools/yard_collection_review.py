"""Check a native Collection capture and optionally make front and reverse proof sheets."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

STEP_PER_ITEM = 24
HERE = Path(__file__).resolve().parent


def district_root() -> Path:
    for base in HERE.parents:
        for candidate in (base, base/'Constantinople1150'/'District'):
            if (candidate/'Regia.uproject').is_file():
                return candidate
    raise ValueError('Set --district to the folder containing Regia.uproject.')


def catalogue(root: Path) -> list[str]:
    path = root/'Source'/'Regia'
    mesh = (path/'YardCollection.cpp').read_text(encoding='utf-8')
    kit = (path/'YardKit.cpp').read_text(encoding='utf-8')
    block = re.search(r'\bCatalogue\s*=\s*\{([^}]+)\}', mesh)
    if not block:
        raise ValueError('Could not read the collection item order.')
    ids = re.findall(r'"([a-z0-9_]+)"', block.group(1))
    gear = re.findall(r'\b(?:Armor|Weapon)\("([a-z0-9_]+)"', kit)
    if not ids or not gear or len(ids) != len(set(ids)) or gear != ids[:len(gear)]:
        raise ValueError('Collection and equipment lists disagree.')
    return ids


def capture_record(report: str, ids: list[str]) -> list[dict]:
    lines = report.splitlines()
    if ('complete=1' not in lines or lines.count(f'PASS turntable {len(ids)}') != 1
            or any(s.startswith('FAILED') for s in lines)):
        raise ValueError('An incomplete or failed turntable cannot be used for a comparison.')
    rows = [s for s in lines if s.startswith('piece ')]
    if len(rows) != len(ids):
        raise ValueError(f'Expected {len(ids)} pieces. Found {len(rows)}.')
    metadata = []
    number = r'([-+\d.eE]+)'
    pattern = re.compile(r'piece (\d+) (\w+) triangles=(\d+) extent=X=' + number +
                         r' Y=' + number + r' Z=' + number)
    for i, (line, name) in enumerate(zip(rows, ids)):
        row = pattern.fullmatch(line)
        if not row or int(row[1]) != i or row[2].lower() != name:
            raise ValueError(f'Unexpected item {i}. Expected {name} in {line!r}.')
        size = np.array([float(row[k]) for k in (4, 5, 6)]) * 2.
        if not (0 < int(row[3]) < 10**7 and np.isfinite(size).all()
                and np.all(size > 0) and 2 < size.max() < 1000):
            raise ValueError(f'Invalid mesh for {name}.')
        metadata.append(dict(name=name, triangles=int(row[3]), dimensions_cm=size.round(3).tolist()))
    return metadata


def launcher_flags(raw: bytes, group: str, total: int) -> tuple[int, tuple[int, int]]:
    # Windows PowerShell and pwsh can use different file encodings. An
    # unrelated launch path may contain machine-specific legacy characters.
    encoding = 'utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
    flags = raw.decode(encoding, errors='replace').splitlines()

    def arg(name):
        values = [line.partition('=')[2] for line in flags if line.partition('=')[0].lower() == '-'+name.lower()]
        if len(values) != 1:
            raise ValueError(f'Expected a single {name} in the launch flags.')
        return values[0]

    if (arg('YardGroup') != group or arg('YardFilm') != 'Collection'
            or int(arg('YardFrames')) != total or int(arg('fps')) != 30
            or [s.lower() for s in flags].count('-usefixedtimestep') != 1):
        raise ValueError('Capture arguments do not match this catalogue.')
    step = int(arg('YardStep'))
    if step <= 0 or STEP_PER_ITEM % step:
        raise ValueError('Choose a step dividing 24. A step of 12 includes both faces.')
    size = (int(arg('ResX')), int(arg('ResY')))
    if min(size) < 1:
        raise ValueError('Both capture dimensions must be positive.')
    return step, size


def load_take(root: Path, group: str) -> tuple[Path, list[str], list[dict], int, tuple[int, int]]:
    if not re.fullmatch('[A-Za-z0-9_-]+', group):
        raise ValueError('Invalid capture group.')
    folder = root/'Checks'/'Yard'/group/'Collection'
    ids = catalogue(root)
    total = STEP_PER_ITEM * len(ids)
    step, size = launcher_flags((folder/'arguments.txt').read_bytes(), group, total)
    relative = Path('Saved')/'DistrictReview'/'Yard'/group/'Collection'
    take = folder/relative if (folder/relative).is_dir() else root/relative
    stamps = (take/'stamps.tsv').read_text(encoding='utf-8-sig').strip()
    if stamps.split() != ['Collection', '120', str(total)]:
        raise ValueError('Unexpected shot, warm-up or frame count.')
    meta = capture_record((take/'result.txt').read_text(encoding='utf-8-sig'), ids)
    expected = {f'Collection_{i:05d}.png' for i in range(0, total, step)}
    existing = {f.name for f in take.glob('Collection_*.png')}
    if existing != expected:
        raise ValueError(f'{len(expected-existing)} missing and {len(existing-expected)} extra frames.')
    return take, ids, meta, step, size


def portrait(path: Path, size: tuple[int, int]) -> tuple[Image.Image, int]:
    with Image.open(path) as src:
        if src.format != 'PNG' or src.size != size:
            raise ValueError(f'Unexpected native image format or size in {path.name}.')
        w, h = src.size
        # Exclude the labels so a visible menu over a missing object fails.
        image = src.crop((round(.08*w), round(.13*h), round(.92*w), round(.87*h))).convert('RGB')
    image.thumbnail((768, 432), Image.Resampling.LANCZOS)
    pixels = np.asarray(image).astype(np.int16)
    edges = sum(int((np.abs(np.diff(pixels, axis=axis)).max(axis=-1) > 11).sum()) for axis in (0, 1))
    if int(pixels.max()) < 24 or edges < image.height * .23:
        raise ValueError(f'Little visible detail in {path.name}. Inspect the capture before sharing.')
    return image, edges


def proof_sheet(root: Path, images, meta: list[dict], subset, title: str, group: str, angle: str):
    fonts = root/'Art'/'Reference'/'Fonts'

    def font(face, pixels, weight):
        result = ImageFont.truetype(str(fonts/face/(face+'[wght].ttf')), pixels)
        result.set_variation_by_axes([weight])
        return result
    head = font('CormorantGaramond', 43, 550)
    body = font('SourceSans3', 20, 540)
    data = font('SourceSans3', 17, 450)
    count = len(subset)
    cols, stride, slab = 3, 602, 342
    width = cols*stride+40
    doc = Image.new('RGB', (width, ((count+cols-1)//cols)*slab+118), (8, 20, 24))
    draw = ImageDraw.Draw(doc)
    draw.text((32, 41), title, font=head, fill=(249, 237, 210), anchor='lm')
    draw.text((width-32, 41), f'REGIA    /    {group}    /    {angle}', font=body,
              fill=(193, 221, 224), anchor='rm')
    draw.line((32, 81, width-32, 81), fill=(163, 130, 71), width=1)
    for i, ix in enumerate(subset):
        entry = meta[ix]
        x = i%cols * stride + 30
        y = i//cols * slab + 100
        pic = images[ix].copy()
        pic.thumbnail((stride-18, slab-49), Image.Resampling.LANCZOS)
        doc.paste(pic, (x+(stride-18-pic.width)//2, y+(slab-49-pic.height)//2))
        draw.text((x+4, y+slab-26), f'{ix+1:02d}   {entry["name"]}', font=body,
                  fill=(246, 214, 154), anchor='lm')
        dims = ' × '.join(f'{v:.1f}' for v in entry['dimensions_cm'])
        draw.text((x+stride-24, y+slab-26), f'{dims} cm     /     {entry["triangles"]:,} triangles',
                  font=data, fill=(191, 207, 210), anchor='rm')
    return doc


def review(root: Path, group: str, output: Path | None = None) -> dict:
    take, ids, meta, step, size = load_take(root, group)
    reverse = (STEP_PER_ITEM//2) % step == 0
    pages = {'Front': []}
    if reverse:
        pages['Reverse'] = []
    for index, entry in enumerate(meta):
        for angle, collection in pages.items():
            frame = index*STEP_PER_ITEM + (0 if angle == 'Front' else STEP_PER_ITEM//2)
            name = f'Collection_{frame:05d}.png'
            image, edges = portrait(take/name, size)
            entry[angle.lower()] = {'name': name, 'edges': edges}
            if output is not None:
                collection.append(image)
    report = dict(group=group, size=list(size), step=step, clock=STEP_PER_ITEM*len(ids),
                  inspected=len(meta)*len(pages), items=meta)
    if output is not None:
        output.mkdir(parents=True, exist_ok=False)
        sectors = [('Arms', list(range(ids.index('hood')))), ('Wardrobe', list(range(ids.index('hood'), ids.index('sun')))),
                   ('Details', list(range(ids.index('sun'), len(ids))))]
        for angle, images in pages.items():
            for title, subset in sectors:
                proof_sheet(root, images, meta, subset, title, group, angle).save(output/f'{title}-{angle}.png')
        (output/'collection.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--group', required=True)
    args.add_argument('--district', type=Path)
    args.add_argument('--output', type=Path, help='Optional new directory for the proof sheets and JSON')
    opts = args.parse_args()
    try:
        record = review(opts.district or district_root(), opts.group, opts.output)
    except (OSError, ValueError) as exc:
        args.error(str(exc))
    print(f'{record["group"]}: {len(record["items"])} meshes and {record["inspected"]} portraits checked.')


if __name__ == '__main__':
    main()
