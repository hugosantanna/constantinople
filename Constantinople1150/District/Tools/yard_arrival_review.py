"""Build an offline shot review from an existing Unreal TestArrival or Landfall take.

No editor, render, saved profile or movie export. The HTML links the original PNGs.
Use --jpg for the project's three-column contact sheets, or --plan to print a
Markdown shot list before the artist has received any frames.
"""
from argparse import ArgumentParser
from dataclasses import dataclass
from html import escape
from pathlib import Path
from urllib.parse import quote
import os
import re
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
import yard_landfall_film as film
from yard_reel import FPS, find_group
from yard_reel_proof import sheets


@dataclass(frozen=True)
class Beat:
    target: int
    first: int
    last: int
    title: str
    look: str

    def select(self, frames):
        # An absent shot is more informative than the wrong outfit or camera.
        return min((f for f in frames if self.first <= f <= self.last),
                   key=lambda f: abs(f - self.target), default=None)


# ArrivalDraw.cpp manifest, in the same order as the native controller rehearsal.
KITS = {
    'warden': ('Caravan guard', 'Trace the sword grip, kite shield and mail. The clerk and tablet should disappear.'),
    'breaker': ('Shipwright', 'Look for a two-handed grip and a readable blade clear of the text.'),
    'scout': ('Marsh hunter', 'Follow the bowstring from limb to limb. Check the hood, bracers and fingers.'),
    'lancer': ('Cistern watch', 'Follow the spear point, shaft and hands. Check the panel edges as the view widens.'),
    'sage': ('Copyist', 'Check the staff silhouette against the pier and the robe hem above the planks.'),
    'duelist': ('Lamp maker', 'Remember the ember blade, buckler and linen. Compare them again after landing.'),
}


def plan(shot):
    # RecordArrival in ArrivalTest.cpp drives the player controller. The test
    # skips at 8, backs out at 43, reopens at 56 and turns the lancer at 122.
    short = shot == 'TestArrival'
    if short:
        start, span, accept, leave = 64, 19, 182, 206
        yield Beat(0, 0, 7, 'Daylight at Mangana', 'Check sky detail, water, hull and the skip prompt before the shortcut.')
        yield Beat(14, 10, 17, 'After skip', 'Look at the clerk’s gaze, tablet and pen. Only the question should be open.')
        yield Beat(25, 20, 31, 'Open the register', 'Check the keyboard prompt, six choices and centered visitor.')
        yield Beat(39, 34, 42, 'Controller preview', 'The second row and longsword should agree with the gamepad hint.')
        yield Beat(52, 45, 55, 'Back to the clerk', 'Check that the visitor and equipment vanish without leaving a double image.')
        yield Beat(60, 57, 63, 'Reopen the register', 'Check the controller hints as the register returns and the stick moves up.')
    else:
        start, span, accept, leave = film.PREVIEW, film.SPAN, film.HEARD, film.LAND
        yield Beat(0, 0, 12, 'Daylight at Mangana', 'Check city silhouette, morning shadows, skiff and the first visible waterline.')
        yield Beat(60, 50, 105, 'Location title', 'Read the city, quay and year. Check lower corners and skip prompt.')
        yield Beat(175, 150, 185, 'Passing ship', 'Track the left-hand rigging against the city. Check for shimmer and texture drift.')
        yield Beat(244, 241, 270, 'Find the gate', 'The title should be gone. Look for a continuous horizon and natural glare.')
        yield Beat(317, 300, 329, 'Last pull', 'Check the direction of the passing water and listen for the final oar stroke.')
        yield Beat(350, 342, 368, 'Rise from the thwart', 'Compare the bow, pier posts and horizon as the viewpoint lifts.')
        yield Beat(402, 397, 408, 'First footfall', 'Check the small camera dip against the first step on the boards.')
        yield Beat(448, 442, 453, 'Second footfall', 'The bow should leave the lower frame without a sharp roll or cut.')
        yield Beat(489, 482, 498, 'Line thrown', 'Listen for the line. Check the approach to the timber edge and the clerk’s silhouette.')
        yield Beat(515, 510, 535, 'Boat settles', 'Check for a soft stop, a steady horizon and a clear view past the rail.')
        yield Beat(580, 550, 599, 'The clerk asks', 'Check eye contact, writing grip, pen and tablet. Look for a complete gesture.')
        yield Beat(614, 600, start-1, 'Who are you?', 'Read both lines and the answer prompt. Check the face above the caption.')
    for i, key in enumerate(film.CALLINGS):
        at = start + i*span
        end = at + span if i < 5 else accept
        trade, note = KITS[key]
        yield Beat(at + span - 6, at + 2, end - 1, trade + ' · ' + key.title(), note)
    yield Beat(accept+12, accept+3, leave-(1 if short else 12), 'Identity confirmed', 'Look for the lamp maker reply, blue thread and Step ashore prompt.')
    if not short:
        yield Beat(leave-1, leave-11, leave-1, 'Last look aboard', 'Check that the clerk stays in focus and the caption holds to the cut.')
    yield Beat(leave+4, leave+1, leave+10, 'Step ashore', 'Expect a brief fade. Watch for empty scenery, held props or a stray menu.')
    yield Beat(leave+15, leave+11, leave+20, 'Shoulder view', 'Check the exposure recovery, facing direction and first clear view of the back.')
    yield Beat(leave+27, leave+21, leave+36, 'On the pier', 'Check boot contact, cloak and fitted gear. The camera faces inland, away from the skiff.')
    if short:
        yield Beat(258, 249, 269, 'Bronze Yard', 'Compare the selected duelist kit with the register and the street outfit.')
        yield Beat(287, 275, 299, 'Return to walking', 'Check shoulder view, wardrobe and absence of any register or Yard overlay.')
    else:
        yield Beat(film.COUNT-1, leave+37, film.COUNT-1, 'Control restored', 'Check the settled shoulder view and street prompts after the fade.')


