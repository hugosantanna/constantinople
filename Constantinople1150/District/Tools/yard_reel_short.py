"""The short opens on physical play, then returns to the streets.

Each row gives the first and after-last *source* frame. Shots keep their
native clock. The bite carries over into Pottery as in the long edit.
"""
WINDOWS = {
    'Guard': (4, 158), 'Bow': (27, 71), 'Spell': (74, 146),
    # Leave time for day, evening and late night on the upper street.
    # Shorter approaches preserve the reveal at the top of the gate.
    'Arrival': (8, 125), 'Nave': (53, 195), 'Gold': (37, 118),
    'Dusk': (38, 126), 'Senate': (13, 104), 'Chalke': (15, 105), 'Triumph': (52, 147),
    'Headland': (22, 160),
    'Market': (4, 125), 'Weaver': (10, 92), 'Well': (5, 109),
    'Bakery': (163, 390), 'Pottery': (11, 137),
    'Arm': (18, 138), 'Talent': (23, 111), 'Magic': (25, 93), 'Train': (20, 108),
    'TestAI': (25, 183), 'Result': (0, 120), 'Journal': (31, 145),
    'Balance': (10, 104), 'Knot': (10, 112), 'City': (0, 146)
}

# The shorter edit needs concise text that describes the surviving action.
NOTES = {
    'Guard': [(8, 'Parry. Answer with the sword.\n[Metal rings against a shield.]',
               'Apare e revide com a espada.\n[Metal contra o escudo.]')],
    'Bow': [(28, '[A bowstring twangs.]', '[A corda do arco vibra.]')],
    'Spell': [(76, 'A storm gathers. [Thunder.]', 'Vem a tempestade. [Trovão.]')],
    'Arrival': [(16, 'Constantinople, 1150. [Wind on the roofs.]',
                 'Constantinopla, 1150. [Vento nos telhados.]')],
    'Nave': [(36, 'Beneath the dome of Hagia Sophia.', 'Sob a cúpula de Santa Sofia.')],
    'Gold': [(40, 'The church and city offered in gold.', 'A igreja e a cidade em mosaico dourado.')],
    'Dusk': [(39, 'The lamps come on at dusk.', 'As lamparinas se acendem ao anoitecer.')],
    'Senate': [(10, 'The Senate House on the Augustaion.', 'A Casa do Senado no Augustaion.')],
    'Chalke': [(13, 'The Chalke Gate leads to the palace.', 'A Porta de Calce leva ao palácio.')],
    'Triumph': [(24, 'A lost mosaic reimagined in the dome.', 'Um mosaico perdido, recriado na cúpula.')],
    'Headland': [(24, 'L advances the hour. Watch the windows.', 'L avança a hora. Observe as janelas.')],
    'Market': [(10, 'On the Mese. [Footsteps on stone.]', 'Na Mese. [Passos na pedra.]')],
    'Weaver': [(12, 'The weaver’s indigo awning.', 'O toldo azul da tecelã.')],
    'Well': [(10, 'Anna — “Blue cloth is dear this week.”',
              'Anna — “O tecido azul está caro esta semana.”')],
    'Bakery': [(165, '[A coin clinks.] One loaf changes hands.',
                '[Tilintar de uma moeda.] Um pão muda de mãos.'),
               (287, 'Turn the loaf. F takes a bite.', 'Gire o pão. F dá uma mordida.')],
    'Pottery': [(14, 'Lift the jug and throw it.', 'Pegue a jarra e arremesse.'),
                (88, '[Clay shatters.]', '[A jarra se quebra.]')],
    'Arm': [(20, 'B opens the Bronze Yard. Choose your weapon.',
             'B abre o Pátio de Bronze. Escolha sua arma.')],
    'Talent': [(26, 'Light step unlocks True flight.', 'Passo leve libera Voo certeiro.')],
    'Magic': [(28, 'Set a spell for each key.', 'Um feitiço para cada tecla.')],
    'Train': [(23, 'Select your opponent and difficulty.', 'Escolha o oponente e a dificuldade.')],
    'TestAI': [(28, 'Leon picks his own attacks.\nPress Space to dodge.',
                'Leão escolhe os golpes.\nUse Espaço para se esquivar.')],
    'Result': [(3, 'A new bout. The scout falls.\n[The victory cue sounds.]',
                'Outro duelo. O batedor cai.\n[Sinal de vitória.]')],
    'Journal': [(34, 'Anna’s blue thread. Who will pay for the bread?',
                 'O fio azul de Anna. Quem paga pelo pão?')],
    'Balance': [(12, 'Leon loses two weeks’ pay.', 'Leão perde duas semanas de soldo.')],
    'Knot': [(12, 'Or the neighbours repay the debt.', 'Ou os vizinhos pagam a dívida.')],
    'City': [(12, 'Development build by @hugosantanna and @maulmota.',
              'Versão em desenvolvimento de @hugosantanna e @maulmota.')]
}

# Distinguish a shorter excerpt from a failed action in a full take.
BEATS = {
    'Bow': ['fire', 'impact'],
    'Spell': ['cast.storm'],
}

CHAPTERS = {
    'Guard': ('Into the Bronze Yard', 'No Pátio de Bronze'),
    'Arrival': ('Constantinople 1150', 'Constantinopla 1150'),
    'Senate': ('The Augustaion', 'O Augustaion'),
    'Headland': ('The upper street', 'A rua alta'),
    'Market': ('On the Mese', 'Na Mese'),
    'Arm': ('Prepare for a bout', 'Prepare-se para a luta'),
    'TestAI': ('Against the trainer', 'Contra o instrutor'),
    'Journal': ('The Blue Knot', 'O nó azul'),
    'City': ('Above the square', 'Sobre a praça')
}
