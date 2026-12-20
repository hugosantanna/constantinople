"""Standalone locator drawn from the current district survey and city outline.
Run after baking, with --output to put these maps in a separate folder.
"""
from pathlib import Path
import argparse, json, math, shutil, sys
import cv2 as cv
import numpy as np
root = Path(__file__).resolve().parents[2]
sys.path.append(str(root/'City'/'Source'))
import guide as ui
import geography as c
from grove_site import X,Y
from grove_houses import HOMES
from PIL import Image

route=json.loads((ui.OUT/'GroveLoop.json').read_text('utf8'))
world=json.loads((ui.DATA/'world.json').read_text('utf8'))
total=round(route['metres']['HillNorth'])
crypt=round(route['metres']['Crypt'])
names,coords=zip(*[(r[0],r[1:3]) for r in route['path']])
co,si=math.cos(math.radians(33.5)),math.sin(math.radians(33.5))
scale,dx,dy=2.04,301,606
W,H=1720,1140
ink,ivory,gold,mute='#11272b','#f6ecd8','#e4b675','#b9cec4'
violet,blue,red='#642d50','#274a73','#9f462e'
def site(x,y):return co*x-si*y,si*x+co*y
def point(p):
    a,b=site(*p)
    return dx+a*scale,dy+b*scale
markers={k:point(v) for k,v in zip(names,coords)}
def surface():
    d=np.load(ui.OUT/'MapAll.npz')
    u=float(d['unit'])
    x0,y0=point((d['x'],d['y']))
    S=ui.S
    m=S*np.array([[scale*u*co,-scale*u*si,x0],[scale*u*si,scale*u*co,y0]])
    width,height=W*S,H*S
    path=cv.warpAffine(d['reach'].astype('u1')*255,m,(width,height),flags=cv.INTER_LINEAR)
    land=cv.morphologyEx(path,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(43,43)))
    # Hatch individual buildings but keep the large, unexplorable slope
    # enclosed by the two footpaths in the same ink as the outer city.
    _,labels,regions,_=cv.connectedComponentsWithStats(255-land)
    fill=regions[:,cv.CC_STAT_AREA]<2400*(scale*S)**2
    fill[0]=False
    land[fill[labels]]=255
    del labels
    outside=cv.distanceTransform(255-land,cv.DIST_L2,5)/S
    # All colour and contour marks below are generated directly from the survey.
    img=np.empty((height,width,3),np.uint8)
    img[:]=(17,39,43)
    coast=np.int32([(S*(dx+x*scale),S*(dy+y*scale)) for x,y in c.city.exterior.coords])
    within=np.zeros((height,width),'u1')
    cv.fillPoly(within,[coast],255)
    img[within==0]=(22,51,62)
    water=cv.distanceTransform(255-within,cv.DIST_L2,5)/S
    for band in (7,15,25,41,65,101,153):
        img[abs(water-band)<.46]=(36,70,80)
    for r,k in ((22,(70,79,67)),(20.9,(17,39,43)),(12,(179,139,80)),(10.8,(17,39,43)),(7,(234,198,138)),(6,(102,78,60))):
        img[outside<r]=k
    y,x=np.ogrid[:height,:width]
    img[((x+y)%(6*S)<1.5)&(outside<6)]=(138,108,76)
    img[cv.dilate(path,np.ones((7,7),'u1'))>90]=(60,54,43)
    img[path>100]=(221,207,172)
    img[cv.erode(path,np.ones((6,6),'u1'))>100]=(240,226,193)
    rng=np.random.default_rng(2301)
    noise=rng.normal(0,2.53,(height,width)).astype('f')
    noise+=cv.resize(rng.normal(0.,1.37,(44,57)).astype('f'),(width,height),interpolation=cv.INTER_CUBIC)
    for i in range(3):img[:,:,i]=np.clip(img[:,:,i]+noise,0,255)
    g=ui.Canvas(W,H)
    g.img.paste(Image.fromarray(img))
    # Draw the sixteen measured house footprints, trunks and individual graves.
    for h in HOMES:
        footprint=[point((X+i,Y+j)) for i,j in (h.local(a,b) for a,b in ((-4.5,0),(4.5,0),(4.5,-7.064),(-4.5,-7.064)))]
        g.poly(footprint,'#995a3c','#594334',1.3)
        g.line([point((X+i,Y+j)) for i,j in (h.local(-4.5,-3.532),h.local(4.5,-3.532))],'#d0a56b',1.3)
    for x,y,yaw in json.loads((ui.OUT/'Grove.json').read_text('utf8'))['graves']:
        a=math.radians(yaw)
        g.line([point((X+x-t*math.sin(a),Y+y+t*math.cos(a))) for t in (-1,1)],'#928574',2)
    for k,x,y,z,yaw,size,*_ in world['actors']:
        if not k.startswith(('GroveOak','GroveCypress')):continue
        a,b=point((x,y))
        rad=size*(5.7 if k.startswith('GroveOak') else 4.2)
        g.disk(a+.92,b+1.7,rad,'#726547')
        g.disk(a,b,rad,'#375947','#273c32',.79)
        g.disk(a-.81,b-1.27,rad*.66,'#668161')
    return g
