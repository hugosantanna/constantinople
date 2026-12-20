"""1080p plates for One hit point. Every view begins with an original game frame."""
from functools import lru_cache
from math import pi, sin, cos

import numpy as np
from PIL import Image, ImageDraw

from yard_cards import FRAME, face
from yard_duel_review_data import NAMES, INTRO, REPEAT, CREDIT, HOLD
from yard_duel import HOLD as SCORE_HOLD

W, H = FRAME
DIV, BASE = 1200, 908
DEEP, INK = '#08151a', '#102329'
PAPER, TEXT, MUTED = '#ffefd5', '#e9e8dc', '#b4c2bd'
BRASS, EDGE, GRID, STONE = '#e5bb72', '#a38052', '#365057', '#4f5f60'
BLUE, CORAL = COLORS = ('#70d6cd', '#fa906e')
# Leave the two native prompts and strikes in the shot. The diagram replaces
# the HUD's rounded HP with the tenths printed in the game log.
REPLAY_BOX = (455, 105, 1473, 875)


@lru_cache(maxsize=64)
def font(size, bold, serif):
    return face(size, 600 if bold else 500 if serif else 450, serif)


def text(draw, position, words, size, color=TEXT, bold=False, serif=False, align='ls', fit=None):
    f = font(size, bold, serif)
    while fit and f.getlength(words) > fit:
        size -= 1
        if size < 28:
            raise ValueError(f'Check the length of the review text "{words}"')
        f = font(size, bold, serif)
    draw.text(position, words, font=f, anchor=align, fill=color)


def caps(draw, x, y, words, size=23, color=BRASS, spacing=3, align='left'):
    words = words.upper()
    f = font(size, True, False)
    advances = [f.getlength(t) + spacing for t in words]
    x -= {'left': 0, 'center': .5, 'right': 1}[align] * (sum(advances)-spacing)
    for letter, width in zip(words, advances):
        draw.text((round(x), y), letter, font=f, anchor='ls', fill=color)
        x += width


def diamond(draw, x, y, r, color, hollow=False):
    draw.polygon([(x-r, y), (x, y+r), (x+r, y), (x, y-r)], fill='#0b1b21' if hollow else color,
                 outline=color, width=2)


def rosette(draw, x, y, r):
    for i in range(8):
        angle = i*pi/4

        def tip(z, s=0):
            return (round(x+r*(z*cos(angle)-s*sin(angle))), round(y+r*(z*sin(angle)+s*cos(angle))))

        draw.polygon([tip(.26), tip(.58, .16), tip(1), tip(.58, -.16)], fill=BRASS)
    diamond(draw, x, y, r*.25, PAPER)


def marker(draw, x, y):
    draw.polygon([(x, y), (x+234, y), (x+248, y+14), (x+248, y+61), (x, y+61)], fill=DEEP)
    draw.line((x, y, x, y+61), BRASS, 4)
    draw.ellipse((x+20, y+14, x+53, y+47), outline=BRASS, width=2)
    draw.pieslice((x+24, y+18, x+49, y+43), -90, 30, fill=BRASS)
    draw.line((x+30, y+10, x+43, y+10), BRASS, 2)
    caps(draw, x+74, y+40, f'1/{REPEAT} speed', 27, PAPER, 2)


def fade(image, fraction):
    if fraction >= 1:
        return image
    alpha = max(0, fraction)
    return Image.blend(Image.new('RGB', FRAME, DEEP), image, alpha*alpha*(3-2*alpha))


def load(path, box=None, size=FRAME):
    with Image.open(path) as native:
        if native.size != FRAME:
            raise ValueError(f'Expected 1080p at {path}')
        rgb = native.convert('RGB')
        return rgb.crop(box).resize(size, Image.Resampling.LANCZOS) if box else rgb


@lru_cache(maxsize=1)
def veil():
    """Keep the title legible as the camera turns toward the bright pavement."""
    x = np.arange(W, dtype=np.float32)[None, :]/W
    y = np.arange(H, dtype=np.float32)[:, None]/H
    s = np.clip((x-.351)*3.89, 0, 1)
    m = .928-.907*s*s*(3-2*s)
    t = np.maximum(0, 1-4.7*y)**1.7
    m = 1-(1-m)*(1-t*.56)*(1-y**7*.71)*(1-x**12*.34)
    return Image.fromarray(np.uint8(m*255))