def evidence(shot, report, stamp):
    rows = report.lower().strip().splitlines()
    short = shot == 'TestArrival'
    count = 300 if short else film.COUNT
    if stamp.strip().split() != [shot, '120', str(count)] or not rows or rows[-1] != 'complete=1':
        raise ValueError('Wait for the complete take with 120 warm-up frames.')
    if any(row.startswith('failed') for row in rows):
        raise ValueError('The controller rehearsal reported a failure. Inspect result.txt.')
    if short:
        required = ['arrival skiff and reader', '14 reader asks the passenger',
                    '39 gamepad preview', '52 back preserves starting inventory']
        required += [f'{77+19*i} calling {i} {name}' for i, name in enumerate(film.CALLINGS)]
        required += ['194 confirmed identity', '194 read back equipment and origin',
                     '233 on foot at the pier wearing the chosen kit', '258 carry choice into the yard',
                     '287 resume the pier', 'arrival controls']
        previous = -1
        for key in required:
            mark = 'pass ' + key
            if rows.count(mark) != 1 or rows.index(mark) <= previous:
                raise ValueError('Missing or unordered controller check ' + key)
            previous = rows.index(mark)
    else:
        film.marks(report, stamp)
    landing = 233 if short else film.LAND+27
    extra = {f'{landing} skiff still afloat with both lines fast after landing': 'two mooring lines',
             f'{landing} the blue knot remembers the answer': 'journal identity'}
    if short:
        extra['194 replay keeps the fitted kit and original answer after retraining'] = 'replay inventory'
    return [label for key, label in extra.items() if 'pass '+key not in rows]


def acquire(group, shot, partial=False):
    root, log = find_group([group], shot)
    folder = root / shot
    args = film.arguments(log.with_name('arguments.txt').read_bytes())

    def field(key):
        values = [s.split('=', 1)[1] for s in args if s.startswith('-'+key+'=')]
        if len(values) != 1:
            raise ValueError('Expected one launch value for '+key)
        return values[0]

    count = 300 if shot == 'TestArrival' else film.COUNT
    step = int(field('yardstep'))
    size = int(field('resx')), int(field('resy'))
    if (field('yardfilm') != shot.lower() or field('yardgroup') != group.lower()
            or int(field('yardframes')) != count or int(field('fps')) != FPS
            or '-usefixedtimestep' not in args or not 1 <= step <= count):
        raise ValueError('Capture identifiers or fixed-clock settings do not match this review.')
    if '-yardclean' in args or '-yardnight' in args:
        raise ValueError('Select a daytime arrival take with the native user interface.')
    frames = {i: folder / f'{shot}_{i:05d}.png' for i in range(0, count, step)}
    if partial:
        # Inspect only the contiguous prefix of an interrupted rehearsal.
        # An artist can still check the costumes after a later stage fails.
        missing = []
        for index, path in frames.items():
            if not path.is_file():
                frames = {n: image for n, image in frames.items() if n < index}
                break
        if not frames:
            raise ValueError('No picture at frame zero yet.')
    else:
        report = (folder / 'result.txt').read_text(encoding='utf-8-sig')
        stamp = (folder / 'stamps.tsv').read_text(encoding='utf-8-sig')
        missing = evidence(shot, report, stamp)
        if shot == film.SHOT:
            film.cues(folder / 'Arrival.tsv')
    if not partial and set(folder.glob(shot+'_*.png')) != set(frames.values()):
        raise ValueError('The recorded PNG sequence differs from the requested cadence.')
    chosen = [(b, b.select(frames)) for b in plan(shot)]
    for beat, i in chosen:
        if i is None:
            continue
        with Image.open(frames[i]) as image:
            if image.format != 'PNG' or image.size != size:
                raise ValueError(f'Unexpected native resolution or encoding in {frames[i].name}')
            image.verify()
    language = 'PT' if '-yardpt' in args else 'EN'
    return folder, frames, chosen, step, size, language, missing


