"""Shared flat survey and drawing symbols. Keep the wet landings outside the wall."""
from pen import *
from checks import *

def rows(name):
    return list(csv.DictReader(open(S/(name+'.csv'),encoding='utf8')))
def typed(name,exclude):
    return [{k:(float(v) if k not in exclude and v else v)for k,v in r.items()}for r in rows(name)]
LOTS=read(S/'Landings.json')
MARK=typed('Markers',{'code','name','source','part','appearance'})
NODES=typed('Curtain',{'run'})
TOWERS=typed('Towers',{'id','gate'})
LAMPS=typed('Lamps',{'anchor','id','host','kind'})
PLOTS=read(S/'Roofs.json')
GROVES=typed('Groves',set())
BUILT,WALL,STAND,BOATS=footprints(LOTS,NODES,TOWERS)
PROFILE=typed('Profile',{'model','source'})
FLATS=read(SRC/'Elevations.json')
PARTS=read(SRC/'Parts.json')
WALLCOLOUR='#b9aa88';LINE='#755e4c';PLINTH='#e3cfaa';DECK='#c59264';LAKE='#b8d8d8'
def keybox(d,x,y,num_,t):
    d.tag(x+22,y-8,num_)
    d.tx(x+58,y,t,21,INK,b=True)
def human(d,x,y,k,c=INK):
    with d.group('person',f'transform="translate({x} {y}) scale({k} {k})"'):
        d.dot(0,-1.58,.12,c)
        d.path('M-.08 -1.48 L-.16 -1.4 L-.23 -.85 L-.165 -.81 L-.103 -1.08 L-.15 -.57 L-.11 -.02 L-.16 0 H-.01 L.02 -.51 L.08 0 H.24 L.16 -.049 L.126 -.54 L.163 -.62 L.108 -1.05 L.21 -.83 L.26 -.9 L.173 -1.35 L.061 -1.483 Z',c,NONE)
def mark(d,x,y,c=RUST,s=5):
    d.dot(x,y,s*2.0,BONE,c,1.45)
    d.dot(x,y,s,c)
def cutline(d,p,q,t,c=RUST):
    d.line(*p,*q,c,1.7,'18 4 2 4')
    for x,y in [p,q]:
        d.dot(x,y,15,BONE,c,1.7);d.tx(x,y+6,t,18,c,'middle',b=True)
def wick(d,x,y,r=5):
    d.dot(x,y,5.2*r,'url(#wick)');d.dot(x,y,r,AMBER);d.dot(x,y,.57*r,'#fff1b9')
def runways(d,f,mark=False):
    for m,g in WALL.items():
        d.poly([f(a)for a in g.exterior.coords],WALLCOLOUR,LINE,.9)
    for k,g in STAND.items():
        d.poly([f(a)for a in g.exterior.coords],WARM if k.startswith('G')else '#bdac8e',LINE,1.2)
    for k,r in LOTS.items():
        ground=d.poly([f(a)for a in r['apron']],PLINTH,LINE,1)
        d.poly([f(a)for a in r['landing']],DECK,LINE,.9)
        for t in r['sheds']:
            d.poly([f(a)for a in t['walls']],TERRA,LINE,.9)
    for k,a in BOATS.items():d.poly([f(p)for p in a.exterior.coords],INK,LINE,.8)
    if mark:
        for lamp in LAMPS:
            x,y=f([lamp['x'],lamp['y']]);d.dot(x,y,4.2,AMBER,INK,1.3)
