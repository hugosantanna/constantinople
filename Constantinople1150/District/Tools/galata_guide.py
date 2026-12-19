"""The date and status of each landmark stay in the view itself."""
from guide import Canvas,GOLD,MUTED,IVORY,LIGHT

# Same click region as the drawing in Regia/Guide.cpp. This is a camera
# selection, separate from the numbered and lettered travel destinations.
def map_entry(g,pt):
    x=1496;y=666;w=480;h=198
    g.rect(x,y,w,h,'#102527ed','#967148',1.5,7)
    g.line([(x+16,y+12),(x+w-16,y+12)],'#715f42',1.)
    # An original ink elevation keeps the two sites distinct at map scale.
    for i in range(3):
        g.line([(x+19+9*i,y+152+8*i),(x+138-11*i,y+152+8*i)],'#7ca1a2',1.8)
    def outline(points,fill='#192e2f',ink=GOLD):
        g.poly([(x+u,y+v) for u,v in points],fill,ink,1.6)
    outline([(22,146),(52,114),(96,116),(139,146)])
    outline([(40,120),(40,64),(36,57),(68,57),(64,65),(64,119)])
    outline([(34,56),(52,28),(70,56)],'#997345')
    for i in range(3):g.line([(x+44+i*8,y+66),(x+44+i*8,y+76)],GOLD,3.)
    for i in range(2):g.line([(x+52,y+82+i*12),(x+52,y+87+i*12)],LIGHT,1.8)
    outline([(89,133),(89,89),(95,89),(95,95),(103,95),(103,89),
             (109,89),(109,95),(116,95),(116,89),(122,89),(122,133)])
    outline([(69,146),(69,116),(76,116),(76,121),(85,121),(85,116),
             (92,116),(92,121),(101,121),(101,116),(108,116),(108,121),
             (117,121),(117,116),(124,116),(124,121),(133,121),(133,146)])
    g.line([(x+81,y+134),(x+81,y+145)],GOLD,4.)
    g.key('G',x+161,y+57,38)
    g.text('Gálata' if pt else 'Galata',x+217,y+57,42,IVORY,'title',660)
    for i,line in enumerate(('Ver a fortaleza bizantina','e a torre do século XIV') if pt else
                            ('View the Byzantine fort','and the 14th-century tower')):
        assert g.text(line,x+163,y+111+i*32,24,MUTED,weight=530)<308
    g.text('›',x+448,y+55,38,LIGHT,anchor='mm')

NOTES=(
    (('Across the Golden Horn',
      'The Byzantine fort stood at the water’s edge.',
      'The Genoese built the tower on the hill nearly',
      'two centuries after 1150. Compare the two views.'),
     ('Do outro lado do Corno de Ouro',
      'A fortaleza bizantina ficava à beira da água.',
      'Os genoveses ergueram a torre na colina quase',
      'dois séculos depois de 1150. Compare as vistas.')),
    (('The Kastellion',
      'The harbour fort anchored one end of the chain.',
      'Its vaulted base survives beneath Yeraltı Mosque.',
      'We imagined the upper defences as they might',
      'have looked in 1150.'),
     ('O Kastellion',
      'A fortaleza prendia uma ponta da corrente do porto.',
      'A base abobadada fica sob a mesquita de Yeraltı.',
      'Imaginamos como seriam as defesas superiores',
      'em 1150.')),
    (('The harbour chain',
      'In 1203, crusaders took the fort and broke through',
      'the barrier. Turn the windlass to lift the chain',
      'across the passage. The mechanism is our',
      'interpretation.'),
     ('A corrente do porto',
      'Em 1203, os cruzados tomaram a fortaleza e',
      'romperam a barreira. Gire o guincho para erguer',
      'a corrente na passagem. O mecanismo é uma',
      'interpretação nossa.')),
    (('Galata Tower',
      'The Genoese tower dates to the mid-1300s.',
      'The conical roof was restored in 1965–67.',
      'We included this later landmark to help you',
      'recognise the skyline.'),
     ('Torre de Gálata',
      'A torre genovesa é de meados do século XIV.',
      'O telhado cônico foi restaurado entre 1965 e 1967.',
      'Incluímos este monumento posterior para ajudar',
      'a reconhecer a paisagem.')),
    (('Closing the harbour',
      'Timber floats supported the barrier across the',
      'Golden Horn. Here we have left a passage beside',
      'the fort. Lift the submerged links to close it.',
      'Its position and width are conjectural.'),
     ('Fechar o porto',
      'Boias de madeira sustentavam a corrente no',
      'Corno de Ouro. Deixamos uma passagem junto',
      'à fortaleza. Erga os elos submersos para fechá-la.',
      'Sua posição e largura são hipotéticas.')),
)
EARLY=(
    (('The Byzantine shore',
      'The fort guarded the entrance to the Golden Horn.',
      'The hill behind it had no Genoese tower in 1150.',
      'The houses and fields suggest a possible setting.'),
     ('A margem bizantina',
      'A fortaleza protegia a entrada do Corno de Ouro.',
      'Em 1150, a colina ainda não tinha a torre genovesa.',
      'As casas e os campos sugerem uma paisagem possível.')),
    NOTES[1],NOTES[2],
    (('Before the tower',
      'The later landmark is hidden. The crest is at the',
      'site of Galata Tower. The paths and planting are',
      'an interpretation of the slope in Byzantine times.'),
     ('Antes da torre',
      'A torre foi ocultada. No topo desta colina seria',
      'erguida a Torre de Gálata. Os caminhos e a',
      'vegetação são uma interpretação da encosta',
      'na época bizantina.')),
    NOTES[4],
)
WIDTH=704
HEIGHT=252
STRIP=78

