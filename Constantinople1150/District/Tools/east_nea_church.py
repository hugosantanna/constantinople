"""Crossing, four subsidiary bays, narthex, thresholds and three conches."""
from math import sin,cos,pi,tan,degrees
import stonework as sw

from east_nea_order import (A,B,C,NECK,POST,SPRING,WALL,INSIDE,site,band,
                            door,opening,blocks,shaft)
from east_nea_images import icon
from east_nea_roofs import _bowl


def _crossing(p,q):
    for k in range(4):
        f,c=p.sub(a=90*k),q.sub(a=90*k)
        shaft(f,c,POST,POST,NECK)
        f.box('PalatineVein',POST,POST,NECK-.004,.96,.96,SPRING-NECK+.004,
              c=.89,offset=True)
        c.box('Collision',POST,POST,NECK-.003,.96,.96,SPRING-NECK+.005)
        f.box('BlueSmalt',POST,POST,NECK+.357,.988,.988,1.678,.012,c=.874)
        f.box('Giallo',POST,POST,SPRING-.274,1.055,1.055,.103,.014,c=.898)
        f.box('PalatineVein',POST,POST,SPRING-.181,1.19,1.19,.196,.023,c=.941)
        icon(f,POST,A-.024,NECK+1.199,.408,180,elder=k%2==1)
        icon(f,A-.024,POST,NECK+1.199,.408,90,elder=k%2==0)
        for x in (-C,C):
            f.spandrel('PalatineBond',x,POST,NECK,B,.96,SPRING,n=20,c=.909)
            c.spandrel('Collision',x,POST,NECK,B,.96,SPRING,n=10)
            f.arch('GoldVault',x,POST,NECK,B-.036,1.02,.058,n=21,c=.93)
            f.voussoirs('PalatineVein',x,A-.043,NECK,B,.163,.228,19,'Verde',5,c=.93)
            f.arch('Giallo',x,A-.08,NECK,B+.232,.147,.053,n=24)
    sw.lamp(p.pt(0,0,8.063),'SkyFill',973.,1315.,5290)


def _panel(p,x,w,h):
    """Paired, mirror-cut slabs above a dark plinth, inside each aisle."""
    f=p.sub(x,.319)
    f.box('PalatineVein',0,.021,0,w,.077,h,.013,c=.897,chip=.58,offset=True)
    f.box('Porphyry',0,.038,.171,w-.116,.091,.772,.013,c=.82,offset=True)
    f.box('Verde',0,.039,.953,w,.111,.096,.013,c=.918)
    if h<1.46:return
    w2=w*.5-.091
    u,v=p.rng.random(),p.rng.random()
    mat=p.rng.choice(('Cipollino','Proconnesian','Pavonazzetto'))
    for s in (-1,1):
        pos=[(s*.003,.069,1.104),(s*w2,.069,1.104),
             (s*w2,.069,h-.095),(s*.003,.069,h-.095)]
        uv=[(u,v),(u+w2/2.73,v),(u+w2/2.73,v-(h-1.199)/2.73),
            (u,v-(h-1.199)/2.73)]
        f.face(mat,pos[::-s],.894,uv[::-s])
        f.box('Giallo',s*(w2+.014),.05,1.063,.055,.085,h-1.114,.006,c=.789)
    f.box('PalatineVein',0,.103,h-.088,w,.122,.124,.012,c=.921)


def _axis(p,q,apse=False):
    prev=-WALL-.306
    # Local +Y is the interior of the building.
    for x in (-C,0.,C):
        r=(1.407 if x else 2.836) if apse else (.917 if x else 1.763)
        blocks(p,q,prev,x-r,-.062,SPRING,.64)
        if apse:
            h=5.62 if x else 6.038
            p.spandrel('PalatineBond',x,0,h,r,.642,SPRING,c=.878)
            q.spandrel('Collision',x,0,h,r,.642,SPRING,n=13)
            p.voussoirs('PalatineVein',x,.353,h,r,.213,.232,21,'Verde',4)
            p.arch('Gilt',x,.382,h,r+.261,.191,.052,n=26,c=.767)
            for s in (-1,1):
                p.box('Cipollino',x+s*(r+.103),.336,.047,.243,.235,h,.019,c=.927)
        else:
            door(p,q,x,r*2,3.391 if not x else 3.039,SPRING,.64)
            icon(p,x,.36,6.339,1.103 if not x else .756,elder=x<0)
        prev=x+r
    blocks(p,q,prev,WALL+.306,-.062,SPRING,.64)
    for s in (-1,1):
        w=1.953 if apse else 2.837
        _panel(p,s*4.14,w,4.622)
        band(p.sub(a=180),-s*4.14,-.358,4.695,w)
        p.box('PalatineVein',s*4.14,.39,5.044,w,.173,.115,.013,c=.951)


