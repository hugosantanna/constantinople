"""The high southern portico of the Tribunal, First Hill only.

The court and route are comparative. Neither the order nor the three
porches are a claim to a surviving mid-twelfth-century elevation.
"""
from palace_mason import pair, floor, tiles, flight, rail, lantern, shaft

FRONT=252.14
REAR=262.37
SILLS=(-73,-46,-31)
# Stoa and two flank aisles. Columns are paired across the depth. Never
# run a partition down the middle of the guard and courier lanes.
BAYS=(-92.9,-88.8,-84.9,-81.15,-77,-69,-65.26,-61.52,-57.8,-54.11,-50.5,
      -41.5,-37.77,-34.10,-27.90,-23.92,-20,-16,-12,-7.52)


def band(p,x1,x2,y,z,h,m='DaphneLaurel',facing=1):
    """Single register on a plane, increasing V towards the floor."""
    points=[(x1,y,z),(x2,y,z),(x2,y,z+h),(x1,y,z+h)]
    u=(x2-x1)/1.60
    uv=[(0,1),(u,1),(u,0),(0,0)]
    if facing>0:
        points.reverse()
        uv.reverse()
    p.face(m,points,c=.96,uv=uv)


def arcade(p,q):
    h=4.49
    for y in (FRONT,REAR):
        for i,x in enumerate(BAYS):
            important=any(abs(x-s)<4.67 for s in SILLS)
            r=.463 if important else .348
            shaft(p,q,x,y,0.,h,r,'Porphyry' if important else ('Verde' if i%2 else 'Proconnesian'))
            if important:
                p.drum('DullGold',x,y,.83,.995*r,.072,20)
                p.drum('Gilt',x,y,h-1.197,r*.893,.118,20)
        for i,(x1,x2) in enumerate(zip(BAYS,BAYS[1:])):
            x,w=(x1+x2)/2,x2-x1
            r=w*.5-.246
            rise=2.6 if w>6 else 1.34
            crown=h+rise+.702
            p.spandrel('OldBrick',x,y,h,r,.711,crown,rise=rise)
            p.voussoirs('PaleBrick',x,y,h,r,.77,.281,21 if w>6 else 15,
                        accent='Giallo' if w>6 else 'ArchBrick',every=4,rise=rise)
            p.arch('Proconnesian',x,y,h,r-.043,.829,.092,n=18,rise=rise-.04)
            # Springing block and lower continuous entablature.
            p.box('OldBrick',x1,y,h,.492,.711,2.044)
            p.box('MarbleCut',x,y,crown-.069,w+.001,.886,.212,.023,c=.85)
            p.box('Porphyry',x,y,crown+.139,w+.002,.764,.137,.018,c=.891)
            p.box('Cream',x,y,crown+.264,w+.003,.99,.138,.017,c=.91)
            p.box('Giallo',x,y,crown+.386,w+.008,1.03,.067,.007,c=.88)
            if w>6:
                for sign in (-1,1):
                    band(p,x1+.18,x2-.18,y+sign*.362,crown-.53,.4,facing=sign)
                    for xx in (x1+.635,x2-.635):
                        for j in range(4):
                            p.box('DullGold',xx,y+sign*.371,h+1.17+j*.217,.181,.071,.119,.03)
                for xx in (x1,x2):
                    p.box('Proconnesian',xx,y,h+.022,.484,.889,crown-h-.049,.02)
            elif (i+y)%2<1:
                for s in (1,-1):
                    p.rod('Verde',(x,y+s*.347,h+rise+.32),(x,y+s*.406,h+rise+.32),.211,n=16)
        p.box('OldBrick',BAYS[-1],y,h,.492,.711,2.054)
        q.box('Collision',-50.21,y,h,86.09,.704,2.065)