def cover(path, end=False):
    image = load(path, (154, 164, 1242, 776))
    image.paste(DEEP, (0, 0, W, H), veil())
    d = ImageDraw.Draw(image)
    d.line((100, 130, 166, 130), BRASS, 2)
    rosette(d, 202, 130, 24)
    caps(d, 251, 140, 'Constantinople   /   1150', 28, PAPER, 4)
    if not end:
        marker(d, 105, 925)
        caps(d, 101, 351, 'The Bronze Yard   ·   Veteran', 25, BRASS, 4)
        text(d, (90, 518), 'One hit point', 145, PAPER, True, True, fit=855)
        text(d, (103, 609), 'How Leon turned the duel around', 46, fit=832)
        d.line((105, 717, 721, 717), EDGE, 2)
        for i, role in enumerate(('Scripted player', 'Live trainer')):
            x = 109+338*i
            diamond(d, x+10, 798, 10, COLORS[i])
            text(d, (x+37, 810), NAMES[i], 49, PAPER, True, True)
            text(d, (x+37, 865), role, 34)
    else:
        caps(d, 102, 324, 'For the next bout', 26, BRASS, 4)
        text(d, (93, 450), 'Time the shield', 118, PAPER, True, True, fit=831)
        text(d, (104, 546), 'Lower it to recover stamina.', 42, fit=798)
        text(d, (104, 607), 'Press X just before the blade lands.', 42, fit=798)
        d.line((106, 750, 810, 750), EDGE, 2)
        caps(d, 103, 816, 'The Bronze Yard   /   Unreal Engine')
        text(d, (100, 886), '@hugosantanna   ×   @maulmota', 41, PAPER, True)
    return image


def tx(lesson, frame):
    return round(456+1400*(frame-lesson.fight)/(lesson.score-1-lesson.fight))


def ty(lesson, health):
    return round(1030-88*health/max(lesson.health[0]))


def panel(lesson):
    # A small amount of deterministic grain helps the dark ink gradient.
    y, x = np.ogrid[:H, :W]
    value = .52*np.exp(-((x-W*.78)/(W*.49))**2-((y-H*.37)/H)**2)+.08
    value += np.random.default_rng(1150).normal(0, .04, (H, W))
    image = Image.fromarray((np.array([5, 15, 20])+np.array([17, 35, 35])*value[:, :, None]).astype('uint8'))
    d = ImageDraw.Draw(image)
    d.line((DIV, 0, DIV, BASE), EDGE, 3)
    d.line((0, BASE, W, BASE), EDGE, 2)
    d.line((1260, 108, 1856, 108), GRID, 2)
    rosette(d, 1279, 64, 21)
    caps(d, 1319, 73, 'The Bronze Yard', 24)
    caps(d, 1855, 73, 'Veteran', 22, MUTED, 2, 'right')
    d.line((1260, 564, 1856, 564), GRID, 2)
    caps(d, 1262, 610, 'Health', 21, MUTED)
    caps(d, 1855, 610, 'HP', 21, MUTED, 3, 'right')
    for i, weapon in enumerate(('Sword & shield', 'Longsword')):
        y = 678+126*i
        diamond(d, 1274, y-12, 12, COLORS[i])
        text(d, (1304, y), NAMES[i], 44, PAPER, True, True)
        text(d, (1476, y-1), weapon, 29, MUTED)
        d.rectangle((1264, y+22, 1856, y+34), fill='#345057')
        diamond(d, 267, 975+50*i, 9, COLORS[i])
        text(d, (290, 985+50*i), NAMES[i], 30, COLORS[i], True)
    caps(d, 56, 971, 'Frame')
    d.line((222, 942, 222, 1050), GRID, 2)
    for y in (942, 986, 1030):
        d.line((456, y, 1856, y), '#253d43')
    marks = [lesson.strikes[i].frame for i in (2, 3, 6, 9, 10, 11)]
    for frame in [lesson.fight, *marks, lesson.score-1]:
        x = tx(lesson, frame)
        d.line((x, 940, x, 1037), '#32484d')
        text(d, (x, 1064), str(frame), 23, MUTED, align='ms')
    return image


def health_chart(d, lesson, n):
    text(d, (55, 1042), f'{n:03}', 66, PAPER, True)
    x = tx(lesson, n)
    for side, color in enumerate(COLORS):
        y = ty(lesson, lesson.health[0][side])
        trace = [(456, y)]
        for hit in lesson.strikes:
            if hit.frame > n:
                break
            if hit.attacker != side and hit.kind != 'parry':
                u = tx(lesson, hit.frame)
                trace.append((u, y))
                y = ty(lesson, lesson.health[hit.frame][side])
                trace.append((u, y))
        trace.append((x, y))
        d.line(trace, fill=color, width=4, joint='curve')
    d.line((x, 931, x, 1038), BRASS, 2)
    diamond(d, x, 933, 6, BRASS)
    for side, h in enumerate(lesson.health[n]):
        y = ty(lesson, h)
        d.ellipse((x-6, y-6, x+6, y+6), fill=COLORS[side], outline=DEEP, width=2)
        y = 678+126*side
        full = lesson.health[0][side]
        end = round(1264+592*h/full)
        before = round(1264+592*lesson.health[max(0, n-7)][side]/full)
        if before > end:
            d.rectangle((end, y+22, before, y+34), fill='#957354')
        if h > 0:
            d.rectangle((1264, y+22, end, y+34), fill=COLORS[side])
        text(d, (1856, y), f'{h:.1f}', 47, COLORS[side], True, align='rs')