def _flank(p,q):
    for x in (-C,C):
        r=.646
        blocks(p,q,x-r,x+r,-.045,1.441,.64)
        opening(p,q,x,0,1.441,r,1.593,.64,5.602,window=True)
        opening(p,q,x,0,5.602,r,1.403,.64,SPRING,window=True)
        _panel(p,x,1.304,1.281)
    for a,b in ((-INSIDE,-C-.646),(-C+.646,-1.22),
                (1.22,C-.646),(C+.646,INSIDE)):
        blocks(p,q,a,b,-.062,SPRING,.64)
        if b-a>2.:
            mid=(a+b)*.5
            for u,v in ((a+.119,mid),(mid,b-.121)):
                _panel(p,.5*(u+v),v-u-.013,4.533)
            icon(p,mid,.34,5.991,.559,elder=mid>0)
        else:_panel(p,(a+b)*.5,b-a-.065,4.533)
    door(p,q,0.,2.44,3.117,SPRING,.64)
    for side in (-1,1):
        p.box('PalatineBlock',0,.338*side,4.795,17.803,.16,.391,c=.832)
        f=p.sub(a=0 if side<0 else 180)
        band(f,0,-.421,4.813,17.687)
        p.box('PalatineVein',0,.335*side,5.174,17.829,.238,.123,.014,c=.914,chip=.517)


def _apse(p,q,r,h,count):
    d=.429
    w=(r+d)*tan(pi/(count*2))+.008
    for i in range(count):
        a=pi*((i+.5)/count-.5)
        u,v=(r+d*.5)*cos(a),(r+d*.5)*sin(a)
        f=p.sub(u,v,0,degrees(a)+90)
        c=q.sub(u,v,0,degrees(a)+90)
        if i%2==0:
            blocks(f,c,-w,w,-.04,h+.013,d)
            f.box('PalatineVein',0,-.208,1.837,.194,.125,h-2.22,.014,c=.831)
            if i==count//2:icon(f,0,.249,h*.605,w*.68,elder=True)
        else:
            slit=min(w*.552,.465)
            for a,b in ((-w,-slit),(slit,w)):
                blocks(f,c,a,b,-.04,h+.012,d)
            blocks(f,c,-slit,slit,-.036,2.232,d)
            opening(f,c,0,0,2.232,slit,2.267,d,h+.016,window=True)
        for z,m,top in ((.041,'PalatineBlock',.312),(1.607,'OldBrick',.211),
                        (h-.286,'PalatineVein',.209)):
            f.box(m,0,-.218,z,w*2.056,.194,top,.013,c=.932)
        f.box('Cipollino',0,.197,.081,2*w-.105,.117,1.39,.019,c=.859,offset=True)
        f.box('PalatineVein',0,.209,1.454,2*w-.046,.182,.123,.012,c=.955)
    _bowl(p,q,r,h,r,count,False)


