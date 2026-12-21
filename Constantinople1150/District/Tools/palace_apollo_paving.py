"""Worn fragments of the processional pavement, flush with the play court."""
from palace_apollo_order import AZURE, OXIDE


def _flag(p,x0,y0,x1,y1,damaged):
    # A broad diagonal break with a few triangular chips taken from the
    # dressed edge. The cavern floor is visible through the open joints.
    a,b,c,d=x0+.012,y0+.011,x1-.012,y1-.011
    w,h=c-a,d-b
    z=p.rng.uniform(.009,.014)
    tone=p.rng.uniform(.726,.956)
    material=p.rng.choice(('StoaFoot','StoaCap','MarbleCut','TideSeaCut'))
    if damaged:
        outline=[(a,b+.01),(c-.079,b),(c,b+.103),(c,b+.24*h),
                 (a+w*.69,b+h*.492),(a+w*.416,b+h*.685),(a,b+h*.813)]
        p.floorpoly(material,outline,z,.036,c=tone)
        if p.rng.random()<.826:
            p.floorpoly(material,[(a,b+h*.837),(a+w*.439,b+h*.714),
                        (a+w*.724,b+h*.497),(c,b+.27*h),(c,d-.013),
                        (a+.066,d),(a,d-.121)],z-.002,.036,c=tone*.949)
    else:
        p.floorpoly(material,[(a+.059,b),(c-.036,b),(c,b+.051),(c,d-.062),
                    (c-.097,d),(a+.017,d),(a,d-.061),(a,b+.059)],z,.036,c=tone)


def _border(p,s):
    # Broken double chevrons. These are thin stone inlays rather than a
    # raised dais, door trigger or additional interaction surface.
    width=.361
    for i in range(23):
        if i in ((1,7,8,17) if s<0 else (0,1,2,12,19)):continue
        a=.215+i*width
        b=a+width-.008
        c=(a+b)*.5
        p.floorpoly('Lime',[(a,s*.549),(b,s*.549),(b,s*.721),(a,s*.721)],
                    .01,.028,c=AZURE if i%6 else OXIDE)
        if i%9==3:continue
        line=[(a+.068,.565),(a+.137,.565),(c+.108,.634),
              (a+.137,.702),(a+.068,.702),(c+.035,.634)]
        p.floorpoly('Gilt' if i%7 in (2,3) else 'StoaCap',[(x,s*y) for x,y in line],
                    .017,.011,c=p.rng.uniform(.606,.867))


def paving(p):
    lanes=[.075,.88,2.091,3.193,4.413,5.173,6.217,7.505,8.629]
    for i,(a,b) in enumerate(zip(lanes,lanes[1:])):
        _flag(p,a,-.553,b,.553,i in (0,2,6))
    for s in (-1,1):
        _border(p,s)
        f=p.sub(y=3.016*s)
        for i,(a,b) in enumerate(zip(lanes,lanes[1:])):
            if i in ((0,4) if s<0 else (0,1,2)):continue
            _flag(f,a,-.545,b,.545,i in (1,3,7))
    # Dislocated blocks of paving survive in the roofed strip on the left.
    for i in range(8):
        a=-1.836+.876*i
        if i in (2,6):continue
        _flag(p,a,-6.551,a+.876,-5.708,i%2==0)
