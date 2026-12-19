"""Cut verified Unreal hunts into a 38- or 54-second development reel at game speed.

Use Yard.ps1 for each of Ferryman, Sentinel, Gryphon and Basilisk with the
same -Group, -Frames 240 -Step 1 -Clean -Mix -View Ringside. With --six,
record Archer and Hound too. The optional alternate group can contain any
subset captured with another camera. All audio stays on the primary take.
"""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO, StringIO
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

import numpy as np
from PIL import Image

import yard_hunt_art as art
import yard_reel as reel
from yard_armory import feather, picture
from yard_reel import FRAME, FPS
from yard_reel_audio import RATE, SPF, export, lay, native, rms, source_mix

SOURCE = reel.DISTRICT / 'Source/Regia/YardHunt.cpp'
COUNT, OPEN, CREDIT = 240, 75, 105
ARTIST = '@hugosantanna × @maulmota'
TIPS = {
    'Ferryman': ('fire', 'Sidestep the hook. Burn his bindings.',
                 'Desvie do gancho. Queime as amarras.'),
    'Sentinel': ('shock', 'Bash the shield. Shock the armour.',
                 'Golpeie o escudo. Use um raio na armadura.'),
    'Gryphon': ('pierce', 'Escape the storm. Strike with a spear.',
                'Fuja da tempestade. Ataque com uma lança.'),
    'Basilisk': ('frost', 'Block the bite. Slow it with frost.',
                 'Bloqueie a mordida. Use gelo contra o bote.'),
}
SIX_TIPS = {
    **TIPS,
    'Archer': ('crush', 'Dodge the arrow. Close in with a mace.',
               'Desvie da flecha. Avance com a maça.'),
    'Hound': ('cut', 'Guard the leap. Cut between the plates.',
              'Bloqueie o salto. Corte entre as placas.'),
}
HITS = ('impact', 'block', 'break', 'parry')
# The taller six-arch plate must clear the tab bar above the models
# and the bestiary ribbon below. Positions in a 1600 × 900 viewport.
PORTRAITS = (
    # Name, cue, native marker, wide crop, narrow crop
    ('Ferryman', 81, 'drowned ferryman', (803, 302, 220), (801, 304, 188)),
    ('Sentinel', 123, 'hollow sentinel', (826, 299, 310), (822, 325, 264)),
    ('Gryphon', 165, 'mosaic gryphon', (826, 326, 311), (834, 353, 264)),
    ('Basilisk', 207, 'cistern basilisk', (807, 299, 269), (807, 323, 232)),
    ('Archer', 249, 'ash archer', None, (802, 304, 216)),
    ('Hound', 291, 'kiln hound', None, (906, 332, 232)),
)


def frames(chapters):
    return OPEN + COUNT * len(chapters) + CREDIT


def catalogue(source, lang, six=False):
    """Bind translated names and counters to the current game roster."""
    tips = SIX_TIPS if six else TIPS
    names = r'TEXT\(\s*"([^"]+)"\s*\)\s*,\s*'
    pattern = r'\{\s*"(\w+)"\s*,\s*"(\w+)"\s*,\s*"\w+"\s*,\s*"(\w+)"\s*,\s*"\w+"\s*,\s*' + names*4
    entries = {}
    for key, weapon, weak, en, pt, trait, trait_pt in re.findall(pattern, source):
        shot = key.capitalize()
        if shot not in tips:
            continue
        if shot in entries or weak != tips[shot][0]:
            raise ValueError(f'Review {shot} counter and entry in YardHunt.cpp')
        localized = lang == 'pt'
        kind = (trait_pt if localized else trait).partition('/')[0].strip()
        entries[shot] = dict(shot=shot, weapon=weapon, weak=weak, kind=kind, name=pt if localized else en,
                             hint=tips[shot][2 if localized else 1])
    if entries.keys() != tips.keys():
        raise ValueError('Missing hunt names or traits in YardHunt.cpp')
    return {shot: entries[shot] for shot in tips}