def board(path, base, lesson, n):
    image = base.copy()
    image.paste(load(path, REPLAY_BOX, (DIV, BASE)), (0, 0))
    d = ImageDraw.Draw(image)
    marker(d, 42, 42)
    index = max(k for k, moment in enumerate(lesson.moments) if n >= moment.start)
    note = lesson.moments[index]
    caps(d, 1260, 164, f'Moment   {index+1:02}   /   {len(lesson.moments)}', 22)
    text(d, (1258, 262), note.title, 77, PAPER, True, True, fit=604)
    for i, words in enumerate(note.lines):
        text(d, (1261, 332+48*i), words, 37, fit=596)
    d.line((1276, 447, 1276, 518), STONE, 2)
    (start, _), (end, _) = note.cues
    if n >= start:
        y = 447+round(71*min(1, (n-start)/(end-start)))
        d.line((1276, 447, 1276, y), BRASS, 3)
    for (frame, label), y in zip(note.cues, (447, 518)):
        tint = BRASS if n >= frame else MUTED
        diamond(d, 1276, y, 11, tint, hollow=n < frame)
        text(d, (1311, y+10), label, 33, tint, True)
        caps(d, 1856, y+10, f'F {frame}', 29, tint, 1, 'right')
    health_chart(d, lesson, n)
    return image


def ruler(d, x, hit, remaining, span):
    """Each mark is one native frame before this side's contact."""
    left = x+17
    end = left+790
    start = round(end-hit.lead/span*790)
    pos = round(end-remaining/span*790)
    d.line((left, 864, end, 864), STONE, 3)
    d.line((start, 864, end, 864), BRASS, 6)
    for i in range(span+1):
        tick = round(left+i/span*790)
        height = 9 if i % 5 else 14
        d.line((tick, 864-height, tick, 864+height), STONE if tick < start else BRASS, 2)
    d.line((left, 864, pos, 864), BLUE, 4)
    diamond(d, start, 864, 11, BRASS)
    d.polygon([(pos-10, 840), (pos+10, 840), (pos, 852)], fill=PAPER)
    d.line((pos, 854, pos, 883), PAPER, 2)
    d.line((end, 844, end, 882), CORAL, 3)
    text(d, (x+16, 932), f'Guard at {hit.guard}', 32, BRASS, True)
    text(d, (end, 932), f'Contact at {hit.frame}', 32, CORAL, True, align='rs')


def compare(files, lesson, remaining):
    image = Image.new('RGB', FRAME, INK)
    d = ImageDraw.Draw(image)
    caps(d, 72, 76, 'Timing the guard', 27, BRASS, 4)
    if remaining:
        marker(d, 1597, 33)
        suffix = 's' if remaining != 1 else ''
        caps(d, 942, 74, f'{remaining} frame{suffix} to contact', 22, MUTED, 3, 'center')
        advice = 'Watch when the Warden raises the shield.'
    else:
        caps(d, 1847, 76, 'Contact   /   freeze frame', 23, PAPER, 3, 'right')
        advice = 'Raise the shield just before contact to parry and counter.'
    d.line((70, 113, 1850, 113), EDGE, 2)
    d.line((960, 132, 960, 960), GRID, 2)
    for i, hit in enumerate(lesson.pair):
        x = 68+918*i
        text(d, (x, 195), hit.kind.title(), 72, PAPER, True, True)
        label = f'{hit.action.title()} strike   /   {hit.lead}-frame lead'
        text(d, (x+855, 191), label, 34, MUTED, True, align='rs')
        image.paste(load(files[hit.frame-remaining], (510, 162, 1433, 825), (862, 619)), (x, 212))
        for y in (212, 830):
            d.line((x, y, x+862, y), EDGE, 2)
        ruler(d, x+15, hit, remaining, lesson.approach)
        if not remaining:
            loss = lesson.health[hit.frame-1][0]-lesson.health[hit.frame][0]
            color = CORAL if loss else BLUE
            d.polygon([(x, 745), (x+267, 745), (x+281, 759), (x+281, 811), (x, 811)], fill=DEEP)
            d.line((x, 745, x, 811), color, 4)
            text(d, (x+23, 790), f'{loss:.1f} HP lost' if loss else 'No HP lost', 37, color, True)
    d.line((70, 965, 1850, 965), GRID, 2)
    text(d, (960, 1036), advice, 40, PAPER, True, align='ms')
    return image


def pictures(files, lesson):
    """Yield each drawn RGB plate once and its integer repetition count."""
    for i in range(INTRO):
        image = cover(files[lesson.preview+i])
        yield fade(image, min((i+1)/4, (INTRO-i)/3)), REPEAT
    base = panel(lesson)
    for n in range(lesson.fight, lesson.score):
        yield board(files[n], base, lesson, n), REPEAT
    for i in range(SCORE_HOLD):
        yield fade(load(files[lesson.score+i]), (SCORE_HOLD-i)/7), 1
    for remaining in range(lesson.approach, 0, -1):
        yield compare(files, lesson, remaining), REPEAT
    yield compare(files, lesson, 0), HOLD
    advice = cover(files[lesson.pair[0].guard], end=True)
    yield advice, CREDIT-18
    for i in range(18):
        yield fade(advice, 1-i/17), 1
