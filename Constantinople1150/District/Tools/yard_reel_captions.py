"""Optional text tracks. Artwork and in-game prompts stay visible by default."""
from textwrap import wrap
from yard_reel_short import NOTES as SHORT

# Cue frame within the original take, English and Brazilian Portuguese.
# Camera rails show the installed district. The Yard is an invented game.
NOTES = {
    'Arrival': [(15, 'Constantinople, 1150.\n[Wind above the roofs.]',
                 'Constantinopla, 1150.\n[Vento sobre os telhados.]')],
    'Nave': [(12, 'Hagia Sophia. Look up past the marble arcades.',
              'Santa Sofia. Olhe além das arcadas de mármore.'),
             (130, 'Press G to fly above the nave.',
              'Aperte G para sobrevoar a nave.')],
    'Gold': [(10, 'Above the bronze doors, Justinian offers the church and Constantine the city.',
              'Sobre as portas de bronze, Justiniano oferece a igreja e Constantino, a cidade.')],
    'Dusk': [(8, 'L changes the light. At night the lamps pick out the gold.',
              'L muda a iluminação. À noite, as lamparinas realçam o ouro.')],
    'Senate': [(9, 'The Senate House, reconstructed on the edge of the Augustaion.',
                'A Casa do Senado, reconstituída junto ao Augustaion.')],
    'Reading': [(6, 'Press E to read the plaque. Pause here for the full text.',
                 'E abre a placa. Pause aqui para ler o texto inteiro.')],
    'Chalke': [(9, 'The Chalke Gate marks the approach to the imperial palace.',
                'A Porta de Calce marca o acesso ao palácio imperial.')],
    'Triumph': [(8, 'A lost subject, imagined here in the dome.\nIts position in 1150 is uncertain.',
                 'Uma cena perdida, recriada na cúpula.\nSeu lugar em 1150 é incerto.')],
    'Court': [(6, 'Beyond the gate, we imagined a court\nwhere visitors might wait.',
               'Além da porta, um pátio imaginário\npara quem aguarda a entrada.')],
    'Headland': [(8, 'L advances the hour. Watch the windows.\nShift + L pauses the clock.',
                  'L avança a hora. Observe as janelas.\nShift + L pausa o relógio.')],
    'Map': [(6, 'Press M to choose a place to visit.', 'Aperte M para escolher um destino.')],
    'Market': [(10, 'V changes to an over-the-shoulder view.\n[Footsteps on stone.]',
                'V muda para a câmera em terceira pessoa.\n[Passos na pedra.]')],
    'Weaver': [(5, 'An indigo awning and wool mark the weaver’s house.',
                'Um toldo azul e lã marcam a casa da tecelã.')],
    'Well': [(8, 'Press E to greet Anna.\n“Blue cloth is dear this week.”',
              'Aperte E para falar com Anna.\n“O tecido azul está caro esta semana.”')],
    'Bakery': [(11, 'E asks the baker for a loaf.',
                'Aperte E para pedir pão ao padeiro.'),
               (169, '[A coin clinks.] The baker picks up a loaf.',
                '[Tilintar de uma moeda.] O padeiro pega um pão.'),
               (282, 'Turn the loaf. E stows it. F takes a bite.',
                'Gire o pão. E guarda o pão. F dá uma mordida.')],
    'Pottery': [(6, 'E lifts the jug. Left-click to throw it.',
                 'E pega a jarra. Clique para arremessar.'),
                (88, '[Clay shatters on stone.]', '[Barro se partindo na pedra.]')],
    'Arm': [(6, 'B opens the Bronze Yard from the city. Try a weapon before equipping it.',
             'B abre o Pátio de Bronze na cidade. Veja a arma antes de equipá-la.')],
    'Fitting': [(5, 'Press R or click the right stick\nto inspect your gear up close.',
                 'Use R ou aperte o analógico direito\npara examinar seu equipamento.')],
    'Talent': [(5, 'K opens the talent tree.\nLight step unlocks True flight.',
                'K abre os talentos.\nPasso leve libera Voo certeiro.')],
    'Magic': [(6, 'Assign a spell to each of the keys 1, 2 and 3.',
               'Escolha um feitiço para cada tecla de 1 a 3.')],
    'Train': [(6, 'Choose a trainer and a difficulty. F starts the bout.',
               'Escolha o oponente e a dificuldade. F inicia o combate.')],
    'Study': [(8, 'F7 opens the combat study.\nCompare strikes and turn the camera.',
               'F7 abre o estudo de combate.\nCompare golpes e gire a câmera.')],
    'Guard': [(4, 'Press X just before the blow.\n[A sharp parry.]',
               'Use X pouco antes do golpe para aparar.\n[Soa um golpe seco.]'),
              (108, 'Hold X to block.\n[The shield takes the blow.]',
               'Segure X para bloquear.\n[O escudo recebe o golpe.]')],
    'Bow': [(4, 'Hold Z to draw. Release to shoot.\n[A bowstring twangs.]',
             'Segure Z e solte para atirar.\n[A corda vibra.]'),
            (103, 'A second arrow, then a frost spell.', 'Outra flecha, depois um feitiço de gelo.')],
    'Spell': [(6, 'A ward softens the flames. Frost slows the advance.',
               'A égide amortece as chamas. O gelo retarda o avanço.'),
              (103, '[Thunder rolls.]\nUse 5 to drink a mana potion.',
               '[Trovoada.]\nUse 5 para beber uma poção de mana.')],
    'TestAI': [(6, 'Press Space to dodge.\n[A blade whistles past.]',
                'Use Espaço para se esquivar.\n[A lâmina sibila.]'),
               (96, 'Leon picks his own attacks.\nWatch his sword hand.',
                'Leão escolhe os golpes.\nObserve a mão que segura a espada.')],
    'Result': [(6, 'A new bout against the scout.\nEnter to fight again. B returns to town.',
                'Outro duelo, contra o batedor.\nEnter para lutar de novo. B para voltar.')],
    'Journal': [(6, 'Open the journal. J or RB + click LS.\nFollow Anna’s blue thread.',
                 'Abra o diário com J ou RB + clique em LS.\nSiga o fio azul de Anna.')],
    'Balance': [(5, 'If Leon signs, it costs him two weeks’ pay. The oven stays lit.',
                 'Se Leão assina, perde duas semanas de soldo. O forno segue aceso.')],
    'Knot': [(5, 'If the neighbours pay, Anna ties twelve blue threads at the well.',
              'Se os vizinhos pagam, Anna amarra doze fios azuis no poço.')],
    'City': [(14, 'Development build by @hugosantanna and @maulmota.',
              'Versão em desenvolvimento de @hugosantanna e @maulmota.')]
}


