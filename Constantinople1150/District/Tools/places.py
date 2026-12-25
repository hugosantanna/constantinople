"""Bilingual guide to the walk. Modern interpretation, readable with E.
Each source group is in Docs/HISTORICAL_SOURCES.md. X east along the
church axis, Y south. The approach shot and heading fix the reading side.
"""
from stonework import *
from mason import Frame
from palacewalk import SHOW_CARVING

# Key, centre of the area, half-widths, approach in an existing ground test,
# name, evidence and reconstructed detail. Narrower zones have priority.
SITES=[
('Sophia',(-1,0,48,35),'Joined','Arrival','Hagia Sophia','Santa Sofia',
 'The great church opened in 537 under Justinian. The dome above the nave was rebuilt after a partial collapse. The surviving piers guide the plan here. The light from the lamps and the hangings suggest one evening in 1150.',
 'A grande igreja foi inaugurada em 537, no reinado de Justiniano. A cúpula sobre a nave foi refeita após um desabamento parcial. Os pilares preservados orientam a planta. As cortinas e a luz das lamparinas sugerem uma noite em 1150.'),
('Court',(-77,0,29,35),'Artisans','Phiale','Fountain court','Átrio da fonte',
 'Before the nave came a courtyard. A sixth-century poet described a jet of water rising from a bronze pipe at its centre. The shape of the bowl, its colour and the paving around it are our reconstruction.',
 'Antes da nave havia um pátio. Um poeta do século VI descreveu um jato de água que saía de um tubo de bronze no centro. A forma da bacia, a cor e o piso ao redor são uma interpretação.'),
('Bread',(-141.2,132.7,6.9,6.2),'Bread','Door','Bakery on the Mese','Padaria da Mese',
 'Bakers used animals to grind their grain and wood to fire their ovens. A tenth-century law barred bakeries beneath homes and tied the size of a loaf to the price of wheat. We imagined this shop near the Milion, with a storage loft above. The price of one coin is a rule of the game.',
 'Os padeiros usavam animais para moer o trigo e lenha para aquecer os fornos. Uma lei do século X proibia padarias embaixo de casas e ligava o tamanho do pão ao preço do trigo. Imaginamos esta loja perto do Milion, com um depósito no andar superior. O preço de uma moeda é uma regra do jogo.'),
('Weaver',(-190,99,13,12),'Weavers','Yard','Weaver’s house','Casa do tecelão',
 'Households could share a court, and work could take place at home. Follow the stair to see how an upper room might have caught the light. The family, loom and exact plan of this house are imagined.',
 'Famílias podiam dividir um pátio e trabalhar em casa. Suba a escada para ver como a luz poderia entrar no andar superior. A família, o tear e a planta desta casa são imaginados.'),
('Exchange',(-228,146,19,20),'Exchange','Stalls','Market square','Praça do mercado',
 'The Mese joined commercial streets and public squares. A trader could work under a portico along a busy route. We placed a cluster of stalls here to explore that mix of traffic and trade.',
 'A Mese ligava ruas de comércio e praças. Um vendedor podia trabalhar sob um pórtico ao longo do caminho. Reunimos bancas aqui para imaginar como o comércio dividia espaço com quem passava.'),
('Square',(-53,111,63,33),'Headway','West','Augustaion','Augustaion',
 'This enclosed court linked the church and the palace district. A bronze horseman crowned the column of Justinian. The column has gone. Its height, the paving and the freedom to cross the court are interpretations.',
 'Este recinto ligava a igreja à área do palácio. Uma figura equestre de bronze coroava a coluna de Justiniano. A coluna desapareceu. A altura, o piso e o livre acesso ao pátio são interpretações.'),
('Font',(-30,50.8,13.6,12.6),'Through','Arcade','Baptistery','Batistério',
 'The small domed building at the southwest of the church has eight interior sides. It served for baptisms, though its first use remains debated. The furnishings and the way the light reaches the font are conjectural.',
 'O pequeno edifício com cúpula a sudoeste da igreja tem oito lados no interior. Serviu para batismos, mas sua função original ainda é discutida. Os móveis e a luz que chega à pia são hipóteses.'),
('Silk',(-47,167,29,17),'Zeuxippos','Door','Zeuxippos silk workshops','Oficinas de seda de Zeuxipo',
 'A great bath complex once stood near the palace. Later accounts associate the site with a prison and the production of imperial silk. We have imagined the looms inside reused chambers. The textiles take cues from surviving pieces.',
 'Grandes termas ficavam perto do palácio. Registros posteriores associam o local a uma prisão e à produção de seda imperial. Imaginamos os teares em salas reaproveitadas. Os tecidos se inspiram em peças preservadas.'),
('Sea',(73,0,15,28),'Terrace','Upper','Sea terrace','Terraço sobre o mar',
 'Constantinople rose on a peninsula. The sea beyond the roofline helps locate the great church in that landscape. We used modern ground data for the distant relief and invented the stairs and this terrace.',
 'Constantinopla cresceu numa península. O mar além dos telhados ajuda a situar a grande igreja na paisagem. Usamos dados modernos para o relevo distante e imaginamos a escada e este terraço.'),
('Well',(-172,166,13,12),'WellHouse','Facade','House by the well','Casa do poço',
 'Courtyards, upper rooms and shared access appear in accounts of Byzantine housing. Look up at the timber gallery. The well, stair and game left on the table belong to a fictional household.',
 'Pátios, pavimentos superiores e acessos comuns aparecem em descrições de casas bizantinas. Olhe para a varanda de madeira. O poço, a escada e o jogo sobre a mesa pertencem a uma família imaginada.'),
('Milion',(-128,116,12,10),'Headway','Mile','Milion','Milion',
 'The Milion marked the starting point of the Mese. Accounts describe a monument of four arches adorned with statues. The proportions, surviving sculpture and state of its stone in 1150 are uncertain.',
 'O Milion marcava o início da Mese. Os relatos descrevem um monumento com quatro arcos e estátuas. As proporções, as esculturas ainda presentes e o desgaste da pedra em 1150 são incertos.'),
('Treasury',(28,-47,12,12),'NorthWalk','Treasury','Treasury','Tesouro da igreja',
 'The round structure northeast of Hagia Sophia is known as the skeuophylakion. The clergy kept liturgical objects in this building. We show a closed door. The bronze fittings and exterior finish are conjectural.',
 'A construção circular a nordeste de Santa Sofia é conhecida como skeuophylakion. O clero guardava aqui objetos litúrgicos. Mostramos a porta fechada. As ferragens de bronze e o acabamento externo são hipóteses.'),
('Hall',(-6,-52,16,9),'NorthWalk','Hall','North hall','Salão norte',
 'Surveyors found traces of piers and a green and white pavement north of the church. One proposal links this area with a large baptistery. The identification remains open. The vaulted hall seen here tests one possible reconstruction.',
 'Ao norte da igreja, pesquisadores encontraram vestígios de pilares e de um piso verde e branco. Uma hipótese liga a área a um grande batistério. A identificação é incerta. O salão abobadado mostra uma reconstrução possível.'),
('Gate',(47,135,16,19),'Chalke','Icon','Chalke Gate','Porta de Calce',
 'Walk under the dome to enter the Great Palace. In the sixth century Procopius described a ceiling mosaic showing Justinian and Theodora. We imagined its position, the figures and the gate in 1150.',
 'Passe sob a cúpula para entrar no Grande Palácio. No século VI, Procópio descreveu um mosaico no teto com Justiniano e Teodora. Imaginamos sua posição, as figuras e a aparência da porta em 1150.'),
('Senate',(53,94,25.5,16),'Senate','Steps','Senate House','Casa do Senado',
 'Procopius described a Senate House east of the square. Its porch had six white columns and statues above the roof. We used his sixth-century account to imagine the portico. How much remained in 1150 is uncertain.',
 'Procópio descreveu uma sede do Senado a leste da praça. O pórtico tinha seis colunas brancas e estátuas sobre o telhado. Usamos o relato do século VI para imaginar a fachada. Quanto restava em 1150 é incerto.'),
('Books',(-52,48,8,10),'Letters','Pen','Hall of letters','Sala dos escribas',
 'The patriarch lived and received visitors beside Hagia Sophia. This lower hall may have hosted meetings. Other rooms stood above the southwest vestibule. We imagined the scribes at work here.',
 'O patriarca morava e recebia visitas junto a Santa Sofia. Este salão térreo talvez servisse para reuniões. Havia outras salas sobre o vestíbulo sudoeste. A presença dos escribas aqui é uma hipótese.'),
('Ambo',(8.2,0,8.5,4.5),'Ambo','Riser','Ambo','Ambão',
 'The ambo was the raised place for reading aloud. A sixth-century description evokes two stairs and carved marble. Here you can climb the steps. The exact dimensions and fittings for 1150 are uncertain.',
 'O ambão era o lugar elevado de onde se fazia a leitura em voz alta. Um relato do século VI descreve duas escadas e mármore esculpido. Aqui você pode subir os degraus. As medidas e a decoração de 1150 são incertas.'),
('Mese',(-184,125,66,26),'Headway','Start','The Mese','A Mese',
 'The main avenue began at the Milion. Shops and porticoes bordered stretches of this processional route. We have imagined the frontages, street width and daily traffic in this part of the city.',
 'A avenida principal começava no Milion. Lojas e pórticos ladeavam trechos dessa rota de procissões. Imaginamos as fachadas, a largura da rua e o movimento cotidiano nesta parte da cidade.'),
('Watch',(47,169.5,26.5,16.9),'Porters','InCourt','Guard court','Pátio da guarda',
 'Step under the portico and look for the red shields. Guards served near the Chalke. We imagined their room here, with a place to write and racks for their equipment. The arched passage leads to the palace garden.',
 'Passe sob o pórtico e procure os escudos vermelhos. Havia guardas perto da Porta de Calce. Imaginamos aqui uma sala com uma mesa para escrever e suportes para as armas. A passagem em arco leva ao jardim do palácio.'),
('Palace',(60,215.6,39.6,29.5),'Enclosure','AudienceHall','Great Palace','Grande Palácio',
 'We imagined these courts and hall. A tenth-century envoy saw gilded lions and a tree of singing birds in the Magnaura. The peacock and four eagles on our floor come from a description of a palace bedchamber.',
 'Imaginamos estes pátios e este salão. No século X, um embaixador viu na Magnaura leões dourados e uma árvore com pássaros que cantavam. O pavão e as quatro águias do piso vêm da descrição de um quarto do palácio.'),
]
if SHOW_CARVING:
    SITES.append(('Oyster',(80.24,207.98,4.97,4.51),'Lapidary','Stand','The stone oyster','A ostra de pedra',
        'A Byzantine poet marvelled at an oyster that grew from stone without water. The heading places the carving in the Great Palace. We imagined the two valves, the pedestal and this spot by a window.',
        'Um poeta bizantino se admirou com uma ostra que brotou da pedra sem água. O título do poema situa a escultura no Grande Palácio. Imaginamos as duas conchas, o pedestal e este lugar junto à janela.'))