def arguments(data):
    codec = 'utf-16' if data.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
    return data.decode(codec, errors='replace').lower().splitlines()


def flags(group, shot, data):
    """Acquisition flags are checked even when the output lives in the editor tree."""
    args = arguments(data)

    def values(key):
        return [a for a in args if a.partition('=')[0] == key]

    for flag in ('-yardfilm='+shot.lower(), '-yardgroup='+group.lower(), '-yardclean', '-yardstep=1',
                 f'-yardframes={COUNT}', '-resx=1920', '-resy=1080', '-usefixedtimestep', f'-fps={FPS}',
                 '-reviewmix', '-deterministicaudio', '-forcesound'):
        if values(flag.partition('=')[0]) != [flag]:
            raise ValueError(f'{group}/{shot} requires exactly one {flag}')
    view = values('-yardview')
    if (values('-nosound') or values('-yardnight') not in ([], ['-yardnight'])
            or view not in ([], ['-yardview=ringside'], ['-yardview=contact'])):
        raise ValueError(f'Conflicting audio, camera or lighting flags in {group}/{shot}')
    return (view[0].partition('=')[2] if view else 'player'), '-yardnight' in args


def timeline(entry, log, stamp, view):
    shot = entry['shot'].lower()
    lines = [s.strip().lower() for s in log.splitlines() if s.strip()]
    if stamp.strip().lower() != f'{shot}\t120\t{COUNT}':
        raise ValueError(f'Wrong shot or duration in {shot} stamps.tsv')
    for field, expected in [('camera=', [] if view == 'player' else ['camera='+view]),
                            ('pass ', ['pass hunt '+shot]), ('mixed=', ['mixed=1']),
                            ('complete=', ['complete=1']), ('failed', [])]:
        if [s for s in lines if s.startswith(field)] != expected:
            raise ValueError(f'Check {field.strip()} for {shot} in result.txt')
    if lines[-1] != 'complete=1':
        raise ValueError(f'Unfinished {shot} report')
    summary = [s for s in lines if s.startswith('creature=')]
    match = re.fullmatch(rf'creature={shot} parts=(\d+) moves=(\d+) hits=(\d+)/(\d+) parries=(\d+)/(\d+)',
                         summary[0]) if len(summary) == 1 else None
    if not match:
        raise ValueError(f'Missing native creature report for {shot}')
    parts, moves, us, them, ours, theirs = map(int, match.groups())
    if parts <= 12 or not moves or not us+them+ours+theirs:
        raise ValueError(f'Check creature model, AI and contact for {shot}')
    rows = [s.split() for s in lines if re.match(r'[+\-\d]', s)]
    if len(rows) != COUNT:
        raise ValueError(f'{shot} needs {COUNT} frame records')
    last_phase = 0
    for i, row in enumerate(rows):
        if (len(row) != 12 or row[0] != str(i) or row[6] != entry['weapon']
                or not all(math.isfinite(float(row[k])) and float(row[k]) >= 0 for k in (4, 5, 8, 9, 10))
                or float(row[4]) > 1 or float(row[8]) > 1 or not float(row[10])):
            raise ValueError(f'Unexpected {shot} status at frame {i}')
        phase = {'fight': 0, 'finish': 1, 'over': 2}.get(row[-1], -1)
        if (phase < last_phase or phase > last_phase+1 or (not i and phase)
                or row[1] != ('result' if phase == 2 else 'arena')):
            raise ValueError(f'Unexpected {shot} phase at frame {i}')
        last_phase = phase
    stats = dict(parts=parts, moves=moves, hits=[us, them], parries=[ours, theirs],
                 health_after=[float(rows[-1][5]), float(rows[-1][9])])
    return rows, stats


