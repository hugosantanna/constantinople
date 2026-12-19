"""Check delivery pixels and audio, then index the two verified Unreal cuts."""
from argparse import ArgumentParser
from itertools import groupby
from pathlib import Path
import json
import subprocess

import numpy as np

from yard_reel import DEFAULT, FPS, SPF, LENGTHS, CHAPTERS, companion, digest, feature_order, tool
from yard_reel_audio import MENUS

# Titles for individual takes that do not open an MP4 chapter.
NAMES = {
    **CHAPTERS,
    'Gold': ('The offering mosaic', 'O mosaico das oferendas'),
    'Dusk': ('Lamplight · L', 'Lamparinas · L'),
    'Reading': ('The Senate plaque · E', 'A placa do Senado · E'),
    'Chalke': ('The Chalke Gate', 'A Porta de Calce'),
    'Triumph': ('An imagined dome mosaic', 'Um mosaico recriado na cúpula'),
    'Court': ('The waiting court', 'O pátio de espera'),
    'Map': ('District map · M', 'Mapa do bairro · M'),
    'Market': ('Walk the Mese · V', 'Percorra a Mese · V'),
    'Weaver': ('The weaver’s house', 'A casa da tecelã'),
    'Well': ('Greet Anna · E', 'Fale com Anna · E'),
    'Bakery': ('Buy and taste a loaf · E, F', 'Compre e prove um pão · E, F'),
    'Pottery': ('Throw the jug', 'Arremesse a jarra'),
    'Arm': ('Choose a weapon · B', 'Escolha uma arma · B'),
    'Fitting': ('Inspect equipment · R / R3', 'Examine o equipamento · R / R3'),
    'Talent': ('Talent tree · K', 'Árvore de talentos · K'),
    'Magic': ('Assign a spell', 'Escolha um feitiço'),
    'Train': ('Choose an opponent', 'Escolha o oponente'),
    'Study': ('Compare strikes · F7', 'Compare golpes · F7'),
    'Guard': ('Parry and block · X', 'Apare e bloqueie · X'),
    'Bow': ('Draw and shoot · Z', 'Arme o arco e atire · Z'),
    'Spell': ('Call a storm', 'Invoque uma tempestade'),
    'Result': ('Bout result', 'Resultado do combate'),
    'Journal': ('The Blue Knot · J', 'O nó azul · J'),
    'Balance': ('First settlement', 'Primeiro desfecho'),
    'Knot': ('Second settlement', 'Segundo desfecho'),
    'City': ('Above the square and credits', 'Vista aérea da praça e créditos')
}


def longest(mask):
    return max((sum(1 for _ in run) for hit, run in groupby(mask) if hit), default=0)


def inspect(row, pictures, levels):
    name, count = row['take'], row['frames']
    if count != len(pictures) or count != len(levels) or not np.isfinite(levels).all():
        raise ValueError(f'{name} truncated picture or audio')
    # The cut begins on black at Arrival, even in the action-first film.
    # Allow the intended fades, reading time and static displays.
    dark = np.flatnonzero(pictures.mean(axis=(1, 2)) < 5)
    if len(dark) and not ((name == 'Arrival' and dark[-1] < 3) or
                          (name == 'City' and dark[0] >= count-3)):
        raise ValueError(f'{name} black frame at {dark[0]}')
    changes = np.abs(np.diff(pictures.astype(np.int16), axis=0)).mean(axis=(1, 2))
    still = longest(changes < .045)
    if still >= FPS//2 and name not in (*MENUS, 'Reading', 'Map', 'Study', 'Journal', 'Result'):
        raise ValueError(f'{name} frozen for {still} frames')
    silence = longest(levels < 1e-5)
    if silence > 3:
        raise ValueError(f'{name} silent for {silence} frames')
    mix = row['audio']
    if name == 'Court' and not row['markers'].get('court_paved'):
        raise ValueError('Missing court paving record')
    if mix['native_mix'] == 'Room.wav' and mix.get('events') and mix.get('yard_rms', 0) > 1e-6:
        cues = mix.get('menu_cues', [])
        if (name not in MENUS or not cues or len(cues) != len(mix['events']) or
                any(abs(c['delay_ms']) > 1000/FPS or c['correlation'] < .38 for c in cues)):
            raise ValueError(f'{name} overlapping or unverified native cues')
    return dict(frame=row['at'], group=row['group'], source=mix['native_mix'],
                black=len(dark), longest_still=still, longest_silence=silence)


