"""Assemble the six native exchanges and inspect the delivered combat MP4."""
from argparse import ArgumentParser
from pathlib import Path
import json
import subprocess

from PIL import ImageDraw

from yard_cards import BRASS, PAPER, face, gradient
from yard_reel import (DEFAULT, FPS, assemble, ffmpeg, find_group, picture,
                       probe, shot_at)
from yard_reel_audit import audit

# The player and opponent change loadouts between takes. Chapter boundaries
# and subtitles keep the last scout strike separate from the AI exchange.
CHAPTERS = {
    'Guard': ('The Bronze Yard · Parry and counter', 'Pátio de Bronze · Aparar e revidar'),
    'Fitting': ('Inspect the equipment', 'Examine o equipamento'),
    'Bow': ('Longbow and frost', 'Arco longo e gelo'),
    'Spell': ('Ward, flame and storm', 'Égide, fogo e tempestade'),
    'TestAI': ('Leon chooses his attacks', 'Leão escolhe os golpes'),
    'Result': ('Another bout · The scout', 'Outro duelo · O batedor')
}


def credit(lang):
    """Fit above the native score. The first line of that panel is at y=229."""
    plate = gradient(220, 242, bottom=False)
    draw = ImageDraw.Draw(plate)
    project = 'Constantinopla 1150' if lang == 'pt' else 'Constantinople 1150'
    build = 'EM DESENVOLVIMENTO' if lang == 'pt' else 'DEVELOPMENT BUILD'
    draw.text((960, 81), project, font=face(65, 590, True), fill=PAPER, anchor='ms')
    draw.text((960, 133), '@hugosantanna   ×   @maulmota',
              font=face(38, 560), fill=PAPER, anchor='ms')
    draw.text((960, 180), f'UNREAL ENGINE    /    {build}', font=face(25, 650),
              fill=BRASS, anchor='ms')
    for x in (609, 1208):
        draw.line((x, 172, x+103, 172), fill=BRASS, width=2)
    return plate


def footage(shot, folder, lang, threads):
    if shot.name != 'Result':
        return picture(shot, folder, lang, threads)
    # Only the score take is different. Encode directly from the native
    # frame sequence so no part of the action gets a second lossy pass.
    plate = folder/f'Combat-{lang}.png'
    output = folder/f'Combat-{lang}.mp4'
    credit(lang).save(plate)
    graph = ('[0:v]format=rgb24,setpts=PTS-STARTPTS[view];'
             '[1:v]format=rgba,loop=loop=-1:size=1:start=0,setpts=N/(30*TB),'
             'fade=t=in:s=72:n=7:alpha=1[titles];'
             '[view][titles]overlay=format=rgb:shortest=1,'
             'scale=1920:1080:out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p[v]')
    ffmpeg('-threads', threads, '-f', 'image2', '-framerate', FPS,
           '-start_number', shot.start, '-i', shot.sequence, '-framerate', FPS, '-i', plate,
           '-filter_complex', graph, '-map', '[v]', '-an', '-frames:v', shot.length,
           '-r', FPS, '-fps_mode', 'cfr', '-video_track_timescale', 30000, '-movie_timescale', 30000,
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 16, '-threads', threads,
           '-profile:v', 'high', '-level:v', '4.1', '-pix_fmt', 'yuv420p',
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', output)
    probe(output, shot.length)
    return output


def make(groups, work, output, lang, threads):
    scenes = []
    for name in CHAPTERS:
        source, log = find_group(groups, name)
        shot = shot_at(source, name)
        shot.log = log
        if name == 'Result' and 'PASS bout review' not in shot.notes():
            raise ValueError('The standalone film requires the score and coaching panel')
        scenes.append(shot)
    folder = work/f'Combat-{lang}'
    folder.mkdir(parents=True, exist_ok=True)
    assemble(scenes, folder, output, lang, threads, decode=True, require_events=True,
             picture_for=footage, chapter_names=CHAPTERS)
    book = json.loads((folder/'reel.json').read_text(encoding='utf-8'))
    report = audit(output, book, CHAPTERS, threads)
    (folder/'Audit.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--group', required=True, nargs='+', help='Native recording groups, newest first')
    parser.add_argument('--lang', choices=('en', 'pt'), default='en', help='Titles only, both caption tracks included')
    parser.add_argument('--work', type=Path, default=DEFAULT/'Edit')
    parser.add_argument('--output', type=Path, default=DEFAULT/'Constantinople-1150-Combat.mp4')
    parser.add_argument('--threads', type=int, choices=range(1, 9), default=2)
    args = parser.parse_args()
    make(args.group, args.work, args.output, args.lang, args.threads)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as err:
        raise SystemExit(str(err))
