"""Check the local East Gardens PCM sources without starting Unreal."""

import argparse
from hashlib import sha256
from itertools import combinations
import json
from math import dist
from pathlib import Path
import re
import wave

import numpy as np

import east_sounds as synth


def _check_sites():
    cpp = Path(__file__).resolve().parents[1]/'Source'/'Regia'/'EastSounds.cpp'
    source = cpp.read_text(encoding='utf-8')
    bank = re.search(r'\bNames\s*\[\]\s*=\s*\{([^}]*)\}', source).group(1)
    keys = re.findall(r'TEXT\("([A-Za-z]+)"\)', bank)
    if sorted(keys) != sorted(synth.CUES):
        raise ValueError('East Gardens sound bank and generator disagree')

    # Prove that no three water activation spheres even meet pairwise,
    # including 1.9 m of hysteresis after a listener has walked away.
    points = []
    for xyz, key, radius in re.findall(
            r'\{\{([^{}]+)\},\s*TEXT\("(LoopEast\w+)"\),\s*([0-9.]+)f', source):
        if key not in keys:
            raise ValueError(key)
        points.append((tuple(map(float, xyz.split(','))), float(radius)+1.9))
    if len(points) < 3:
        raise ValueError('Could not read water sites')
    for triple in combinations(points, 3):
        if all(dist(a[0], b[0]) <= a[1]+b[1] for a, b in combinations(triple, 2)):
            raise ValueError('Check overlapping loop ranges', triple)
    return len(points)


def verify(folder, repeat=False):
    report = dict(waterPoints=_check_sites(), sources=len(synth.CUES), seconds=0., bytes=0,
                  maximumPeakDb=-100., worstSeam=0.)
    digest = sha256()
    for key, (duration, target) in synth.CUES.items():
        path = Path(folder)/(key+'.wav')
        with wave.open(str(path), 'rb') as f:
            if f.getparams()[:4] != (1, 2, synth.RATE, round(synth.RATE*duration)):
                raise ValueError('Unexpected PCM format or duration', key)
            raw = f.readframes(f.getnframes())
        if repeat and synth._render(key).tobytes() != raw:
            raise ValueError('Regeneration changed PCM data', key)
        x = np.frombuffer(raw, '<i2')/32768.
        peak = float(np.abs(x).max())
        rms = 10.*np.log10(np.mean(x*x))
        if peak > .749 or abs(x.mean()) > .00012 or not target-3.2 <= rms <= target+.1:
            raise ValueError('Unexpected level, peak or DC offset', key)
        if key.startswith('Loop'):
            ratio = float(abs(x[-1]-x[0])/np.std(np.diff(x)))
            if ratio > 3.5:
                raise ValueError('Check loop boundary', key)
            report['worstSeam'] = max(report['worstSeam'], round(ratio, 4))
        elif x[0] or x[-1]:
            raise ValueError('Nonzero endpoint', key)
        report['seconds'] += duration
        report['bytes'] += path.stat().st_size
        report['maximumPeakDb'] = max(report['maximumPeakDb'], round(float(20.*np.log10(peak)), 2))
        digest.update(raw)
    report['seconds'] = round(report['seconds'], 3)
    report['pcmSha256'] = digest.hexdigest()
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--repeat', action='store_true', help='Compare a second in-memory synthesis')
    args = parser.parse_args()
    print(json.dumps(verify(args.folder, args.repeat), indent=2))