def footage(folder, shot):
    files = [folder/f'{shot}_{i:05d}.png' for i in range(COUNT)]
    if sorted(folder.glob(shot+'_*.png')) != files:
        raise ValueError(f'Expected exactly {COUNT} consecutive {shot} frames from zero at -Step 1')
    digest = sha256()
    for path in files:
        raw = path.read_bytes()
        if not raw.endswith(b'IEND\xaeB\x60\x82'):
            raise ValueError(f'Truncated PNG at {path.name}')
        with Image.open(BytesIO(raw)) as img:
            if img.format != 'PNG' or img.size != FRAME:
                raise ValueError(f'Expected 1920×1080 PNG at {path.name}')
            img.verify()
        digest.update(raw)
    return digest.hexdigest()


@dataclass
class Take:
    folder: Path
    shot: str
    view: str
    night: bool
    rows: list
    cues: list
    sound: np.ndarray
    receipt: dict

    def still(self, frame):
        if not 0 <= frame < COUNT:
            raise ValueError(f'{self.shot} has frames 0 through {COUNT-1}')
        with Image.open(self.folder/f'{self.shot}_{frame:05d}.png') as img:
            return img.convert('RGBA')


def load(group, entry):
    shot = entry['shot']
    home, runlog = reel.find_group([group], shot)
    folder = home/shot
    args = runlog.with_name('arguments.txt')
    view, night = flags(group, shot, args.read_bytes())
    rows, stats = timeline(entry, (folder/'result.txt').read_text(encoding='utf-8-sig'),
                           (folder/'stamps.tsv').read_text(encoding='utf-8-sig'), view)
    audio = {}
    sound = source_mix(folder, COUNT, audio)
    if audio.get('native_mix') != 'Yard.wav' or sound is None or len(sound) != COUNT*SPF:
        raise ValueError(f'Missing or silent native stereo Yard.wav in {group}/{shot}')
    cues = [(int(e['frame']), e['kind'].lower(), e['actor'], e['weapon'].lower(), e['spell'].lower(),
             int(e['frames']))
            for e in audio.pop('events') if int(e['frame']) >= 0]
    if not any(e[2] == '1' and e[1] in ('wind', 'charge', 'swing', 'cast') for e in cues):
        raise ValueError(f'No enemy action in {group}/{shot}')
    if not any(k in HITS and rms(sound[f*SPF:(f+4)*SPF]) > .0005 for f, k, *_ in cues):
        raise ValueError(f'No audible contact in {group}/{shot}')
    files = [folder/f for f in ('result.txt', 'Yard.wav', 'Yard.tsv', 'stamps.tsv')]
    receipt = dict(group=group, view=view, night=night, stats=stats, audio=audio,
                   files={p.name: reel.digest(p) for p in [args]+files},
                   png_sha256=footage(folder, shot))
    return Take(folder, shot, view, night, rows, cues, sound, receipt)


def angle(primary, alternate):
    """Never cut between different exchanges, even if the final HP matches."""
    if primary.shot != alternate.shot or primary.view == alternate.view or primary.night != alternate.night:
        raise ValueError(f'{primary.shot} needs a different angle on the same fight and light')
    if (primary.rows != alternate.rows or primary.cues != alternate.cues
            or primary.receipt['stats'] != alternate.receipt['stats']):
        raise ValueError(f'{primary.shot} action, HP or cue clocks differ between takes')
    # Enter the other angle ahead of the next strike. Keep both shots
    # at least 2.5 seconds. Prefer a parry or a shield break to a hit.
    weight = {'parry': 0, 'break': 0, 'block': 6, 'impact': 12, 'swing': 24, 'cast': 28}
    cuts = [(abs(f-135)+weight[k], f-13) for f, k, *_ in primary.cues
            if k in weight and 105 <= f <= 174]
    return min(cuts)[1] if cuts else COUNT//2