SITES.append(('Galata',(140.408,-276.096,5.63,4.27),'GalataRoad','Road','Across the Golden Horn','Do outro lado do Corno de Ouro',
    'Look northwest across the Golden Horn. The Genoese built Galata Tower in the 14th century. Its familiar roof is a later restoration. Press M, then G to compare the skyline and see the Byzantine chain fort at the water’s edge.',
    'Olhe a noroeste, do outro lado do Corno de Ouro. Os genoveses ergueram a Torre de Gálata no século XIV. O telhado atual é de uma restauração posterior. Pressione M e depois G para comparar as vistas e ver a fortaleza bizantina da corrente à beira da água.'))
AREAS=[('Courtyards','Pátios'),('Palace district','Bairro do palácio'),('North portico','Pórtico norte'),
       ('Streets of the Mese','Ruas da Mese'),('The stone yard','Pátio dos canteiros'),
       ('Upper gardens','Jardins do alto'),('Road to Mangana','Caminho de Mangana'),
       ('Mangana landing','Cais de Mangana'),('Mangana Grove','Bosque de Mangana'),
       ('The crypt','A cripta')]


def placements():
    import numpy as np
    from scipy.ndimage import distance_transform_edt
    data=np.load(OUT/'MapAll.npz')
    unit=float(data['unit'])
    floor=data['z']
    dist=distance_transform_edt(data['reach'])*unit
    def pixel(u,v):
        return round((v-float(data['y']))/unit),round((u-float(data['x']))/unit)
    placements=[]
    for i,(name,(x0,y0,w,d),r,shot,*_) in enumerate(SITES):
        choices=json.loads((TESTS/(r+'.json')).read_text('utf8'))['stops']
        visit=next(q for q in choices if q[0]==shot)
        _,x,y,h,_,yaw=visit[:6]
        if name=='Mese':
            from street import streetFrame
            frame=streetFrame(None)
            x,y,h=frame.pt(-46.017,-7.405,.003)
            yaw=frame.a+96.
        options=[]
        # Stand to the side of the approach, off the centreline. We can
        # use an upper-floor datum where the street survey has no surface.
        for spread in [33.,46.,23.,15.,54.]:
            for g in [-1.,1.]:
                a=radians(yaw+spread*g)
                for step in [1.47,1.67,1.29,1.81,1.088]:
                    u=x+step*cos(a);v=y+step*sin(a)
                    j,t=pixel(u,v)
                    if name!='Sea':
                        z=float(floor[j,t])
                        if dist[j,t]<.25 or abs(z-h)>.129:continue
                        if not all(abs(float(floor[pixel((1.-t)*x+t*u,(1.-t)*y+t*v)])-h)<.16 for t in np.linspace(.0,1.,14)):continue
                    else:z=h-.008
                    score=abs(spread-34.)*.049+abs(step-1.486)*3.5+.21*min(dist[j,t],1.8)+.18*g
                    options.append((score,u,v,z,yaw+spread*g))
        assert options,name
        _,u,v,z,heading=min(options)
        if name=='Mese':
            u,v,z=frame.pt(-47.127,-6.724,.012)
            heading=degrees(atan2(v-y,u-x))
        # Use the nearest edge for names along the western street.
        placements.append((name,u,v,z,heading,x,y,h,yaw,x0,y0,w,d))
    return placements
