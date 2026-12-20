"""Assemble two verified 360-frame Unreal fights into The Last Crossing.

Capture Keeper and Lion with Yard.ps1 at -Frames 360 -Step 1 -Clean -Mix
-View Ringside, then optionally capture one or both again with -View Player.
Only the primary camera supplies fight audio. Use --proof to check the two
title cards, portrait crops, camera handoffs and phase changes before export.
"""
from argparse import ArgumentParser
from contextlib import ExitStack
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

import numpy as np
from PIL import Image

import yard_crossing_art as art
import yard_hunt_film as hunt
import yard_reel as reel
from yard_armory import feather, picture
from yard_reel import FRAME, FPS
from yard_reel_audio import RATE, SPF, export, lay, native, rms, source_mix

SOURCE = hunt.SOURCE
COUNT, OPEN, CREDIT = 360, 90, 90
TOTAL = OPEN + 2*COUNT + CREDIT
BOSSES = {
    'Keeper': ('storm', 'fire', 'Dodge the storm. Strike with fire.',
               'Desvie da tempestade. Ataque com fogo.'),
    'Lion': ('frost', 'crush', 'Avoid the frost. Strike with a mace.',
             'Desvie do gelo. Ataque com uma maça.'),
}


def catalogue(text, lang):
    """Read the same translated names, attacks and weaknesses as the game."""
    fields = r'"(\w+)"\s*,\s*'
    names = r'TEXT\(\s*"([^"]+)"\s*\)\s*,\s*'
    found = {}
    for key, weapon, spell, weak, _, en, pt in re.findall(r'\{\s*'+fields*5+names*2, text):
        shot = key.capitalize()
        if shot not in BOSSES:
            continue
        if shot in found or weapon != 'mace' or (spell, weak) != BOSSES[shot][:2]:
            raise ValueError(f'Review {shot} names, weapon, spell and weakness in YardHunt.cpp')
        found[shot] = dict(shot=shot, weapon=weapon, spell=spell, weak=weak,
                           name=pt if lang == 'pt' else en, hint=BOSSES[shot][3 if lang == 'pt' else 2])
    if found.keys() != BOSSES.keys():
        raise ValueError('Expected Keeper and Lion in YardHunt.cpp')
    return [found[key] for key in BOSSES]


def settings(group, shot, data, view):
    args = hunt.arguments(data)
    required = ['-yardfilm='+shot.lower(), '-yardgroup='+group.lower(), '-yardclean', '-yardstep=1',
                f'-yardframes={COUNT}', '-resx=1920', '-resy=1080', '-usefixedtimestep', f'-fps={FPS}',
                '-reviewmix', '-deterministicaudio', '-forcesound']
    for option in required:
        key = option.partition('=')[0]
        if [a for a in args if a.partition('=')[0] == key] != [option]:
            raise ValueError(f'{group}/{shot} requires exactly one {option}')
    # The launcher omits -YardView on the player's camera.
    camera = [a for a in args if a.partition('=')[0] == '-yardview']
    if camera != (['-yardview=ringside'] if view == 'ringside' else []):
        raise ValueError(f'{group}/{shot} requires the {view} camera')
    light = [a for a in args if a.partition('=')[0] == '-yardnight']
    if light not in ([], ['-yardnight']) or any(a.partition('=')[0] == '-nosound' for a in args):
        raise ValueError(f'Conflicting sound or lighting flags in {group}/{shot}')
    return bool(light)


