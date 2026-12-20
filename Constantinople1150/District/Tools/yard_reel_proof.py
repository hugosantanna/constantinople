"""Contact sheets and timing checks for a sparse -Step Unreal review.

A review may skip frames to save disk space. The game still writes a cue
log and an audio stream for the full take. These frames cannot be edited
as a regular 30 Hz movie.
"""
from argparse import ArgumentParser
from collections import Counter
import json
import math
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

from yard_reel import DEFAULT, FPS, find_group
from yard_cards import face
from yard_reel_audio import RATE, SPF, native, rms, source_mix


def contact(voices, sample, frame):
    """Estimate the delay of a pitched, spatialised hit in a live mix."""
    from scipy.signal import butter, correlate, sosfilt
    # High frequencies isolate the short taps from wind and room tone.
    # Decimate only after band limiting. Compare the two channels summed.
    band = butter(2, [1300, 5700], fs=RATE, btype='bandpass', output='sos')
    target = frame*SPF
    lead = min(target, 9*SPF)
    section = voices[target-lead:target+20*SPF]
    capture = sosfilt(band, section.mean(axis=1))[::3]
    cue = sosfilt(band, sample.mean(axis=1))[::3]
    n = min(len(cue), 5400)
    if not n or len(capture) < n:
        raise ValueError('Too little sound around contact')
    indices = np.arange(n)
    best = (-1., 0., 0.)
    # URegiaAcoustics::Work varies pitch in [.945, 1.048]. Search a
    # little farther to avoid snapping a near match to an interval edge.
    for speed in np.arange(.925, 1.075, .0005):
        candidate = np.interp(indices*speed, np.arange(len(cue)), cue, right=0)
        signal = correlate(capture, candidate, mode='valid', method='fft')
        at = int(np.argmax(signal))
        energy = np.linalg.norm(candidate)*np.linalg.norm(capture[at:at+n])
        strength = float(signal[at])/max(float(energy), 1e-7)
        best = max(best, (strength, float(speed), (at*3-lead)/RATE))
    strength, pitch, delay = best
    return dict(marker=frame, pitch=round(pitch, 4), correlation=round(strength, 3),
                delay_ms=round(1000*delay, 2), matched=strength >= .45 and abs(delay) <= 1/FPS)


def levels(data):
    peak = float(np.max(np.abs(data)))
    power = rms(data)
    db = lambda x: round(20*math.log10(max(1e-7, float(x))), 2)
    return {'peak_dbfs': db(peak), 'rms_dbfs': db(power),
            'crest_db': db(peak/max(power, 1e-7)),
            'stereo_difference_db': db(rms(data[:, 0]-data[:, 1])),
            'clipped_samples': int(np.count_nonzero(np.abs(data) >= 1.))}