def ceiling(p,q):
    # Three transverse gables cut across a much lower horizontal tiled roof.
    x0,xn=-93.57,-6.89
    front,back=251.364,263.141
    for i,(a,b) in enumerate(zip(BAYS,BAYS[1:])):
        w,x=b-a,.5*(b+a)
        high=w>6
        top=8.246 if high else 6.985
        low=top-.43
        # Carved summer beams sit between the two arcades.
        p.box('PalaceOak',a,257.24,4.21,.353,10.976,.387,.026,c=.944,grain=2)
        p.box('PalaceBraid',a,257.24,4.14,.316,10.476,.089,c=.833)
        for y in [253.84,256.02,258.45,260.64]:
            p.box('Cedar',x,y,low-.30,w,.283,.315,.014,c=.88,grain=1)
            p.box('DullGold',x,y,low-.31,w-.345,.088,.033)
        p.box('Cedar',x,257.24,low,w,10.29,.227,c=.742,grain=2)
        p.box('DullGold',x,257.24,low-.04,.121,9.92,.045)
        if not high:
            t=p.sub(x,257.25,top,90.)
            t.profile('MarlTiles',[(-5.87,-.238),(-5.87,.022),(0,1.055),(5.87,.022),
                                   (5.87,-.238),(0,-.094)],0,w)
            q.box('Collision',x,257.25,low,w,11.71,.724)
        else:
            # A civic pediment over each large opening. The eagle marks the
            # centre, with the other two announcing portico and feast hall.
            r=w*.5+.367
            for sign in (-1,1):
                y=front+.39 if sign<0 else back-.39
                p.profile('MarbleCut',[(-r+x,top-.04),(r+x,top-.04),(x,top+1.39)],y,.377,c=.829)
                p.profile('Porphyry',[(x-r*.74,top+.076),(x+r*.74,top+.076),(x,top+1.174)],
                          y+sign*.201,.056)
                p.box('Giallo',x,y,top-.019,w+.911,.859,.127,.014)
                p.rod('DullGold',(x,y,top+.576),(x,y+sign*.264,top+.576),.461,n=16)
                p.box('PalaceEagle' if x==-46 else 'PalacePeacock',x,y+sign*.275,top+.181,
                      .787,.036,.761,c=.95)
            p.profile('UmberTiles',[(-r+x,top-.041),(-r+x,top+.19),(x,top+1.61),
                                     (r+x,top+.19),(r+x,top-.041),(x,top+.942)],257.25,12.2)
            for xx in (a,b):
                p.box('OldBrick',xx,257.24,6.79,.309,10.439,1.391,c=.82)
            q.box('Collision',x,257.25,low,w,11.84,1.394)
        if high or i in (0,6,15,18):
            for y in ((253.84,260.64) if high else (256.02,)):
                lantern(p,x,y,low-.29,1.91 if high else 1.17,1.24,power=237)
    # End trusses and two low screens leave the whole centre aisle clear.
    p.box('PalaceOak',BAYS[-1],257.24,4.21,.353,10.976,.387,.026,grain=2)
    for x in BAYS[0],BAYS[-1]:
        f=p.sub(x,257.25,0,90)
        f.profile('OldBrick',[(-5.82,6.597),(5.82,6.597),(0,8.032)],0,.391)
        f.box('OldBrick',0,0,4.565,10.4,.349,2.131,.016,c=.86)
        for y in (254.27,260.21):
            shaft(p,q,x,y,.001,4.214,.27,'Verde')
            rail(p,q,x,y-1.03,x,y+1.03)
    for s in (-1,1):
        x=x0 if s<0 else xn
        rail(p,q,x,251.15,x,263.85)


def stylobate(p,q):
    floor(p,q,-94,-6,251,264,material='RegiaPaving',base=-1.4)
    for x1,x2 in [(-94,-77.79),(-68.21,-51.71),(-40.29,-34.97),(-27.03,-6)]:
        # A low balustrade continues between the three flights.
        rail(p,q,x1,251.32,x2,251.32,h=.77,base=-1.13)
    for x,w in [(-73,9.58),(-46,11.42),(-31,7.94)]:
        flight(p,q,x,249.48,-.54,0,w,1.52,.54,4,base=-1.12)
        for s in (-1,1):
            a=x+s*(w*.5+.117)
            p.box('Porphyry',a,250.263,-.559,.618,1.57,.989,.035,c=.889)
            p.slab('Limestone',a,250.263,.566,.717,1.673,.146,.021)
            p.drum('DullGold',a,249.962,.569,.183,.114,12,top=.095)
            q.box('Collision',a,250.263,-.64,.648,1.566,1.264)
        for a in (251.,260.148):
            end=a+3.314 if a<260 else 264.
            tiles(p,x-w*.317,x+w*.317,a,end,1.349,1.28,m='Proconnesian')
    tiles(p,-93.2,-6.8,254.32,260.134,1.531,1.32,m='MarbleCut')
    for y in [254.46,259.99]:
        p.slab('Verde',-50,y,.027,86.38,.178,.078,c=.88)
    for x in SILLS:
        p.drum('Verde',x,257.25,.013,2.48,.014,n=36)
        p.drum('Proconnesian',x,257.25,.021,2.317,.012,n=36)
        p.drum('Porphyry',x,257.25,.027,1.118,.012,n=32)
        for i in range(18):
            t=p.sub(x,257.25,.032,i*20)
            t.drum('Giallo',0,1.691,-.004,.444,.016,n=4,a=45)


def build(world):
    with pair('TribunalStoa',.20) as (p,q):
        stylobate(p,q)
        arcade(p,q)
        ceiling(p,q)
    return dict(level=.20,stairs=list(SILLS),stations=len(BAYS)*2)