def timeline(label, log, stamp, view):
    key = label['shot'].lower()
    lines = [s.strip().lower() for s in log.splitlines() if s.strip()]
    if stamp.strip().lower() != f'{key}\t120\t{COUNT}':
        raise ValueError(f'Expected 120 warm-up and {COUNT} recorded frames for {key}')
    for field, expected in [('camera=', [] if view == 'player' else ['camera='+view]),
                            ('pass ', ['pass hunt '+key]), ('mixed=', ['mixed=1']),
                            ('complete=', ['complete=1']), ('failed', [])]:
        if [s for s in lines if s.startswith(field)] != expected:
            raise ValueError(f'Check {field.strip()} in {key}/result.txt')
    summary = [s for s in lines if s.startswith('creature=')]
    pattern = (rf'creature={key} parts=(\d+) moves=(\d+) hits=(\d+)/(\d+) '
               r'parries=(\d+)/(\d+) awakenframe=(\d+)')
    match = re.fullmatch(pattern, summary[0]) if len(summary) == 1 else None
    if not match or lines[-1] != 'complete=1':
        raise ValueError(f'Incomplete {key} report or missing positive awakenFrame')
    parts, moves, us, them, ours, theirs, awaken = map(int, match.groups())
    if parts <= 12 or not moves or not us+them+ours+theirs or not 0 < awaken < COUNT:
        raise ValueError(f'Check {key} body, AI, contact and awakenFrame')
    rows = [s.split() for s in lines if re.match(r'[+\-\d]', s)]
    if len(rows) != COUNT:
        raise ValueError(f'Expected {COUNT} consecutive status rows for {key}')
    phase = 0
    for i, row in enumerate(rows):
        if (len(row) != 12 or row[0] != str(i) or row[6] != label['weapon']
                or not all(math.isfinite(float(row[k])) and float(row[k]) >= 0 for k in (4, 5, 8, 9, 10))
                or float(row[4]) > 1 or float(row[8]) > 1 or not float(row[10])):
            raise ValueError(f'Invalid {key} status at frame {i}')
        state = {'fight': 0, 'finish': 1, 'over': 2}.get(row[-1], -1)
        if not phase <= state <= phase+1 or (not i and state) or row[1] != ('result' if state == 2 else 'arena'):
            raise ValueError(f'Invalid {key} phase at frame {i}')
        phase = state
    if not 0 < float(rows[awaken][9]) < float(rows[awaken-1][9]):
        raise ValueError(f'{key} awakenFrame requires a nonlethal hit')
    return rows, dict(parts=parts, moves=moves, hits=[us, them], parries=[ours, theirs],
                      awakenFrame=awaken, health_after=[float(rows[-1][5]), float(rows[-1][9])])


def audio(folder, awaken):
    details = {}
    sound = source_mix(folder, COUNT, details)
    if details.get('native_mix') != 'Yard.wav' or sound is None or len(sound) != COUNT*SPF:
        raise ValueError(f'Expected an audible native stereo Yard.wav in {folder}')
    events = [(int(e['frame']), e['kind'].lower(), e['actor'], e['weapon'].lower(),
               e['spell'].lower(), int(e['frames'])) for e in details.pop('events')]
    if not any(f >= 0 and a == '1' and k in ('wind', 'charge', 'swing', 'cast') for f, k, a, *_ in events):
        raise ValueError(f'No boss action in {folder}')
    if not any(f >= 0 and k in hunt.HITS and rms(sound[f*SPF:(f+4)*SPF]) > .0005 for f, k, *_ in events):
        raise ValueError(f'No audible contact in {folder}')
    cues = [e for e in events if e[1] == 'awaken']
    if (len(cues) != 1 or cues[0][2] != '1' or abs(cues[0][0]-awaken) > 1 or cues[0][0] <= 0
            or cues[0][-1] != 33280 or rms(sound[awaken*SPF:(awaken+24)*SPF]) <= .0005):
        raise ValueError(f'Expected one aligned 1.04 s boss awakening in {folder}/Yard.tsv')
    details['awakenFrame'] = cues[0][0]
    return sound, events, details


