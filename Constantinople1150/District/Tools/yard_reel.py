"""Edit native Unreal takes at 30 Hz. Run --plan or --help for the shot list."""
from argparse import ArgumentParser
from dataclasses import dataclass
from hashlib import sha256
from inspect import getsource
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys

from PIL import Image, ImageDraw

from yard_cards import FRAME, card, face
from yard_reel_audio import RATE, SPF, blend, export, sounds
from yard_reel_captions import optional, tracks as captions
import yard_reel_short as companion

DISTRICT = Path(__file__).resolve().parents[1]
WORK = DISTRICT.parents[1] / 'Work'
DEFAULT = WORK / 'Film'
FPS = 30
# Acquisition order can differ from screen order. Each take is clocked
# independently from frame 0, after 120 unrecorded simulation frames.
LENGTHS = {
    'Arrival': 180, 'Nave': 240, 'Gold': 150, 'Dusk': 150,
    'Senate': 150, 'Reading': 120, 'Chalke': 150, 'Triumph': 150,
    'Court': 120, 'Headland': 180, 'Map': 99, 'Market': 180, 'Weaver': 105,
    'Well': 150, 'Bakery': 420, 'Pottery': 159, 'Arm': 150, 'Fitting': 150,
    'Talent': 120, 'Magic': 120, 'Train': 120, 'Study': 180, 'Guard': 210,
    'Bow': 180, 'Spell': 240, 'TestAI': 210, 'Result': 140,
    'Journal': 150, 'Balance': 126, 'Knot': 126, 'City': 150
}
# Editorial trims (first, after-last). No optical flow, repeats or retiming.
CUT = {'Bakery': (75, 390)}
# Cut on the actual bite and let its sound run into the potter's street.
# Keep the audible ending in a stand-alone review of the sale.
BITE_CUT = 370
CHAPTERS = {
    'Arrival': ('Constantinople 1150', 'Constantinopla 1150'),
    'Nave': ('Beneath the dome', 'Sob a cúpula'),
    'Study': ('Combat study', 'Estudo de combate'),
    'Senate': ('The Augustaion', 'O Augustaion'),
    'Headland': ('The upper street', 'A rua alta'),
    'Map': ('The guide and the market', 'O guia e o mercado'),
    'Bakery': ('Bread and clay', 'Pão e barro'),
    'Arm': ('The Bronze Yard', 'Pátio de Bronze'),
    'Guard': ('At close quarters', 'Corpo a corpo'),
    'Bow': ('At range', 'À distância'),
    'Spell': ('Spellwork', 'Feitiços'),
    'TestAI': ('Against the trainer', 'Contra o instrutor'),
    'Journal': ('The Blue Knot', 'O nó azul'),
    'Balance': ('Two ways to settle', 'Dois desfechos'),
    'City': ('Above the square', 'Sobre a praça')
}
# Review at action beats. Samples are original, uncaptioned frames.
BEATS = {
    'Bakery': [99, 176, 279, 333], 'Pottery': [29, 74, 100, 139],
    'Well': [2, 31, 73, 123], 'Dusk': [18, 58, 74, 133],
    'Fitting': [31, 69, 105, 144], 'TestAI': [29, 44, 47, 117],
    'Court': [2, 37, 81, 113], 'Headland': [39, 68, 112, 153]
}


def feature_order(court=False):
    """The palace-side courtyard needs the newer paving beyond the gate."""
    return [name for name in LENGTHS if court or name != 'Court']


def digest(path):
    """Bind a measured delivery to its ledger, even after moving the MP4."""
    result = sha256()
    with path.open('rb') as source:
        while chunk := source.read(1024*1024):
            result.update(chunk)
    return result.hexdigest()


def tool(name):
    local = WORK / 'Tools' / 'FFmpeg' / 'bin' / (name + '.exe')
    found = str(local) if local.is_file() else shutil.which(name)
    if not found:
        raise ValueError(f'Install {name} in PATH or Work/Tools/FFmpeg/bin')
    return found


