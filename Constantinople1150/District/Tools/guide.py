"""Create graphic overlays for the walk, using the measured collision plan.
These are original map plates drawn directly from the ground survey and the
generated routes. No historic engraving or third-party cartography.
"""
from stonework import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
import cv2
cv2.setNumThreads(2)
FONTS=ART/'Reference'/'Fonts'
FOLDER=ART/'Guide'
FOLDER.mkdir(parents=True,exist_ok=True)
W,H=2048,1152
# Canvas positions must agree with Source/Regia/Guide.cpp. Frame linear
# transformation from floor metres. Natural church axis appears horizontal.
ORIGIN=(1124,723)
RES=1.463
S=2
GOLD='#daa665';LIGHT='#f4d39d';INK='#142527';GARNET='#8f3429'
IVORY='#f6ecd6';MUTED='#b9c7bc';RUBY='#bd5742'
def world(x,y):return (ORIGIN[0]+RES*x,ORIGIN[1]+RES*y)
def px(x):return round(x*S)
def XY(x,y):return (px(x),px(y))
def box(x,y,w,h):return (*XY(x,y),*XY(x+w,y+h))
@lru_cache(maxsize=98)
def font(face,size,weight):
    group='SourceSans3' if face=='text' else 'CormorantGaramond'
    suffix='-Italic' if face=='italic' else ''
    f=ImageFont.truetype(str(FONTS/group/(group+suffix+'[wght].ttf')),px(size))
    f.set_variation_by_axes([weight])
    return f
