"""Independent street parts for occupied houses. Dimensions are design metres.

Keep the parcel generator's keys, floor plans, door widths and visit anchors.
The bearer, cover and edge share one seat. Work hangs in the free strip
between the door and the first window. Positive Y looks out to the lane.
"""
import random
from households import read_rules, seed
from mason import Frame, Piece, mesh_records
from frontwork import bearer, cover, edge, shade, work

# These weights are art direction. A plain wall and an uncovered door
# are deliberate choices, particularly under a carved or arched head.
COVERS = {
    'modest':      ('open', 'open', 'boards', 'boards', 'reed', 'reed', 'flax'),
    'comfortable': ('open', 'open', 'boards', 'reed', 'flax', 'madder', 'tiles', 'tiles'),
    'wealthy':     ('open', 'open', 'madder', 'indigo', 'tiles', 'tiles', 'boards'),
}
WORK = {
    'weaving': ('skeins', 'skeins', 'wool'),
    'cloth_trade': ('wool', 'skeins'),
    'vegetables': ('braids', 'braids', 'basket'),
    'poultry': ('basket', 'basket', 'grain'),
    'pottery': ('pitchers', 'bowls'),
    'provisions': ('grain', 'braids', 'pitchers', 'basket'),
    'shipping': ('coil', 'basket'),
}
BEARERS = ('knee', 'fork', 'console')
EDGES = ('pegs', 'lozenges', 'steps')
SHADES = ('clear', 'reed', 'flax', 'slats')
DRAW = {'bearer': 73., 'cover': 73., 'edge': 73., 'work': 39., 'shade': 49.}
BUILD = {'bearer': bearer, 'cover': cover, 'edge': edge, 'work': work, 'shade': shade}


def layout(row, rules):
    """Return installed parts in house coordinates. Never retry another plot."""
    h = row.get('household')
    door = row.get('door')
    if not h or row['stage'] or not door or door['face'] != 0:
        return []
    key = h['key']
    choices = rules['plots'].get(key, {}).get('frontage', {})
    salt = seed(rules['seed'], key, h['profile'], h['variant'], 'street')
    unused = set(choices)

    def choose(slot, allowed):
        if slot in choices:
            unused.remove(slot)
            if choices[slot] not in allowed:
                raise ValueError(f'{key} incompatible {slot} {choices[slot]}')
            return choices[slot]
        return random.Random(seed(salt, slot)).choice(allowed)

    x = door['x']
    half = row['width'] / 2
    top = row['heights'][0]
    side = -1 if x > 0 else 1
    windows = sorted((u, z, w, height, kind) for j, k, cells in row['openings']
                     if j == k == 0 for u, z, w, height, kind, gate in cells if not gate)
    parts = []

    def add(slot, style, u=x, z=0.):
        parts.append((slot, style, u, z))

    # Retain the existing stone arch and oak drip ledge behind a new hood.
    # Do not span a corner or cantilever into a neighbouring window reveal.
    jamb_gap = min([half - abs(x)] + [abs(u + w / 2 - x) - w / 2 - .25
                                      for u, _, w, _, _ in windows])
    if jamb_gap >= 1.30 and door['free'] >= 2.65 and top >= 3.24:
        options = COVERS[h['means']]
        if h['trade'] in ('weaving', 'cloth_trade'):
            options += ('indigo', 'indigo', 'flax', 'madder')
        hood = choose('cover', options)
        if hood != 'open':
            add('cover', hood)
            supports = BEARERS[:2] if h['means'] == 'modest' else BEARERS
            add('bearer', choose('bearer', supports))
            if hood in ('tiles', 'boards'):
                add('edge', choose('edge', EDGES[:1] if h['means']=='modest' else EDGES))

    # Keep the whole rack on blank wall. All distances include the window
    # casing and the widest projecting shelf, independent of the trade.
    limit = half - side * x - .15
    for u, _, w, _, _ in windows:
        gap = (u + w / 2 - x) * side - w / 2
        if gap > 0:
            limit = min(limit, gap - .26)
    if limit >= 2.00:
        add('work', choose('work', WORK[h['trade']]), x + side * min(1.84, (1.31 + limit) / 2), 1.57)

    # Only shade a rectangular high light. A paired arcade, open shutter,
    # existing veil or low sill already has its own fitted joinery.
    fits = [(u + w / 2, z + height) for u, z, w, height, kind in windows
            if kind in (0, 1, 2) and z >= 1.21 and z + height + .42 < top
            and abs(u + w / 2 - x) > 2.78 and abs(u + w / 2) + .65 < half]
    if fits:
        fabric = choose('shade', SHADES)
        if fabric != 'clear':
            u, z = random.Random(seed(salt, 'bay')).choice(fits)
            add('shade', fabric, u, z)
    if unused:
        raise ValueError(f'{key} no seat for {sorted(unused)}')
    return parts


def model(slot, style):
    name = 'Front_' + slot + '_' + style
    if name not in mesh_records:
        piece = Piece(name, df=False)
        BUILD[slot](Frame(piece), style)
        piece.save(False)
    return name


def install(rows, rules=None):
    rules = rules or read_rules()
    for row in rows:
        parts = layout(row, rules)
        if not parts:
            continue
        frame = Frame(None, *row['origin'])
        row['frontage'] = {slot: style for slot, style, _, _ in parts}
        for slot, style, x, z in parts:
            frame.instance(model(slot, style), x, 0., z, limit=DRAW[slot])