def plan_slope(d,f):
    """Trace survey heights as contours. OpenCV reads scalar samples; no illustration is rasterised here."""
    import cv2
    for h,fill in [(0,'#ece2c8'),(6,'#e7debd'),(15,'#d7d4ae'),(25,'#c0cba6'),(35,'#b2c29a'),(45,'#a2b58f'),(55,'#8ea687'),(65,'#84997d'),(75,'#788f73')]:
        mask=(T['h']>=h).astype('u1')
        loops,_=cv2.findContours(mask,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
        paths=[]
        for loop in loops:
            if cv2.contourArea(loop)<13:continue
            loop=cv2.approxPolyDP(loop,.9,True)[:,0,:]
            if len(loop)<3:continue
            points=[f([T['x'][i],T['y'][j]])for i,j in loop]
            paths.append('M'+' L'.join(f'{x:.2f} {y:.2f}'for x,y in points)+'Z')
        with d.group('relief-'+str(h),'fill-rule="evenodd"'):
            d.path(''.join(paths),fill,'#8e9e7b'if h else '#628784',.78)
def arrow_n(d,x,y):
    d.dot(x,y,46,BONE,SUB,1.1)
    with d.group('north',f'transform="translate({x} {y}) rotate(-33.5)"'):
        d.poly([(0,-37),(0,15),(-9,28)],INK,INK,1.4)
        d.poly([(0,-37),(0,15),(9,28)],WHITE,INK,1.4)
    d.tx(x-34,y-44,'N',22,INK,'middle',b=True,halo=5)
def roofink(t):
    return dict(Pale='#c88b60',Rose='#be7253',Clay='#ae5339',Umber='#9c6041')[t['material']]
def at(r,k):return tuple(r[a]for a in k)
def fprint(poly):return list(poly.exterior.coords)
def lot_view(d,f,k,annotate=False):
    r=LOTS[k];s=r['station'];w=r['span'];lp=lambda u,v:f(pos(s,u,v))
    d.poly([f(a)for a in r['apron']],PLINTH,LINE,1.3)
    d.poly([f(a)for a in r['landing']],DECK,LINE,1.3)
    d.poly([f(a)for a in r['landing']],'url(#plank)',NONE)
    d.poly([f(a)for a in r['stair']],SAND,LINE,.98)
    for v in np.linspace(-5.85,-2,12):d.line(*lp(r['stair_u']-1.2,v),*lp(r['stair_u']+1.2,v),LINE,.8)
    for t in r['sheds']:
        c=roofink(t)
        lo,hi=t['u0']-.28,t['u1']+.28;b=t['front']-.28;e=t['front']+t['depth']+.28
        q=[lp(l,v)for l,v in [(lo,b),(hi,b),(hi,e),(lo,e)]]
        d.poly(q,c,LINE,1.36)
        if t['ridge_along']=='v':
            x=(lo+hi)*.5
            d.poly([lp(x,b),lp(x,e),lp(lo,e),lp(lo,b)],INK,NONE,a=.19)
            ridge=[lp(x,b),lp(x,e)]
        else:
            v=(b+e)*.5
            d.poly([lp(lo,v),lp(hi,v),lp(hi,b),lp(lo,b)],INK,NONE,a=.19)
            ridge=[lp(lo,v),lp(hi,v)]
        d.line(*ridge[0],*ridge[1],BONE,1.15)
        if annotate:
            d.tx(*lp((lo+hi)*.5,(b+e)*.5),t['id'],18,WHITE,'middle',MONO,True,halo=4,bg='#783e31')
    for p in r['posts']:d.dot(*lp(p['u'],p['v']),2.8,LINE)
    if k in BOATS:
        vessel=r['hull'];l=vessel['length']/2;b=vessel['beam']/2
        d.poly([lp(-.7+u*l,-11.24+v*b)for u,v in [(-1,0),(-.53,-.88),(.58,-1),(1,0),(.53,.92),(-.57,1)]],'#976449',INK,1.2)
        d.line(*lp(-1.3,-11.24),*lp(0,-11.24),INK,2.2)
    for lamp in LAMPS:
        if lamp['host']==k:
            x,y=f([lamp['x'],lamp['y']]);d.dot(x,y,5.5,AMBER,INK,1.5)
def titlepanel(d,y,k,title,note):
    d.sub(67,y,k);d.title(67,y+44,title);d.p(67,y+81,note,530)