def _leaves(p,q):
    # A pair opened inwards. The threshold remains an unobstructed gap.
    for s in (-1,1):
        f=p.sub(s*1.757,.92,0,90)
        c=q.sub(s*1.757,.92,0,90)
        f.box('PalaceOak',0,0,.039,1.584,.146,3.286,.016,c=.831,grain=3)
        c.box('Collision',0,0,.033,1.597,.253,3.301)
        for row in range(4):
            for col in (-1,1):
                u=col*.375
                z=row*.772+.511
                f.box('BronzeDoor',u,.021*s,z-.321,.674,.166,.656,.013,c=.964)
                f.rod('Bronze',(u,.097*s,z),(u,.142*s,z),.219,n=12,c=.79,end=.58)
                f.arch('Gilt',u,.127*s,z,.195,.036,.021,n=18,c=.681,span=360)
        for z in (.084,1.617,3.166):
            f.box('UmberBronze',0,0,z,1.613,.212,.117,.017,c=.917)
        f.arch('Bronze',.562,.189*s,1.248,.095,.047,.028,n=17,c=.813,span=360)
        f.rod('Gilt',(.562,.059*s,1.342),(.562,.214*s,1.342),.039,n=10)


def _narthex(p,q):
    x=-12.87
    f=p.sub(x,0,0,-90)
    c=q.sub(x,0,0,-90)
    prev=-9.53
    h=5.481
    for u in (-C,0.,C):
        r=.908 if u else 1.752
        blocks(f,c,prev,u-r,-.052,h,.581)
        door(f,c,u,2*r,3.071 if u else 3.376,h,.581,metal=u!=0)
        prev=u+r
    blocks(f,c,prev,9.53,-.052,h,.581)
    _leaves(f,c)
    for s in (-1,1):
        f.box('PalatineVein',0,s*.317,5.191,19.088,.169,.215,.016,c=.91)
        f.box('PalatineVein',s*4.437,-.341,.023,.587,.267,5.196,.018,c=.898)
        f.box('Verde',s*4.437,-.404,.48,.24,.184,4.228,.016,c=.957)
        icon(f,s*4.437,-.562,3.081,.723,180,elder=s<0)
    # A transverse barrel, closed at both ends and connected to the inner
    # door wall. Its independent lower eaves step down towards the court.
    a,b=-11.06,1.52
    for s in (-1,1):
        blocks(p,q,a-b,a+b,-.07,h,.60,y=s*WALL)
        outline=[(a+b*cos(k*pi/26),h+b*sin(k*pi/26)) for k in range(27)]
        p.profile('PalatineBond',outline,s*WALL,.60,c=.884)
        q.profile('Collision',outline,s*WALL,.60)
    for k in range(26):
        s,t=pi*k/26,pi*(k+1)/26
        for d,m in ((0.,'GoldVault'),(.185,'VaultLead')):
            v=[(a+b*cos(u),y,h+b*sin(u)+d) for u,y in
               ((s,-9.521),(s,9.521),(t,9.521),(t,-9.521))]
            p.face(m,v if d else v[::-1],.76)
            if d:
                q.face('Collision',v)
                for sign in (-1,1):
                    p.face('PalatineVein',[(a+b*cos(u),9.521*sign,h+b*sin(u)+w)
                            for u,w in ((s,0),(t,0),(t,d),(s,d))][::sign],.89)
    # Return the vertical edge of the sheeting to the wall. Otherwise the
    # unlit reverse of the intrados shows above the western cornice.
    p.box('VaultLead',a-b-.281,0,h-.007,.643,19.164,.063,.013,c=.851)
    p.box('PalatineVein',a-b-.088,0,h+.041,.213,19.094,.183,.012,c=.888)
    p.box('VaultLead',a+b+.069,0,h-.023,.154,19.092,.236,.012,c=.94)
    for y in (-6.78,-3.39,0.,3.39,6.78):
        p.arch('BlueSmalt',a,y,h,b-.046,.183,.064,n=22,c=.931)


def structure():
    with site('Church') as (p,q):
        _crossing(p,q)
        _axis(p.sub(-WALL,0,0,-90),q.sub(-WALL,0,0,-90))
        _axis(p.sub(WALL,0,0,90),q.sub(WALL,0,0,90),True)
        _flank(p.sub(y=-WALL),q.sub(y=-WALL))
        _flank(p.sub(y=WALL,a=180),q.sub(y=WALL,a=180))
        for i in (-1,0,1):
            _apse(p.sub(WALL,i*C),q.sub(WALL,i*C),1.407 if i else 2.836,
                  5.62 if i else 6.038,5 if i else 7)
        _narthex(p,q)
