"""Compare native Bell Vault melee frames. Requires Pillow >= 10.1 and the review scripts."""
import argparse
from functools import lru_cache
from hashlib import sha256
import io
import json
from pathlib import Path
import statistics

try:
    from PIL import Image, ImageDraw, ImageFont
except ModuleNotFoundError as problem:
    if __name__ == '__main__':
        raise SystemExit('motion_strip.py requires Pillow 10.1 or newer in this Python environment.') from problem
    raise

import contact
from contact import FPS, require
import marks
import motion


class Take:
    def __init__(self, path):
        run, self.identity, self.folder, lines = contact.receipt(path)
        self.run, self.size = run, tuple(self.identity['size'])
        req = run['request']
        require(run['renderer'] == 'offscreen', 'Use rendered offscreen takes')
        w, h = self.size
        require(w >= 280 and h >= 200 and w*h <= 34_000_000, 'Unsupported source size')
        self.controls = {k: v for k, v in req.items() if k.startswith('vault_') and v}
        n = req['frames']
        self.states, self.events = contact.timeline(lines, n)
        self.poses, self.strokes, _ = motion.samples(lines, self.states)
        require(self.strokes, 'No posed melee in this take')
        self.tracks = {}
        if any(line.startswith('mark ') for line in lines):
            _, self.tracks = marks.measure(lines, self.events, w, h)
        samples = req.get('samples')
        self.frames = set(map(int, samples.split('_'))) if samples else set(range(0, n, req['step']))
        self.steps = {}
        for f in range(1, n):
            a, b = self.poses.get(f-1), self.poses.get(f)
            prev, cur = self.states[f-1:f+1]
            if not a or not b or ('stroke' not in a and 'stroke' not in b):
                continue
            if prev['phase'] != cur['phase'] or prev['weapon'] != cur['weapon'] or prev['clock'] > cur['clock']:
                continue
            phase = motion.category(a, b, prev['clock'] == cur['clock'])
            self.steps[f] = dict(phase=phase, **motion.step(a, b))

    def impact(self, f):
        batch = self.events[f]
        if any(e['actor'] == 0 and e['kind'] == 'swing' for e in batch):
            return [e for e in batch if e['actor'] == 0 and e['kind'] in contact.DAMAGE and e['target'] > 0]
        return []

    def complete(self, f):
        return f in self.steps and {f-1, f, f+1} <= self.frames

    def score(self, kind, f):
        row = self.steps[f]
        if kind == 'turn' and row['phase'] == 'link_switch':
            return row.get('shoulders_deg', row.get('stance_deg', row['blade_deg']))
        if kind == 'release' and row['phase'] == 'release':
            return row['tip_cm']
        if kind == 'impact' and 'stroke' in self.poses[f] and (hits := self.impact(f)):
            return sum(e['amount'] for e in hits)
        return None

    def image(self, f, crop):
        raw = contact.image_at(self.run, self.folder, f)
        require(raw, f'Frame {f} was not captured')
        digest = sha256(raw).hexdigest()
        expected = (self.run['evidence'].get('image_sha256') or {}).get(str(f))
        if expected:
            require(digest == expected, f'Changed image at frame {f}')
        with Image.open(io.BytesIO(raw), formats=['PNG']) as image:
            require(image.size == self.size and image.mode in ('RGB', 'RGBA'), 'Expected RGB or RGBA pixels')
            tile = image.crop(crop).convert('RGB')
        pose = self.poses.get(f, {})
        return tile, dict(frame=f, seconds=round(f/FPS, 4), contact_ms=pose.get('ms'),
                          clock=self.states[f]['clock'], sha256=digest, verified=bool(expected),
                          step=self.steps.get(f), hits=self.impact(f))


def match(before, after, f, kind):
    """Match the same attack in order. Never substitute an unrelated after peak."""
    phase = before.steps[f]['phase']
    offset = int(phase == 'exit')
    p = before.poses[f-offset]
    i = p['stroke']
    if before.strokes[:i+1] != after.strokes[:i+1]:
        return None

    def hits(take, frame):
        return sorted((e['kind'], e['target']) for e in take.impact(frame))

    choices = []
    for g, row in after.steps.items():
        if row['phase'] != phase:
            continue
        q = after.poses[g-offset]
        if q['stroke'] != i or p['actor'] != q['actor'] or (kind == 'impact' and hits(before, f) != hits(after, g)):
            continue
        choices.append((abs(p['ms'] - q['ms']), abs(f - g), g))
    if choices:
        dt, _, g = min(choices)
        # Select by the trace first. A missing image cannot change the match.
        if after.complete(g) and (dt <= 500/FPS or phase.startswith('link_') or kind == 'impact'):
            return g
    return None