def choose_portrait(take, compact=False):
    """During a readable wind-up, frame the head on the opponent's side."""
    def quality(row):
        moves = {'heavy': 0, 'draw': 0, 'light': 1, 'cast': 1, 'move': 2, 'idle': 2.5, 'block': 3}
        return (moves.get(row[7], 7) + abs(float(row[8])-.23)*3 +
                abs(float(row[10])-179)/78 + (3 if row[-1] != 'fight' else 0))

    row = min(take.rows, key=quality)
    bird = take.shot == 'Gryphon'
    if take.view == 'ringside':
        if take.shot == 'Hound':
            return int(row[0]), 1210, 540, 510
        if take.shot == 'Archer':
            gap = float(row[10])
            span = max(285*16/9, gap+195)
            return int(row[0]), min(1650, 960+round(1920*.46*(gap-18)/span)), 459, 510
        # Ring camera looks 110 degrees off the line of attack. Approximate
        # projected root X with the same minimum span as FYard::UpdateCamera.
        gap = float(row[10])
        span = max((358 if bird else 285)*16/9, gap+195)
        center = 960+round(1920*.47*(gap-(70 if bird else 28))/span)
        width = (540 if bird else 456) if compact else (692 if bird else 582)
        return int(row[0]), min(1555, center), 476, width
    if take.view == 'contact':
        return int(row[0]), 1100, 545, 584 if compact else 774
    return int(row[0]), 1110, 468, 450 if compact else 582


def bestiary(group, six=False):
    """Optional native TestHunt portrait pass. Stay inside the character viewport."""
    home, runlog = reel.find_group([group], 'TestHunt')
    folder = home/'TestHunt'
    args = runlog.with_name('arguments.txt')
    flags = arguments(args.read_bytes())
    step = [s for s in flags if s.startswith('-yardstep=')]
    result = folder/'result.txt'
    lines = result.read_text(encoding='utf-8-sig').lower().splitlines()
    stamps = folder/'stamps.tsv'
    stamp = stamps.read_text(encoding='utf-8-sig').strip().lower()
    count = 666 if stamp == 'testhunt\t120\t666' else 546 if six or stamp == 'testhunt\t120\t546' else 432
    required = ['-yardfilm=testhunt', '-yardgroup='+group.lower(), f'-yardframes={count}']
    if (not lines or lines[-1] != 'complete=1' or any(s.startswith('failed') for s in lines)
            or [s for s in lines if s.startswith('complete=')] != ['complete=1']
            or stamp != f'testhunt\t120\t{count}'
            or any([v for v in flags if v.partition('=')[0] == k.partition('=')[0]] != [k] for k in required)
            or len(step) != 1 or step[0] not in ('-yardstep=1', '-yardstep=3', '-yardstep=6')):
        raise ValueError(f'Expected a completed {count}-frame TestHunt at step 1, 3 or 6 in {group}')
    step = int(step[0].partition('=')[2])
    hashes = {p.name: reel.digest(p) for p in (args, result, stamps)}
    plates = {}
    previous = -1
    for name, cue, caption, wide, narrow in PORTRAITS[:6 if count >= 546 else 4]:
        marker = f'pass {cue} {caption} portrait'
        if lines.count(marker) != 1 or lines.index(marker) <= previous:
            raise ValueError(f'Unverified {name} portrait')
        previous = lines.index(marker)
        if not six and wide is None:
            continue
        # For the longer pass use the same composition at every capture
        # step. Each portrait is steady three ticks before its check.
        frame = cue-3 if count >= 546 else cue - cue % step
        path = folder/f'TestHunt_{frame:05d}.png'
        with Image.open(path) as native_frame:
            if native_frame.format != 'PNG' or native_frame.size not in ((1600, 900), FRAME):
                raise ValueError(f'Expected 1600×900 or 1920×1080 at {path.name}')
            still = native_frame.convert('RGBA')
        crop = narrow if six else wide
        box = (frame, *(round(n*still.width/1600) for n in crop))
        plates[name] = (still, box, dict(group=group, shot='TestHunt', frame=frame,
                                        png_sha256=reel.digest(path), files=hashes))
    if count == 666:
        for marker in ('pass 333 bell keeper portrait', 'pass 348 select both guardians',
                       'pass 375 porphyry lion portrait', 'pass 405 return to solo'):
            if lines.count(marker) != 1 or lines.index(marker) <= previous:
                raise ValueError(f'Unverified guardian in {group}, expected {marker}')
            previous = lines.index(marker)
    if count >= 546:
        leave = f'pass {count-3} leave hunt on foot'
        if lines.count(leave) != 1 or lines.index(leave) <= previous:
            raise ValueError(f'Missing return to the street in {group}')
    return plates