def ffmpeg(*args, cwd=None):
    subprocess.run([tool('ffmpeg'), '-hide_banner', '-nostdin', '-loglevel', 'error', '-xerror',
                    '-filter_threads', '1', '-filter_complex_threads', '1', '-y', *map(str, args)],
                   check=True, cwd=cwd)


@dataclass
class Shot:
    name: str
    folder: Path
    files: list
    sequence: Path
    start: int
    stop: int
    digest: str
    log: Path = None
    tail: int = 0
    short: bool = False

    @property
    def count(self):
        return len(self.files)

    @property
    def length(self):
        return self.stop-self.start

    def notes(self):
        texts = [f for f in sorted(self.folder.iterdir()) if f.suffix.lower() in ('.txt', '.log')]
        if self.log and self.log.is_file() and self.log not in texts:
            texts.append(self.log)
        return '\n'.join(f.read_text(encoding='utf-8-sig', errors='replace')
                         for f in texts if f.stat().st_size < 8_000_000)


def find_group(groups, name):
    """Yard.ps1 uses a separate profile per shot and a shared UEditor map."""
    for group in groups:
        if not re.fullmatch(r'[a-zA-Z0-9_-]+', group):
            raise ValueError('Invalid take group')
        home = DISTRICT/'Checks'/'Yard'/group/name
        suffix = Path('Saved')/'DistrictReview'/'Yard'/group
        for root in (home/suffix, DISTRICT/suffix):
            if (root/name).is_dir():
                return root, home/'Regia.log'
        if home.is_dir():
            raise ValueError(f'{group} started but has no images yet')
    raise ValueError('Take not yet present')