def footage(folder, shot):
    files = [folder/f'{shot}_{i:05d}.png' for i in range(COUNT)]
    if sorted(folder.glob(shot+'_*.png')) != files:
        raise ValueError(f'Expected exactly {COUNT} consecutive {shot} frames from zero')
    digest = sha256()
    opening, changed = None, False
    for path in files:
        raw = path.read_bytes()
        if not raw.endswith(b'IEND\xaeB\x60\x82'):
            raise ValueError(f'Truncated PNG at {path}')
        with Image.open(BytesIO(raw)) as image:
            if image.format != 'PNG' or image.size != FRAME:
                raise ValueError(f'Expected a 1920×1080 PNG at {path}')
            image.verify()
        digest.update(raw)
        if opening is None:
            opening = raw
        elif not changed:
            changed = raw != opening
    if not changed:
        raise ValueError(f'All recorded {shot} frames are identical')
    return digest.hexdigest()


class Take(hunt.Take):
    def still(self, frame):
        if not 0 <= frame < COUNT:
            raise ValueError(f'{self.shot} has frames 0 to {COUNT-1}')
        with Image.open(self.folder/f'{self.shot}_{frame:05d}.png') as image:
            return image.convert('RGBA')

    @property
    def awaken(self):
        return self.receipt['stats']['awakenFrame']


def load(group, label, view):
    shot = label['shot']
    home, log = reel.find_group([group], shot)
    folder, args = home/shot, log.with_name('arguments.txt')
    print(f'Reading {group}/{shot} · {view}', flush=True)
    night = settings(group, shot, args.read_bytes(), view)
    rows, stats = timeline(label, (folder/'result.txt').read_text(encoding='utf-8-sig'),
                           (folder/'stamps.tsv').read_text(encoding='utf-8-sig'), view)
    sound, events, details = audio(folder, stats['awakenFrame'])
    files = [folder/f for f in ('result.txt', 'Yard.wav', 'Yard.tsv', 'stamps.tsv')]
    receipt = dict(group=group, view=view, night=night, stats=stats, audio=details,
                   files={p.name: reel.digest(p) for p in [args]+files}, png_sha256=footage(folder, shot))
    return Take(folder, shot, view, night, rows, events, sound, receipt)


