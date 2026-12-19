"""Encode one continuous native Bronze Yard Duel from frame zero to the score."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from hashlib import sha256
from io import BytesIO, StringIO
from itertools import groupby
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

from PIL import Image

import yard_reel as reel
from yard_reel_audio import RATE, SPF, export, source_mix

OUTPUT = reel.DEFAULT / 'Constantinople-1150-Uncut-Duel.mp4'
ARTIST = 'Hugo (@hugosantanna) × @maulmota'
HOLD = 69  # 2.3 seconds at 30 fps


def timeline(folder):
    stamp = (folder/'stamps.tsv').read_text(encoding='utf-8-sig').strip()
    match = re.fullmatch(r'Duel\t120\t([1-9]\d*)', stamp)
    if not match:
        raise ValueError('Expected Duel, 120 preroll frames and a positive duration in stamps.tsv')
    count = int(match[1])
    lines = (folder/'result.txt').read_text(encoding='utf-8-sig').splitlines()
    if (lines.count('complete=1') != 1 or any(line.startswith('FAILED') for line in lines)
            or lines.count('PASS trainer duel') != 1):
        raise ValueError('Missing or conflicting PASS trainer duel and complete=1')
    rehearsal = [m.groups() for line in lines if (m := re.fullmatch(
        r'PASS rehearsal frames=(\d+) hits=(\d+)/(\d+) parries=(\d+)/(\d+)', line))]
    if len(rehearsal) != 1 or not sum(map(int, rehearsal[0][1:3])):
        raise ValueError('Missing a successful rehearsal with at least one hit')
    rows = [line.lower().split() for line in lines if re.match(r'^\s*[-+]?\d', line)]
    if len(rows) != count:
        raise ValueError(f'Expected {count} status rows, found {len(rows)}')
    result = None
    for i, row in enumerate(rows):
        if len(row) != 12 or row[0] != str(i) or not all(
                math.isfinite(float(row[k])) for k in (4, 5, 8, 9, 10)):
            raise ValueError(f'Invalid or out-of-order status at frame {i}')
        if row[1] == 'result' and row[-1] == 'over':
            if result is None:
                result = i
        elif result is not None or row[1] != 'arena' or row[-1] not in ('ready', 'fight', 'finish'):
            raise ValueError(f'Unexpected page or phase at frame {i}')
    phases = [phase for phase, _ in groupby(row[-1] for row in rows)]
    if phases != ['ready', 'fight', 'finish', 'over'] or result is None:
        raise ValueError('Expected the countdown, fight, finish and final result screen in order')
    # The first visible result is also the last tick counted in DuelLength.
    if int(rehearsal[0][0]) != result+1 or count-result < HOLD:
        raise ValueError('Score timing does not match rehearsal or the 69-frame hold')
    # Preserve a changing score. Only the repeated terminal state may be shortened.
    static = count-1
    while static > result and rows[static-1][1:] == rows[-1][1:]:
        static -= 1
    return count, result, min(count, static+HOLD)


def footage(folder, count, stop):
    files = [folder/f'Duel_{i:05d}.png' for i in range(count)]
    if sorted(folder.glob('Duel_*.png')) != files:
        raise ValueError('Expected a contiguous Duel PNG sequence captured with -Step 1')
    fingerprint = sha256()
    for path in files:
        data = path.read_bytes()
        if not data.endswith(b'IEND\xaeB\x60\x82'):
            raise ValueError(f'Incomplete PNG at {path.name}')
        with Image.open(BytesIO(data)) as frame:
            if frame.format != 'PNG' or frame.size != reel.FRAME:
                raise ValueError(f'Expected a 1920×1080 PNG at {path.name}')
            frame.verify()
        fingerprint.update(data)
    return reel.Shot('Duel', folder, files, folder/'Duel_%05d.png', 0, stop, fingerprint.hexdigest())


def soundtrack(folder, count, result, stop):
    ledger = {}
    # The event render runs on the same clock as the pictures. A separate
    # Room.wav may contain these same sounds with device latency.
    signal = source_mix(folder, count, ledger)
    if ledger['native_mix'] != 'Yard.wav' or signal is None or len(signal) != count*SPF:
        raise ValueError('Missing or silent native Yard.wav')
    events = [e for e in ledger.pop('events') if 0 <= int(e['frame']) < result]
    attacks = [e for e in events if e['actor'] == '1' and
               e['kind'].lower() in ('wind', 'swing', 'cast', 'fire')]
    fallen = [e for e in events if e['kind'].lower() == 'down']
    decisions = [e for e in events if e['kind'].lower() in ('win', 'lose')]
    if not attacks or not fallen or not decisions or int(fallen[-1]['frame']) > int(decisions[-1]['frame']):
        raise ValueError('Expected trainer action, knockdown and victory or defeat before the result')
    ledger.update(trainer_cues=len(attacks), down=int(fallen[-1]['frame']),
                  outcome=decisions[-1]['kind'].lower(), decision=int(decisions[-1]['frame']))
    return signal[:stop*SPF], ledger


def verify(movie, frames, threads):
    stats = reel.probe(movie, frames)
    raw = subprocess.check_output([reel.tool('ffprobe'), '-v', 'error', '-show_streams',
                                   '-show_format', '-of', 'json', str(movie)])
    info = json.loads(raw)
    streams = info['streams']
    if len(streams) != 2 or info['format']['tags'].get('artist') != ARTIST:
        raise ValueError('Unexpected stream count or missing game credits')
    if any(abs(float(s['start_time'])) > .001 or
           abs(float(s['duration']) - frames/reel.FPS) > .022 for s in streams):
        raise ValueError('Elapsed time or stream alignment does not match the native frame count')
    a = streams[1]
    if (a['codec_name'], a['channels'], int(a['sample_rate'])) != ('aac', 2, RATE):
        raise ValueError('Expected stereo AAC at 48 kHz')
    # The shared meter prints a caption summary for the edited reel.
    with redirect_stdout(StringIO()):
        stats.update(reel.verify_delivery(movie, (), threads))
    stats.update(audio_seconds=float(a['duration']), sha256=reel.digest(movie))
    return stats


def encode(folder, output=OUTPUT, threads=3):
    folder, output = folder.resolve(), output.resolve()
    if output.suffix.lower() != '.mp4':
        raise ValueError('Choose an MP4 output')
    count, result, stop = timeline(folder)
    print(f'Duel  0–{stop-1} of {count} frames, score at {result}, {stop/reel.FPS:.3f} s', flush=True)
    shot = footage(folder, count, stop)
    signal, audio = soundtrack(folder, count, result, stop)
    if reel.card('Duel', 'en') is not None:
        raise ValueError('Uncut delivery cannot include title cards')
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='Duel-', dir=output.parent) as stage:
        stage = Path(stage)
        stereo, movie = stage/'Stereo.wav', stage/'Uncut.mp4'
        mix = export(stereo, [signal])
        if mix['samples'] != stop*SPF:
            raise ValueError('Stereo sample count mismatch')
        video = reel.picture(shot, stage, 'en', threads)
        reel.ffmpeg('-i', video, '-i', stereo, '-map', '0:v:0', '-map', '1:a:0',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '224k', '-ar', RATE, '-ac', 2,
                    '-metadata', 'title=Constantinople 1150 · Uncut Duel',
                    '-metadata', 'artist='+ARTIST, '-metadata',
                    'comment=Scripted player against the live Bronze Yard trainer in one Unreal Engine take.',
                    '-movflags', '+faststart', movie)
        ledger = dict(captured=count, first=0, result=result, end_exclusive=stop,
                      png_sha256=shot.digest, audio=audio, mix=mix, movie=verify(movie, stop, threads))
        receipt = stage/'Duel.json'
        receipt.write_text(json.dumps(ledger, indent=2)+'\n', encoding='utf-8')
        movie.replace(output)
        receipt.replace(output.with_suffix('.json'))
    print(f"{output}  {ledger['movie']['integrated_lufs']} LUFS, {ledger['movie']['peak_dbtp']} dBTP")
    return ledger


def main(argv=None):
    p = ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument('--group', help='Capture group passed to Yard.ps1')
    source.add_argument('--take', type=Path, help='Direct path to the folder containing stamps.tsv')
    p.add_argument('--output', type=Path, default=OUTPUT)
    p.add_argument('--threads', type=int, choices=range(1, 17), default=3)
    args = p.parse_args(argv)
    folder = args.take or reel.find_group([args.group], 'Duel')[0]/'Duel'
    encode(folder, args.output, args.threads)


if __name__ == '__main__':
    try:
        main()
    except (EOFError, OSError, ValueError, wave.Error, subprocess.CalledProcessError) as err:
        sys.exit(str(err))
