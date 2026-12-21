"""The remaining pitched cover follows the east pediment and north wing.

The broken collar is deliberately limited to the portico. There is no lid
or hidden collision plane above the instrument in the roofless court.
"""
from math import cos, sin, pi
from palace_apollo_order import WING, AZURE, OXIDE, PALE


def _deck(y):
    return 10.362-.266*abs(y)


def _coffers(p,q):
    # Stone transfer beams span the narrow north passage. The coffered lid
    # is stripped beyond the last beam, opening the remaining court to sky.
    for i,x in enumerate(WING[:-1]):
        p.box('StoaCap',x,-6.155,6.818,.523,2.808,.618,.027,
              c=.863,chip=1.084,offset=True)
        p.box('Lime',x,-6.194,6.808,.411,2.765,.085,.016,c=OXIDE)
        q.box('Collision',x,-6.17,6.814,.512,2.751,.632)
    for i in range(6):
        x=WING[0]+(i+.5)*1.515
        if i==5:continue
        y=-6.183
        p.box('Battered',x,y,7.562,1.517,1.946,.29,c=.773,offset=True)
        q.box('Collision',x,y,7.219,1.51,1.893,.634)
        for s in (-1,1):
            p.box('StoaCap',x+s*.656,y,7.154,.19,1.919,.438,.018,
                  c=.874,chip=.993,offset=True)
            p.box('MarbleCut',x,y+s*.719,7.201,1.211,.356,.393,
                  .024,c=.833,chip=1.1,offset=True)
            p.box('Lime',x+s*.514,y,7.312,.134,1.162,.272,.011,c=AZURE)
            p.box('Lime',x,y+s*.507,7.316,.909,.125,.281,.007,c=AZURE)
        if i in (1,2,4):
            p.box('Lime',x,y,7.535,.961,.947,.045,c=OXIDE)
            p.drum('UmberBronze',x,y,7.446,.121,.103,16,c=.713,top=.164)
            for j in range(6):
                f=p.sub(x,y,7.511,60*j)
                f.rod('Gilt',(.052,0,0),(.402,0,0),.067,n=5,c=.598,end=.126)
        # Weight under the intact portion of the tile bed.
        p.box('Battered',x,-6.024,7.812,1.505,1.279,.451,.036,c=.83,chip=1.441)
    # Stone wall-plate against the surviving side wall.
    p.box('StoaFoot',.916,-4.977,7.814,6.41,.893,.768,.044,c=.838,chip=1.24)
    p.box('Battered',.935,-4.987,8.514,6.421,.719,.394,.031,c=.9,chip=1.014)
    q.box('Collision',.943,-4.978,7.862,6.39,.845,1.046)


def _brackets(p):
    # Rear of the pediment. Short cantilevers sit on projecting courses.
    for y in (-4.031,.0,3.891):
        h=_deck(y)
        p.profile('Battered',[(5.402,7.88),(5.425,8.073),(6.949,8.073),
                  (6.94,7.166),(6.502,7.168),(6.244,7.458),
                  (5.989,7.476),(5.729,7.79)],y,.51,c=.891)
        p.box('StoaCap',6.118,y,8.005,1.522,.613,.229,.021,c=.847,chip=1.174)
        p.box('Battered',5.697,y,8.167,.363,.414,h-8.338,.021,c=.773,chip=1.326)
    for x in (5.67,6.362):
        for s,span in ((-1,7.881),(1,3.963)):
            p.beam('Battered',(x,0.,10.143),(x,s*span,_deck(span)-.219),
                   .296+.013*s,.248,c=.904)
    for x in WING[:3]:
        p.beam('StoaFoot',(x,-5.066,_deck(-5.066)-.201),
               (x,-7.535,_deck(-7.535)-.201),.331,.243,c=.894)


def _bed(p,q,x0,x1,a,b):
    # Local X traverses the rise of the roof. A real underside and
    # broken edges are visible looking up from the court.
    deck=[(a,_deck(a)-.034),(b,_deck(b)-.034),
          (b,_deck(b)-.164),(a,_deck(a)-.164)]
    f=p.sub((x0+x1)*.5,0,0,90)
    f.profile('StoaFoot',deck,0,x1-x0-.003,c=.808)
    g=q.sub((x0+x1)*.5,0,0,90)
    g.profile('Collision',[(a,_deck(a)+.035),(b,_deck(b)+.035),
              (b,_deck(b)-.16),(a,_deck(a)-.16)],0,x1-x0)


def _run(p,x0,x1,a,b):
    # Shallow overlapping pans. The short uphill edge is irregular where
    # courses are missing. Narrow covers ridge each surviving joint.
    n=max(1,round((b-a)/.69))
    f=p.sub((x0+x1)*.5,0,0,90)
    for j in range(n):
        y0=a+(b-a)*j/n
        y1=a+(b-a)*(j+1)/n
        z0,z1=_deck(y0),_deck(y1)
        if a<0:z0+=.021
        else:z1+=.021
        tint=p.rng.uniform(.547,.791)
        width=x1-x0
        if (j==n-1 and a<0 or j==0 and a>=0) and p.rng.random()<.27:
            tint=.447
        f.profile('RoofClay',[(y0,z0),(y1,z1),(y1,z1-.057),(y0,z0-.057)],
                  0,width-.008,c=tint)
        p.beam('RoofClay',(x0,y0,z0+.009),(x0,y1,z1+.009),
               .094,.092,c=tint+.075)
    if b==0:
        # Individual curved covers at the ridge.
        g=p.sub((x0+x1)*.5,0,10.313,90)
        hoop=[(.167*cos(pi*j/8),.167*sin(pi*j/8)) for j in range(9)]
        hoop+=[(-.167,-.047),(.167,-.047)]
        g.profile('RoofClay',hoop,0,x1-x0-.013,c=.853)


def roof(p,q):
    _coffers(p,q)
    _brackets(p)
    # Sparse sections of cover at the broken northern return leave all
    # of the focal sculpture open to the light shafts cut by the cavern.
    a,b=-2.373,6.788
    n=19
    for i in range(n):
        x0=a+(b-a)*i/n
        x1=a+(b-a)*(i+1)/n
        low=-8.085-p.rng.uniform(-.035,.113)
        high=-p.rng.uniform(4.597,4.961) if i<16 else 0.
        _bed(p,q,x0,x1,low,high)
        _run(p,x0,x1,low,high)
        if i>=16:
            y=(3.905,4.122,4.237)[i-16]
            _bed(p,q,x0,x1,0.,y)
            _run(p,x0,x1,0.,y)