@dataclass
class Chapter:
    label: dict
    main: Take
    second: Take
    cut: int
    portrait: tuple
    profile: Image.Image = None
    return_cut: int = COUNT

    def segments(self):
        """Half-open intervals shared by proof, receipt and final encode."""
        spans = [(self.main, 0, self.cut)]
        if self.second:
            spans.append((self.second, self.cut, self.return_cut))
            if self.return_cut < COUNT:
                spans.append((self.main, self.return_cut, COUNT))
        if (spans[-1][2] != COUNT or any(a >= b for _, a, b in spans)
                or (not self.second and self.return_cut != COUNT)):
            raise ValueError(f'Invalid camera sequence for {self.label["shot"]}')
        return spans

    def emblem(self, compact=False):
        frame, *box = self.portrait
        plate = self.profile if self.profile is not None else self.main.still(frame)
        return art.portrait(plate, box, self.label['weak'], compact)

    def report(self, idx):
        info = dict(**self.label, start=OPEN+idx*COUNT, end=OPEN+(idx+1)*COUNT,
                    portrait=self.portrait, primary=self.main.receipt,
                    camera=[dict(view=take.view, start=a, end=b) for take, a, b in self.segments()])
        if self.second:
            info.update(cut=self.cut, alternate=self.second.receipt)
            if self.return_cut != COUNT:
                info.update(return_cut=self.return_cut)
        return info


def plan(group, alternate, lang, crops, cuts, portraits=None, *, six=False, returns=None):
    entries = catalogue(SOURCE.read_text(encoding='utf-8-sig'), lang, six)
    returns = returns or {}
    unknown = (crops.keys() | cuts.keys() | returns.keys()) - entries.keys()
    if unknown:
        raise ValueError(f'Check shot selection or --six for {sorted(unknown)}')
    chapters = []
    profiles = bestiary(portraits, six) if portraits else {}
    if alternate and not re.fullmatch(r'[\w-]+', alternate, re.ASCII):
        raise ValueError('Invalid alternate take group')
    for shot, entry in entries.items():
        print(f"Reading {group}/{shot}", flush=True)
        primary = load(group, entry)
        other, split, back = None, COUNT, COUNT
        if alternate and (reel.DISTRICT/'Checks'/'Yard'/alternate/shot).exists():
            other = load(alternate, entry)
            split = angle(primary, other)
            if shot in cuts:
                split = cuts[shot][0]
                if not 1 <= split < COUNT:
                    raise ValueError(f'Cut outside {shot} take')
            if shot in returns:
                back = returns[shot][0]
                if not split < back < COUNT:
                    raise ValueError(f'Return cut for {shot} must be after frame {split} and before {COUNT}')
        elif shot in cuts or shot in returns:
            raise ValueError(f'No alternate camera for {shot}')
        crop = crops.get(shot) or choose_portrait(primary, six)
        still = None
        if shot in profiles and shot not in crops:
            still, crop, entry['bestiary'] = profiles[shot]
        chapters.append(Chapter(entry, primary, other, split, crop, still, back))
    if alternate and not any(c.second for c in chapters):
        raise ValueError(f'No matching shots in {alternate}')
    return chapters


