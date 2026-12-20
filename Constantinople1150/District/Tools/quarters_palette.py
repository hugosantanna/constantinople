"""Domestic render and clay batches. See Docs/Quarters.md for grades.

Keep every existing map and its metric repeat. Multipliers here are linear
RGB, including where the neutral scan or fired clay needs a lift. Each new
name is private to dwellings. Churches, palace and timber arcade keep their
own materials and the original lighting presets.
"""

from finishes import clone
from stonework import seedfor

# The white and grey rely on very little pigment. Two strengths of earth
# green, faded rose and an ochre wash sit alongside exposed masonry.
WASHES = {
    'ShellWash': ('Flaking', (1.10, 1.15, 1.18)),
    'AshWash': ('Lime', (.48, .65, .78)),
    'EarthGreen': ('Flaking', (.41, .68, .54)),
    'OliveWash': ('Lime', (.55, .62, .37)),
    'PinkWash': ('Flaking', (.99, .59, .58)),
    'BuffWash': ('Lime', (1.01, .80, .48)),
}

# Close cover tiles use the project's original 4.2 m pan-and-cover map.
# On the distant Prospect shells the existing 2.78 m CC0 map has a darker
# blue channel. Correct the same five clay batches for that map separately.
CLAYS = {
    'Rose': ((.81, .93, 1.76), (.93, 1.04, 2.89)),
    'Umber': ((.36, .74, 1.29), (.42, .83, 2.12)),
    'Marl': ((.96, 2.04, 2.41), (1.13, 2.30, 3.94)),
    'Russet': ((.59, .59, 1.10), (.70, .66, 1.80)),
    'Weathered': ((.58, 1.29, 2.09), (.68, 1.45, 3.43)),
}


def register():
    for name, (source, colour) in WASHES.items():
        clone(name, source, colour)
    for batch, (close, far) in CLAYS.items():
        clone(batch+'Pans', 'PanCovers', close)
        clone(batch+'Tiles', 'Tiles', far)


PLASTER = frozenset(('Lime', 'Flaking', 'Ash', 'Ivory', 'HoneyLime', 'RedLime', 'Milk'))
WALLS = ('ShellWash', 'ShellWash', 'AshWash', 'EarthGreen', 'OliveWash',
         'PinkWash', 'BuffWash', 'Lime', 'Milk', 'Ivory')
PANS = ('RosePans', 'UmberPans', 'MarlPans', 'RussetPans', 'WeatheredPans',
        'PanCovers', 'UmberPans', 'WeatheredPans', 'MarlPans', 'BurntTiles')


def finish_plot(row, lower, upper):
    """Change plaster only. Leave masonry, repairs and household specs intact."""
    if row.get('household'):
        return lower, upper
    seed = row['seed']
    washed = WALLS[seedfor('domestic wash '+str(seed)) % len(WALLS)]
    if lower == upper and lower in PLASTER:
        lower = washed
    if upper in PLASTER:
        upper = washed
    return lower, upper


def cover(row, mesh, default):
    if 'seed' in row:
        key = str(row['seed'])
    elif mesh.startswith('House_'):
        return SHOP_CLAY[int(mesh.split('_')[1])-1]
    else:
        return default
    return PANS[seedfor('clay batch '+key) % len(PANS)]


# The twelve existing distant house types and twelve Mese shops have
# stable indices. Space like colours apart along the two facing rows.
PROSPECTS = (
    ('OldBrick', 'UmberTiles'), ('AshWash', 'MarlTiles'),
    ('ShellWash', 'RoseTiles'), ('Rubble', 'Tiles'),
    ('EarthGreen', 'RussetTiles'), ('PaleBrick', 'WeatheredTiles'),
    ('PinkWash', 'UmberTiles'), ('Ivory', 'MarlTiles'),
    ('OliveWash', 'TileShade'), ('BuffWash', 'WeatheredTiles'),
    ('ShellWash', 'Tiles'), ('AshWash', 'RussetTiles'),
)
SHOP_WASH = ('Milk', 'BuffWash', 'EarthGreen', 'ShellWash', 'Flaking',
             'PinkWash', 'AshWash', 'Wheat', 'ShellWash', 'OliveWash',
             'Ivory', 'AshWash', 'Milk')
SHOP_CLAY = ('UmberPans', 'WeatheredPans', 'PanCovers', 'RosePans',
             'MarlPans', 'UmberPans', 'MarlPans', 'BurntTiles', 'RosePans',
             'RussetPans', 'WeatheredPans', 'PanCovers')