def inset(g,pt):
    x,y=1162,632
    g.rect(x,y,492,344,'#102529','#97794d',1.35,5)
    g.text('A PENÍNSULA' if pt else 'THE PENINSULA',x+22,y+33,17,gold,weight=640,tracking=2.)
    g.text('1150',x+465,y+33,20,ivory,weight=630,anchor='rm')
    g.line([(x+22,y+56),(x+470,y+56)],'#725b3c',1)
    def geo(p):return x+236+p[0]*.041,y+222+p[1]*.041
    g.poly([geo(p) for p in c.city.exterior.coords],'#415d53','#ad966a',1.4)
    for _,line in c.main_routes:
        g.line([geo(p) for p in line],'#9b936a',1.)
    for line in (c.landwall,c.blach):
        g.line([geo(p) for p in line],gold,2.35)
    for p in c.landwall[::4]:
        a,b=geo(p)
        g.rect(a-1.55,b-1.55,3,3,gold)
    actual=[geo(site(*p)) for p in coords]
    g.line(actual,'#ffe3aa',2.3)
    a,b=geo(site(*coords[names.index('Fork')]))
    g.disk(a,b,24,None,'#fdcd89',2.)
    g.line([(a+22,b-10),(x+302,y+184),(x+320,y+184)],gold,1.7)
    g.text('Mangana',x+329,y+183,24,ivory,weight=630)
    g.text('Percurso inicial' if pt else 'Opening walk',x+289,y+242,19,mute)
    g.text(f'{total} m',x+289,y+274,35,ivory,'title',680)
    g.line([(x+28,y+315),(x+69,y+315)],gold,3)
    g.text('1 km',x+79,y+315,14,mute)
def map_plate(pt):
    g=surface()
    stops=route['metres']
    trail=[point(k) for k in coords]
    first=names.index('Fork')
    second=names.index('Market')
    for a,b,col in [(0,first,blue),(first,second,violet),(second,len(names)-1,blue)]:
        g.line(trail[a:b+1],ivory,10.)
        g.line(trail[a:b+1],col,5.4)
        carry=12.
        for l,r in zip(trail[a:b],trail[a+1:b+1]):
            d=math.dist(l,r)
            while carry<d:
                u,v=(p+(q-p)*carry/d for p,q in zip(l,r))
                g.disk(u,v,1.5,ivory)
                carry+=15.
            carry-=d
    # The journey starts on the right. Numbering follows the walking direction.
    labels=(('Pier','Mangana pier','Cais de Mangana',1630,294,'rm'),
            ('Postern','Sea gate','Portão do mar',1430,529,'rm'),
            ('Fork','Dyers’ turn','Tintureiros',1064,234,'lm'),
            ('Crypt','Burial grove','Bosque funerário',944,737,'lm'),
            ('Market','Upper market','Mercado do alto',804,197,'lm'),
            ('HillNorth','Hagia Sophia','Santa Sofia',368,305,'rm'))
    for index,(k,en,br,x,y,anchor) in enumerate(labels,1):
        a,b=markers[k]
        n=1 if anchor=='lm' else -1
        lead=[(a,b),(x-28*n,y),(x-11*n,y)]
        if k=='Crypt':lead=[(a,b),(x-61,y),(x-11,y)]
        if k=='HillNorth':lead=[(a,b),(x-44*n,y+31),(x-19*n,y)]
        if k=='Pier':lead=[(a,b),(x-49,y+38),(x-16,y+38)]
        g.line(lead,ink,4.2)
        g.line(lead,gold,1.9)
        g.disk(a,b,19,ink,ivory,2.1)
        g.disk(a,b,15,violet if k=='Crypt' else red)
        g.text(str(index),a,b-.5,22,ivory,weight=690,anchor='mm')
        g.text(br if pt else en,x,y,27,ivory,weight=590,anchor=anchor)
        line='INÍCIO' if pt else 'START'
        if k!='Pier':line=str(round(stops[k]))+' m'
        if k=='Crypt':g.text('Cripta fictícia' if pt else 'Fictional crypt',x,y+56,20,mute)
        g.text(line,x,y+29,17,gold,weight=640,anchor=anchor,tracking=1.3)
    inset(g,pt)
    g.rect(0,0,W,157,ink)
    g.line([(60,155),(W-60,155)],'#9b8357',1.1)
    g.motif(75,56,12)
    g.text('CONSTANTINOPLA   /   1150' if pt else 'CONSTANTINOPLE   /   1150',108,55,19,gold,weight=620,tracking=3.7)
    g.text('Do cais a Santa Sofia' if pt else 'From the pier to Hagia Sophia',61,105,56,ivory,'title',640)
    g.text('PERCURSO A PÉ' if pt else 'ON FOOT',1251,56,18,gold,weight=650,tracking=2.1)
    g.text(f'{crypt} m até a cripta   ·   {total} m no total' if pt else f'{crypt} m to the crypt   ·   {total} m total',1250,101,23,ivory)
    x,y=92,266
    g.disk(x,y,38,None,'#82684b',1.5)
    g.motif(x,y,31,gold)
    g.poly([(x,y-37),(x+9,y),(x,y-4),(x-9,y)],ivory)
    g.text('N',x,y-56,20,ivory,'title',700,anchor='mm')
    g.line([(911,936),(1115,936)],gold,4.)
    for m in range(3):
        t=911+m*102
        g.line([(t,929),(t,943)],gold,2.)
        g.text(('100 m' if m==2 else str(50*m)),t,960,16,mute,anchor='mm')
    g.rect(0,1007,W,133,ink)
    g.line([(60,1007),(W-60,1007)],'#9b8357',1.1)
    for x,k,en,br in [(68,'M','District map','Mapa do bairro'),(429,'Y','Visit or return','Visitar ou voltar'),
                       (814,'L','Change hour','Mudar a hora'),(1198,'T','Hand torch','Tocha de mão')]:
        g.key(k,x,1065,34)
        g.text(br if pt else en,x+54,1065,23,ivory)
    g.motif(1626,1066,17)
    g.rect(25,24,W-50,H-48,None,'#8f754d',1.1)
    for xx in (25,W-25):
        for yy in (24,H-24):g.motif(xx,yy,10.)
    g.save('Percurso de Mangana' if pt else 'Mangana pier walk')
