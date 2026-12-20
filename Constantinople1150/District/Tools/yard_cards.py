"""Original type and inlaid rules for the optional Unreal development reel.

The rendered image is always the film plate. These transparent marks are
the only added graphics. Both typefaces ship with the district guide.
"""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = Path(__file__).resolve().parents[1] / 'Art' / 'Reference' / 'Fonts'
FRAME = (1920, 1080)
PAPER = (255, 245, 221, 255)
BRASS = (243, 195, 125, 255)
PINE = (7, 23, 26)
SAND = (235, 228, 207, 255)
CHAPTERS = {
    'Nave': ('I', 'Hagia Sophia', 'Santa Sofia', 'BENEATH THE DOME', 'SOB A CÚPULA'),
    'Senate': ('II', 'The Augustaion', 'O Augustaion', 'THE SENATE HOUSE', 'A CASA DO SENADO'),
    'Chalke': ('II', 'The Chalke Gate', 'Porta de Calce', 'THE IMPERIAL APPROACH', 'O ACESSO IMPERIAL'),
    'Headland': ('III', 'The upper street', 'A rua alta', 'DAY TO NIGHT', 'DO DIA À NOITE'),
    'Market': ('III', 'On the Mese', 'Na Mese', 'THE MARKET STREET', 'A RUA DO MERCADO'),
    'Bakery': ('III', 'Bread from the oven', 'Pão do forno', 'THE BAKERY', 'A PADARIA'),
    'Balance': ('A', 'The balance', 'A balança', 'IF LEON SIGNS', 'SE LEÃO ASSINAR'),
    'Knot': ('B', 'Twelve blue threads', 'Doze fios azuis', 'IF THE NEIGHBOURS PAY', 'SE OS VIZINHOS PAGAREM'),
}


@lru_cache(maxsize=18)
def face(height, weight=500, serif=False):
    family = 'CormorantGaramond' if serif else 'SourceSans3'
    f = ImageFont.truetype(str(FONTS / family / (family + '[wght].ttf')), height)
    f.set_variation_by_axes([weight])
    return f


def gradient(height, opacity, bottom=True):
    # A native-resolution mask keeps horizon texture visible through the title.
    fade = Image.new('L', (1, height))
    fade.putdata([round(opacity * (x / (height - 1)) ** 1.25) for x in range(height)])
    if not bottom:
        fade = fade.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    ink = Image.new('RGBA', (FRAME[0], height), PINE)
    ink.putalpha(fade.resize(ink.size))
    return ink


def card(name, lang='en'):
    if name not in CHAPTERS and name not in ('Arrival', 'City'):
        return None
    pt = lang == 'pt'
    first = name == 'Arrival'
    last = name == 'City'
    plate = Image.new('RGBA', FRAME)
    base = Image.new('RGBA', FRAME)
    draw = ImageDraw.Draw(plate)

    def line(x, y, end, tint=BRASS):
        draw.line((x, y, end, y), tint, width=2)

    def diamond(x, y, r, tint=BRASS):
        draw.polygon(((x-r, y), (x, y-r), (x+r, y), (x, y+r)), fill=tint)

    def flower(x, y, r):
        for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            draw.polygon([(x, y), (x+dx*r*.31+dy*r*.21, y+dy*r*.31+dx*r*.21),
                          (x+dx*r, y+dy*r), (x+dx*r*.31-dy*r*.21, y+dy*r*.31-dx*r*.21)], fill=BRASS)
        diamond(x, y, .27*r, PAPER)
        diamond(x, y, .12*r, (*PINE, 255))

    def text(s, x, y, size, color=PAPER, serif=False, weight=500, gap=0, center=False):
        font = face(size, weight, serif)
        if gap:
            widths = [font.getlength(letter) for letter in s]
            if center:
                x -= .5 * (sum(widths) + (len(s)-1) * gap)
            for letter, width in zip(s, widths):
                draw.text((round(x), y), letter, font=font, anchor='ls', fill=color)
                x += width + gap
        else:
            draw.text((x, y), s, font=font, anchor='ms' if center else 'ls', fill=color)

    if first:
        base.alpha_composite(gradient(490, 225), (0, 590))
        text('Constantinopla' if pt else 'Constantinople', 100, 921, 130, serif=True, weight=540)
        line(109, 796, 171)
        flower(195, 796, 13)
        text('1150', 222, 809, 46, BRASS, True, 650, 7)
        text('UNREAL ENGINE     /     EM DESENVOLVIMENTO' if pt else
             'UNREAL ENGINE     /     DEVELOPMENT FOOTAGE', 111, 984, 23, SAND, weight=570, gap=3)
    elif last:
        base.alpha_composite(gradient(740, 239), (0, 340))
        text('Constantinopla 1150' if pt else 'Constantinople 1150', 960, 780,
             90, serif=True, weight=540, center=True)
        line(690, 836, 917)
        diamond(933, 836, 4)
        flower(960, 836, 16)
        diamond(987, 836, 4)
        line(1003, 836, 1230)
        text('@hugosantanna   ×   @maulmota', 960, 912, 43, PAPER, weight=520, center=True)
        text('VERSÃO DE DESENVOLVIMENTO' if pt else 'DEVELOPMENT BUILD',
             960, 978, 23, BRASS, weight=600, gap=4, center=True)
    else:
        numeral, english, portuguese, title, translated = CHAPTERS[name]
        base.alpha_composite(gradient(339, 205), (0, 741))
        text(numeral, 93, 898, 30, BRASS, True, 700, center=True)
        line(124, 890, 180)
        diamond(191, 890, 4)
        text(translated if pt else title, 212, 898, 22, BRASS, weight=600, gap=3)
        text(portuguese if pt else english, 72, 980, 77, PAPER, True, 570)
    shadow = Image.new('RGBA', FRAME, (3, 8, 7, 255))
    shadow.putalpha(plate.getchannel('A').filter(ImageFilter.GaussianBlur(4)).point(lambda x: .87*x))
    base.alpha_composite(shadow, (0, 3))
    base.alpha_composite(plate)
    return base