def soundtrack(chapters, path):
    """Use the original stereo combat render at real speed, with short click guards.

    A quiet district bed and its metal cues accompany just the opening and
    closing inscriptions. Camera changes never duplicate a voice or a hit.
    """
    total = frames(chapters)
    full = np.zeros((total*SPF, 2), np.float32)
    for i, chapter in enumerate(chapters):
        lay(full, feather(chapter.main.sound, .011), SPF*(OPEN+i*COUNT))
    for at, size, accent in [(0, OPEN, 'Clink'), (total-CREDIT, CREDIT, 'Tap_metal')]:
        title = np.zeros((size*SPF, 2), np.float32)
        for name, gain, start in [('LoopBreeze', .008, 0), ('LoopCourt', .004, 0), (accent, .009, 9)]:
            sample = native(name)
            lay(title, sample * (gain/max(.001, rms(sample))), start*SPF)
        lay(full, feather(title, .24), at*SPF)
    return export(path, [full])


def arches(chapters):
    compact = len(chapters) == 6
    for i, chapter in enumerate(chapters):
        mark = chapter.emblem(compact)
        gap = 300 if compact else 452
        x = (FRAME[0] - mark.width - gap*(len(chapters)-1))//2 + i*gap
        yield mark, x, 110 if compact else 80


def card(chapters, lang, end):
    return art.card(lang, end, tuple(c.label['weak'] for c in chapters))


def proof(chapters, lang, path):
    """Make a title and framing check before investing in a full encode."""
    sheet = Image.new('RGB', (1920, 540+270*len(chapters)), art.INK[:3])
    intro = card(chapters, lang, False)
    for mark, x, y in arches(chapters):
        intro.alpha_composite(mark, (x, y))
    for i, layer in enumerate((intro, card(chapters, lang, True))):
        sheet.paste(layer.resize((960, 540), Image.Resampling.LANCZOS), (960*i, 0))
    for idx, chapter in enumerate(chapters):
        mark = art.lower(idx, chapter.label)
        pose = chapter.portrait[0] if chapter.profile is None else 85
        spans = chapter.segments()
        last = chapter.return_cut if chapter.return_cut < COUNT else COUNT-32
        for k, f in enumerate((39, pose, chapter.cut if chapter.second else 154, last)):
            shot = next(take for take, a, b in spans if a <= f < b)
            image = shot.still(f)
            if not k:
                image.alpha_composite(mark, (0, FRAME[1]-mark.height))
            sheet.paste(image.resize((480, 270), Image.Resampling.LANCZOS), (480*k, 540+270*idx))
        if chapter.profile is None:
            print(f"  --portrait {chapter.main.shot}:"+':'.join(map(str, chapter.portrait)))
    with path.open('xb') as out:
        sheet.save(out, 'PNG')
    print(path)


def title(stage, chapters, lang, threads, end=False):
    file = stage/'card.png'
    card(chapters, lang, end).save(file)
    inputs = ['-framerate', FPS, '-i', file]
    loop = f'format=rgba,loop=loop=-1:size=1:start=0,setpts=N/({FPS}*TB)'
    graph = '[0:v]'+loop
    if not end:
        for j, (emblem, x, y) in enumerate(arches(chapters), 1):
            file = stage/f'arch-{j}.png'
            emblem.save(file)
            inputs += ['-framerate', FPS, '-i', file]
            graph += (f'[base{j}];[{j}:v]{loop},fade=t=in:s={j*4-3}:n=11:alpha=1[mark{j}];'
                      f'[base{j}][mark{j}]overlay=x={x}:y={y}:format=rgb')
    graph += ',format=rgb24,fade=t=in:s=0:n=7'
    if end:
        graph += f',fade=t=out:s={CREDIT-14}:n=13'
    return picture(stage, 'end' if end else 'open', CREDIT if end else OPEN, threads, inputs, graph)