def audit(path, book, expected, threads=2):
    if (not book.get('checked_events') or not book.get('movie', {}).get('fully_decoded') or
            [s['take'] for s in book['shots']] != list(expected)):
        raise ValueError(f'{path.name} needs a complete edit with --decode --require-events')
    if book['movie']['sha256'] != digest(path):
        raise ValueError(f'{path.name} does not match the verified edit')

    def decode(*args):
        return subprocess.check_output([tool('ffmpeg'), '-v', 'error', '-nostdin', '-xerror',
                                        '-threads', str(threads), '-filter_threads', '1',
                                        '-i', str(path), *args, '-'])

    raw = decode('-map', '0:v:0', '-vf', 'scale=200:112:flags=area,format=gray', '-f', 'rawvideo')
    pictures = np.frombuffer(raw, dtype='uint8').reshape(-1, 112, 200)
    pcm = np.frombuffer(decode('-map', '0:a:0', '-f', 'f32le'), dtype='<f4')
    n = book['frames']*SPF*2
    # The last AAC packet can pad the film with up to 1023 stereo samples.
    if len(pictures) != book['frames'] or not n <= len(pcm) < n+2048:
        raise ValueError(f'{path.name} stream lengths disagree')
    levels = np.sqrt(np.mean(pcm[:n].reshape(-1, SPF*2)**2, axis=1))
    first, result = 0, {}
    for row in book['shots']:
        if row['at'] != first:
            raise ValueError(f"{row['take']} discontinuous edit")
        stop = first+row['frames']
        result[row['take']] = inspect(row, pictures[first:stop], levels[first:stop])
        first = stop
    if first != len(pictures):
        raise ValueError('The last shot stops before the end of the film')
    print(path.name, len(pictures), 'frames checked,', n//2, 'stereo samples')
    return dict(movie=path.name, sha256=book['movie']['sha256'], frames=first, shots=result)


def index(full, short, pt=False):
    def stamp(frame):
        return f'{frame//(60*FPS)}:{frame//FPS%60:02d}'

    def link(film, title):
        return f"[{title} · {stamp(film['frames'])}]({film['movie']})"

    one, two = ('Cidade e pátio', 'Direto ao combate') if pt else ('City and yard', 'Action first')
    lines = ['# Constantinopla 1150' if pt else '# Constantinople 1150', '',
             '@hugosantanna × @maulmota · Unreal Engine', '',
             link(full, one)+' · '+link(short, two), '',
             ('Cenas de desenvolvimento com legendas em português do Brasil e inglês. '
              'Para evitar spoilers, pare ao chegar ao diário. A câmera e os comandos foram programados. '
              'Leão escolhe os golpes durante o duelo com o instrutor.') if pt else
             ('Development footage with Brazilian Portuguese and English subtitles. '
              'Stop at the journal to avoid spoilers. Camera moves and player inputs are staged. '
              'Leon chooses his attacks in the trainer exchange.'), '',
             f'| {one} | {two} | '+('Cena' if pt else 'Scene')+' |', '| ---: | ---: | --- |']
    for name, row in full['shots'].items():
        other = short['shots'].get(name)
        if other and other['group'] != row['group']:
            raise ValueError(f'{name} uses different capture groups in the two films')
        time = stamp(other['frame']) if other else '—'
        lines.append(f"| {stamp(row['frame'])} | {time} | {NAMES[name][pt]} |")
    return '\n'.join(lines)+'\n'


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--folder', type=Path, default=DEFAULT, help='Folder with both MP4 files')
    p.add_argument('--work', type=Path, default=DEFAULT/'Edit', help='Directory with both edit ledgers')
    p.add_argument('--lang', choices=['en', 'pt'], default='en', help='Editorial card language')
    p.add_argument('--threads', type=int, choices=range(1, 9), default=2)
    args = p.parse_args()
    cuts = []
    for suffix in ('', '-short'):
        key = args.lang+suffix
        path = args.folder/f'Constantinople-1150-{key}.mp4'
        book = json.loads((args.work/key/'reel.json').read_text(encoding='utf-8'))
        expected = companion.WINDOWS if suffix else feature_order(any(
            row['take'] == 'Court' for row in book['shots']))
        cuts.append(audit(path, book, expected, args.threads))
    for pt, name in enumerate(('WATCH', 'ASSISTA')):
        dest = args.folder/(name+('.md' if args.lang == 'en' else '-pt.md'))
        dest.write_text(index(*cuts, pt=pt), encoding='utf-8')
        print(dest)
    (args.folder/f'Audit-{args.lang}.json').write_text(json.dumps(cuts, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as err:
        raise SystemExit(str(err))