class Canvas:
    def __init__(self,w=W,h=H,clr=(0,0,0,0)):
        self.img=Image.new('RGBA',XY(w,h),clr)
        self.draw=ImageDraw.Draw(self.img)
    def text(self,s,x,y,sz,col=IVORY,face='text',weight=500,anchor='lm',tracking=0):
        f=font(face,sz,weight)
        if tracking:
            assert anchor[0] in 'lmr'
            widths=[self.draw.textlength(c,font=f)/S for c in s]
            length=sum(widths)+(len(s)-1)*tracking
            x-=length*{'l':0,'m':.5,'r':1}[anchor[0]]
            for c,t in zip(s,widths):
                self.draw.text(XY(x,y),c,font=f,fill=col,anchor='l'+anchor[1])
                x+=t+tracking
            return length
        self.draw.text(XY(x,y),s,font=f,fill=col,anchor=anchor)
        return self.draw.textlength(s,font=f)/S
    def disk(self,x,y,r,col=GOLD,border=None,wd=1):
        self.draw.ellipse(box(x-r,y-r,r*2,r*2),fill=col,outline=border,width=px(wd))
    def rect(self,x,y,w,h,col,border=None,wd=1,r=0):
        self.draw.rounded_rectangle(box(x,y,w,h),radius=px(r),fill=col,outline=border,width=px(wd))
    def line(self,points,col=GOLD,w=1.):
        self.draw.line([XY(*a) for a in points],fill=col,width=px(w),joint='curve')
    def poly(self,points,col=GOLD,border=None,w=1):
        self.draw.polygon([XY(*a) for a in points],fill=col,outline=border,width=px(w))
    def motif(self,x,y,r,col=GOLD):
        pts=[(x+r*cos(t*pi/8)*(1 if t%2==0 else .371),y+r*sin(t*pi/8)*(1 if t%2==0 else .371)) for t in range(16)]
        self.poly(pts,col);self.disk(x,y,r*.209,INK)
    def rule(self,y,x,w):
        for s in (-1,1):
            self.line([(x+.5*w+s*.5*w,y),(x+.5*w+s*15,y)],'#916b45',1)
            self.disk(x+.5*w+s*16,y,2)
        self.motif(x+.5*w,y,9.)
    def key(self,key,x,y,size=36,color=GOLD):
        w=max(size,size*.355*len(key)+15)
        self.rect(x,y-size*.5,w,size,None,color,1.5,4)
        self.text(key,x+w*.5,y-.5,size*.625,color,weight=640,anchor='mm')
        return w
    def save(self,name):
        img=self.img.resize((self.img.width//S,self.img.height//S),Image.Resampling.LANCZOS)
        if img.getextrema()[-1]==(255,255):img=img.convert('RGB')
        img.save(FOLDER/(name+'.png'),compress_level=3)
def route(key):return json.loads((TESTS/(key+'.json')).read_text('utf8'))['stops']
def stopby(key,label):
    return next(row for row in route(key) if row[0]==label)
def stops():
    from shore_plan import shore
    return [
        ('Hagia Sophia','Santa Sofia','Joined','Arrival',0.,0,(-4,-7)),
        ('Fountain court','Átrio da fonte','Artisans','Phiale',1.,2,(-75,0)),
        ('Mese bakery','Padaria da Mese','Bread','Door',-6.9,73.29,(-141,132)),
        ('Weaver’s house','Casa do tecelão','Weavers','Yard',4.,-127,(-193,88)),
        ('Market square','Praça do mercado','Exchange','Stalls',-1.,162,(-221,143)),
        ('Augustaion','Augustaion','Headway','West',7.,-4,(-54,105)),
        ('Baptistery','Batistério','Through','Arcade',0.,0,(-27,51)),
        ('Silk workshops','Oficinas de seda','Zeuxippos','Door',-2.,90,(-48,167)),
        ('Sea terrace','Terraço sobre o mar','Terrace','Upper',-5.,17,(73,-4)),
        ('Lane by the well','Rua do poço','WellLane','Arrival',-4.5,117.,(-175.62,159.87)),
        ('Mangana landing','Cais de Mangana','ManganaWalk','Cargo',-4.,-12.8,shore(0.,52.73))]
def folio_stops():
    """The live index and the printed city plates share names and key order."""
    import json
    from campaign_area import AREA
    from east_guide import WALK
    def literal(s):
        return 'TEXT(' + json.dumps(s, ensure_ascii=False) + ')'
    lines=['// Generated from Tools/guide.py',
           'static constexpr const TCHAR* Names[][2]={']
    for en, pt, *_ in stops():
        lines.append('    {'+literal(en)+','+literal(pt)+'},')
    lines += ['};','static_assert(UE_ARRAY_COUNT(Names)==PlaceCount);',
              f'static constexpr const TCHAR* SurveyArea=TEXT("{AREA/10_000:g} ha");',
              f'static constexpr uint32 EasternWalk=0x{WALK[1:]};']
    return ('\n'.join(lines)+'\n').encode('utf8')

def digit(i):return '1234567890B'[i]
def charts():
    # Make the native navigation choices and test trip from one set of
    # validated destinations. The marker shows the point of interest.
    writebytes(ROOT/'Source'/'Regia'/'FolioStops.inl',folio_stops())
    table=[];trip=[]
    for en,pt,key,label,pitch,yaw,xy in stops():
        pos=stopby(key,label)[1:4]
        table.append('{'+','.join('%.6f'%a for a in (*pos,pitch,yaw,*world(*xy)))+'},')
        trip.append(stop(label,*pos,pitch,yaw,1.483,True))
    writebytes(ROOT/'Source'/'Regia'/'Destinations.inl',('// Generated from Tools/guide.py\n'+'\n'.join(table)+'\n').encode())
    projection='// Generated from Tools/guide.py\nconstexpr float MapX=%.1ff,MapY=%.1ff,PixelsPerMetre=%.4ff;\n'
    import grove_map
    grove_map.bake(FOLDER)
    writebytes(ROOT/'Source'/'Regia'/'MapProjection.inl',
               (projection%(*ORIGIN,RES)+grove_map.projection()).encode())
    inspection('Landmarks',trip)
    # Flight starts at the bakery map pin. The remaining positions are
    # optical centres, in metres. The last shot repeats the first vault
    # camera with the overlay hidden.
    inspection('Flight',[
        ['Bakery',0,0,0,0,0,1.35,True,False,82],
        ['Vault',28,0,20,25,0,3.0,True,False,65],
        ['Dusk',-91,50,63,-26,-24,2.6,True,True,76],
        ['Clear',28,0,20,25,0,2.2,True,False,65]])
    for name in ('ArrivalEN','ArrivalPT','HelpEN','HelpPT','SourcesEN','SourcesPT','MapEN','MapPT','OptionsEN','OptionsPT'):
        inspection(name,[stop(name,*trip[0][1:6],1.81,True)])
    # Save upstairs, move back to the street, read from disk and return.
    # Exercise both daylight and oil light at the original location.
    check=[]
    for i,(source,key) in enumerate([('WellHouse','Table'),('Hearth','Room'),('Ambo','High'),('Terrace','Upper'),('ManganaWalk','Cargo'),('ManganaWalk','InnerCourt')]):
        a=stopby(source,key)[1:6]
        b=trip[2][1:6]
        for label,place,dusk in [('Save',a,i%2==1),('Leave',b,i%2==0),('Restore',a,i%2==1)]:
            # The court round trip also covers the dim threshold hour.
            sample=stop(label+str(i),*place,1.162,True,dusk)
            if source=='ManganaWalk' and key=='InnerCourt' and dusk:
                sample.extend([76.,True])
            check.append(sample)
    inspection('Bookmarks',check)
@lru_cache(maxsize=1)
def mapbase():
    # Layered silk paper and a quiet border cut from the ground survey.
    data=np.load(OUT/'MapAll.npz')
    hi,wi=H*S,W*S
    reach=data['reach'].astype('uint8')*255
    matrix=np.array([[RES*S*data['unit'],0.,(ORIGIN[0]+RES*data['x'])*S],
                     [0.,RES*S*data['unit'],(ORIGIN[1]+RES*data['y'])*S]])
    clear=cv2.warpAffine(reach,matrix,(wi,hi))
    def circle(size):return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(size*2+1,)*2)
    # The exterior outline includes the covered east terrace and upper room.
    outline=cv2.morphologyEx(clear,cv2.MORPH_CLOSE,circle(px(15)))
    shapes=cv2.findContours(outline,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]
    outline.fill(0)
    cv2.drawContours(outline,shapes,-1,255,cv2.FILLED)
    outline=cv2.dilate(outline,circle(px(11)))
    backdrop=np.empty((hi,wi,3),'uint8')
    backdrop[:]=(18,39,43)
    # Sample the same relief and recess as the playable water, at a
    # deliberately coarser resolution than the walking plan.
    from panorama import altitude_sampler
    from shore_plan import SEA,cut
    jj,ii=np.mgrid[:H:2,:W:2]
    x=(ii-ORIGIN[0])/RES
    y=(jj-ORIGIN[1])/RES
    water=(cut(x,y,altitude_sampler()(x,y))<SEA)&(x>287.)
    wet=cv2.resize(water.astype('uint8')*255,(wi,hi),interpolation=cv2.INTER_LINEAR)
    backdrop[wet>126]=(24,53,62)
    inset=cv2.distanceTransform((wet>126).astype('uint8'),cv2.DIST_L2,5)
    for i in range(6):
        backdrop[np.abs(inset-(4.+7.4*i)*S)<.42*S]=(42,74,79)
    for width,color in ((15,(34,56,55)),(13,(18,39,43)),(5,(126,101,66)),(4,(18,39,43)),(1,(210,170,100))):
        backdrop[cv2.dilate(outline,circle(px(width)))>99]=color
    backdrop[outline>99]=(108,85,68)
    venation=np.zeros_like(outline)
    for k in range(-hi,wi,px(4.)):
        cv2.line(venation,(k,0),(k+hi,hi),255,1)
    backdrop[(outline>99)&(venation>99)]=(156,121,91)
    mask=cv2.dilate(clear,circle(px(1.)))
    backdrop[mask>98]=(62,54,45)
    backdrop[clear>99]=(230,212,174)
    edge=cv2.erode(clear,circle(px(1)))
    backdrop[(edge<95)&(clear>99)]=(189,165,131)
    # Soft offset shadows suggest the folded roof edges.
    shade=cv2.GaussianBlur(cv2.warpAffine(255-clear,np.float32([[1,0,px(2)],[0,1,px(3)]]),(wi,hi)),(19,19),4)
    rng=np.random.default_rng(4227)
    pat=cv2.resize(rng.normal(0.,2.61,(74,101)).astype('f'),(wi,hi),interpolation=cv2.INTER_CUBIC)
    pat+=rng.normal(0.,4.2,pat.shape).astype('f')
    pat-=(shade.astype('f')*.102)*(clear>99)
    for c in range(3):backdrop[:,:,c]=np.clip(backdrop[:,:,c]+pat,0,255)
    return Image.fromarray(backdrop).convert('RGBA')
def draw_trees(g):
    # Tree trunks and path junctions provide references for the walker.
    info=json.loads((DATA/'world.json').read_text('utf8'))
    reach=np.load(OUT/'MapAll.npz')
    mask=cv2.dilate(reach['reach'].astype('uint8'),np.ones((35,35),'u1'))
    for key,x,y,z,yaw,s,*_ in info['actors']:
        if not key.endswith('Bark') and not key.startswith(('GroveCypress','GroveOak')):continue
        i,j=[round((v-float(reach[k]))/float(reach['unit'])) for k,v in zip(['x','y'],[x,y])]
        if not (0<=j<mask.shape[0] and 0<=i<mask.shape[1] and mask[j,i]>0):continue
        a,b=world(x,y);r=(3.24 if key in ('SpireBark','PillarBark') else 5.23)*s
        g.disk(a+1,b+2,r,INK)
        g.disk(a,b,r,'#637a58','#43553c',.81)
        g.disk(a-r*.17,b-r*.27,r*.613,'#839065')
    x,y=world(-75.595,0)
    g.disk(x,y,11.,'#587a78','#654f39',1.2)
    g.disk(x,y,6.,None,'#f2ddae',1.2)
def dotted(g,xy,color):
    last=None
    for p in xy:
        if last:
            a,b=world(*last);u,v=world(*p);n=max(1,round(hypot(u-a,v-b)/12.))
            for i in range(n):g.disk(a+(u-a)*i/n,b+(v-b)*i/n,2.78,color)
        last=p
def routes(g):
    def xy(key,i,j=None):return [r[1:3] for r in route(key)[i:j]]
    dotted(g,xy('Headway',0,7)+[(-61.38,79.913)]+xy('Headway',7,9)+xy('Passage',2,5)+[(-61.38,.0),(-45.,0.),(-7,0.)],GARNET)
    dotted(g,xy('Weavers',3,4)+xy('Artisans',0,8)+xy('Artisans',18,None)+[(-81.,0.)],'#2c7068')
    dotted(g,[(-178.8,130.6)]+xy('Weavers',1,5)+[(-198.1,96.6),(-199.7,94.4),(-193.,92.3)],GARNET)
    dotted(g,[(-178.6,130.6),(-218.58,142.2)],GARNET)
    dotted(g,xy('WellHouse',0,7),GARNET)
    journey=route('Enclosure')
    turn=next(i for i,row in enumerate(journey) if row[0]=='Throne')
    dotted(g,[row[1:3] for row in journey[:turn+1]],'#9b532d')
    from headwalk import APPROACH,ROUND
    dotted(g,[s[1:3] for s in APPROACH+ROUND],'#385181')
    from headland_plan import END
    from shore_plan import ROAD,shore,BERTH
    dotted(g,[END]+[p[:2] for p in ROAD]+[shore(*BERTH)],'#385181')
    grove=route('GroveLoop')
    fork=next(i for i,p in enumerate(grove) if p[0]=='Fork')
    link=next(i for i,p in enumerate(grove) if p[0]=='_Upper')
    footpath=[p[1:3] for p in grove[fork:link+1]]
    g.line([world(*p) for p in footpath],'#efdbb6',8.)
    dotted(g,footpath,'#4b3050')

def grove_entry(g,pt):
    from grove_site import X,Y
    x,y=world(X,Y)
    g.line([(x,y),(1554,543),(1574,523)],'#16342b',5.)
    g.line([(x,y),(1554,543),(1574,523)],GOLD,1.8)
    g.disk(x,y,14,INK,IVORY,1.75)
    g.motif(x,y,9,GOLD)
    g.rect(1572,463,404,178,'#102527ed','#967148',1.55,7)
    g.key('Y',1593,502,33)
    g.text('MANGANA',1696,501,27,LIGHT,weight=650,tracking=3.)
    g.text('Cripta fictícia · À noite' if pt else 'Fictional crypt · Nightfall',1597,543,22,IVORY,weight=540)
    metres=json.loads((OUT/'GroveLoop.json').read_text('utf8'))['metres']
    walk=round(metres['Crypt']-metres['Fork'])
    g.line([(1599,577),(1644,577)],'#efdbb6',8.)
    for i in range(4):g.disk(1604+12*i,577,3.,'#4b3050')
    mark=f'{walk} m dos tintureiros' if pt else f'{walk} m from the dyers'
    g.text(mark,1655,577,20,MUTED,weight=530)
    g.text('Aperte Y de novo para voltar' if pt else 'Press Y again to return',1597,610,20,MUTED)
    # A tall cypress and a shallow stepped vault mark the walk on both maps.
    for ix,top in [(1909,501),(1924,483),(1939,497)]:
        g.poly([(ix,top),(ix+7,top+27),(ix+7,536),(ix,542),(ix-7,536),(ix-6,top+28)],'#547465',GOLD,.89)
        g.line([(ix,top+18),(ix,551)],GOLD,1.)
    g.line([(1879,563),(1899,563),(1899,568),(1919,568),(1919,573),(1939,573),(1939,578),(1958,578)],GOLD,2.)
def places(g,pt):
    for i,(en,br,key,label,_,__,xy) in enumerate(stops()):
        x,y=world(*xy)
        g.disk(x+2,y+3,19,INK)
        g.disk(x,y,19,GARNET,IVORY,2.)
        g.text(digit(i),x,y-.6,25,IVORY,weight=700,anchor='mm')
    for xy,names in [
        ((-26,-89),('NORTH PORTICO','PÓRTICO NORTE')),
        ((-231,43),('STONE YARD','PÁTIO DOS CANTEIROS'))]:
        if not names[pt]:continue
        x,y=world(*xy)
        g.text(names[pt],x,y,19,LIGHT,weight=550,anchor='mm',tracking=2.)
    for xy,ab in [((-119,47),(-148,43))]:
        g.line([world(*xy),world(*ab)],GOLD,1)
        g.disk(*world(*xy),2.8,GOLD)
    from headland_plan import END
    # The lettered pier is also a travel destination. Other marks are
    # landmarks along the uninterrupted walk from the garden.
    from shore_plan import GATE,shore
    for mark,x1,y1,en,br in [
        ((49.,94.),1335,853,'Senate','Senado'),
        ((48.,139.),1335,923,'Chalke','Calce'),
        ((77.,216.6),1349,1041,'Great Palace','Grande Palácio'),
        (END,1257,249,'Bosporus lookout','Mirante do Bósforo'),
        ((37.,-222.),1110,369,'Chapel yard','Pátio da capela'),
        ((44.,-182.6),1110,437,'Inn','Hospedaria'),
        ((63.,-181.76),1110,402,'Orchard','Pomar'),
        ((64.,-161.),1110,478,'Upper well','Poço do alto'),
        ((87.,-140.),1110,522,'Wine shop','Taberna'),
        ((73.17,-57.8),1110,561,'Garden gate','Portão do jardim'),
        (stopby('GroveLoop','Fork')[1:3],1397,360,'Dyers','Tintureiros'),
        ((259.,-315.),1531,305,'Well','Poço'),
        (GATE,1637,96,'Sea gate','Portão do mar'),
        (shore(-19.,16.),1781,259,'Fish market','Peixaria')]:
        a,b=world(*mark)
        side=-1 if x1<a else 1
        g.line([(a,b),(x1-20*side,y1),(x1-8*side,y1)],'#644733',3.3)
        g.line([(a,b),(x1-20*side,y1),(x1-8*side,y1)],GOLD,1.6)
        g.disk(a,b,8 if mark==END else 4.6,'#9b532d' if mark[1]>90 else '#385181',IVORY,1.4)
        g.text(br if pt else en,x1,y1,22,IVORY,weight=560,anchor='rm' if side<0 else 'lm')
    x,y=world(*shore(0.,52.73))
    g.text('Cais de Mangana' if pt else 'Mangana landing',x+6,61,24,
           IVORY,weight=670,anchor='mm')
    g.line([(x,79),(x,y-20)],GOLD,1.4)
    g.text('RUMO AO MAR NEGRO' if pt else 'TOWARDS THE BLACK SEA',934,126,20,GOLD,weight=640,tracking=2.1)
    g.text('Passe pelo portão do jardim.' if pt else 'Go through the garden gate.',934,173,23,IVORY)
    g.text('Siga o caminho azul até o cais.' if pt else 'Follow the blue trail to the pier.',934,210,23,IVORY)
    # True north relative to church axis X, bearing 123.5 degrees.
    x,y=805,178
    g.disk(x,y,60,None,'#977b53',1.2)
    g.disk(x,y,47,None,'#977b53',.8)
    for j in range(16):
        t=radians(j*22.5-123.5)
        def offset(r,n=0):return (x+r*cos(t)-n*sin(t),y+r*sin(t)+n*cos(t))
        g.line([offset(54),offset(60)],GOLD,1.4)
        if j%2:continue
        length=56 if j==0 else 41 if j%4==0 else 22
        g.poly([offset(0.),offset(9,-7),offset(length)],LIGHT if j else IVORY)
        g.poly([offset(0.),offset(9,7),offset(length)],'#976443' if j else RUBY)
    g.disk(x,y,5.2,INK,LIGHT,1.4)
    g.text('N',763,112,27,IVORY,'title',690,anchor='mm')
    x,y=746,1051
    for j in range(4):g.rect(x+12.5*RES*j,y-6,12.5*RES,6,GOLD if j%2==0 else None,GOLD)
    for j,mark in enumerate(['0','25','50 m']):g.text(mark,x+25*RES*j,y+18,18,MUTED,anchor='mm')
def plate(pt=False):
    g=Canvas()
    g.img.paste(mapbase())
    draw_trees(g);routes(g);places(g,pt)
    from galata_guide import map_entry
    map_entry(g,pt)
    grove_entry(g,pt)
    # List lives on the quiet western side of the map.
    g.rect(0,0,645,H,'#122224')
    g.rect(639,0,2,H,'#745833')
    g.rect(646,0,4,H,'#1d2a29')
    g.text('CONSTANTINOPLA   /   1150' if pt else 'CONSTANTINOPLE   /   1150',67,94,23,GOLD,weight=610,tracking=4.)
    g.text('Bairro de Santa Sofia' if pt else 'Hagia Sophia',63,160,56 if pt else 69,IVORY,'title',610)
    g.rule(224,67,503)
    g.text('LUGARES PARA VISITAR' if pt else 'PLACES TO VISIT',68,277,22,MUTED,weight=640,tracking=2.61)
    for i,place in enumerate(stops()):
        y=329+49*i
        g.key(digit(i),68,y,34)
        w=g.text(place[pt],126,y-.5,33,IVORY,weight=510)
        assert w<428,(place,w)
    g.rule(851,67,503)
    for y,col,ttl in [(873,RUBY,'Pelas lojas' if pt else 'By the shops'),
                      (904,'#5ba499','Pela rua dos artesãos' if pt else 'By the artisans’ lane'),
                      (935,'#88a7de','Até o cais de Mangana' if pt else 'To the Mangana landing'),
                      (966,'#dea168','Até o Grande Palácio' if pt else 'To the Great Palace')]:
        for x in (72,84,96,108):g.disk(x,y,4.,col)
        g.text(ttl,126,y-.5,26,MUTED)
    g.key('0 – 9, B',68,1011,29)
    g.text('Ir até o local' if pt else 'Go to a place',181,1011,23,IVORY)
    g.key('↑ ↓',332,1011,33)
    g.text('Escolher' if pt else 'Select',402,1011,25,MUTED)
    g.key('M',68,1061,33)
    g.text('Fechar mapa' if pt else 'Close map',116,1061,25,IVORY)
    g.key('P',298,1061,33)
    g.text('English' if pt else 'Português',348,1061,25,IVORY)
    g.rect(26,26,W-52,H-52,None,'#886e47',1)
    for x,y in [(26,26),(W-26,26),(W-26,H-26),(26,H-26)]:
        g.motif(x,y,12)
    g.save('PlanPT' if pt else 'PlanEN')
def pointer():
    g=Canvas(112,112)
    # Forward is screen-right at zero. Centre coincides with character.
    g.disk(56,56,34,'#122224a3')
    g.disk(56,56,31,None,IVORY,2)
    g.disk(56,56,23,'#244e59',INK,2)
    g.poly([(101,56),(34,34),(45,56),(34,78)],IVORY,INK,3)
    g.poly([(85,56),(43,42),(50,56),(43,70)],'#da8f34')
    g.disk(56,56,7,IVORY,INK,1.)
    g.save('Visitor')
def help_card(pt):
    g=Canvas(986,956)
    g.rect(12,12,962,932,'#102326f5')
    g.rect(24,24,938,908,None,'#846844',1)
    heading=g.text('CONSTANTINOPLA   /   1150' if pt else 'CONSTANTINOPLE   /   1150',
                   74,84,20,GOLD,weight=620,tracking=2.1)
    assert 74+heading<389
    title=g.text('Explorar a cidade' if pt else 'Explore the city',72,143,54,IVORY,'title',610)
    assert 72+title<505
    g.key('T',403,84,30)
    g.text('Tocha' if pt else 'Torch',445,84,21,MUTED,weight=510)
    g.key('Shift + L',514,84,30)
    g.text('Pausar' if pt else 'Pause time',637,84,21,MUTED,weight=510)
    g.key('U',751,84,30)
    g.text('Ritmo do céu' if pt else 'Sky speed',790,84,21,MUTED,weight=510)
    g.key('B',535,143,32)
    yard=g.text('Pátio de Bronze' if pt else 'Bronze Yard',581,142,23,LIGHT,weight=560)
    assert 581+yard<749
    g.key('J',764,143,32)
    journal=g.text('Diário' if pt else 'Journal',810,142,23,LIGHT,weight=560)
    assert 810+journal<927
    g.rule(201,74,837)
    entries=[
        [('W A S D','Walk','Andar'),('Mouse','Look around','Olhar ao redor'),('Shift','Run','Correr'),('Ctrl','Walk slowly','Andar devagar'),('RMB','Hold + wheel to zoom','Segure e role p/ zoom'),('R','Return to start','Voltar ao início')],
        [('M','District map','Mapa do bairro'),('0–9, B','Travel on the map','Viajar pelo mapa'),('L','Change time of day','Mudar a hora'),('Tab','Campaign book','Campanha'),('P','Português','English'),('Esc','Back or pause','Voltar ou pausar')]]
    for i,group in enumerate(entries):
        for j,(key,en,br) in enumerate(group):
            x=74+i*438;y=253+j*60
            if key=='RMB' and pt:key='Dir.'
            g.key(key,x,y,size=36)
            w=g.text(br if pt else en,x+116,y-1,27,IVORY,weight=480)
            assert w<306
    for x,key,en,br in [(74,'F5','Save view','Salvar vista'),(363,'F9','Return to view','Voltar à vista'),(685,'O','Settings','Opções')]:
        w=g.key(key,x,627,36)
        g.text(br if pt else en,x+w+18,626,26,IVORY)
    g.rule(691,74,837)
    for x,key,en,br in [(74,'G','Fly / return','Voar / voltar'),(329,'F12','Capture','Capturar'),(577,'K','Mosaic hypotheses','Mosaicos hipotéticos')]:
        w=g.key(key,x,726,35)
        g.text(br if pt else en,x+w+18,726,26,LIGHT,weight=600)
    for x,y,key,en,br in [(74,775,'V','Change camera','Mudar câmera'),(512,775,'E','Greet / pick up / read','Saudar / pegar / ler'),
                          (74,824,'I','Examine bread','Examinar pão'),(512,824,'F','Eat while holding','Comer o pão na mão')]:
        w=g.key(key,x,y,35)
        g.text(br if pt else en,x+w+18,y,26,IVORY)
    for x,end,key,en,br in [(74,238,'H','Resume','Voltar'),(238,479,'F10','Hide guides','Ocultar texto'),
                            (479,702,'F3','Light study','Estudo de luz'),(702,940,'F4','Mosaic credits','Mosaicos')]:
        w=g.key(key,x,879,33)
        label=g.text(br if pt else en,x+w+12,878,23,MUTED)
        assert x+w+12+label<end-8,(key,x+w+12+label)
    g.save('KeysPT' if pt else 'KeysEN')
def credits(pt):
    g=Canvas(986,956)
    g.rect(12,12,962,932,'#102326fa')
    g.rect(24,24,938,908,None,'#846844',1)
    def title(s,x,y,sz=21):
        w=g.text(s,x,y,sz,GOLD,weight=625,tracking=1.7)
        assert x+w<927,(s,x+w)
    def item(en,br,y,size=25,shade=IVORY):
        s=br if pt else en
        w=g.text(s,74,y,size,shade,weight=485)
        assert w<842,(s,w)
    title('CONSTANTINOPLA    /    1150' if pt else 'CONSTANTINOPLE    /    1150',74,78)
    g.text('Os mosaicos de Santa Sofia' if pt else 'The mosaics of Hagia Sophia',72,137,53,IVORY,'title',610)
    g.rule(191,74,837)
    title('DO PORTAL À ABSIDE' if pt else 'FROM THE DOOR TO THE APSE',74,232)
    item('From the Imperial Door, look east for Mary and the Child.', 'Da Porta Imperial, olhe para leste para ver Maria e o Menino.',274)
    item('Gabriel stands on the right. We have imagined Michael on the left.', 'À direita está Gabriel. À esquerda, recriamos a figura de Miguel.',310,24)
    item('K   ·   Hide or show the more uncertain figures.', 'K   ·   Ocultar ou mostrar as figuras mais incertas.',349,24,GOLD)
    title('SOB AS JANELAS ALTAS' if pt else 'BELOW THE HIGH WINDOWS',74,413)
    item('Face the north wall. Count seven niches from left to right.', 'De frente para a parede norte, conte sete nichos da esquerda',452)
    item('Three portraits survive in substantial part, in positions 1, 4 and 5.', 'para a direita. Resta boa parte dos retratos 1, 4 e 5.',488,24)
    item('Ignatios the Younger, John Chrysostom and Ignatios of Antioch', 'Inácio, o Jovem, João Crisóstomo e Inácio de Antioquia',525,23,MUTED)
    item('The other portraits draw on fragments and old drawings.', 'Os demais retratos se baseiam em fragmentos e desenhos antigos.',568,24)
    item('One bishop on the south wall remains unnamed.', 'Um dos bispos da parede sul continua sem identificação.',604)
    item('Christ in the dome and the six-winged figures are a hypothesis.', 'O Cristo da cúpula e as figuras de seis asas são hipóteses.',643,24)
    g.rule(704,74,837)
    title('IMAGENS E FONTES' if pt else 'IMAGES AND SOURCES',74,746)
    item('The new paintings use OpenAI image generation.', 'As novas pinturas usam o gerador de imagens da OpenAI.',784,24)
    item('See Mosaics / Credits.html beside the Windows folder.', 'Veja Mosaics / Credits.html ao lado da pasta Windows.',817,24)
    for x,key,a,b in [(74,'H','Controls','Controles'),(397,'P','Português','English'),(711,'Esc','Resume','Voltar')]:
        w=g.key(key,x,878,34)
        g.text(b if pt else a,x+w+13,878,24,MUTED)
    g.save('SourcesPT' if pt else 'SourcesEN')
def options(pt):
    # Render labels here once so named settings and text remain legible
    # in builds without a runtime font atlas. Live values use a small strip.
    g=Canvas(780,910)
    g.rect(8,8,764,894,'#102326f6')
    g.rect(20,20,740,870,None,'#846844',1)
    g.text('CONSTANTINOPLA   /   1150' if pt else 'CONSTANTINOPLE   /   1150',64,76,21,GOLD,weight=620,tracking=3.4)
    g.text('Opções' if pt else 'Settings',62,137,58,IVORY,'title',615)
    g.rule(192,64,652)
    labels=[('Field of view','Campo de visão'),('Key and stick look speed','Giro por tecla e analógico'),('Brightness','Brilho'),
            ('Sound volume','Volume'),('Render scale','Resolução interna'),('Sharpness','Nitidez'),('Frame limit','Limite de quadros')]
    for i,pair in enumerate(labels):
        y=238+i*64
        w=g.text(pair[pt],79,y,29,IVORY,weight=490)
        assert w<343
        for s in (-1,1):
            x=569+123*s
            g.line([(x-s*4,y-8),(x+s*4,y),(x-s*4,y+8)],GOLD,2.6)
    g.rule(668,64,652)
    keys=[(64,718,'↑ ↓','Select','Escolher'),(397,718,'← →','Change','Ajustar'),
          (64,775,'R','Reset settings','Restaurar padrão'),(397,775,'O','Resume walk','Voltar à rua')]
    for x,y,key,en,br in keys:
        g.key(key,x,y,35);g.text(br if pt else en,x+79,y,25,IVORY)
    tip=g.text('Ajuste o mouse no menu de pausa (Esc).' if pt else
               'Adjust the mouse in the pause menu (Esc).',64,844,24,MUTED)
    assert tip<652
    g.save('OptionsPT' if pt else 'OptionsEN')
def value_labels():
    values=[['65°','72°','78°','82°','86°','90°','96°','103°'],
        ['40%','60%','80%','100%','125%','150%','180%','220%'],
        ['−1.5','−1.0','−0.75','−0.5','−0.25','0','+0.25','+0.5','+0.75','+1.0','+1.5'],
        [f'{n*10}%' for n in range(11)],
        ['50%','58%','67%','75%','83%','90%','100%'],
        ['0%','15%','30%','40%','55%','70%','85%','100%'],
        ['30 fps','40 fps','45 fps','50 fps','60 fps','72 fps','90 fps','120 fps','144 fps']]
    g=Canvas(11*184,len(values)*56)
    for i,series in enumerate(values):
        for j,label in enumerate(series):
            w=g.text(label,j*184+92,i*56+27,31,LIGHT,weight=550,anchor='mm')
            assert w<172
    g.save('SettingsValues')
def actions():
    # One row per state, language and input family. Use the same copper
    # rule as the district guide. Centre the whole group, including keys.
    g=Canvas(960,72*4*14)
    for device in range(2):
        for pt in range(2):
            E,I,F,B=('A','↑','↓','B') if device else ('E','I','F','Esc')
            turn=('Analógico direito' if pt else 'Right stick') if device else ('Mouse' if not pt else 'Mouse')
            labels=[]
            for n in (1,2,3):
                money=('1 moeda' if pt else '1 coin') if n==1 else (f'{n} moedas' if pt else f'{n} coins')
                labels.append([(E,'Comprar pão  ·  1 moeda' if pt else 'Buy bread  ·  1 coin'),('',('Bolsa  ·  ' if pt else 'Purse  ·  ')+money)])
            labels+=[
                [('', 'Sem moedas' if pt else 'Your purse is empty')],
                [(B, 'Sair da fila' if pt else 'Leave the queue')],
                [(B, 'Cancelar a compra' if pt else 'Cancel purchase')],
                [(turn,'Girar' if pt else 'Turn'),(E,'Guardar' if pt else 'Stow'),(F,'Comer' if pt else 'Eat')],
                [(I, 'Examinar o pão' if pt else 'Examine your bread')],
                [('', 'Sem pão na bolsa' if pt else 'You have no bread')],
                [('', 'Aproxime-se pelo centro do balcão' if pt else 'Approach the middle of the counter')],
                [(E,'Ler' if pt else 'Read')],
                [(E,'Fechar' if pt else 'Close')],
                [('', 'Pão guardado' if pt else 'Bread stowed'),(I,'Examinar' if pt else 'Examine')],
                [('', 'Uma moeda pelo pão' if pt else 'One coin for the loaf')]]
            assert len(labels)==14
            for i,items in enumerate(labels):
                y=((device*2+pt)*14+i)*72+36
                txt=font('text',30,560)
                def width(key,value):
                    k=(max(40.,g.draw.textlength(key,font=font('text',24,640))/S+24.)+15.) if key else 0.
                    return k+g.draw.textlength(value,font=txt)/S
                content=sum(width(*v) for v in items)+51.*(len(items)-1)
                x=480.-content*.5
                assert x>38,items
                g.rect(x-31,y-32,content+62,64,'#0b1c1fdf',r=5)
                g.rect(x-31,y-25,2.4,50,GOLD)
                for n,(key,value) in enumerate(items):
                    if n:
                        g.disk(x-25,y,2.4,GOLD)
                    start=x
                    if key:
                        w=max(40.,g.draw.textlength(key,font=font('text',24,640))/S+24.)
                        g.rect(x,y-20,w,40,None,LIGHT,1.6,4)
                        g.text(key,x+w*.5,y-.8,24,LIGHT,weight=640,anchor='mm')
                        x+=w+15
                    g.text(value,x,y-1,30,IVORY if key or n==0 else LIGHT,weight=560)
                    x=start+width(key,value)+51.
    g.save('Actions')
def captions():
    hints=[
        ('View saved   ·   F9 to return','Vista salva   ·   F9 para voltar'),
        ('Back at your saved view','De volta à vista salva'),
        ('Press F5 to save your first view','Aperte F5 para salvar uma vista'),
        ('Stand on clear ground to save','Pare em um local livre para salvar'),
        ('The path is blocked. Try again shortly.','Passagem obstruída. Tente de novo em breve.'),
        ('Could not write to the save folder','Não foi possível salvar na pasta do jogo'),
        ('Settings restored','Opções restauradas'),
        ('Saved view unavailable in this district','Vista salva indisponível neste bairro')]
    g=Canvas(720,len(hints)*2*76)
    for j,pair in enumerate(hints):
        for i,label in enumerate(pair):
            y=(j*2+i)*76
            g.rect(0,y+3,720,70,'#102326ed')
            g.motif(38,y+38,13)
            w=g.text(label,380,y+37,27,IVORY,weight=525,anchor='mm')
            assert w<633,(label,w)
    g.save('Messages')
def arrival(pt):
    g=Canvas(756,174)
    g.rect(0,0,756,174,'#102326e5')
    g.rect(0,0,4,174,GOLD)
    g.motif(48,48,20)
    g.text('SANTA SOFIA    /    1150' if pt else 'HAGIA SOPHIA    /    1150',88,47,26,LIGHT,weight=620,tracking=3.1)
    g.line([(31,82),(713,82)],'#957448',1)
    x=32
    for key,en,br in [('W A S D','Walk','Andar'),('M','Map','Mapa'),('H','Help','Ajuda'),('P','Português','English')]:
        x+=g.key(key,x,124,36)+13
        x+=g.text(br if pt else en,x,124,26,IVORY,weight=520)+36
    assert x<780,x
    g.save('ArrivalPT' if pt else 'ArrivalEN')
if __name__=='__main__':
    charts();pointer();value_labels();captions();actions()
    from galata_guide import sheets
    sheets()
    from places import pages
    pages()
    from walkfilm import film,lighting
    film();lighting()
    from sky_charts import bake as bake_sky
    bake_sky()
    from mosaic import views
    views()
    from groundcheck import routes as check_routes
    check_routes()
    from cape_walk import routes as cape_route
    cape_route(ROOT/'Saved'/'DistrictReview')
    for pt in [False,True]:
        help_card(pt);credits(pt);arrival(pt);options(pt)
        if '--quick' not in sys.argv:plate(pt)