def shot_at(rushes, name, extended=False, short=False):
    folder = rushes / name
    if not folder.is_dir():
        raise ValueError('Take not yet present')
    matches = {}
    for img in folder.iterdir():
        parts = re.fullmatch(r'([a-zA-Z0-9_ -]*?)(\d+)(\.(?:png|bmp))', img.name, re.I)
        if parts:
            key = (parts[1], len(parts[2]), parts[3])
            matches.setdefault(key, {})[int(parts[2])] = img
    if not matches:
        raise ValueError('No numbered frames')
    (stem, digits, suffix), numbered = max(matches.items(), key=lambda pair: len(pair[1]))
    expected = LENGTHS[name]
    stamp = folder/'stamps.tsv'
    report = folder/'result.txt'
    if stamp.is_file():
        recorded = stamp.read_text(encoding='utf-8-sig').strip().split('\t')
        if recorded != [name, '120', str(expected)]:
            raise ValueError('Capture metadata does not match requested name, lead or duration')
    if report.is_file() and 'complete=1' not in report.read_text(encoding='utf-8-sig').splitlines():
        raise ValueError('Unfinished engine capture')
    missing = sorted(set(range(expected)).difference(numbered))
    if missing or len(numbered) != expected:
        raise ValueError(f'Found {len(numbered)}/{expected} frames, missing {missing[:5]}')
    seq = folder / f'{stem}%0{digits}d{suffix}'
    files = [numbered[i] for i in range(expected)]
    first, after = (0, expected) if extended else CUT.get(name, (0, expected))
    if short:
        first, after = companion.WINDOWS[name]
    if not 0 <= first < after <= expected:
        raise ValueError(f'Invalid edit window {first}..{after}')
    sig = sha256()
    for path in files:
        st = path.stat()
        if st.st_size <= 128:
            raise ValueError(f'Incomplete image {path.name}')
        if suffix.lower() == '.png':
            with path.open('rb') as stream:
                header = stream.read(24)
                stream.seek(-8, 2)
                complete = stream.read(8) == b'IEND\xaeB\x60\x82'
            if not complete or header[:8] != b'\x89PNG\r\n\x1a\n':
                raise ValueError(f'Incomplete PNG {path.name}')
            if struct.unpack('>II', header[16:24]) != FRAME:
                raise ValueError(f'Unexpected frame size {path.name}. Expected {FRAME}')
        sig.update(f'{path.name} {st.st_size} {st.st_mtime_ns}\n'.encode())
    for frame in {0, first, (first+after)//2, after-1, expected-1}:
        with Image.open(files[frame]) as image:
            if image.size != FRAME:
                raise ValueError(f'{files[frame].name} is {image.size}. Expected {FRAME}')
            image.verify()
    return Shot(name, folder, files, seq, first, after, sig.hexdigest(), short=short)


def sheets(shots, folder):
    """Save four photographs of each take. No titles or filters on review frames."""
    folder.mkdir(parents=True, exist_ok=True)
    for offset in range(0, len(shots), 4):
        group = shots[offset:offset+4]
        result = Image.new('RGB', (1536, 248*len(group)), '#112427')
        draw = ImageDraw.Draw(result)
        for y, shot in enumerate(group):
            samples = BEATS.get(shot.name, [min(4, shot.stop-1), shot.count//3,
                                            2*shot.count//3, shot.count-6])
            for x, n in enumerate(samples):
                with Image.open(shot.files[n]) as image:
                    frame = image.convert('RGB').resize((384, 216), Image.Resampling.LANCZOS)
                result.paste(frame, (384*x, 248*y))
                draw.text((384*x+10, 248*y+220), f'{shot.name}   /   {n:04d}',
                          font=face(17, 560), fill='#ffe1b0')
        result.save(folder / f'Sheet-{offset//4+1:02d}-{group[0].name}.jpg',
                    quality=95, subsampling=0)


def probe(path, frames, chapters=None):
    raw = subprocess.check_output([tool('ffprobe'), '-v', 'error', '-show_streams', '-show_chapters',
                                   '-show_format', '-of', 'json', str(path)])
    info = json.loads(raw)
    video = [s for s in info['streams'] if s['codec_type'] == 'video']
    audio = [s for s in info['streams'] if s['codec_type'] == 'audio']
    if len(video) != 1 or (video[0]['width'], video[0]['height']) != FRAME:
        raise ValueError(f'{path.name} invalid cinema frame size')
    v = video[0]
    if (v['codec_name'], v.get('pix_fmt'), v.get('avg_frame_rate'), int(v['nb_frames'])) != (
            'h264', 'yuv420p', '30/1', frames):
        raise ValueError(f'{path.name} invalid clock or codec {v}')
    if chapters is not None:
        if len(audio) != 1 or len(info['chapters']) != len(chapters):
            raise ValueError(f'{path.name} invalid audio or chapter count')
        subs = [s for s in info['streams'] if s['codec_type'] == 'subtitle']
        if ([s.get('tags', {}).get('language') for s in subs] != ['eng', 'por']
                or any(s['disposition']['default'] or s['codec_name'] != 'mov_text' for s in subs)):
            raise ValueError(f'{path.name} expected two optional caption tracks')
        a = audio[0]
        if ((a['codec_name'], a['channels'], int(a['sample_rate'])) != ('aac', 2, RATE)
                or abs(float(a['duration'])-frames/FPS) > .06):
            raise ValueError(f'{path.name} invalid audio format or duration {a}')
        for (at, title), saved in zip(chapters, info['chapters']):
            if (abs(float(saved['start_time'])-at/FPS) > .002
                    or title != saved['tags']['title']):
                raise ValueError(f'{path.name} invalid chapter {saved}')
    return dict(frames=frames, duration=round(float(v['duration']), 3),
                dimensions=list(FRAME), fps=FPS, bytes=int(info['format']['size']))



def verify_delivery(path, captions, threads):
    """Decode the actual delivery streams, including both text tracks."""
    result = subprocess.run([
        tool('ffmpeg'), '-hide_banner', '-nostdin', '-nostats', '-xerror', '-threads', str(threads),
        '-filter_threads', '1', '-i', str(path), '-map', '0:v:0', '-map', '0:a:0',
        '-filter:a', 'ebur128=peak=true:framelog=verbose', '-f', 'null', '-'
    ], stderr=subprocess.PIPE)
    log = result.stderr.decode('utf-8', errors='replace')
    if result.returncode:
        raise ValueError(log[-1200:])
    stats = {'fully_decoded': True}
    for field, pattern in (('integrated_lufs', r'\bI:\s+([-\d.]+)\s+LUFS'),
                           ('peak_dbtp', r'Peak:\s+([-\d.]+)\s+dBFS')):
        values = re.findall(pattern, log)
        if not values:
            raise ValueError('Meter failed. Use FFmpeg with the ebur128 filter.')
        stats[field] = float(values[-1])
    if stats['peak_dbtp'] >= 0 or stats['integrated_lufs'] < -40:
        raise ValueError(f'Check the decoded mix {stats}')
    for i, original in enumerate(captions):
        exported = subprocess.check_output([tool('ffmpeg'), '-v', 'error', '-nostdin', '-xerror',
                                            '-i', str(path), '-map', f'0:s:{i}', '-f', 'srt', '-'])
        def cues(srt):
            # Include both timestamps so a missing initial silence or a
            # subtitle track drifting out of sync also fails delivery.
            return [s.strip() for s in srt.splitlines() if s and not s.isdigit()]
        expected = cues(original.read_text(encoding='utf-8'))
        if not expected or cues(exported.decode('utf-8-sig')) != expected:
            raise ValueError(f'Caption round trip failed for {original.name}')
    print(f"  Decoded {stats['integrated_lufs']} LUFS / {stats['peak_dbtp']} dBTP and both text tracks")
    return stats


def picture(shot, folder, lang, threads):
    """Cache only the picture. Rebuild the stereo edit on every run."""
    n = shot.length
    cache_key = f'{shot.digest}:{shot.start}:{shot.stop}:{lang}'
    sig = sha256(cache_key.encode())
    sig.update(getsource(picture).encode())
    # Include the typefaces and real pixels of this title. Revising a
    # Portuguese caption should not invalidate the English picture cache.
    mark = card(shot.name, lang)
    if mark is not None:
        sig.update(mark.tobytes())
    saved = folder / f'{shot.name}.hash'
    movie = folder / f'{shot.name}.mp4'
    if movie.is_file() and saved.is_file() and saved.read_text() == sig.hexdigest():
        try:
            probe(movie, n)
            print('  Cached', shot.name, flush=True)
            return movie
        except (ValueError, subprocess.CalledProcessError):
            pass
    print('  Encoding', shot.name, shot.start, 'to', shot.stop-1, flush=True)
    sources = ['-threads', threads, '-f', 'image2', '-framerate', FPS, '-start_number', shot.start,
               '-i', shot.sequence]
    chain = '[0:v]format=rgb24,setpts=PTS-STARTPTS'
    if mark is not None:
        drawing = folder / f'{shot.name}.png'
        mark.save(drawing)
        intro = 9 if shot.name != 'City' else 18
        end = min(n-20, 121 if shot.name == 'Arrival' else n if shot.name == 'City' else 85)
        sources.extend(['-framerate', FPS, '-i', drawing])
        chain += (f'[view];[1:v]format=rgba,loop=loop=-1:size=1:start=0,setpts=N/({FPS}*TB),'
                  f'fade=t=in:s={intro}:n=12:alpha=1,fade=t=out:s={end}:n=14:alpha=1[mark];'
                  '[view][mark]overlay=format=rgb:shortest=1')
    if shot.name == 'Arrival':
        chain += ',fade=t=in:s=0:n=12'
    if shot.name == 'City':
        chain += f',fade=t=out:s={n-23}:n=22'
    chain += ',scale=1920:1080:out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p[v]'
    temp = folder / f'{shot.name}-new.mp4'
    ffmpeg(*sources, '-filter_complex', chain, '-map', '[v]', '-an', '-frames:v', n,
           '-r', FPS, '-fps_mode', 'cfr', '-video_track_timescale', '30000', '-movie_timescale', '30000',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 16, '-threads', threads,
           '-profile:v', 'high', '-level:v', '4.1', '-pix_fmt', 'yuv420p',
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', temp)
    probe(temp, n)
    temp.replace(movie)
    saved.write_text(sig.hexdigest(), encoding='ascii')
    return movie


def headings(shots, folder, lang, names=None):
    chapters = []
    cursor = 0
    for shot in shots:
        book = names or (companion.CHAPTERS if shot.short else CHAPTERS)
        if shot.name in book or not chapters:
            title = book.get(shot.name, (shot.name, shot.name))[lang == 'pt']
            chapters.append((cursor, title))
        cursor += shot.length
    meta = folder / 'Chapters.ffmeta'
    title = 'Constantinopla 1150' if lang == 'pt' else 'Constantinople 1150'
    with meta.open('w', encoding='utf-8', newline='\n') as f:
        f.write(f';FFMETADATA1\ntitle={title}\nartist=@hugosantanna × @maulmota\n')
        for (start, title), (end, _) in zip(chapters, chapters[1:]+[(cursor, None)]):
            f.write(f'[CHAPTER]\nTIMEBASE=1/{FPS}\nSTART={start}\nEND={end}\ntitle={title}\n')
    return meta, chapters


def sequence_cuts(shots):
    for left, right in zip(shots, shots[1:]):
        windows = companion.WINDOWS if left.short else CUT
        if left.name == 'Bakery' and right.name == 'Pottery' and (left.start, left.stop) == windows[left.name]:
            left.tail = left.stop-BITE_CUT
            left.stop = BITE_CUT


def actions(shot, log, mix, strict):
    """Read the markers from this launch. A good frame count cannot prove a sale."""
    timings = {}
    for key, pattern in (
            ('greeting', r'film well greeting frame=(\d+)'),
            ('coin', r'film coin frame=(\d+)'),
            ('loaf', r'film bakery frame=(\d+) state=4 orders=1 coins=2'),
            ('bite', r'film bite frame=(\d+)'),
            ('lift', r'film lifted the jug frame=(\d+)'),
            ('throw', r'film released the jug frame=(\d+)'),
            ('break', r'film clay broke frame=(\d+) pieces=[1-9]\d*')):
        match = re.search(pattern, log)
        if match:
            timings[key] = int(match[1])
    if strict:
        check = {'Well': ['greeting'], 'Bakery': ['coin', 'loaf', 'bite'],
                 'Pottery': ['lift', 'throw', 'break']}.get(shot.name, [])
        previous = shot.start-1
        for key in check:
            limit = shot.stop+shot.tail if key == 'bite' else shot.stop
            if not previous < timings.get(key, -1) < limit:
                raise ValueError(f'{shot.name} missing {key} in the edit window')
            if key == 'bite' and shot.tail and timings[key] != shot.stop:
                raise ValueError('Bite timing changed. Review the Bakery cut before delivery')
            previous = timings[key]
        if shot.name == 'Reading':
            # Shipping writes result.txt. Development also logs this
            # observation. Accept identical copies, never contradictory ones.
            reads = set(re.findall(r'film read frame=(-?\d+) plaque=(-?\d+)', log))
            final = set(re.findall(r'film guide plaque=(-?\d+)', log))
            if len(reads) != 1 or final != {'14'}:
                raise ValueError('Missing or conflicting Senate House plaque evidence')
            frame, plaque = reads.pop()
            if plaque != '14' or not shot.start <= int(frame) < shot.stop-60:
                raise ValueError('Missing Senate House plaque or too little time to see it')
            timings['plaque'] = int(frame)
        if shot.name == 'Headland':
            hours = re.findall(r'film street frame=(\d+) evening=(\d+) late=(\d+)', log)
            if hours != [('0', '0', '0'), ('52', '1', '0'), ('124', '1', '1')]:
                raise ValueError('Missing upper street clock transition')
            if shot.start >= 52 or shot.stop <= 124:
                raise ValueError('Upper street cut omits a clock transition')
            timings.update(evening=52, late=124)
        if shot.name == 'Court':
            if 'FAILED palace court' in log or not re.search(r'(?m)^PASS palace court\s*$', log):
                raise ValueError('Missing palace court paving check')
            timings['court_paved'] = True
        if shot.name == 'Journal':
            if not re.search(r'(?m)^journal=5 focus=1 confirm=1\s*$', log):
                raise ValueError('Missing journal choice or confirmation')
            timings['choice'] = 'second, awaiting confirmation'
        if shot.name == 'Study' and 'PASS combat study' not in log:
            raise ValueError('Incomplete combat study')
        if shot.name == 'Fitting':
            if not re.search(r'(?m)^PASS equipment focus\b', log):
                raise ValueError('Incomplete equipment inspection')
            timings['equipment_focus'] = True
        if shot.name == 'Result' and 'bout review' in log:
            if 'FAILED bout review' in log or 'PASS bout review' not in log:
                raise ValueError('Incomplete bout review')
            timings['bout_review'] = True
        if shot.name in ('Balance', 'Knot'):
            if not re.search(rf'(?im)^PASS 3D evidence {shot.name}\s*$', log):
                raise ValueError(f'No settlement object found for {shot.name}')
            timings['settlement'] = shot.name.lower()
        if shot.name == 'TestAI':
            shown = [e for e in mix.get('events', []) if shot.start <= int(e['frame']) < shot.stop]
            moves = [e['kind'].lower() for e in shown if e.get('actor') == '1']
            if mix['native_mix'] != 'Yard.wav' or not set(moves) & {'wind', 'cast', 'swing', 'fire'}:
                raise ValueError('Missing trainer attack in TestAI')
            timings['trainer_actions'] = moves
            # The guide describes a blade sweeping past the player. An
            # input alone cannot tell us whether the dodge happened.
            dodged = next(((int(a['frame']), int(b['frame'])) for a in shown
                           if a['actor'] == '0' and a['kind'].lower() == 'dodge'
                           for b in shown if b['actor'] == '1' and b['kind'].lower() == 'miss'
                           and int(a['frame']) <= int(b['frame']) <= int(a['frame'])+12
                           and int(b['frame']) < 93), None)
            if not dodged:
                raise ValueError('Missing player dodge and trainer miss in TestAI')
            timings['dodge'], timings['miss'] = dodged
        # Confirm that each narrated action actually happened. A queued
        # attack during a reload can expire before the character is free.
        expected = {
            'Fitting': ['equip', 'equip'],
            'Talent': ['learn', 'learn'],
            'Magic': ['select'],
            'Train': ['select', 'select'],
            'Guard': ['parry', 'block'],
            'Bow': ['fire', 'impact', 'fire', 'impact', 'cast.frost'],
            'Spell': ['cast.ward', 'cast.flame', 'cast.frost', 'cast.storm', 'drink.blue'],
            'Result': ['down', 'win']
        }.get(shot.name, [])
        if shot.short:
            expected = companion.BEATS.get(shot.name, expected)
        if expected:
            if mix['native_mix'] != 'Yard.wav' and not (shot.name in ('Fitting', 'Talent', 'Magic', 'Train')
                    and mix['native_mix'] == 'Room.wav' and mix.get('menu_cues')):
                raise ValueError(f'Missing native yard recording for {shot.name}')
            audible = iter(e for e in mix.get('events', [])
                           if shot.start <= int(e['frame']) < shot.stop)
            timings['beats'] = []
            for wanted in expected:
                kind, _, spell = wanted.partition('.')
                hit = next((e for e in audible if e['kind'].lower() == kind and
                            (not spell or e['spell'].lower() == spell)), None)
                if hit is None:
                    raise ValueError(f'Missing or misordered {wanted} in {shot.name}')
                timings['beats'].append([wanted, int(hit['frame'])])
    return timings


def assemble(shots, folder, output, lang, threads, decode, require_events=False,
             *, picture_for=picture, chapter_names=None):
    rows, tracks = [], []
    cursor = 0
    tail = None
    for shot in shots:
        log = shot.notes()
        data, mix = sounds(shot, shot.start, shot.length+shot.tail, cursor*SPF, log)
        markers = actions(shot, log, mix, require_events)
        if tail is not None:
            blend(tail, data)
        tail = data[shot.length*SPF:] if shot.tail else None
        if shot.tail:
            mix['sound_end_exclusive'] = shot.stop+shot.tail
        tracks.append(data[:shot.length*SPF])
        rows.append(dict(take=shot.name, group=shot.folder.parent.name if shot.log else None,
                         markers=markers, at=cursor, frames=shot.length, first=shot.start,
                         end_exclusive=shot.stop, captured=shot.count, audio=mix))
        print(f"  {shot.name:11} {mix['native_mix']:24} {mix['rms']:.4f} RMS  "
              f"{len(mix.get('events', []))} yard cues, {len(mix['effects'])} district effects")
        cursor += shot.length
    stereo = folder / 'Mix.wav'
    report = export(stereo, tracks)
    report['captured_wavs'] = sum(r['audio']['native_mix'].endswith('.wav') for r in rows)
    report['native_assets'] = sorted({track for row in rows for track in row['audio']['tracks']} |
                                     {e[0] for row in rows for e in row['audio']['effects']})
    if report['samples'] != cursor*SPF:
        raise ValueError('Stereo sample count does not match frame count')
    print(f"  {report['captured_wavs']} recorded takes, {len(report['native_assets'])} "
          f"district sounds. {report['samples']} samples per channel", flush=True)
    listing = dict(shots=rows, audio=report, frames=cursor, fps=FPS, duration=cursor/FPS,
                   checked_events=bool(require_events))
    ledger = folder / 'reel.json'
    ledger.write_text(json.dumps(listing, indent=2, ensure_ascii=False), encoding='utf-8')
    if not output:
        return
    # Same pictures for an early partial edit and the finished programme.
    cache = folder.parent / ('Pictures-'+lang+('-short' if shots[0].short else ''))
    cache.mkdir(parents=True, exist_ok=True)
    playlist = cache / (folder.name+'.ffconcat')
    clips = [picture_for(s, cache, lang, threads) for s in shots]
    with playlist.open('w', encoding='ascii', newline='\n') as f:
        f.write('ffconcat version 1.0\n')
        for clip, shot in zip(clips, shots):
            f.write(f"file '{clip.name}'\nduration {shot.length/FPS:.9f}\n")
    tags, chapters = headings(shots, folder, lang, chapter_names)
    en, pt = captions(shots, folder)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.suffix.lower() != '.mp4' or output.resolve() in {p.resolve() for p in clips}:
        raise ValueError('Choose a .mp4 destination distinct from the individual takes')
    tmp = output.with_name(output.stem+'-pending.mp4')
    # ffconcat treats '#' as a fragment delimiter in the playlist URL.
    # A relative name keeps directories containing it usable on Windows.
    ffmpeg('-f', 'concat', '-safe', 1, '-i', playlist.name, '-i', stereo.resolve(),
           '-f', 'ffmetadata', '-i', tags.resolve(), '-i', en.resolve(), '-i', pt.resolve(),
           '-map', '0:v:0', '-map', '1:a:0', '-map', '3:s:0', '-map', '4:s:0',
           '-map_metadata', 2, '-map_chapters', 2, '-c:v', 'copy', '-c:a', 'aac',
           '-c:s', 'mov_text', '-disposition:s:0', '0', '-disposition:s:1', '0',
           '-metadata:s:s:0', 'language=eng', '-metadata:s:s:0', 'handler_name=English',
           '-metadata:s:s:1', 'language=por', '-metadata:s:s:1', 'handler_name=Português (Brasil)',
           '-b:a', '224k', '-ar', RATE, '-ac', '2', '-movflags', '+faststart', tmp.resolve(),
           cwd=cache)
    optional(tmp)
    listing['movie'] = probe(tmp, cursor, chapters)
    if decode:
        listing['movie'].update(verify_delivery(tmp, (en, pt), threads))
    listing['movie']['sha256'] = digest(tmp)
    listing['chapters'] = chapters
    ledger.write_text(json.dumps(listing, indent=2, ensure_ascii=False), encoding='utf-8')
    tmp.replace(output)
    print(f'{output}\n  {cursor} frames, {cursor/FPS:.3f} seconds, {len(chapters)} chapters.')


def main(argv=None):
    p = ArgumentParser(description=__doc__)
    p.add_argument('--plan', action='store_true', help='Print the shot list without reading any captures')
    source = p.add_mutually_exclusive_group()
    source.add_argument('--rushes', type=Path, default=DEFAULT/'Rushes')
    source.add_argument('--group', nargs='+', help='Native Yard.ps1 groups in descending priority')
    p.add_argument('--work', type=Path, default=DEFAULT/'Edit', help='Cache and diagnostic output directory')
    p.add_argument('--output', type=Path, help='Destination .mp4, defaults under Work/Film')
    p.add_argument('--lang', choices=['en', 'pt'], default='en', help='Cards and chapters only')
    p.add_argument('--only', nargs='+', choices=LENGTHS, help='Review or edit a subset in this order')
    p.add_argument('--journal', action='store_true', help='Include the optional narrative journal')
    p.add_argument('--reading', action='store_true', help='Include the interpretive guide at the Senate')
    p.add_argument('--partial', action='store_true', help='Skip absent or incomplete takes, report them')
    p.add_argument('--features', action='store_true', help='Include the guide, combat study, trainer and both outcomes')
    p.add_argument('--court', action='store_true', help='Extend the full tour with the guard court beyond the Chalke')
    duration = p.add_mutually_exclusive_group()
    duration.add_argument('--short', action='store_true', help='Gameplay-first companion with its own cut and captions')
    duration.add_argument('--extended', action='store_true', help='Include untrimmed leads and tails')
    p.add_argument('--dry-run', action='store_true', help='Check source sequence and build stereo only')
    p.add_argument('--sheets', action='store_true', help='Save review sheets of the original photographs')
    p.add_argument('--decode', action='store_true', help='Decode the entire edit before delivery')
    p.add_argument('--require-events', action='store_true', help='Verify the greeting, purchase, throw and combat cues')
    p.add_argument('--threads', type=int, choices=range(1, 17), default=3)
    args = p.parse_args(argv)
    if args.court and args.short:
        p.error('The palace court is only in the long cut')
    if args.court:
        args.features = True
    pickups = {'Balance', 'Knot', 'TestAI', 'Study', 'Fitting', 'Triumph', 'Weaver', 'Headland'}
    if not args.journal:
        pickups.add('Journal')
    if not args.reading:
        pickups.add('Reading')
    sequence = list(companion.WINDOWS) if args.short else [
        n for n in feature_order(args.court) if n not in pickups or args.features]
    names = list(args.only or sequence)
    if args.short and any(n not in companion.WINDOWS for n in names):
        p.error('A selected shot is absent from the short edit')
    if len(set(names)) != len(names):
        p.error('Duplicate takes')
    print(' '.join(f'{n} {LENGTHS[n]}' for n in names))
    frames = sum(LENGTHS[n] for n in names)
    print(f'{len(names)} takes, {frames} source frames at {FPS} fps, {frames/FPS:.3f} s')
    if args.plan:
        windows = companion.WINDOWS if args.short else {} if args.extended else CUT
        total = 0
        for index, name in enumerate(names):
            start, stop = windows.get(name, (0, LENGTHS[name]))
            if name == 'Bakery' and names[index+1:index+2] == ['Pottery'] and not args.extended:
                stop = BITE_CUT
            total += stop-start
        print(f'{total} selected frames, {total/FPS:.3f} s')
        return 0
    shots = []
    for name in names:
        try:
            root, log = find_group(args.group, name) if args.group else (args.rushes, None)
            shot = shot_at(root, name, args.extended, args.short)
            shot.log = log
            shots.append(shot)
        except (ValueError, OSError) as err:
            print(f'  {name:11} {err}', file=sys.stderr)
    if not shots or (len(shots) != len(names) and not args.partial):
        print('Waiting for complete takes. No movie written.', file=sys.stderr)
        return 2
    sequence_cuts(shots)
    label = args.lang + ('-short' if args.short else '-full' if args.extended else '')
    if [s.name for s in shots] != sequence:
        label += '-test'
    elif not (args.short or args.features):
        label += '-base'
    folder = args.work/label
    folder.mkdir(parents=True, exist_ok=True)
    if args.sheets:
        sheets(shots, folder)
    target = args.output or DEFAULT / f'Constantinople-1150-{label}.mp4'
    assemble(shots, folder, None if args.dry_run else target,
             args.lang, args.threads, args.decode, args.require_events)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.CalledProcessError) as err:
        sys.exit(str(err))