def insert(main):
    """Keep the transformation and fall in the wide view. Prefer an exchange in the longer gap."""
    finish = next((int(row[0]) for row in main.rows if row[-1] != 'fight'), COUNT)
    limit = min(COUNT-32, finish-5)
    first = max(1, min(48, main.awaken-65))
    windows = [(first, min(limit, main.awaken-20)), (max(48, main.awaken+45), limit)]
    lo, hi = max(windows, key=lambda ab: ab[1]-ab[0])
    if hi-lo < 2:
        raise ValueError(f'Choose a manual --cut for the short {main.shot} exchange')
    span = min(107, hi-lo)
    actions = [f for f, k, *_ in main.cues if k in hunt.HITS and lo+15 <= f < hi-12]
    center = (lo+hi)//2
    action = min(actions, key=lambda f: abs(f-center)) if actions else center
    start = min(hi-span, max(lo, action-span//2))
    return start, start+span


@dataclass
class Fight:
    label: dict
    main: Take
    portrait: tuple
    player: Take = None
    cut: int = COUNT
    back: int = COUNT
    source_sha256: str = ''

    def segments(self):
        spans = [(self.main, 0, self.cut)]
        if self.player:
            spans.append((self.player, self.cut, self.back))
            if self.back < COUNT:
                spans.append((self.main, self.back, COUNT))
        if spans[-1][2] != COUNT or any(a >= b for _, a, b in spans) or self.back > COUNT:
            raise ValueError(f'Invalid camera range for {self.main.shot}')
        return spans

    def still(self, frame):
        return next(t for t, a, b in self.segments() if a <= frame < b).still(frame)

    def report(self, idx):
        start = OPEN+idx*COUNT
        return dict(**self.label, start=start, end=start+COUNT, portrait=self.portrait,
                    awaken_movie_frame=start+self.main.awaken, primary=self.main.receipt,
                    alternate=self.player.receipt if self.player else None,
                    camera=[dict(view=t.view, start=a, end=b) for t, a, b in self.segments()])


def plan(group, alternate, lang, crops, cuts, returns):
    source = SOURCE.read_bytes()
    labels = catalogue(source.decode('utf-8-sig'), lang)
    if any(not re.fullmatch(r'[\w-]+', s, re.ASCII) for s in (group, alternate) if s is not None):
        raise ValueError('Invalid take group')
    fights = []
    for label in labels:
        shot = label['shot']
        main = load(group, label, 'ringside')
        crop = crops.get(shot) or art.choose(main)
        art.box(*crop[1:])
        if not 0 <= crop[0] < COUNT:
            raise ValueError(f'Invalid {shot} portrait frame')
        fight = Fight(label, main, crop, source_sha256=sha256(source).hexdigest())
        if alternate and (reel.DISTRICT/'Checks'/'Yard'/alternate/shot).exists():
            fight.player = load(alternate, label, 'player')
            hunt.angle(main, fight.player)  # Check every status and cue before selecting the insert.
            if main.receipt['png_sha256'] == fight.player.receipt['png_sha256']:
                raise ValueError(f'{shot} alternate has the same pictures as the primary')
            if shot in cuts:
                fight.cut = cuts[shot][0]
            else:
                fight.cut, fight.back = insert(main)
            if shot in returns:
                fight.back = returns[shot][0]
            if shot in returns and fight.back == COUNT:
                raise ValueError(f'{shot} return cut must precede frame {COUNT}')
        elif shot in cuts or shot in returns:
            raise ValueError(f'No matching Player take for {shot}')
        fight.segments()
        fights.append(fight)
    if alternate and not any(c.player for c in fights):
        raise ValueError(f'No matching fights in {alternate}')
    return fights


def proof(fights, lang, hints, path):
    sheet = Image.new('RGB', (1920, 1080))
    for side in (0, 1):
        card = art.card(fights, lang, bool(side))
        sheet.paste(card.resize((960, 540), Image.Resampling.LANCZOS), (960*side, 0))
    for i, fight in enumerate(fights):
        # Include the first Player frame and the return to Ringside, where available.
        watch = (32, fight.cut if fight.player else 108, min(COUNT-1, fight.main.awaken+13),
                 fight.back if fight.back < COUNT else COUNT-27)
        for j, frame in enumerate(watch):
            still = fight.still(frame)
            if j == 0:
                label = art.lower(i, fight.label, hints)
                still.alpha_composite(label, (0, FRAME[1]-label.height))
            sheet.paste(still.resize((480, 270), Image.Resampling.LANCZOS), (480*j, 540+i*270))
        print(f"  --portrait {fight.main.shot}:"+':'.join(map(str, fight.portrait)))
        print(f"  Phase change at {fight.main.awaken}, proof frames {watch}")
    with path.open('xb') as out:
        sheet.save(out, 'PNG')
    print(path)


def soundtrack(fights, path):
    """A metal tap over district ambience on each card. Only the original Ringside mix in combat."""
    full = np.zeros((TOTAL*SPF, 2), np.float32)
    for i, fight in enumerate(fights):
        lay(full, feather(fight.main.sound, .011), (OPEN+i*COUNT)*SPF)
    for at, size, accent in ((0, OPEN, 'Clink'), (TOTAL-CREDIT, CREDIT, 'Tap_metal')):
        plate = np.zeros((size*SPF, 2), np.float32)
        for name, gain, start in (('LoopBreeze', .007, 0), ('LoopCourt', .004, 0), (accent, .01, 13)):
            sound = native(name)
            lay(plate, sound*(gain/max(.001, rms(sound))), start*SPF)
        lay(full, feather(plate, .21), at*SPF)
    return export(path, [full])


def title(stage, fights, lang, threads, end=False):
    count, name = (CREDIT, 'credits') if end else (OPEN, 'title')
    base, lettering = art.layers(fights, lang, end)
    inputs = []
    for image, file in ((base, 'ground.png'), (lettering, 'type.png')):
        image.save(stage/file)
        inputs.extend(['-framerate', FPS, '-i', stage/file])
    hold = f'format=rgba,loop=loop=-1:size=1:start=0,setpts=N/({FPS}*TB)'
    graph = (f'[0:v]{hold},fade=t=in:s=0:n=7[ground];[1:v]{hold},fade=t=in:s=5:n=13:alpha=1[type];'
             '[ground][type]overlay=format=rgb,format=rgb24')
    if end:
        graph += f',fade=t=out:s={count-16}:n=15'
    return picture(stage, name, count, threads, inputs, graph)


def action(stage, fight, index, hints, threads):
    spans = fight.segments()
    inputs, graph = [], ''
    for i, (take, first, last) in enumerate(spans):
        inputs.extend(['-threads', threads, '-framerate', FPS, '-start_number', first,
                       '-start_number_range', 1, '-i', take.folder/f'{take.shot}_%05d.png'])
        graph += f'[{i}:v]trim=end_frame={last-first},format=rgb24,setpts=PTS-STARTPTS[p{i}];'
    graph += ''.join(f'[p{i}]' for i in range(len(spans)))
    graph += f'concat=n={len(spans)}:v=1:a=0,fps={FPS}[fight];'
    plate = stage/'mark.png'
    art.lower(index, fight.label, hints).save(plate)
    inputs.extend(['-framerate', FPS, '-i', plate])
    fade = 97 if hints else 63
    graph += (f'[{len(spans)}:v]format=rgba,loop=loop=-1:size=1:start=0,setpts=N/({FPS}*TB),'
              f'fade=t=in:s=3:n=9:alpha=1,fade=t=out:s={fade}:n=11:alpha=1[mark];'
              '[fight][mark]overlay=x=0:y=H-h:shortest=1:format=rgb')
    return picture(stage, fight.main.shot, COUNT, threads, inputs, graph)


def metadata(fights, lang):
    title, project = art.names(lang)
    rows = [';FFMETADATA1', 'title='+project+' · '+title, 'artist='+hunt.ARTIST,
            'comment=Unreal Engine · Development build']
    marks = [(0, OPEN, title)]
    for i, fight in enumerate(fights):
        marks.append((OPEN+i*COUNT, OPEN+(i+1)*COUNT, fight.label['name']))
    marks.append((TOTAL-CREDIT, TOTAL, 'Créditos' if lang == 'pt' else 'Credits'))
    for a, b, name in marks:
        escaped = re.sub(r'([\\=;#])', r'\\\1', name)
        rows.extend(['[CHAPTER]', f'TIMEBASE=1/{FPS}', f'START={a}', f'END={b}', 'title='+escaped])
    return '\n'.join(rows)+'\n', marks


def encode(fights, lang, hints, threads, out):
    ledger = dict(language=lang, artist=hunt.ARTIST, title=art.names(lang)[0], hints=hints,
                  source_sha256=fights[0].source_sha256, chapters=[c.report(i) for i, c in enumerate(fights)])
    with TemporaryDirectory(prefix='Crossing-', dir=out.parent) as folder:
        stage = Path(folder)
        mix, movie = stage/'Mix.wav', stage/'Crossing.mp4'
        ledger['audio'] = soundtrack(fights, mix)
        clips = [title(stage, fights, lang, threads)]
        for i, fight in enumerate(fights):
            print('  '+fight.label['name']+' · '+' → '.join(f'{t.view} at {a}' for t, a, _ in fight.segments()),
                  flush=True)
            clips.append(action(stage, fight, i, hints, threads))
        clips.append(title(stage, fights, lang, threads, True))
        text, marks = metadata(fights, lang)
        (stage/'Chapters.txt').write_text(text, encoding='utf-8')
        (stage/'Clips.txt').write_text('\n'.join(clips)+'\n', encoding='ascii')
        # An absolute playlist under a folder containing '#' loses its
        # directory in ffconcat's URL parser. Resolve clips from their own folder.
        reel.ffmpeg('-f', 'concat', '-safe', 1, '-i', 'Clips.txt', '-i', mix.resolve(),
                    '-f', 'ffmetadata', '-i', 'Chapters.txt', '-map', '0:v', '-map', '1:a',
                    '-map_metadata', 2, '-map_chapters', 2, '-c:v', 'copy', '-c:a', 'aac', '-threads', threads,
                    '-b:a', '224k', '-ar', RATE, '-ac', 2, '-movflags', '+faststart',
                    '-video_track_timescale', 30000, '-movie_timescale', 30000, movie.resolve(), cwd=stage)
        ledger['movie'] = hunt.verify(movie, marks, threads)
        receipt = out.with_suffix('.json')
        # Preserve existing files if another encoder has already delivered the same name.
        with ExitStack() as rollback:
            with out.open('xb') as dest:
                rollback.callback(out.unlink, missing_ok=True)
                with movie.open('rb') as src:
                    shutil.copyfileobj(src, dest)
            with receipt.open('x', encoding='utf-8') as report:
                rollback.callback(receipt.unlink, missing_ok=True)
                report.write(json.dumps(ledger, ensure_ascii=False, indent=2)+'\n')
            rollback.pop_all()
    print(f"{out} · {TOTAL/FPS:g} s · {ledger['movie']['integrated_lufs']} LUFS · "
          f"{ledger['movie']['peak_dbtp']} dBTP")
    return ledger


def options(items, count):
    result = {}
    for item in items:
        shot, *numbers = item.split(':')
        key = shot.capitalize()
        if key not in BOSSES or key in result or len(numbers) != count:
            raise ValueError(f'Invalid or repeated shot option {item!r}')
        result[key] = tuple(map(int, numbers))
    return result


def main(argv=None):
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--group', required=True, help='Ringside group containing Keeper and Lion')
    parser.add_argument('--alternate', help='Player group containing either or both matching fights')
    parser.add_argument('--cut', action='append', default=[], metavar='SHOT:FRAME',
                        help='First frame in Player view. Without --return-cut this stays until the end.')
    parser.add_argument('--return-cut', action='append', default=[], metavar='SHOT:FRAME',
                        help='First frame back in Ringside view')
    parser.add_argument('--portrait', action='append', default=[], metavar='SHOT:FRAME:X:Y:WIDTH',
                        help='Opening portrait from a Ringside frame, native pixel center and crop width')
    parser.add_argument('--hints', action='store_true', help='Add a brief counter hint under each name')
    parser.add_argument('--lang', choices=('en', 'pt'), default='en')
    parser.add_argument('--threads', type=int, choices=range(1, 17), default=2)
    parser.add_argument('--proof', action='store_true', help='Only write a framing sheet next to the MP4 path')
    parser.add_argument('--output', type=Path, required=True, help='New MP4 path, with matching JSON receipt')
    args = parser.parse_args(argv)
    out = args.output.absolute()
    sheet = out.with_name(out.stem+'-proof.png')
    if out.suffix.lower() != '.mp4' or not out.stem:
        raise ValueError('Choose an .mp4 file for --output')
    if (sheet.exists() if args.proof else out.exists() or out.with_suffix('.json').exists()):
        raise ValueError('Output already exists. Choose a new name.')
    fights = plan(args.group, args.alternate, args.lang, options(args.portrait, 4),
                  options(args.cut, 1), options(args.return_cut, 1))
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.proof:
        proof(fights, args.lang, args.hints, sheet)
    else:
        encode(fights, args.lang, args.hints, args.threads, out)


if __name__ == '__main__':
    try:
        main()
    except (EOFError, OSError, ValueError, wave.Error, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