def sheets():
    for pt in (False,True):
        g=Canvas(WIDTH*2,HEIGHT*5+STRIP*2+46+102)
        for early,notes in enumerate((NOTES,EARLY)):
            x=WIDTH*early
            for j,entry in enumerate(notes):
                y=HEIGHT*j
                title,*lines=entry[pt]
                g.rect(x+3,y+3,WIDTH-6,HEIGHT-6,'#102326ef','#967148',1.6,6)
                g.motif(x+34,y+37,10.4)
                label=('MARGEM BIZANTINA' if pt else 'BYZANTINE SHORE') if early else ('GÁLATA   /   DUAS ÉPOCAS' if pt else 'GALATA   /   TWO PERIODS')
                g.text(label,x+57,y+37,20,GOLD,weight=600,tracking=2.)
                g.text(f'0{j+1}   /   05',x+WIDTH-34,y+37,20,MUTED,weight=610,anchor='rm')
                assert g.text(title,x+31,y+79,42,IVORY,'title',640)<WIDTH-60
                for i,line in enumerate(lines):
                    assert g.text(line,x+33,y+127+i*30,25,IVORY,weight=490)<WIDTH-58,line
            y=HEIGHT*5+early*STRIP
            g.rect(3,y+3,WIDTH*2-6,STRIP-6,'#102326ec','#886844',1.5,5)
            toggles=('Mostrar torre genovesa','Show later tower') if early else ('Ocultar torre genovesa','Hide later tower')
            actions=[(37,'←  →','Vista' if pt else 'View'),(261,'T',toggles[not pt]),
                     (672,'L','Hora' if pt else 'Time'),(850,'P','English' if pt else 'Português'),
                     (1109,'Esc','Voltar ao passeio' if pt else 'Return to walk')]
            for u,key,line in actions:
                k=g.key(key,u,y+STRIP/2,38)
                assert u+k+14+g.text(line,u+k+14,y+STRIP/2,24,IVORY,weight=540)<WIDTH*2-15
        # Keep location credits in the game when distributed on its own.
        y=HEIGHT*5+STRIP*2
        g.rect(3,y+3,WIDTH-6,40,'#102326de',r=5)
        line='© OpenStreetMap contributors   ·   openstreetmap.org/copyright'
        assert g.text(line,WIDTH/2,y+23,21,MUTED,weight=530,anchor='mm')<WIDTH-27
        # Two reversible states of the large button. The metal links
        # and the direction mark remain legible without colour.
        y+=46
        for i in range(2):
            x=WIDTH*i
            g.rect(x+3,y+3,WIDTH-6,95,'#112c2df9','#d9af72',2,8)
            g.rect(x+10,y+10,WIDTH-20,81,'#263d3d' if i else '#493824','#916d44',1,5)
            g.key('C',x+39,y+50,45)
            text=(('Erguer a corrente','Baixar a corrente') if pt else ('Raise chain','Lower chain'))[i]
            assert g.text(text,x+118,y+48,43,IVORY,'title',655)<350
            for k in range(3):
                a=x+485+k*27
                b=9 if k==1 else 16
                g.rect(a,y+50-b/2,45,b,None,GOLD,3.3,b/2)
            for dy in (0,11):
                s=(-1 if i else 1)
                g.line([(x+614,y+51+dy),(x+632,y+51+dy-13*s),
                        (x+650,y+51+dy)],LIGHT,4.2)
        g.save('GalataPT' if pt else 'GalataEN')

if __name__=='__main__':sheets()