def play_guide(review,visits=False,sky=None):
    """Bundle unmodified, matching views from a successful rendered review."""
    pictures=[]
    routes={'GroveHours':('Open','Shut'),'GroveFlight':('Threshold','Aisle')}
    page=Path(__file__).with_name('ManganaGuide.html').read_text('utf8')
    if visits:
        routes.update(CityLife=('Debate','Drill'),PalaceFlight=('Gallery',),GalataChain=('ClosedWide',))
        visits_page=Path(__file__).with_name('ManganaVisits.html').read_text('utf8')
        page=page.replace('<!-- nearby visits -->',visits_page)
    for name,labels in routes.items():
        folder=review/name
        log=(folder/'result.txt').read_text(encoding='utf-8-sig').splitlines()
        if 'passed=1' not in log or (name.startswith('Grove') and 'groveMistakes=0' not in log):
            raise ValueError('Check the outcome of '+name)
        for label in labels:
            file=folder/(label+'.png')
            with Image.open(file) as frame:
                if frame.width<960 or frame.height<540 or abs(frame.width/frame.height-16/9)>.002:
                    raise ValueError('Expected a 16:9 review view at '+str(file))
                frame.verify()
            pictures.append(file)
    import grove_map
    plan=ui.ART/'Guide'/'CryptPlan.png'
    with Image.open(plan) as image:
        if not np.array_equal(np.asarray(image.convert('RGB')),np.asarray(grove_map.chart())):
            raise ValueError('Rebuild the guide to match the current crypt before publication')
    pictures.append(plan)
    for file in pictures:
        shutil.copyfile(file,ui.FOLDER/file.name)
    if sky:
        if sky.suffix.lower()!='.mp4' or not sky.is_file():
            raise ValueError('Expected the MP4 from sky_film.py')
        dest=ui.FOLDER/'Milion.mp4'
        if dest.resolve()!=sky.resolve():
            shutil.copyfile(sky,dest)
        cinema=Path(__file__).with_name('ManganaSky.html').read_text('utf8')
        page=page.replace('<!-- cinema -->',cinema)
    (ui.FOLDER/'index.html').write_text(page,encoding='utf8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ui.OUT/'Mangana')
    parser.add_argument('--review',type=Path,help='Add the guide and the rendered GroveFlight and GroveHours stills')
    parser.add_argument('--visits',action='store_true',help='Include CityLife, PalaceFlight and GalataChain')
    parser.add_argument('--sky',type=Path,help='Include an MP4 from sky_film.py')
    args=parser.parse_args()
    if (args.visits or args.sky) and not args.review:
        parser.error('--visits and --sky require --review')
    ui.FOLDER=args.output
    ui.FOLDER.mkdir(parents=True,exist_ok=True)
    for pt in (False,True):map_plate(pt)
    if args.review:
        play_guide(args.review,args.visits,args.sky)
    print('Mangana maps',ui.FOLDER.resolve())
