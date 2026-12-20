"""Make a controls walkthrough or a dawn preview from a continuous packaged Unreal take.

For TestPause use step 1 and the regular HUD. The 15 fps silent reading copy
shows all 456 images at half speed. Valley keeps real time and the outdoor
stereo recording, omitting the opening journal and its bakery verdict.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image

import chapter_audit
import yard_reel as reel
from yard_hunt_film import ARTIST, arguments

# Source frames, with menu anchors a few frames after each input.
POINTS = {
    'TestPause': [
        (0, 'Pause in the city', 'Pausa na cidade'),
        (24, 'Mouse and stick', 'Mouse e analógico'),
        (67, 'Key guide', 'Guia de comandos'),
        (90, 'Cancel exit', 'Cancelar saída'),
        (137, 'The nave', 'A nave'),
        (214, 'Controller and defaults', 'Controle e padrões'),
        (266, 'Keep the checkpoint', 'Manter o progresso'),
        (320, 'Training', 'Treino'),
        (374, 'Pause in the yard', 'Pausa no pátio'),
        (400, 'Equipment between bouts', 'Equipamento entre duelos'),
    ],
    'Valley': [
        (54, 'Upper Lykos Valley', 'Alto vale do Lico'),
        (76, 'Wait for dusk', 'Esperar o anoitecer'),
        (402, 'Wait for dawn', 'Esperar o amanhecer'),
        (826, 'The households return', 'O retorno dos moradores'),
    ],
}
CLOCK = {'TestPause': (456, 15), 'Valley': (870, 30)}
TITLES = {
    'TestPause': ('Controls at half speed', 'Comandos em meia velocidade'),
    'Valley': ('A night in Upper Lykos', 'Uma noite no alto vale do Lico'),
}


def markers(shot, pt):
    points = POINTS[shot]
    count, fps = CLOCK[shot]
    start = points[0][0]
    rows = []
    for i, point in enumerate(points):
        end = points[i+1][0] if i+1 < len(points) else count
        rows.append((point[0]-start, end-start, point[1+pt]))
    header = [';FFMETADATA1', 'title=Constantinople 1150 · ' + TITLES[shot][pt],
              'artist=' + ARTIST, 'comment=Regia · Unreal Engine · Development']
    for a, b, label in rows:
        header += ['[CHAPTER]', f'TIMEBASE=1/{fps}', f'START={a}', f'END={b}', 'title='+label]
    return rows, '\n'.join(header) + '\n'


def capture(shot, group):
    base, log = reel.find_group([group], shot)
    folder = base / shot
    args = arguments(log.with_name('arguments.txt').read_bytes())
    count, fps = CLOCK[shot]
    flags = ('-yardstep=1', '-yardgroup=' + group.lower(), '-yardfilm=' + shot.lower(),
             '-yardframes=' + str(count), '-fps=30', '-usefixedtimestep')
    if (any(args.count(flag) != 1 for flag in flags)
            or any(f in args for f in ('-nullrhi', '-yardclean'))
            or ('-pt' in args) != ('-yardpt' in args)):
        raise ValueError('Check the capture flags. Record the full HUD at step 1.')
    status = (folder / 'result.txt').read_text(encoding='utf-8-sig').strip().splitlines()
    if not status or status[-1] != 'complete=1' or any('FAILED' in line for line in status):
        raise ValueError('Unreal did not complete the take successfully.')
    stamp = (folder / 'stamps.tsv').read_text(encoding='utf-8-sig').split()
    if stamp != [shot, '120', str(count)]:
        raise ValueError('The capture clock disagrees with the requested shot.')
    if shot == 'Valley':
        report, _, _ = chapter_audit.inspect(folder, rehearsal=True)
        if report['errors'] or report['frames'] != count:
            raise ValueError('Check valley sound and timeline. ' + str(report['errors']))
    else:
        if not all(line in status for line in (
                'PASS 118 saved sensitivity and inverted mouse move the camera',
                'PASS 243 combat clock frozen', 'PASS 308 leave preserves checkpoint',
                'PASS 412 stage a weapon change', 'PASS 450 default mouse moves the camera',
                'PASS pause controls')):
            raise ValueError('Incomplete control rehearsal.')
    sequence = [folder / f'{shot}_{f:05d}.png' for f in range(count)]
    if sorted(folder.glob(shot + '_*.png')) != sequence:
        raise ValueError('Expected a continuous sequence from the first to the last frame.')
    with Image.open(sequence[0]) as first:
        size = first.size
    for path in sequence:
        with Image.open(path) as frame:
            if frame.size != size or frame.format != 'PNG':
                raise ValueError('Frame size or format changed at ' + path.name)
    return folder, size, '-pt' in args


def check(movie, size, fps, rows, sound, threads):
    info = json.loads(subprocess.check_output([
        reel.tool('ffprobe'), '-v', 'error', '-show_chapters', '-show_streams',
        '-show_format', '-of', 'json', str(movie)]))
    video = [s for s in info['streams'] if s['codec_type'] == 'video']
    audio = [s for s in info['streams'] if s['codec_type'] == 'audio']
    count = rows[-1][1]
    if len(video) != 1 or len(audio) != int(sound) or info['format']['tags']['artist'] != ARTIST:
        raise ValueError('Unexpected streams or missing contributor credits.')
    v = video[0]
    if ((v['width'], v['height']) != size or int(v['nb_frames']) != count
            or v['avg_frame_rate'] != str(fps)+'/1' or v['pix_fmt'] != 'yuv420p'
            or abs(float(v['duration']) - count/fps) > .001):
        raise ValueError('Incorrect video format or length.')
    if audio and (int(audio[0]['sample_rate']) != 48000 or audio[0]['channels'] != 2
                  or abs(float(audio[0]['duration']) - count/fps) > .025):
        raise ValueError('Valley audio drifted.')
    if len(info['chapters']) != len(rows):
        raise ValueError('Missing chapter markers.')
    probes = subprocess.check_output([
        reel.tool('ffprobe'), '-v', 'error', '-threads', str(threads), '-skip_frame', 'nokey',
        '-select_streams', 'v:0', '-show_frames', '-show_entries', 'frame=pts_time',
        '-of', 'json', str(movie)])
    frames = {round(float(row['pts_time'])*fps) for row in json.loads(probes)['frames']}
    for (a, b, label), mark in zip(rows, info['chapters']):
        if (a not in frames or mark['tags']['title'] != label
                or abs(float(mark['start_time'])-a/fps) > .002
                or abs(float(mark['end_time'])-b/fps) > .002):
            raise ValueError('Check chapter ' + label)
    reel.ffmpeg('-threads', threads, '-i', movie, '-map', '0:v:0', '-map', '0:a?', '-f', 'null', '-')


def export(shot, group, dest):
    if dest.suffix.lower() != '.mp4' or dest.exists():
        raise ValueError('Use a new MP4 destination.')
    folder, size, pt = capture(shot, group)
    sound = shot == 'Valley'
    count, fps = CLOCK[shot]
    start = POINTS[shot][0][0]
    rows, metadata = markers(shot, pt)
    threads = 2
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        header = Path(tmp)/'Chapters.txt'
        header.write_text(metadata, encoding='utf-8')
        out = Path(tmp)/'review.mp4'
        source = folder / (shot + '_%05d.png')
        inputs = ['-threads', threads, '-framerate', fps, '-start_number', start,
                  '-start_number_range', 1, '-i', source]
        if sound:
            inputs += ['-i', folder/'Crypt.wav']
        meta = 2 if sound else 1
        force = 'expr:' + '+'.join(f'eq(n,{a})' for a, _, _ in rows)
        options = ['-f', 'ffmetadata', '-i', header, '-map', '0:v:0',
                   '-map_metadata', meta, '-map_chapters', meta]
        if sound:
            # Preserve the outdoor game mix. Only soften the two edit edges.
            gain = (f'atrim=start_sample={start*1600}:end_sample={count*1600},asetpts=PTS-STARTPTS,'
                    f'afade=t=in:d=0.060,afade=t=out:st={(count-start)/fps-.2:.3f}:d=0.2')
            options += ['-map', '1:a:0', '-af', gain, '-c:a', 'aac', '-b:a', '224k']
        reel.ffmpeg(*inputs, *options, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 16, '-threads', threads,
                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                    '-force_key_frames', force, '-forced-idr', 1, '-movflags', '+faststart', out)
        check(out, size, fps, rows, sound, threads)
        with dest.open('xb') as writer, out.open('rb') as reader:
            shutil.copyfileobj(reader, writer)
        if reel.digest(out) != reel.digest(dest):
            raise ValueError('Export changed during copying.')
    print(f'{dest} · {count-start} frames at {fps} fps · {len(rows)} chapters · {reel.digest(dest)}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('shot', choices=CLOCK)
    parser.add_argument('group')
    parser.add_argument('output', type=Path)
    cli = parser.parse_args()
    try:
        export(cli.shot, cli.group, cli.output)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