STYLE = """
*{box-sizing:border-box} body{margin:0 auto;max-width:1700px;padding:32px 3vw;background:#091922;
color:#eae7db;font:16px/1.5 system-ui,sans-serif} a,small,button,b{color:#e8c486}
h1,h2{font:normal 36px/1.05 Georgia,serif;margin:12px 0} h2{font-size:24px}
header,footer{display:flex;align-items:center;flex-wrap:wrap;gap:14px;justify-content:space-between}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:18px}
article{background:#102933;padding:14px;border-radius:8px;border:1px solid #38535a;break-inside:avoid}
article:has(input:checked){border-color:#73ccac} article:has(input:checked) small{color:#73ccac}
img,.gap{display:block;width:100%;background:#04090b;object-fit:contain;border-radius:4px}
.gap{aspect-ratio:16/9;display:grid;place-items:center;color:#ffbe89}
small,b{font:14px/1.5 ui-monospace,monospace} p{line-height:1.45;color:#c8d4d4}
button{cursor:pointer;border:1px solid #658389;border-radius:5px;background:#142d36;padding:8px 12px;font:inherit}
button:hover{background:#294754} .preview{width:100%;border:0;padding:0;cursor:zoom-in}
dialog{width:96vw;padding:14px;background:#0a1c26;border:1px solid #476368;color:inherit;max-width:2100px}
dialog::backdrop{background:#000c}dialog img{max-height:78vh;margin-bottom:12px}
input{accent-color:#73ccac}input[type=text]{width:100%;margin-top:12px;border:1px solid #38535a;
padding:8px;color:#f4f5ed;background:#0c222b;font:inherit;border-radius:4px}.warning{color:#ffbe89}
@media print{body{background:white;color:black;padding:0;font-size:11px}main{grid-template-columns:repeat(2,1fr)}
article{background:white}b,small,p,a,.warning{color:#333}button:not(.preview),header p{display:none}}
"""


CONTROLS = r"""
const grid=document.querySelector('main'), modal=document.querySelector('dialog')
const step=Number(grid.dataset.step), last=Number(grid.dataset.last)
const raw=document.querySelector('#raw'), photo=modal.querySelector('img')
let frame=0, origin=0
function show(n){
  frame=Math.max(0, Math.min(last,n))
  raw.href=grid.dataset.path+String(frame).padStart(5,'0')+'.png'
  photo.src=raw.href
  raw.textContent='Open PNG · F'+frame+' · '+(frame/30).toFixed(2)+' s'
}
for(const button of document.querySelectorAll('.preview')) button.onclick=()=>{
  origin=Number(button.dataset.frame)
  show(origin)
  modal.showModal()
}
modal.onkeydown=e=>{
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
    e.preventDefault()
    show(frame+(e.key==='ArrowLeft'?-step:step))
  }
}
document.querySelector('#prev').onclick=()=>show(frame-step)
document.querySelector('#next').onclick=()=>show(frame+step)
document.querySelector('#reset').onclick=()=>show(origin)
document.querySelector('#close').onclick=()=>modal.close()
document.querySelector('#notes').onclick=()=>{
  const rows=Array.from(grid.querySelectorAll('article')).map(card=>{
    const checked=card.querySelector('[type=checkbox]')?.checked
    const name=card.querySelector('h2').textContent
    const info=card.querySelector('small').textContent
    const note=card.querySelector('[type=text]')?.value
    return '- ['+(checked?'x':' ')+'] '+info+' · '+name+(note?' — '+note:'')
  })
  const a=document.createElement('a')
  a.download=grid.dataset.take+'-notes.md'
  a.href=URL.createObjectURL(new Blob(['# '+grid.dataset.take+'\n\n'+rows.join('\n')+'\n'],{type:'text/plain'}))
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
"""