def sheets(name, files, out, width):
    columns = 3
    height = round(width*9/16)
    for pos in range(0, len(files), 12):
        block = files[pos:pos+12]
        art = Image.new('RGB', (columns*width, math.ceil(len(block)/columns)*(height+32)), '#102226')
        pen = ImageDraw.Draw(art)
        for i, (frame, path) in enumerate(block):
            origin = (i % columns * width, i//columns*(height+32))
            with Image.open(path) as image:
                photo = image.convert('RGB').resize((width, height), Image.Resampling.LANCZOS)
            art.paste(photo, origin)
            pen.text((origin[0]+9, origin[1]+height+4), f'{name}    {frame}   /   {frame/FPS:.2f} s',
                     font=face(18), fill='#f7edcf')
        art.save(out/f'{name}-{pos//12+1:02d}.jpg', quality=95, subsampling=0)


def review(group, name, args):
    root, log = find_group([group], name)
    folder = root/name
    out = args.work/group/name
    out.mkdir(parents=True, exist_ok=True)
    markers = folder/'stamps.tsv'
    stamp = markers.read_text(encoding='utf-8-sig').strip().split('\t')
    if len(stamp) != 3 or stamp[:2] != [name, '120']:
        raise ValueError(f'Unrecognized acquisition tag {stamp}')
    count = int(stamp[2])
    report = (folder/'result.txt').read_text(encoding='utf-8-sig').splitlines()
    if 'complete=1' not in report or not 0 < count <= 3600:
        raise ValueError(f'{name} missing completion stamp')
    screens = {int(match[1]): path for path in folder.glob(f'{name}_*.png')
               if (match := re.search(r'_(\d+)\.png$', path.name))}
    indices = sorted(screens)
    if not indices or indices[0] != 0 or indices[-1] >= count:
        raise ValueError(f'{name} missing frame 0 or stale end frame')
    step = indices[1] if len(indices) > 1 else count
    if indices != list(range(0, count, step)):
        raise ValueError(f'{name} gap in {step}-frame review cadence')
    source = {'name': name, 'duration_s': round(count/FPS, 3), 'frames': count, 'step': step,
              'images': len(indices)}
    states = {int(row[0]): row for line in report if len(row := line.split()) == 12 and row[0].isdigit()}
    if states:
        if sorted(states) != list(range(count)):
            raise ValueError(f'{name} incomplete simulation record')
        source['pages'] = dict(Counter(row[1] for row in states.values()))
        source['equipment'] = list(dict.fromkeys(row[2] for row in states.values()))
        source['health'] = [[states[t][5], states[t][9]] for t in (0, count-1)]
    if log.is_file():
        source['interaction'] = re.findall(r'REGIA film [^\n]*', log.read_text(encoding='utf-8', errors='ignore'))
    ledger = {}
    audio = source_mix(folder, count, ledger)
    source['source'] = ledger['native_mix']
    if audio is not None:
        source['levels'] = levels(audio)
        if len(audio) != count*SPF:
            raise ValueError(f'{name} has {len(audio)} samples at {RATE} Hz')
        audible = [e for e in ledger.get('events', []) if int(e['frame']) >= 0]
        source['events'] = dict(Counter(e['kind'] for e in audible))
        for e in audible:
            at = int(e['frame'])
            begin = at*SPF
            # In a mixed wave, this measures the surrounding attack window.
            # Isolated loudness, listening distance and hearing cannot be
            # inferred from a superposition of several active instruments.
            e.update(levels(audio[begin:begin+SPF*3]))
            if at in states:
                row = states[at]
                e['attacker'] = row[3 if e['actor'] == '0' else 7]
                e['distance_cm'] = float(row[10])
        source['cues'] = audible
    if args.contacts and name in ('Bakery', 'Pottery'):
        if audio is None or source['source'] != 'Room.wav':
            raise ValueError('Contact comparison requires the original Room.wav')
        checks = [('SmallChange', 'coin'), ('Crust', 'bite')] if name == 'Bakery' else [('ClayBreak', 'clay broke')]
        source['contacts'] = {}
        for key, label in checks:
            mark = re.search(rf'film {label} frame=(\d+)', '\n'.join(source.get('interaction', [])))
            if not mark:
                raise ValueError(f'Missing {label} action marker')
            source['contacts'][key] = contact(audio, native(key), int(mark[1]))
    if not args.sound_only:
        per = max(1, math.ceil(len(indices)/args.limit))
        sheets(name, [(f, screens[f]) for f in indices[::per]], out, args.width)
    (out/'review.json').write_text(json.dumps(source, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in source.items() if k != 'cues'}, indent=2))


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('group')
    p.add_argument('shot', nargs='+')
    p.add_argument('--work', type=Path, default=DEFAULT/'Proof')
    p.add_argument('--width', type=int, choices=[320, 416, 512, 640], default=416)
    p.add_argument('--limit', type=int, default=36)
    p.add_argument('--sound-only', action='store_true')
    p.add_argument('--contacts', action='store_true', help='Compare bakery or clay sounds against the Unreal mixer')
    args = p.parse_args()
    if args.limit < 1 or not all(re.fullmatch(r'[a-zA-Z0-9_-]+', name) for name in args.shot):
        p.error('Expected -Step review identifiers and a positive maximum frame count')
    for name in args.shot:
        review(args.group, name, args)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as err:
        sys.exit(str(err))
