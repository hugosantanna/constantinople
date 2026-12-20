"""Build a spoiler-light, bilingual PDF using the actual packaged Regia journey.

Requires Pillow and reportlab. Each named group must contain both TestCampaign
(step 120) and TestPause (step 6 or 1). Run campaign_board.py first for the full
story, audio and path audit. This tool reads six unaltered views per language.
"""
from __future__ import annotations

import argparse
from io import BytesIO
from pathlib import Path
import re

from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

DISTRICT = Path(__file__).resolve().parents[1]
FONTS = DISTRICT / 'Art/Reference/Fonts'
W, H = A4
M = 30
END = W - M
PAPER, INK, RED, BRASS, FAINT, SUB = map(HexColor, (
    '#FAF6EC', '#142C34', '#852F1C', '#E7C678', '#D6C9AC', '#455853'))

TRIP = [
    (120,
     ('At the quay', 'Choose 1 for the boat. Wait for the clerk or press Space to skip the crossing. Press Enter, browse six callings with Up and Down, then press Enter to choose. P changes the language.'),
     ('No cais', 'Escolha 1 para chegar de barco. Espere o escrivão ou pule a travessia com Espaço. Pressione Enter, percorra os seis ofícios com as setas para cima e para baixo e confirme com Enter. P muda o idioma.')),
    (360,
     ('The witness', 'On foot with empty hands, press J, Enter, then J to accept the linen note and close the book. In daylight press M, then 0. Turn left by the well. Approach Anna or Leontios and press E.'),
     ('A testemunha', 'A pé e de mãos vazias, use J, Enter e J para aceitar o bilhete e fechar o diário. Durante o dia, pressione M e depois 0. Vire à esquerda no poço. Aproxime-se de Anna ou Leontios e pressione E.')),
    (600,
     ('One coin for a loaf', 'Press M, then 3. Walk through the middle arch before turning left toward the seller. Press E once. Wait for the bread, then press F while inspecting it. The receipt goes into your journal.'),
     ('Uma moeda por um pão', 'Use M e depois 3. Passe pelo arco central antes de virar à esquerda em direção ao vendedor. Pressione E uma vez. Espere o pão e use F ao examiná-lo. O recibo fica no diário.')),
    (1320,
     ('The Bronze Yard', 'Press B, then 4. Select Drill and press F. Tap X just before impact or dodge with Space. Defend five times. Winning a duel also counts. Press B to leave, then M, 0 and E to greet a witness again.'),
     ('O Pátio de Bronze', 'Use B e depois 4. Selecione Exercício e pressione F. Toque em X antes do impacto ou esquive com Espaço. Defenda cinco golpes ou vença um duelo. Saia com B, volte com M e 0 e use E no poço.')),
    (2160,
     ('From the well to the church', 'Press J and choose a verdict. Enter reviews it and Enter again commits it. Close the book. Press Tab, select the main campaign and press Enter. In the valley, T switches between dusk and dawn. Walk to the church door and press E.'),
     ('Do poço à igreja', 'Use J e escolha um veredito. Enter mostra a decisão e Enter de novo a confirma. Feche o diário. Use Tab, selecione a campanha principal e pressione Enter. No vale, T alterna entre o anoitecer e a manhã. Vá até a porta da igreja e pressione E.')),
]