def action(stage, chapter, i, threads):
    sources = []
    graph = ''
    segments = chapter.segments()
    for j, (shot, first, last) in enumerate(segments):
        sources += ['-threads', threads, '-framerate', FPS, '-start_number', first,
                    '-start_number_range', 1, '-i', shot.folder/f'{shot.shot}_%05d.png']
        graph += f'[{j}:v]trim=end_frame={last-first},format=rgb24,setpts=PTS-STARTPTS'
        if chapter.second:
            graph += f'[piece{j}];'
    if chapter.second:
        graph += ''.join(f'[piece{j}]' for j in range(len(segments)))
        graph += f'concat=n={len(segments)}:v=1:a=0,fps={FPS}'
    mark = stage/'lower.png'
    art.lower(i, chapter.label).save(mark)
    sources += ['-framerate', FPS, '-i', mark]
    graph += (f'[cut];[{len(segments)}:v]format=rgba,loop=loop=-1:size=1:start=0,setpts=N/({FPS}*TB),'
              'fade=t=in:s=5:n=11:alpha=1,fade=t=out:s=107:n=14:alpha=1[plate];'
              '[cut][plate]overlay=x=0:y=H-h:format=rgb:shortest=1')
    return picture(stage, chapter.main.shot, COUNT, threads, sources, graph)


def metadata(chapters, lang):
    pt = lang == 'pt'
    name = 'Constantinopla 1150 · A Caçada' if pt else 'Constantinople 1150 · The Hunt'
    rows = [';FFMETADATA1', 'title='+name, 'artist='+ARTIST, 'comment=Unreal Engine · Development build']
    marks = [(0, OPEN, 'A Caçada' if pt else 'The Hunt')]
    for i, c in enumerate(chapters):
        marks.append((OPEN+i*COUNT, OPEN+(i+1)*COUNT, c.label['name']))
    total = frames(chapters)
    marks.append((total-CREDIT, total, 'Controles' if pt else 'Controls'))
    for start, stop, label in marks:
        text = re.sub(r'([\\=;#])', r'\\\1', label)
        rows += ['[CHAPTER]', f'TIMEBASE=1/{FPS}', f'START={start}', f'END={stop}', 'title='+text]
    return '\n'.join(rows)+'\n', marks


def verify(path, marks, threads):
    total = marks[-1][1]
    stats = reel.probe(path, total)
    raw = subprocess.check_output([reel.tool('ffprobe'), '-v', 'error', '-show_streams', '-show_format',
                                   '-show_chapters', '-of', 'json', str(path)])
    info = json.loads(raw)
    audio = [s for s in info['streams'] if s['codec_type'] == 'audio']
    if (len(audio) != 1 or audio[0]['codec_name'] != 'aac' or audio[0]['channels'] != 2
            or int(audio[0]['sample_rate']) != RATE or abs(float(audio[0]['start_time'])) > .001
            or abs(float(audio[0]['duration'])-total/FPS) > .022):
        raise ValueError('Expected one aligned 48 kHz stereo track')
    if info['format'].get('tags', {}).get('artist') != ARTIST or len(info['chapters']) != len(marks):
        raise ValueError('Missing credits or chapters')
    for (begin, end, label), saved in zip(marks, info['chapters']):
        if (saved.get('tags', {}).get('title') != label or abs(float(saved['start_time'])-begin/FPS) > .002
                or abs(float(saved['end_time'])-end/FPS) > .002):
            raise ValueError('Chapter title or timing mismatch for '+label)
    with redirect_stdout(StringIO()):
        stats.update(reel.verify_delivery(path, (), threads))
    stats.update(sha256=reel.digest(path))
    return stats