def choose(before, after, frame=None, turns=1):
    require(before.size == after.size and before.identity['shot'] == after.identity['shot'] and
            before.controls == after.controls and
            before.run['request'].get('view') == after.run['request'].get('view'),
            'Match shot, view, viewport and vault switches')
    if frame is not None:
        require(before.complete(frame), f'Need a melee step and three consecutive images around frame {frame}')
        g = match(before, after, frame, 'frame')
        require(g is not None, 'No matched after stroke with three captured frames')
        return [('frame', frame, g)], []
    selected, notes = [], []
    for kind, count in (('turn', turns), ('release', 1), ('impact', 1)):
        ranked = sorted((-v, f) for f in before.steps if (v := before.score(kind, f)) is not None)
        used = 0
        for rank, (_, f) in enumerate(ranked):
            if not before.complete(f) or (g := match(before, after, f, kind)) is None:
                continue
            selected.append((kind, f, g))
            used += 1
            if rank >= used:
                notes.append(f'{kind} uses rank {rank+1}. A higher baseline event lacks matching samples.')
            if used == count:
                break
        if used < count:
            notes.append(f'{kind} has {used} matched sets of three frames.')
    require(selected, 'No aligned windows. Capture consecutive frames of the same melee sequence.')
    return selected, notes


def crop_box(before, f, width, height):
    """Bias the camera centre toward a nearby projected melee hit. Lock the box for all six crops."""
    w, h = before.size
    points = []
    for delta in (0, 1, -1, 2, -2, 3, -3, 4, -4):
        k = f + delta
        if k not in before.events:
            continue
        for e in before.impact(k):
            for row in before.tracks.get(e['serial'], []):
                if row['frame'] == k:
                    x, y = row['anchor']
                    if abs(x-w/2) < width*.74 and abs(y-h/2) < height*.74:
                        points.append((x, y))
        if points:
            break

    def edge(axis, length, size):
        bias = .5*(statistics.mean(p[axis] for p in points) - length/2) if points else 0.
        # High numbers often belong to a tall opponent. Keep the resident's
        # feet in view when a swing travels toward the far side of the room.
        limit = size * (.08 if axis else .16)
        shift = max(-limit, min(limit, bias))
        return max(0, min(length-size, round((length-size)/2 + shift)))
    x, y = edge(0, w, width), edge(1, h, height)
    return x, y, x+width, y+height