# Action in English and Portuguese, keyboard, controller. A slash names
# alternatives. The three D-pad spell directions follow the order of slots.
BINDS = [
    ('Move / look', 'Mover / olhar', 'W A S D  /  Mouse', 'LS  /  RS'),
    ('City map', 'Mapa da cidade', 'M', 'View'),
    ('Bakery journal', 'Diário da padaria', 'J', 'RB + L3'),
    ('Campaign book', 'Campanha', 'Tab', 'RB + View'),
    ('Equipment and training', 'Equipamento e treino', 'B', 'L3'),
    ('Talk or interact', 'Falar ou interagir', 'E', 'A'),
    ('Dialogue / retry', 'Diálogo / tentar de novo', 'Enter', 'A'),
    ('Light attack', 'Ataque leve', ('Z or left click', 'Z ou clique esquerdo'), 'RT'),
    ('Heavy attack', 'Ataque forte', 'C', 'RB'),
    ('Guard / parry', 'Bloquear / aparar', ('X or right click', 'X ou clique direito'), 'LT'),
    ('Bash', 'Empurrão', 'E', 'LB'),
    ('Dodge', 'Esquiva', ('Space', 'Espaço'), 'A'),
    ('Swap shoulder', 'Trocar ombro', 'Q', 'R3'),
    ('Spells', 'Feitiços', '1   /   2   /   3', ('D-pad left / up / right', 'Direcional esq. / cima / dir.')),
    ('Health / mana / stamina', 'Vida / mana / vigor', '4   /   5   /   6', ('D-pad down / X / B', 'Direcional baixo / X / B')),
    ('Pause', 'Pausa', 'Esc', 'Menu'),
]


def views(group, pt):
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', group):
        raise ValueError('Use a Yard group name.')
    found = {}
    for name, marker, frames in (
        ('TestCampaign', 'PASS campaign continuity', [row[0] for row in TRIP]),
        ('TestPause', 'PASS pause controls', [48])
    ):
        home = DISTRICT / 'Checks/Yard' / group / name
        raw_args = (home / 'arguments.txt').read_bytes()
        codec = 'utf-16' if raw_args.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
        args = raw_args.decode(codec, errors='replace').splitlines()
        path = home / 'Saved/DistrictReview/Yard' / group / name
        result = (path / 'result.txt').read_text(encoding='utf-8-sig').splitlines()
        if (('-YardPT' in args) != pt or ('-PT' in args) != pt or '-YardFilm=' + name not in args or
                '-YardGroup=' + group not in args or '-nullrhi' in args):
            raise ValueError(f'Check language, shot and rendering of {name} in {group}')
        if marker not in result or 'complete=1' not in result or any('FAILED' in line for line in result):
            raise ValueError(f'Unverified {name} in {group}')
        for frame in frames:
            source = path / f'{name}_{frame:05d}.png'
            # Compress for document delivery. Keep the complete 16:9 frame.
            with Image.open(source) as raw:
                if raw.width < 960 or raw.width * 9 != raw.height * 16 or raw.format != 'PNG':
                    raise ValueError(f'Expected a full-width native 16:9 view in {source.name}')
                rgb = raw.convert('RGB')
                rgb.thumbnail((960, 540), Image.Resampling.LANCZOS)
                buf = BytesIO()
                rgb.save(buf, format='JPEG', quality=94, subsampling=0)
                found[frame] = ImageReader(buf)
    return found