def timestamp(frame):
    ms = round(frame * 1000/30)
    seconds, fraction = divmod(ms, 1000)
    minutes, s = divmod(seconds, 60)
    h, m = divmod(minutes, 60)
    return f'{h:02d}:{m:02d}:{s:02d},{fraction:03d}'


def tracks(shots, folder):
    result = []
    for position, language in enumerate(('en', 'pt'), 1):
        lines = []
        cursor = 0
        for shot in shots:
            cues = (SHORT if shot.short else NOTES)[shot.name]
            for i, row in enumerate(cues):
                start = max(shot.start, row[0])
                end = min(shot.stop - 3, cues[i+1][0]-3 if i+1 < len(cues) else shot.stop-3)
                if end-start < 18:
                    continue
                text = '\n'.join(s for p in row[position].splitlines() for s in wrap(p, 43))
                times = f'{timestamp(cursor+start-shot.start)} --> {timestamp(cursor+end-shot.start)}'
                lines.append(f'{len(lines)+1}\n{times}\n{text}\n\n')
            cursor += shot.length
        dest = folder/f'Guide-{language}.srt'
        dest.write_text(''.join(lines), encoding='utf-8')
        if lines:
            result.append(dest)
    return result



def optional(path):
    """Keep both text tracks off by default in our freshly muxed MP4.

    Some versions of the MP4 muxer force the first subtitle on even with
    both dispositions set to zero. Touch only the track_enabled flag on
    the two subtitle tracks. Keep the chapter, video and audio headers
    unchanged. Skip the media payload entirely, even on long edits.
    """
    with path.open('r+b') as out:
        def children(start, end):
            while start < end:
                out.seek(start)
                size = int.from_bytes(out.read(4), 'big')
                tag = out.read(4)
                if size == 1:
                    size = int.from_bytes(out.read(8), 'big')
                if size == 0:
                    size = end-start
                if size < out.tell()-start or start+size > end:
                    raise ValueError(f'Bad box {tag} in pending movie')
                yield tag, (out.tell(), start+size)
                start += size

        root = dict(children(0, path.stat().st_size))
        flags = []
        for tag, box in children(*root[b'moov']):
            if tag != b'trak':
                continue
            track = dict(children(*box))
            media = dict(children(*track[b'mdia']))
            out.seek(media[b'hdlr'][0]+8)
            if out.read(4) == b'sbtl':
                # tkhd full box starts with a version byte and three flag bytes.
                flags.append(track[b'tkhd'][0]+3)
        if len(flags) != 2:
            raise ValueError('Expected English and Portuguese subtitle tracks')
        for offset in flags:
            out.seek(offset)
            active = out.read(1)[0]
            if active & 1:
                out.seek(offset)
                out.write(bytes([active & 0xfe]))
