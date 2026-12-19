"""Compare matched native gear portraits and mark changed regions between two takes."""
from __future__ import annotations

from argparse import ArgumentParser
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from yard_collection_review import STEP_PER_ITEM, district_root, load_take, portrait

THRESHOLD = 12


def changes(before, after):
    """Measure disagreement in the common proof crop, excluding the game's labels."""
    if before.size != after.size or before.mode != 'RGB' or after.mode != 'RGB':
        raise ValueError('Compare two RGB portraits at the same resolution.')
    error = np.abs(np.array(before, dtype=np.int16)-np.array(after, dtype=np.int16))
    peak = error.max(axis=-1)
    pixels = peak > THRESHOLD
    fraction = float(pixels.mean())
    # Absolute differences are bright. Below the threshold, a monochrome
    # underlay preserves the position of unchanged parts for orientation.
    base = np.asarray(after.convert('L'))[..., None]*np.array([.23, .32, .35]) + [4., 12., 16.]
    gain = np.sqrt(np.maximum(0., (peak-THRESHOLD)/(255.-THRESHOLD)))[..., None]
    amber = [194., 86., 35.]+gain*np.array([61., 169., 144.])
    heat = Image.fromarray(np.where(pixels[..., None], amber, base).clip(0, 255).astype('uint8'))
    return dict(changed_fraction=round(fraction, 6), rgb_mean_error=round(float(error.mean()), 4)), heat


def sheet(root, groups, entries):
    advance, rows, stride = 576, len(entries), 325
    page = Image.new('RGB', (advance*3+56, rows*stride+102), (7, 19, 23))
    draw = ImageDraw.Draw(page)
    path = root/'Art/Reference/Fonts/SourceSans3/SourceSans3[wght].ttf'
    head, text = [ImageFont.truetype(str(path), h) for h in (26, 20)]
    head.set_variation_by_axes([600])
    text.set_variation_by_axes([470])
    gold, white = (239, 204, 144), (210, 228, 229)
    for i, title in enumerate([*groups, 'Changed pixels']):
        x = 30+advance*i
        draw.text((x, 14), title, font=head, fill=gold)
        caption = ('Baseline', 'Candidate', f'Any RGB channel differs by more than {THRESHOLD} / 255')[i]
        draw.text((x, 49), caption, font=text, fill=white)
    for row, (data, images) in enumerate(entries):
        y = row*stride+87
        for i, img in enumerate(images):
            x = 30+advance*i
            tile = img.copy()
            tile.thumbnail((advance-16, stride-50), Image.Resampling.LANCZOS)
            page.paste(tile, (x+(advance-16-tile.width)//2, y+(stride-50-tile.height)//2))
        draw.text((30, y+stride-30), f'{data["name"]}   /   {data["face"]}', font=text, fill=white, anchor='lm')
        draw.text((30+advance, y+stride-30), f'{data["triangles"][0]:,}   →   {data["triangles"][1]:,} triangles',
                  font=text, fill=white, anchor='lm')
        draw.text((30+2*advance, y+stride-30), f'{data["changed_fraction"]:.2%} of the review crop',
                  font=text, fill=gold, anchor='lm')
    return page


def compare(root, baseline, candidate, output, selected=None):
    if baseline == candidate:
        raise ValueError('Choose two distinct take groups.')
    a, keys, before, step_a, size = load_take(root, baseline)
    b, others, after, step_b, other_size = load_take(root, candidate)
    if keys != others or size != other_size:
        raise ValueError('Use the same catalogue and capture resolution in both takes.')
    if selected and set(selected)-set(keys):
        raise ValueError(f'Unknown item IDs: {sorted(set(selected)-set(keys))}')
    views = [('Front', 0)]
    if all((STEP_PER_ITEM//2)%step == 0 for step in (step_a, step_b)):
        views.append(('Reverse', STEP_PER_ITEM//2))
    report = dict(groups=[baseline, candidate], size=list(size), threshold=THRESHOLD, portraits=[])
    output.mkdir(parents=True, exist_ok=False)
    for face, offset in views:
        rows, page = [], 1
        for i, key in enumerate(keys):
            if selected and key not in selected:
                continue
            frame = f'Collection_{i*STEP_PER_ITEM+offset:05d}.png'
            lhs, rhs = (portrait(folder/frame, size)[0] for folder in (a, b))
            metrics, heat = changes(lhs, rhs)
            data = dict(name=key, face=face, source=frame,
                        triangles=[before[i]['triangles'], after[i]['triangles']],
                        dimensions_cm=[before[i]['dimensions_cm'], after[i]['dimensions_cm']], **metrics)
            report['portraits'].append(data)
            rows.append((data, (lhs, rhs, heat)))
            if len(rows) == 5:
                sheet(root, report['groups'], rows).save(output/f'{face}-{page:02d}.png')
                rows, page = [], page+1
        if rows:
            sheet(root, report['groups'], rows).save(output/f'{face}-{page:02d}.png')
    (output/'changes.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    return report


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True)
    parser.add_argument('--candidate', required=True)
    parser.add_argument('--output', type=Path, required=True, help='New directory to create for the comparison')
    parser.add_argument('--district', type=Path)
    parser.add_argument('--items', nargs='+')
    args = parser.parse_args()
    try:
        report = compare(args.district or district_root(), args.baseline, args.candidate, args.output, args.items)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f'Compared {len(report["portraits"])} matched portraits.')