def guide(groups, revision):
    if not re.fullmatch('[a-f0-9]{7,40}', revision):
        raise ValueError('Specify the game build revision in hexadecimal.')
    pdfmetrics.registerFont(TTFont('TitleFace', str(FONTS / 'CormorantGaramond/CormorantGaramond[wght].ttf')))
    pdfmetrics.registerFont(TTFont('TextFace', str(FONTS / 'SourceSans3/SourceSans3[wght].ttf')))
    buf = BytesIO()
    c = Canvas(buf, pagesize=A4, invariant=1, pageCompression=1)
    c.setTitle('Constantinople 1150 | The Bell Below / O sino sob a igreja')
    c.setAuthor('Constantinople 1150')
    c.setSubject('Unreal Engine | Chapter I | EN / PT-BR | ' + revision)
    c.setViewerPreference('DisplayDocTitle', 'true')

    def box(x, y, width, height, color):
        c.setFillColor(color)
        c.rect(x, H-y-height, width, height, stroke=0, fill=1)

    def text(x, y, message, size, color=INK, face='TextFace', bound=END):
        stop = x + pdfmetrics.stringWidth(message, face, size)
        if stop > bound + .1:
            raise ValueError(f'Overset by {stop-bound:.1f} pt at {y} for {message}')
        # ReportLab reads the light static master of our two variable faces.
        # Add a small outline so fine stems survive phone-size rendering.
        c.saveState()
        c.setFillColor(color)
        c.setStrokeColor(color)
        c.setLineJoin(1)
        c.setLineWidth(size * (.028 if face == 'TextFace' else .008))
        letters = c.beginText(x, H-y)
        letters.setTextRenderMode(2)
        letters.setFont(face, size)
        letters.textOut(message)
        c.drawText(letters)
        c.restoreState()
        return stop

    def paragraph(x, y, words, width, height, size=12.3, color=INK):
        line = ''
        start = y
        for word in words.split() + [None]:
            test = (line + ' ' + (word or '')).strip()
            if word is None or pdfmetrics.stringWidth(test, 'TextFace', size) > width:
                if y-start+size > height:
                    raise ValueError(f'Paragraph exceeds {height} pt at {start} for {words}')
                text(x, y, line, size, color, bound=x+width)
                y += size * 1.18
                line = word or ''
            else:
                line = test

    def goto(x, y, label, target, color):
        end = text(x, y, label, 11, color)
        box(x, y+3, end-x, .45, color)
        c.linkRect(label, target, (x, H-y-6, end, H-y+12), thickness=0, relative=0)

    def header(index, title, label, buddy):
        c.bookmarkPage(str(index))
        c.addOutlineEntry(title, str(index))
        box(0, 0, W, H, PAPER)
        box(0, 0, W, 93, INK)
        box(0, 93, W, 2, BRASS)
        text(M, 27, label, 10.4, BRASS)
        goto(END-61, 27, 'English' if pt else 'Português', str(buddy), BRASS)
        text(M, 71, title, 40, PAPER, 'TitleFace')
        box(M, 799, END-M, .7, FAINT)
        text(M, 820, ('Desenvolvimento' if pt else 'Development') + '   /   Unreal Engine   /   ' + revision[:7],
             10.4, SUB)
        page = index % 2
        dest = (('Controls and combat', 'Comandos e combate') if page else ('Travel guide', 'Roteiro'))[pt]
        goto(END-176, 820, dest, str(index+1 if page else index-1), RED)
        text(END-24, 820, str(index) + ' / 4', 10.5, SUB)

    for i, group in enumerate(groups):
        pt = bool(i)
        imgs = views(group, pt)
        label = ('CONSTANTINOPLE  1150      /      CHAPTER  I      /      FIRST JOURNEY',
                 'CONSTANTINOPLA  1150      /      CAPÍTULO  I      /      PRIMEIRA VIAGEM')[pt]
        header(2*i+1, ('The Bell Below', 'O sino sob a igreja')[pt], label, 3-2*i)
        text(M, 117, ('On Windows, open Play-Development.cmd beside the Windows folder in the extracted build.',
                      'Após extrair o jogo, abra Play-Development.cmd ao lado da pasta Windows.')[pt], 12.3, RED)
        for n, row in enumerate(TRIP):
            key = row[0]
            heading, details = row[1+i]
            top = 135 + n * 117
            width = 177
            c.drawImage(imgs[key], M, H-top-width*9/16, width, width*9/16)
            x = M + width + 15
            text(x, top+16, f'0{n+1}', 13.8, RED)
            text(x+25, top+17, heading, 21.5, INK, 'TitleFace')
            paragraph(x, top+37, details, END-x, 72, 12)
            box(M, top+108, END-M, .55, FAINT)
        text(M, 737, ('Continuing your journey', 'Retomar a viagem')[pt], 18, RED, 'TitleFace')
        paragraph(M, 755, (
            'Use the same launcher each time. Choose 2 for the main save, then Tab to resume the chapter. Option 8 has its own save. Option 7 previews the valley without saving quest progress.',
            'Use sempre o mesmo atalho. Escolha 2 para o jogo principal e Tab para retomar o capítulo. A opção 8 tem um arquivo separado. A opção 7 mostra o vale sem salvar o progresso da missão.'
        )[pt], END-M, 38, 11.6)
        c.showPage()

        header(2*i+2, ('Controls and combat', 'Comandos e combate')[pt], label, 4-2*i)
        w = 266
        c.drawImage(imgs[48], M, H-116-w*9/16, w, w*9/16)
        x = M+w+15
        text(x, 132, ('Esc  /  Controls & settings', 'Esc  /  Controles e ajustes')[pt], 18.2, RED, 'TitleFace')
        paragraph(x, 154, (
            'Press Esc or the controller Menu button during play. Close your book or inventory first. Drag the sensitivity slider or use Left and Right to adjust it from 25% to 300% in steps of 5.',
            'Durante o jogo, pressione Esc ou Menu no controle. Feche o diário ou o inventário primeiro. Arraste a barra ou use as setas laterais para mudar a sensibilidade de 25% a 300%, em passos de 5 pontos.'
        )[pt], END-x, 72, 11.7)
        paragraph(x, 229, (
            'Invert mouse Y if needed. Keyboard and stick speed have their own slider. Your profile saves these settings.',
            'É possível inverter o eixo Y. Teclado e analógico usam outra barra. O perfil salva esses ajustes.'
        )[pt], END-x, 43, 11.7, SUB)
        box(M, 286, END-M, 23, INK)
        cols = (M+10, M+203, M+360, END)
        headings = (('Action', 'Keyboard / mouse', 'Controller'), ('Ação', 'Teclado / mouse', 'Controle'))[pt]
        for j, name in enumerate(headings):
            text(cols[j], 302, name, 11.6, BRASS, bound=cols[j+1]-5)
        for k, row in enumerate(BINDS):
            y = 309+k*22
            if k == 7:
                box(M, y, END-M, 1, RED)
            for j, val in enumerate((row[i], row[2], row[3])):
                text(cols[j], y+15, val[i] if isinstance(val, tuple) else val, 12,
                     RED if j == 1 else INK, bound=cols[j+1]-5)
            box(M, y+21.6, END-M, .4, FAINT)
        text(M, 693, ('Under the church', 'Sob a igreja')[pt], 21, RED, 'TitleFace')
        paragraph(M, 714, (
            'Before leaving the city, press B to equip your seal in the Neck slot. In the crypt, use E at clues and grave markers. Check Tab for the side quest. After a defeat, press Enter to retry.',
            'Antes de sair da cidade, use B para equipar o selo no espaço Pescoço. Na cripta, use E nas pistas e nas placas. Veja a missão opcional em Tab. Se perder uma luta, use Enter para tentar de novo.'
        )[pt], END-M, 44, 12.2)
        paragraph(M, 766, (
            'Watch the health bar. A red flask takes time to drink. Find an opening near half health. Try Spark with a spear or Hoarfrost with a staff while your stamina returns.',
            'Observe a vida. Beber uma poção vermelha leva tempo. Procure uma abertura perto da metade da barra. Use Faísca com a lança ou Geada com o bastão enquanto recupera o vigor.'
        )[pt], END-M, 28, 11.6, SUB)
        c.showPage()
    c.save()
    return buf.getvalue()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('english')
    ap.add_argument('portuguese')
    ap.add_argument('revision')
    ap.add_argument('output', type=Path)
    args = ap.parse_args()
    try:
        payload = guide([args.english, args.portuguese], args.revision)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open('xb') as stream:
            stream.write(payload)
        print(args.output, len(payload))
    except (ValueError, OSError) as error:
        ap.error(str(error))


if __name__ == '__main__':
    main()