def stands():
    # Modern removable interpretation stands. No collision or cast shadow.
    mesh=Piece('FieldGuide',cast=False,df=False,nanite=False)
    p=Frame(mesh)
    finish('Enamel',0x143438,.56,.203)
    finish('GuideEdge',0xc79956,.42,.41,glow=[.119,.059,.016])
    p.drum('Bronze',0.,0.,-.019,.136,.055,n=21,b=.008)
    p.drum('Bronze',0.,0.,.029,.095,.047,n=18,b=.006)
    p.drum('Bronze',0.,0.,.059,.022,.961,n=12,b=.004)
    for z in [.115,.852,.91]:p.drum('GuideEdge',0.,0.,z,.033,.014,n=13,b=.002)
    p.box('Bronze',0,0,.923,.407,.029,.276,.008)
    p.box('GuideEdge',0,.016,.932,.384,.004,.257,.002)
    p.box('Enamel',0,.018,.937,.374,.003,.246,.001)
    def line(x,y,u,v,r=.002):
        p.rod('GuideEdge',(x,.021,y),(u,.021,v),r,n=6)
    # Open book and a small compass star, visible on approach.
    for g in [-1.,1.]:
        for a in [1.012,1.107]:
            line(0.,a,g*.046,a+.011,.003)
            line(g*.046,a+.011,g*.091,a+.008,.003)
        line(g*.091,1.02,g*.091,1.115,.003)
        line(g*.104,1.008,g*.104,1.092)
        line(g*.104,1.008,0.,1.)
        for j in range(4):
            a=1.035+.015*j
            line(g*.017,a,g*.067,a+.006,.0014)
        for z in (.966,1.155):
            line(g*.14,z,g*.021,z)
            p.rod('GuideEdge',(g*.163,.019,z),(g*.163,.024,z),.005,n=7)
    line(0,1.012,0,1.107,.003)
    for j in range(4):
        a=j*pi/4
        line(.012*cos(a),1.155+.012*sin(a),-.012*cos(a),1.155-.012*sin(a),.0016)
    mesh.save(auto=False)
    for name,u,v,z,heading,*_ in placements():
        # Local +Y faces the reader.
        place('FieldGuide',(u,v,z),heading+90.,limit=23.,style='Interpretation')

