"""Cut the eleven TestGear trials into a chaptered armory film without launching Unreal."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from dataclasses import asdict
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

import numpy as np
from PIL import Image
from scipy.signal import resample_poly

import yard_armory_art as art
import yard_reel as reel
from yard_reel_audio import RATE, SPF, export, lay, native, rms, source_mix
from yard_strikes import FPS, SPAN, WEAPONS, parse

COUNT = len(WEAPONS) * SPAN
INTRO, OUTRO = 100, 80
TOTAL = INTRO + 2 * COUNT + OUTRO
ARTIST = '@hugosantanna & @maulmota'
KIT = reel.DISTRICT / 'Source/Regia/YardKit.cpp'


def check_flags(group, data):
    """Use the original launcher arguments, including for editor captures outside Checks."""
    encoding = 'utf-16' if data.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
    # Machine-specific paths in unrelated flags can use the Windows system encoding.
    args = data.decode(encoding, errors='replace').lower().splitlines()
    required = ['-yardfilm=testgear', '-yardgroup='+group.lower(), '-yardclean', '-yardstep=1',
                f'-yardframes={COUNT}', '-resx=1920', '-resy=1080', '-usefixedtimestep',
                f'-fps={FPS}', '-reviewmix', '-deterministicaudio', '-forcesound']
    for value in required:
        key = value.partition('=')[0]
        if [a for a in args if a.partition('=')[0] == key] != [value]:
            raise ValueError(f'Expected a single {value} in arguments.txt')
    if '-nosound' in args:
        raise ValueError('Record TestGear with -Mix')


def weapon_labels(source, lang):
    """The take records a weapon ID and final HP. Read the separate base value from the kit."""
    pattern = (r'\bWeapon\s*\(\s*"(\w+)"\s*,([^;]+?)'
               r'TEXT\(\s*"([^"]+)"\s*\)\s*,\s*TEXT\(\s*"([^"]+)"\s*\)')
    labels = {}
    for key, fields, en, pt in re.findall(pattern, source):
        if key in WEAPONS:
            # ID is followed by family, type, hands, damage, pierce, reach, speed, cost and weight.
            parts = fields.rstrip().removesuffix(',').split(',')
            if key in labels or len(parts) != 9 or not parts[3].strip().isdigit():
                raise ValueError(f'Check the Weapon declaration for {key} in YardKit.cpp')
            labels[key] = (pt if lang == 'pt' else en, int(parts[3]))
    if labels.keys() != set(WEAPONS):
        raise ValueError('Missing TestGear weapon declarations in YardKit.cpp')
    return labels


def timeline(log, cues, stamp, labels):
    strikes = parse(log, cues, stamp)
    if [s for s in log.splitlines() if s.startswith('mixed=')] != ['mixed=1']:
        raise ValueError('TestGear requires a completed -Mix take')
    health = float(next(s for s in log.splitlines() if s[:1].isdigit()).split()[9])
    chapters = []
    for i, key in enumerate(WEAPONS):
        hit = strikes[key]
        start = i * SPAN
        # Keep a one-second window about the true contact, inside this weapon's attempt.
        replay = max(start, min(hit.impact - 14, start + SPAN - FPS))
        name, base = labels[key]
        chapters.append(dict(id=key, name=name, base=base, start=start, replay=replay,
                             movie=INTRO + 2*start, delay=hit.delay, **asdict(hit)))
    return health, chapters


def footage(folder):
    files = [folder / f'TestGear_{n:05d}.png' for n in range(COUNT)]
    if sorted(folder.glob('TestGear_*.png')) != files:
        raise ValueError(f'Expected {COUNT} consecutive TestGear PNGs from frame zero at -Step 1')
    digest = sha256()
    for path in files:
        data = path.read_bytes()
        if not data.endswith(b'IEND\xaeB\x60\x82'):
            raise ValueError(f'Truncated PNG at {path.name}')
        with Image.open(BytesIO(data)) as image:
            if image.format != 'PNG' or image.size != reel.FRAME:
                raise ValueError(f'Expected a 1920×1080 PNG at {path.name}')
            image.verify()
        digest.update(data)
    return digest.hexdigest()


def feather(data, seconds):
    data = data.copy()
    n = min(len(data)//4, round(seconds*RATE))
    edge = np.sin(np.linspace(0, np.pi/2, n, dtype=np.float32))[:, None]**2
    data[:n] *= edge
    data[-n:] *= edge[::-1]
    return data


def soundtrack(folder, chapters, path):
    audio = {}
    source = source_mix(folder, COUNT, audio)
    if audio.get('native_mix') != 'Yard.wav' or source is None or len(source) != COUNT*SPF:
        raise ValueError('Missing, silent or incomplete native Yard.wav')
    audio.pop('events')
    mix = np.zeros((TOTAL*SPF, 2), np.float32)
    for c in chapters:
        i, j = c['start']*SPF, c['replay']*SPF
        hit = c['impact']*SPF
        if rms(source[hit:hit+5*SPF]) < .0005:
            raise ValueError('Silent contact for '+c['id'])
        lay(mix, feather(source[i:i+SPAN*SPF], .015), c['movie']*SPF)
        replay = resample_poly(source[j:j+FPS*SPF], 2, 1, axis=0)
        lay(mix, feather(replay, .058)*.62, (c['movie']+SPAN)*SPF)
    # Keep the district beds below the strike. Three short smith's taps open the film.
    for name, gain in [('LoopBreeze', .0047), ('LoopVoices1', .0028)]:
        bed = native(name)
        mix += bed[np.arange(len(mix)) % len(bed)] * (gain/max(.001, rms(bed)))
    for name, at, gain in [('Chisel', .50, .014), ('Chisel', 1.18, .012),
                           ('Clink', 2.12, .014), ('Tap_metal', (TOTAL-OUTRO+7)/FPS, .015)]:
        cue = feather(native(name)[:int(RATE*(1 if name == 'Tap_metal' else .74))], .018)
        lay(mix, cue * (gain/max(.001, rms(cue))), round(RATE*at))
    audio['mix'] = export(path, [mix])
    return audio


def picture(stage, name, count, threads, inputs, graph):
    yuv = 'scale=out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p[v]'
    path = stage / (name+'.mp4')
    reel.ffmpeg(*inputs, '-filter_complex', graph+','+yuv, '-map', '[v]', '-an', '-frames:v', count,
                '-r', FPS, '-fps_mode', 'cfr', '-video_track_timescale', 30000, '-movie_timescale', 30000,
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 16, '-threads', threads, '-profile:v',
                'high', '-level:v', '4.1', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                '-color_trc', 'bt709', path)
    reel.probe(path, count)
    return f"file '{path.name}'"


def trial(folder, stage, c, i, lang, threads):
    # Decode the attempt only once. Repeat each selected frame twice without synthesizing poses.
    inputs = ['-threads', threads, '-framerate', FPS, '-start_number', c['start'],
              '-start_number_range', 1, '-t', SPAN/FPS, '-i', folder/'TestGear_%05d.png']
    for slow in (False, True):
        plate = stage / f'mark-{int(slow)}.png'
        art.plate(c, i, slow, lang).save(plate)
        inputs.extend(['-threads', 1, '-i', plate])
    begin = c['replay'] - c['start']
    hit = c['impact'] - c['start']
    again = SPAN + 2*(hit-begin)
    graph = (f'[0:v]trim=end_frame={SPAN},format=rgb24,split[full][part];'
             f'[part]trim=start_frame={begin}:end_frame={begin+FPS},setpts=2*(PTS-STARTPTS),'
             f'tpad=stop=2:stop_mode=clone,fps={FPS},trim=end_frame={SPAN}[replay];'
             f'[full][replay]concat=n=2:v=1:a=0,fps={FPS}[pair];'
             f"[pair][1:v]overlay=format=rgb:enable='lt(n,{SPAN})'[normal];"
             f"[normal][2:v]overlay=format=rgb:enable='gte(n,{SPAN})',"
             'drawbox=x=1352:y=1033:w=154:h=3:color=0x7DE1D0:t=fill:'
             f"enable='between(n,{hit},{hit+5})+between(n,{again},{again+10})'")
    return picture(stage, c['id'], SPAN*2, threads, inputs, graph)


def chapter_metadata(chapters, lang):
    title = 'Constantinopla 1150 · Arsenal' if lang == 'pt' else 'Constantinople 1150 · The Armory'
    lines = [';FFMETADATA1', 'title='+title, 'artist='+ARTIST, 'comment=Unreal Engine · TestGear · 30 Hz']
    marks = []
    for i, c in enumerate(chapters):
        start = c['movie'] if i else 0
        end = chapters[i+1]['movie'] if i+1 < len(chapters) else TOTAL
        marks.append((start, end, c['name']))
        name = re.sub(r'([\\=;#])', r'\\\1', c['name'])
        lines.extend(['[CHAPTER]', f'TIMEBASE=1/{FPS}', f'START={start}', f'END={end}', 'title='+name])
    return '\n'.join(lines)+'\n', marks


def verify(movie, marks, threads):
    stats = reel.probe(movie, TOTAL)
    data = json.loads(subprocess.check_output([reel.tool('ffprobe'), '-v', 'error', '-show_streams',
                      '-show_format', '-show_chapters', '-of', 'json', str(movie)]))
    audio = [s for s in data['streams'] if s['codec_type'] == 'audio']
    if (len(audio) != 1 or audio[0]['codec_name'] != 'aac' or audio[0]['channels'] != 2
            or int(audio[0]['sample_rate']) != RATE or abs(float(audio[0]['start_time'])) > .001
            or abs(float(audio[0]['duration']) - TOTAL/FPS) > .022):
        raise ValueError('Expected one aligned 48 kHz stereo track')
    if data['format'].get('tags', {}).get('artist') != ARTIST or len(data['chapters']) != len(marks):
        raise ValueError('Missing credits or chapters')
    for (begin, end, title), saved in zip(marks, data['chapters']):
        if (saved.get('tags', {}).get('title') != title or abs(float(saved['start_time'])-begin/FPS) > .002
                or abs(float(saved['end_time'])-end/FPS) > .002):
            raise ValueError('Chapter title or timing mismatch for '+title)
    with redirect_stdout(StringIO()):  # This cut has no soft captions.
        stats.update(reel.verify_delivery(movie, (), threads))
    stats.update(sha256=reel.digest(movie))
    return stats


def encode(group, output, lang='en', threads=3):
    output = output.absolute()
    receipt = output.with_suffix('.json')
    if output.suffix.lower() != '.mp4' or output.exists() or receipt.exists():
        raise ValueError('Choose a new MP4 output with room for a matching JSON receipt')
    home, runlog = reel.find_group([group], 'TestGear')
    folder = home / 'TestGear'
    check_flags(group, runlog.with_name('arguments.txt').read_bytes())
    inputs = [folder/name for name in ('result.txt', 'Yard.tsv', 'stamps.tsv')]
    labels = weapon_labels(KIT.read_text(encoding='utf-8-sig'), lang)
    hp, chapters = timeline(*(p.read_text(encoding='utf-8-sig') for p in inputs), labels)
    print(f'{group} · {COUNT} source frames · {len(chapters)} weapons · {TOTAL/FPS:g} s', flush=True)
    ledger = dict(group=group, language=lang, target_hp=hp, source_frames=COUNT, chapters=chapters,
                  sources={p.name: reel.digest(p) for p in inputs+[folder/'Yard.wav', KIT]},
                  png_sha256=footage(folder))
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='Armory-', dir=output.parent) as work:
        stage = Path(work)
        audio, movie = stage/'Mix.wav', stage/'Armory.mp4'
        ledger['audio'] = soundtrack(folder, chapters, audio)

        def title(end):
            art.bookend(hp, end, lang).save(stage/'card.png')
            sources = ['-threads', 1, '-loop', 1, '-framerate', FPS, '-i', stage/'card.png']
            fade = 'fade=t=out:s=67:n=12' if end else 'fade=t=in:s=0:n=10'
            return picture(stage, 'end' if end else 'open', OUTRO if end else INTRO, threads,
                           sources, '[0:v]format=rgb24,'+fade)

        clips = [title(False)]
        for i, c in enumerate(chapters):
            print(f"  {c['name']} · {c['delay']} frames · {c['first_hp']:.1f} HP", flush=True)
            clips.append(trial(folder, stage, c, i, lang, threads))
        clips.append(title(True))
        meta, marks = chapter_metadata(chapters, lang)
        (stage/'Chapters.txt').write_text(meta, encoding='utf-8')
        (stage/'Clips.txt').write_text('\n'.join(clips)+'\n', encoding='ascii')
        # An absolute playlist under a folder containing '#' loses its
        # directory in ffconcat's URL parser. Resolve clips from their own folder.
        reel.ffmpeg('-f', 'concat', '-safe', 1, '-i', 'Clips.txt', '-i', audio.resolve(),
                    '-f', 'ffmetadata', '-i', 'Chapters.txt', '-map', '0:v', '-map', '1:a',
                    '-map_metadata', 2, '-map_chapters', 2, '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '224k', '-ar', RATE, '-ac', 2, '-movflags', '+faststart',
                    '-video_track_timescale', 30000, '-movie_timescale', 30000, movie.resolve(), cwd=stage)
        ledger['movie'] = verify(movie, marks, threads)
        report = stage / 'Armory.json'
        report.write_text(json.dumps(ledger, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        if output.exists() or receipt.exists():
            raise ValueError('Destination changed during this export')
        movie.rename(output)
        report.rename(receipt)
    print(f"{output} · {ledger['movie']['integrated_lufs']} LUFS · {ledger['movie']['peak_dbtp']} dBTP")
    return ledger


def main(argv=None):
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--group', required=True, help='Yard.ps1 -Shot TestGear -Frames 660 -Step 1 -Clean -Mix group')
    parser.add_argument('--output', type=Path, required=True, help='New .mp4 movie and adjacent .json receipt')
    parser.add_argument('--lang', choices=('en', 'pt'), default='en')
    parser.add_argument('--threads', type=int, choices=range(1, 17), default=3)
    args = parser.parse_args(argv)
    encode(args.group, args.output, args.lang, args.threads)


if __name__ == '__main__':
    try:
        main()
    except (EOFError, OSError, ValueError, wave.Error, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
