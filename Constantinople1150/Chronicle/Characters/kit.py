"""Use District's art recipes, with their output root isolated from the game bake.

The core library currently creates output directories relative to __file__ even
on import. Stage that one module in Work so generating outfits cannot disturb a
concurrent District rebuild. Read the human sources and portrait maps in place.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import sys
import time

for variable in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ.setdefault(variable, '1')

HERE = Path(__file__).resolve().parent
CITY = HERE.parents[1]
DISTRICT = CITY / 'District'
TOOLS = DISTRICT / 'Tools'
BODY = DISTRICT / 'Art' / 'PublicDomain' / 'Body'
TEXTURES = DISTRICT / 'Art' / 'Textures'
OUTPUT = CITY.parent / 'Work' / 'Characters'
CACHE = OUTPUT / 'Cache'
STAGE = CACHE / 'Tools'
STAGE.mkdir(exist_ok=True, parents=True)
SOURCE = TOOLS / 'stonework.py'
COPY = STAGE / 'stonework.py'
original = SOURCE.read_bytes()
if not COPY.is_file() or COPY.read_bytes() != original:
    COPY.write_bytes(original)

# Import the pinned district functions without writing bytecode next to them.
sys.dont_write_bytecode = True
sys.path[:0] = [str(STAGE), str(TOOLS)]
import stonework
if stonework.ROOT != CACHE:
    raise RuntimeError('Character build must be started in a fresh Python process.')
import human_sources
human_sources.HERE = BODY
import bakers
import atelier
import portrait
import visitor
import bread
import tailor
import motion
import mason
import numpy as np
from scipy.spatial.transform import Rotation

WEAVE = stonework.TEXTURES
surface = stonework.surfaces
digest = stonework.digest
colour = tailor.color
between = tailor.between
angle = motion.angle
unit = motion.unitrow
ease = motion.ease
LR = motion.LR
Pose = motion.Pose

def check_sources():
    """Verify the exact CC0 body and skin sections used by the modeller."""
    for entry in json.loads((BODY / 'source.json').read_text('utf8'))['files']:
        path = BODY / Path(entry['name']).name
        if not path.is_file() or digest(path.read_bytes()) != entry['sha256']:
            raise ValueError(f'Missing or changed geometry input {path}. Check Git LFS and verify.py.')
    for name, record in json.loads((BODY / 'Portraits.json').read_text('utf8')).items():
        path = TEXTURES / f'{name}_C.png'
        if not path.is_file() or digest(path.read_bytes()) != record['derived']:
            raise ValueError(f'Missing or changed skin input {path}. Check Git LFS and verify.py.')

def export_bytes(path: Path, payload: bytes):
    """Never leave a partial GLB at a URL used by the live preview."""
    if path.is_file() and path.read_bytes() == payload:
        return
    dest = path.with_suffix(path.suffix + f'.{os.getpid()}.part')
    dest.write_bytes(payload)
    # A browser preview on Windows can briefly hold the old model open.
    # Retry the atomic swap, never truncate the file the browser is reading.
    for attempt in range(10):
        try:
            dest.replace(path)
            return
        except PermissionError as error:
            if getattr(error, 'winerror', None) not in (5, 32) or attempt == 9:
                raise
            time.sleep(min(.04 * 2**attempt, .5))

def export_json(path: Path, value):
    export_bytes(path, (json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2) + '\n').encode('utf8'))