def encode(chapters, lang, threads, output):
    receipt = output.with_suffix('.json')
    ledger = dict(artist=ARTIST, language=lang, source_sha256=reel.digest(SOURCE),
                  chapters=[c.report(i) for i, c in enumerate(chapters)])
    with TemporaryDirectory(prefix='Hunt-', dir=output.parent) as work:
        stage = Path(work)
        audio, movie = stage/'Mix.wav', stage/'Hunt.mp4'
        ledger['audio'] = soundtrack(chapters, audio)
        clips = [title(stage, chapters, lang, threads)]
        for i, c in enumerate(chapters):
            moves = ' → '.join(f'{take.view} at {a}' for take, a, _ in c.segments())
            print(f"  {c.label['name']} · {moves}", flush=True)
            clips.append(action(stage, c, i, threads))
        clips.append(title(stage, chapters, lang, threads, end=True))
        content, marks = metadata(chapters, lang)
        (stage/'Chapters.txt').write_text(content, encoding='utf-8')
        (stage/'Clips.txt').write_text('\n'.join(clips)+'\n', encoding='ascii')
        # An absolute playlist under a folder containing '#' loses its
        # directory in ffconcat's URL parser. Resolve clips from their own folder.
        reel.ffmpeg('-f', 'concat', '-safe', 1, '-i', 'Clips.txt', '-i', audio.resolve(),
                    '-f', 'ffmetadata', '-i', 'Chapters.txt', '-map', '0:v', '-map', '1:a',
                    '-map_metadata', 2, '-map_chapters', 2, '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '224k', '-ar', RATE, '-ac', 2, '-movflags', '+faststart',
                    '-video_track_timescale', 30000, '-movie_timescale', 30000, movie.resolve(), cwd=stage)
        ledger['movie'] = verify(movie, marks, threads)
        if output.exists() or receipt.exists():
            raise ValueError('Output changed during rendering. Choose a new name.')
        # Exclusive output even if a second encoder finished while we were working.
        with output.open('xb') as dst:
            with receipt.open('x', encoding='utf-8') as report:
                report.write(json.dumps(ledger, ensure_ascii=False, indent=2)+'\n')
                with movie.open('rb') as src:
                    while block := src.read(1024*1024):
                        dst.write(block)
    print(f"{output} · {frames(chapters)/FPS:g} s · {ledger['movie']['integrated_lufs']} LUFS · "
          f"{ledger['movie']['peak_dbtp']} dBTP")
    return ledger


def options(items, size):
    result = {}
    for item in items:
        key, *numbers = item.split(':')
        key = key.capitalize()
        if key not in SIX_TIPS or key in result or len(numbers) != size:
            raise ValueError(f'Check the shot name and values in {item!r}')
        result[key] = tuple(map(int, numbers))
    return result


def main(argv=None):
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--group', required=True)
    parser.add_argument('--alternate', help='Optional matched camera group, all or selected shots')
    parser.add_argument('--six', action='store_true', help='Include the Ash Archer and Kiln Hound')
    parser.add_argument('--bestiary', help='TestHunt portraits from 666 or 546 frames. Legacy 432 only for four hunts.')
    parser.add_argument('--output', type=Path, required=True, help='New MP4 and matching JSON receipt')
    parser.add_argument('--lang', choices=('en', 'pt'), default='en')
    parser.add_argument('--threads', type=int, choices=range(1, 17), default=3)
    parser.add_argument('--proof', action='store_true', help='Only write a framing sheet next to the MP4 path')
    parser.add_argument('--portrait', action='append', default=[], metavar='SHOT:FRAME:X:Y:WIDTH',
                        help='Override a portrait with a primary take crop. Example Gryphon:108:1160:490:690')
    parser.add_argument('--cut', action='append', default=[], metavar='SHOT:FRAME',
                        help='First frame shown from second camera, e.g. Sentinel:146')
    parser.add_argument('--return-cut', action='append', default=[], metavar='SHOT:FRAME',
                        help='First frame back at the primary camera, e.g. Ferryman:152')
    args = parser.parse_args(argv)
    out = args.output.absolute()
    sheet = out.with_name(out.stem+'-proof.png')
    if out.suffix.lower() != '.mp4' or not out.stem:
        raise ValueError('Choose a new .mp4 path for --output')
    if (sheet.exists() if args.proof else out.exists() or out.with_suffix('.json').exists()):
        raise ValueError('Output already exists. Choose a new name.')
    chapters = plan(args.group, args.alternate, args.lang, options(args.portrait, 4), options(args.cut, 1),
                    args.bestiary, six=args.six, returns=options(args.return_cut, 1))
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.proof:
        proof(chapters, args.lang, sheet)
    else:
        encode(chapters, args.lang, args.threads, out)


if __name__ == '__main__':
    try:
        main()
    except (EOFError, OSError, ValueError, wave.Error, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
