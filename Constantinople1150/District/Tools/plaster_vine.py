"""Carved stucco vine and egg moulding on a blue ground.

The guide curves describe a panel in local XZ from (0,0) to (1,1).
Relief faces +Y. Foliage is attached to the same backing as the berries.
"""
from math import cos,sin,pi,hypot
from functools import lru_cache
from mason import mix

@lru_cache(maxsize=256)
def ribbon(a,b,c,d,start,end,lobes,steps):
    """Cubic spine with an asymmetric serrated blade on either bank."""
    strip=[]
    for j in range(steps+1):
        t=j/steps
        u=1.-t
        x,z=(u**3*v+3.*t*u*u*w+3.*t*t*u*y+t**3*h for v,w,y,h in zip(a,b,c,d))
        dx,dz=(u*u*(w-v)+2.*u*t*(y-w)+t*t*(h-y) for v,w,y,h in zip(a,b,c,d))
        size=hypot(dx,dz)
        assert size>1.e-6
        r=mix(start,end,t)
        if lobes:
            r*=.175+.825*max(0.,sin(t*pi))**.64
        row=[]
        for s in (-1.,-.63,-.24,0.,.27,.62,1.):
            # Notches belong at the edge. Let the spine run unbroken.
            wav=.5+.5*cos(t*2.*pi*lobes+(.32 if s>0 else -.32))
            e=1.-(.37*wav**2*abs(s)**1.63 if lobes else 0.)
            q=s*r*e/size
            height=(1.-abs(s)**.77)*(.83+.17*wav)
            if abs(s)>.4:height+=.21*(1.-abs(s))
            row.append((x-q*dz,z+q*dx,height))
        strip.append(row)
    return strip

def relief(p,left,bottom,w,h,grapes=False):
    def leaf(a,b,c,d,start=.041,end=.083,lobes=0,depth=.036):
        strips=ribbon(a,b,c,d,start,end,lobes,max(8,lobes*5))
        last=None
        for j,strip in enumerate(strips):
            volume=min(1.,j*.7,(len(strips)-1-j)*.7)
            points=[(left+x*w,-.002+depth*t*volume,bottom+z*h) for x,z,t in strip]
            if last is not None:
                for i in range(len(points)-1):
                    p.face('Chalk',[last[i],last[i+1],points[i+1],points[i]],
                           c=(.69,.86,.97,.89,.78,.72)[i])
            last=points
    def berry(x,z,r=.017):
        # Back of the cluster and each bead are seated in the plaster.
        p.lathe('Chalk',left+x*w,r*.72,bottom+z*h,
                [(-r,0.),(-r*.71,.69*r),(0.,r),(.71*r,.69*r),(r,0.)],
                n=9,c=.93,caps=False)

    leaf((.016,.49),(.163,.574),(.197,.965),(.545,.891),.052,.086,5)
    leaf((.389,.891),(.745,.986),(.902,.739),(.985,.462),.095,.113,5)
    leaf((.979,.50),(.826,.382),(.811,.045),(.461,.11),.052,.084,5)
    leaf((.605,.111),(.255,.014),(.09,.261),(.019,.539),.093,.118,5)
    leaf((.056,.431),(.011,.706),(.103,.923),(.213,.946),.012,.014,depth=.014)
    leaf((.091,.795),(.075,.852),(.015,.861),(.034,.945),.042,.029,1,.024)
    leaf((.139,.890),(.155,.923),(.17,.944),(.245,.951),.039,.053,1,.024)
    leaf((.914,.533),(.992,.286),(.919,.116),(.805,.058),.014,.014,depth=.016)
    leaf((.864,.109),(.835,.079),(.816,.062),(.743,.053),.041,.054,1,.025)
    leaf((.922,.210),(.928,.159),(.99,.145),(.963,.056),.032,.039,1,.026)
    leaf((.151,.31),(.174,.648),(.345,.737),(.524,.749),.039,.066,4,.027)
    leaf((.872,.658),(.83,.405),(.721,.25),(.471,.245),.041,.069,4,.025)
    leaf((.38,.731),(.504,.785),(.637,.741),(.732,.647),.036,.05,2,.027)
    if grapes:
        leaf((.556,.72),(.513,.687),(.488,.651),(.51,.593),.016,.017,depth=.021)
        for row,n in enumerate((3,4,3,2,1)):
            for i in range(n):
                berry(.51+.079*(i-(n-1)*.5)+.011*sin(row*2.),
                      .618-.071*row+.007*cos(i*2.),.0183)
    else:
        leaf((.557,.748),(.655,.684),(.604,.542),(.511,.519),.028,.032,depth=.019)
        leaf((.552,.591),(.434,.599),(.370,.47),(.491,.342),.107,.082,2,.043)
        leaf((.518,.584),(.626,.594),(.657,.472),(.492,.341),.109,.092,2,.041)
        leaf((.534,.589),(.50,.526),(.453,.442),(.497,.326),.066,.07,1,.044)

def ovolo(p,width,z):
    n=round(width/.058)
    for j in range(n):
        x=width*((j+.5)/n-.5)
        p.lathe('Chalk',x,.039,z,[(-.021,0.),(-.013,.012),(.003,.017),(.017,.013),(.021,0.)],
                n=9,c=.96,caps=False)
        for sign in (-1.,1.):
            p.rod('Chalk',(x+sign*.024,.039,z+.021),(x+sign*.013,.046,z-.021),
                  .0045,c=.79,n=5)