def pages():
    from guide import Canvas,IVORY,LIGHT,MUTED,GOLD,INK,mapbase,draw_trees,world,FOLDER
    positions=placements()
    panels=[];stops=[];near=[]
    for name,u,v,z,a,x,y,h,yaw,cx,cy,w,d in positions:
        # Persist the plaque key, independent of translation or sheet order.
        panels.append('{TEXT("'+name+'"),'+','.join('%.6f'%t for t in (u,v,z,cx,cy,w,d))+'},')
        angle=degrees(atan2(1.089+z-1.71-h,hypot(u-x,v-y)))
        stops.append(stop('Sign'+name,x,y,h,angle,a,1.37,True,False))
        near.append(stop('Read'+name,x,y,h,angle,a,1.37,True,False))
    writebytes(ROOT/'Source'/'Regia'/'GuideSites.inl',('// Generated by Tools/places.py\n'+'\n'.join(panels)+'\n').encode())
    inspection('Plaques',stops)
    inspection('PlaqueText',near)
    # A caption-free plan under the moving lens. Reuse the exact M map
    # projection down to its pixel origin for alignment with the markers.
    thumb=Canvas()
    thumb.img.paste(mapbase(),(0,0))
    draw_trees(thumb)
    a,b=world(73,-19)
    c,e=world(73,19)
    thumb.rect(a-14,b,30,e-b,'#dfcaa6','#8c6841',1)
    thumb.save('Neighbourhood')
    # One soft elliptical vignette beneath the location title.
    import numpy as np
    from PIL import Image
    y,x=np.mgrid[-1:1:128j,-1:1:512j]
    shade=np.zeros((128,512,4),dtype=np.uint8)
    shade[:,:,:3]=255
    shade[:,:,3]=np.rint(255*np.maximum(0.,1.-x*x-y*y)**2.75)
    Image.fromarray(shade).save(FOLDER/'AreaShade.png')
    for lang in (0,1):
        title=Canvas(1024,120*(len(SITES)+len(AREAS)))
        # Keep both dimensions below 4096. The matching UV grid is read
        # from GuideSites.inl and the three columns in RegiaGuide.
        card=Canvas(1024*3,444*((len(SITES)+2)//3))
        for i,name in enumerate([s[4+lang] for s in SITES]+[s[lang] for s in AREAS]):
            y=i*120
            w=title.text(name,512,y+58,69,IVORY,'title',625,anchor='mm')
            assert w<1014,(name,w)
            if i>=len(SITES):continue
            x=1024*(i%3);y=444*(i//3)
            card.rect(x+6,y+7,1012,430,'#0c2225f7',r=5)
            card.rect(x+18,y+19,988,406,None,'#9d7e52',1)
            card.motif(x+66,y+61,15)
            card.text(('CONSTANTINOPLA' if lang else 'CONSTANTINOPLE')+'    /    1150',x+97,y+61,21,GOLD,weight=640,tracking=2.6)
            card.text(f'{i+1:02}    /    {len(SITES)}',x+956,y+61,23,MUTED,weight=575,anchor='rm')
            w=card.text(name,x+62,y+124,56,IVORY,'title',620)
            assert w<894,(name,w)
            card.line([(x+66,y+174),(x+956,y+174)],'#8d7047',1)
            body=SITES[i][6+lang]
            from guide import font,S
            for size in (32,31,30,29,28):
                lines=[];current=''
                for word in body.split():
                    more=(current+' '+word).strip()
                    if card.draw.textlength(more,font=font('text',size,465))/S>883:
                        lines.append(current);current=word
                    else:current=more
                lines.append(current)
                if len(lines)<=5:break
            assert len(lines)<=5,(name,lines)
            for j,s in enumerate(lines):
                card.text(s,x+66,y+216+j*39.,size,IVORY,weight=465)
        title.save('PlacePT' if lang else 'PlaceEN')
        card.save('ReadPT' if lang else 'ReadEN')
if __name__=='__main__':pages()