@lru_cache(None)
def font(size, bold=False):
    for face in (('segoeuib.ttf', 'DejaVuSans-Bold.ttf') if bold else ('segoeui.ttf', 'DejaVuSans.ttf')):
        try:
            return ImageFont.truetype(face, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


BG, LINE, PAPER, MUTED, GOLD, MINT = '#0e171d', '#263844', '#f3ede0', '#afbec8', '#efbe71', '#8bdfcf'


def build(before, after, frame=None, turns=1):
    selected, notes = choose(before, after, frame, turns)
    w, h = before.size
    tw = min(w, max(280, round(h*.393)))
    th = min(h, max(200, round(h*.336)))
    gutter, margin = 8, 22
    half = 3*tw + 2*gutter
    width, height = half*2 + 3*margin, 137 + (th+98)*len(selected)
    picture = Image.new('RGB', (width, height), BG)
    d = ImageDraw.Draw(picture)

    def text(x, y, value, size=14, color=PAPER, bold=False, right=False):
        d.text((x, y), value, fill=color, font=font(size, bold), anchor='rm' if right else 'lm')

    def metric(step, key, symbol):
        if key not in step:
            return '–'
        return f'{step[key]:.1f}{symbol}'

    same = before.identity['result'] == after.identity['result'] and before.identity['binary'] == after.identity['binary']
    if same:
        notes.append('Identical module and trace. Use this sheet as a framing check.')
    text(margin, 26, 'Bell Vault    /    Melee review', 24, PAPER, True)
    label = 'FRAMING CHECK' if same else 'PAIRED MOMENTS'
    text(width-margin, 26, f'{label}     /     {before.identity["shot"]}     /     {w} × {h}     /     {FPS} FPS',
         15, MUTED, True, True)
    sides = (('before', before, margin, GOLD), ('after', after, width-margin-half, MINT))
    for name, take, x, color in sides:
        info = take.identity
        d.rectangle((x, 52, x+half-1, 83), LINE)
        text(x+10, 67, name.upper() + '      ' + info['group'][:42], 16, color, True)
        target = 'Editor module' if info['target'] == 'editor' else 'Shipping binary'
        text(x+half-10, 67, f'{target}   {info["binary"][:12]}', 14, PAPER, right=True)

    report = dict(before=before.identity, after=after.identity, controls=before.controls, notes=notes, rows=[])
    for index, (kind, f, g) in enumerate(selected):
        y = 89 + index*(th+98)
        crop = crop_box(before, f, tw, th)
        p = before.poses[f - int(before.steps[f]['phase'] == 'exit')]
        item = dict(kind=kind, crop=crop, weapon=p['weapon'], stroke=p['stroke']+1)
        report['rows'].append(item)
        label = before.steps[f]['phase'].replace('_', ' ') if kind == 'frame' else kind
        if label == 'link switch':
            label = 'turn'
        title = f'{index+1:02}   {label.upper()}     /     {p["weapon"].capitalize()}     /     {p.get("beat", p["action"])}'
        if before.steps[f]['phase'] == 'link_switch':
            title += f'     /     Target {before.poses[f-1]["actor"]} to {p["actor"]}'
        text(margin, y+18, title, 16, PAPER, True)
        if kind == 'impact':
            def damage(t, frame):
                hits = t.impact(frame)
                return f'{sum(e["amount"] for e in hits):g} damage on {len(hits)}'
            pair = f'{damage(before, f)}    /    {damage(after, g)}'
        elif label == 'turn' and 'shoulders_deg' in before.steps[f] and 'shoulders_deg' in after.steps[g]:
            pair = f'Shoulders    {before.steps[f]["shoulders_deg"]:.1f}°    /    {after.steps[g]["shoulders_deg"]:.1f}°'
        else:
            pair = f'Tip travel    {before.steps[f]["tip_cm"]:.1f} cm    /    {after.steps[g]["tip_cm"]:.1f} cm'
        text(width-margin, y+18, pair, 16, PAPER, True, True)

        for name, take, x, accent in sides:
            item[name] = []
            anchor = f if name == 'before' else g
            for col, n in enumerate(range(anchor-1, anchor+2)):
                left, top = x + col*(tw+gutter), y+63
                tile, evidence = take.image(n, crop)
                item[name].append(evidence)
                evidence['at'] = (left, top)
                color = accent if col == 1 else MUTED
                d.rectangle((left, top-26, left+tw-1, top-1), LINE)
                text(left+7, top-14, f'F{n}     {n/FPS:.3f} s', 14, color, True)
                ms = evidence['contact_ms']
                timing = f'{ms:+.0f} ms' if ms is not None else take.states[n]['action']
                text(left+tw-7, top-14, timing, 14, color, right=True)
                if col == 1:
                    d.rectangle((left-2, top-28, left+tw+1, top+th+1), outline=accent, width=2)
                picture.paste(tile, (left, top))
                row = evidence['step'] or {}
                tip = 'Tip ' + metric(row, 'tip_cm', ' cm')
                stance = 'Stance ' + metric(row, 'stance_deg', '°')
                shoulders = 'Shoulders ' + metric(row, 'shoulders_deg', '°')
                size = 13
                while size > 10 and font(size, True).getlength(tip) + font(size).getlength(stance+shoulders) > tw-14:
                    size -= 1
                middle = (tw + font(size, True).getlength(tip) - font(size).getlength(stance+shoulders))/2
                text(left, top+th+15, tip, size, color, True)
                text(left+middle, top+th+15, stance, size, PAPER)
                text(left+tw-1, top+th+15, shoulders, size, PAPER, right=True)
    text(margin, height-23, 'Unscaled crops   /   Seconds from frame 0   /   Signed ms from scheduled contact   /   Travel and rotation since previous frame', 14, MUTED)
    verified = all(t['verified'] for row in report['rows'] for name in ('before', 'after') for t in row[name])
    text(width-margin, height-23, 'PNG hashes checked' if verified else 'PNG hashes collected', 14, MUTED, right=True)
    return picture, report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--before', type=Path, required=True, help='Baseline Yard run.json')
    p.add_argument('--after', type=Path, required=True, help='New Yard run.json')
    p.add_argument('--out', type=Path, required=True, help='New PNG outside the recorded evidence')
    pick = p.add_mutually_exclusive_group()
    pick.add_argument('--turns', type=int, choices=range(1, 4), default=1, help='Number of target changes')
    pick.add_argument('--frame', type=int, help='Replace the automatic rows with one baseline frame')
    opts = p.parse_args()
    try:
        require(opts.out.suffix.lower() == '.png', 'Choose a PNG output')
        for run in opts.before, opts.after:
            require(not opts.out.resolve().is_relative_to(run.resolve().parent), 'Keep the strip outside the takes')
        picture, report = build(Take(opts.before), Take(opts.after), opts.frame, opts.turns)
        with opts.out.open('xb') as file:
            picture.save(file, 'PNG', compress_level=3)
        print(json.dumps(report, indent=2, allow_nan=False))
    except (OSError, KeyError, ValueError, TypeError) as error:
        p.error(str(error))


if __name__ == '__main__':
    main()