def review(group, shot, work, jpg=False, partial=False):
    folder, frames, chosen, step, size, language, missing = acquire(group, shot, partial)
    name = 'Incomplete-'+shot if partial else shot
    out = work / group / name
    out.mkdir(parents=True, exist_ok=True)
    base = quote(Path(os.path.relpath(folder, out)).as_posix()) + '/'
    tag = f'{group}-{name}'
    picked = [(i, frames[i]) for _, i in chosen if i is not None]
    if jpg and 9*size[0] != 16*size[1]:
        raise ValueError('The shared JPG tool expects 16:9. Omit --jpg to retain the native aspect ratio.')
    if jpg:
        sheets(name, picked, out, 512)
    doc = [f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{tag}</title>',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           f'<style>{STYLE}</style><body><header><div><b>CONSTANTINOPLE 1150 · DEVELOPMENT</b>',
           f'<h1>Mangana Quay · {name}</h1>{group} &nbsp; / &nbsp; {size[0]} × {size[1]} &nbsp; / &nbsp; {language} &nbsp; / &nbsp; '
           f'{FPS} Hz · step {step} &nbsp; / &nbsp; {len(picked)} of {len(chosen)} shots</div>',
           '<button id="notes">Save review notes</button></header>',
           '<p>Click a picture to enlarge it. Use ← and → to inspect adjacent captures. '
           'Save notes before closing.']
    for file, label in [('result.txt', 'Unreal checks'), ('Arrival.tsv', 'Cue times'), ('Arrival.wav', 'Arrival stem')]:
        if (folder / file).is_file():
            doc.append(f' · <a href="{base}{file}">{label}</a>')
    doc.append('</p>')
    if missing:
        doc.append('<p class="warning">The capture has no recorded check for '+escape(', '.join(missing))+'.</p>')
    if partial:
        doc.append(f'<p class="warning">Incomplete preview through F{max(frames)}. Controller checks and audio timings are unverified.</p>')
    if shot == 'TestArrival':
        doc.append('<p>The player skips at frame 8. Use Landfall for the title, full crossing and approach.</p>')
    doc.append(f'<main data-path="{base}{shot}_" data-step="{step}" data-last="{max(frames)}" data-take="{tag}">')
    for beat, index in chosen:
        title = escape(beat.title)
        doc.append('<article>')
        if index is None:
            doc.append(f'<div class="gap">No capture in frames {beat.first}–{beat.last}</div>'
                       f'<small>Missing · target F{beat.target}</small><h2>{title}</h2></article>')
            continue
        offset = f' · target F{beat.target}' if beat.target != index else ''
        doc.append(f'<button class="preview" data-frame="{index}"><img src="{base}{frames[index].name}" '
                   f'alt="{title}" loading="lazy" width="{size[0]}" style="aspect-ratio:{size[0]}/{size[1]}"></button>'
                   f'<footer><small>F{index} · {index/FPS:.2f} s{offset}</small>'
                   '<label><input type="checkbox"> Approved</label></footer>'
                   f'<h2>{title}</h2><p>{escape(beat.look)}</p>'
                   f'<input type="text" aria-label="Notes on {title}" placeholder="Add a note"></article>')
    doc.append('</main><dialog><img alt="Enlarged Unreal frame"><footer>'
               '<button id="prev">← Previous</button><button id="reset">Shot frame</button>'
               '<a id="raw" target="_blank" rel="noopener"></a><button id="next">Next →</button>'
               f'<button id="close">Close</button></footer></dialog><script>{CONTROLS}</script></body></html>')
    result = out / 'review.html'
    result.write_text('\n'.join(doc), encoding='utf8')
    return result


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('group', nargs='?')
    p.add_argument('shot', nargs='?', choices=['TestArrival', 'Landfall'], default='TestArrival')
    p.add_argument('--plan', action='store_true')
    p.add_argument('--jpg', action='store_true')
    p.add_argument('--partial', action='store_true', help='Inspect the contiguous start of an interrupted take, clearly marked incomplete.')
    p.add_argument('--work', type=Path, default=film.reel.DEFAULT/'Proof' if HERE.name == 'Tools' else HERE/'Proof')
    args = p.parse_args()
    if args.plan:
        for shot in ('Landfall', 'TestArrival'):
            print(f'## {shot}\n')
            for b in plan(shot):
                print(f'- [ ] F{b.target} · {b.target/FPS:.2f} s · **{b.title}** — {b.look}')
            print()
    elif args.group:
        print(review(args.group, args.shot, args.work, args.jpg, args.partial))
    else:
        p.error('Provide a Yard capture group or use --plan.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
