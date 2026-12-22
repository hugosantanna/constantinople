"""Small trades in First Hill. Original models in metres, +Y to the customer.

The apron of a stall and its wares are separate. The rear of the apron lies
on the oak top. Its front falls over the edge under gravity. The longer
version doubles over a rail, well above the heads of anyone in the lane.
"""
from math import cos, sin, tau, pi

from first_hill_garden_art import leaflet, stem
from frontwork import jug
from mason import dim, shade


# Linen and madder are existing tangent-space woven materials. Vary the
# dye at the vertices instead of importing a new set of maps per household.
BONE = (240, 210, 158)
INDIGO = (24, 62, 115)
WELD = (218, 126, 29)
RUBIA = (141, 26, 18)
WINE = (83, 24, 48)
LAUREL = (28, 90, 67)
OCHRE = (157, 67, 26)
STRIPE = ((INDIGO, BONE, WELD), (RUBIA, BONE, INDIGO), (BONE, WINE, WELD),
          (WELD, INDIGO, BONE), (LAUREL, BONE, OCHRE), (WINE, WELD, BONE))


def textile(f, width, length, dye, rail=False):
    """The origin is the top OUTER edge of a counter or balcony handrail."""
    field, band, yarn = STRIPE[dye]
    phase = f.rng.uniform(0, tau)
    # One taller weave can follow a breeze. A short, heavy counter cloth
    # hangs closer to the timber. Unequal ends break the ruler-straight hems.
    lean = (-.036, .043, -.049, -.024, .031, .022)[dye] if rail else .014
    sag = (.037, .044, .02, .052, .071, .029)[dye] if rail else .018
    count = 8 * max(2, round(width/.24))
    rows = [(-.231 if rail else -.18, -.365 if rail else .006),
            (-.118, .006), (-.036, .005), (-.005, .004), (.007, -.008)]
    if rail:
        rows[0] = (-.154, -.33)
        rows.insert(1, (-.125, -.015))

    def fold(t, y, z):
        # Corrugation develops below the seat. Keep both falls outside
        # the timber even at the troughs, and off the feet of the stand.
        u = min(1., max(0., -z / length))
        wind = .029*sin(t*(17+dye)+phase+1.2*u) + .016*sin(t*37-u*2) + .008*sin(9*t-phase)
        x = (t-.5)*width + u*u*(.016*sin(phase+6*t)+.295*lean)
        y += (.058+wind)*u * (1 if y >= 0 else -1)
        z -= u*u*(sag*sin(t*pi)+.012*sin(12*t+phase)+lean*(2*t-1))
        return x, y, z

    def strip(a, b, colour, v0, v1):
        for j in range(count):
            x, xx = j/count, (j+1)/count
            edge = min(j, count-1-j)
            c = colour(j) if callable(colour) else colour
            if edge in ((1,), (0,2), (), (1,2), (), (0,))[dye]:
                c = band
            if (dye == 2 and edge in (2,4)) or (dye == 5 and edge == 2):
                c = yarn
            pts = [fold(t, *p) for t,p in ((x,a),(xx,a),(xx,b),(x,b))]
            uv = [(t*width/.42, v/.42) for t,v in ((x,v0),(xx,v0),(xx,v1),(x,v1))]
            f.face('Linen', pts, c, uv)

    # Parameterise by length over the pole, including the return behind it.
    v1=.008
    for a,b in reversed(list(zip(rows,rows[1:]))):
        v0=v1-((b[0]-a[0])**2+(b[1]-a[1])**2)**.5
        strip(a, b, field, v0, v1)
        v1=v0
    levels = (.008, .12*length, .16*length, .55*length, .59*length, .64*length,
              .69*length, .74*length, .79*length, .84*length, .88*length, .95*length, length)
    for i,(v,v1) in enumerate(zip(levels, levels[1:])):
        def colour(j):
            # Distinct families of plain weave, checks, stripes and stepped
            # motifs. All colour is on the folds. Nothing floats above them.
            d = abs((j % 8) - 3.5)
            if dye == 0:
                if i in (3,9):
                    return band
                if 4 <= i <= 8:
                    k = d+abs(i-6)
                    return band if k==2.5 else yarn if k<2.5 else field
            elif dye == 1:
                if i in (1,8,10):
                    return band
                if 4<=i<=7 and i==4+int(d):
                    return yarn
            elif dye == 2:
                if i in (9,11):
                    return band
                if i in (7,8) and (j//2)%2:
                    return yarn
            elif dye == 3:
                if i in (1,6,7,11):
                    return band if i!=7 else yarn
            elif dye == 4:
                if i in (1,10):
                    return band
                if i==9 and j%4 in (1,2):
                    return yarn
            else:
                if i in (3,4,8):
                    return yarn if i==3 else band
                if i in (5,6,7) and (j-i)%4 < 2:
                    return yarn
            return field
        strip((.007,-v), (.007,-v1), colour, v, v1)
    if dye in (2,4):
        return
    for j in range(0, count+1, 3 if dye in (3,5) else 2):
        x,y,z = fold(j/count, .007, -length)
        f.rod('Linen', (x,y,z+.002), (x+.008*sin(j),y+.009,z-f.rng.uniform(.031,.057)),
              .0047, n=4, c=band if j%6 else yarn)


def reed_basket(f, radius=.186, h=.144):
    """A splayed basket with an inset mouth, split withies and bound lip."""
    r=radius
    f.lathe('Ware_Straw',0,0,0,[(0,.72*r),(.015,.78*r),(.7*h,.97*r),
             (h,r),(h,.92*r),(.19*h,.68*r),(.13*h,.001)],18,c=.77,warp=.014)
    for i in range(14):
        a=tau*i/14
        f.rod('Basket',(.738*r*cos(a),.738*r*sin(a),.006),
              (r*cos(a+.08),r*sin(a+.08),h),.0056,n=4,c=.88)
    for z,t in ((.016,.78),(.72*h,.971),(h,1.0)):
        f.ring('Basket',0,0,z,t*r,.0095,18,5,c=.96)


def harvest(f, colour, leafy=False):
    reed_basket(f)
    f.round('Linen',0,0,.069,.162,.116,10,c=dim(shade(colour),.42))
    for layer, (n,r,z) in enumerate(((10,.129,.102),(6,.075,.157),(1,0,.207))):
        for j in range(n):
            a = j*tau/n + .7*layer
            q=f.sub(r*cos(a),r*sin(a),z+f.rng.uniform(-.007,.007),a=j*137.)
            d=f.rng.uniform(.038,.046)
            q.round('Linen',0,0,0,d,2.12*d,8,c=dim(shade(colour),f.rng.uniform(.66,1.12)))
            q.rod('Stem',(0,0,d*1.8),(.006,.001,d*2.34),.0035,n=4)
            if leafy and j%2 == 0:
                leaflet(q.sub(0,0,2.05*d),.073,.015,.021,.009,(194,211,108))


def bowl(f, inside, incised=True):
    """Low foot and cream slip. A coloured band is inset inside the lip."""
    f.lathe('Ware_ClayPale',0,0,0,[(0,.054),(.014,.056),(.024,.079),(.051,.11),
            (.095,.139),(.101,.138),(.101,.131),(.054,.102),(.027,.069),(.024,0)],18,c=.94)
    f.lathe('Glaze',0,0,0,[(.101,.130),(.055,.1),(.028,.068),(.025,0)],
            18,c=inside,caps=False)
    if incised:
        for z,r in ((.083,.117),(.09,.1215)):
            f.ring('CreamSlip',0,0,z,r,.0025,18,4,c=.8)
        for j in range(8):
            a = tau*j/8
            f.rod('CreamSlip',(.018*cos(a),.018*sin(a),.026),
                  (.067*cos(a+.46),.067*sin(a+.46),.029),.0028,n=4,c=.85)


def coil(f, r=.167, turns=4, material='Rope'):
    """Single continuous lay. Leave a little slack where the end returns."""
    n=turns*18
    def hitch(j):
        a=j*tau/18
        t=r-(.044 if j>n-3 else 0.)
        return (t*cos(a),t*sin(a),.015+.031*j/18)
    for j in range(n):
        f.rod(material,hitch(j),hitch(j+1),.0163,n=5,c=.81+.085*cos(j*.7))
    for j in range(3):
        g=f.sub(a=120*j+66)
        for u in (-.006,.006):
            for x in (r-.022,r+.019):
                g.rod('Flax',(x,u,.004),(x,u,.031*(turns+1)),.005,n=5)
            g.rod('Flax',(r-.022,u,.031*(turns+1)),(r+.019,u,.031*(turns+1)),.005,n=5)


def bolt(f, colour, length=.448):
    """Wound cloth on a wooden core, with twill bands and exposed ends."""
    f.rod('Cedar',(0,-.5*length-.012,.075),(0,.5*length+.012,.075),.021,n=9)
    f.rod('Linen',(0,-.5*length,.075),(0,.5*length,.075),.074,n=14,c=colour)
    for s in (-1,1):
        y = s*length*.5
        for dy, r in ((.002,.062),(.003,.046),(.004,.029)):
            f.rod('Linen',(0,y,.075),(0,y+s*dy,.075),r,n=14,
                  c=dim(shade(colour),.67 if r==.046 else .94))
        for t,depth in ((.031,.012),(.058,.006)):
            f.rod('Linen',(0,y-s*t,.075),(0,y-s*(t+depth),.075),.0755,n=14,c=BONE)


def grain(f):
    f.lathe('Sackcloth',0,0,0,[(0,.117),(.034,.143),(.17,.158),(.26,.127),
            (.283,.138),(.297,.151),(.308,.141),(.289,.121),(.248,.115)],14,warp=.055,c=.92)
    f.ring('Basket',0,0,.257,.131,.009,14,5)
    f.round('Grain',0,0,.251,.122,.072,12)
    for j in range(15):
        r = .105*(j/15)**.5
        f.round('Wheaten',r*cos(j*2.4),r*sin(j*2.4),.277-.012*(j/15),.012,.018,5,c=.82)


def posy(f, colour, n=9):
    """Rose and anemone-like heads. Loose tufts, not planes facing the camera."""
    for i in range(n):
        t=f.sub(a=137.5*i)
        h=t.rng.uniform(.22,.46)
        d=t.rng.uniform(.042,.182)
        line=[(0,0,0),(.44*d,.017,h*.46),(d,0,h)]
        stem(t,line,.005,'VineGreen',.72)
        for s in (-1,1):
            leaflet(t.sub(*line[1],a=64*s),.123,.057,.041,.034,(127,184,74))
        if i%4==3:
            continue
        for j in range(6):
            p=t.sub(d,0,h,a=j*60)
            p.face('Linen',[(0,0,0),(.039,-.021,.016),(.051,0,.034),(.039,.021,.021)],
                   [dim(shade(colour),.49),shade(colour),shade(colour),shade(colour)])
        t.round('Wheaten',d,0,h+.01,.014,.017,n=5)


def flower_crock(f, colour):
    f.lathe('Pottery',0,0,0,[(0,.09),(.026,.109),(.131,.149),(.187,.135),
            (.21,.139),(.215,.123),(.166,.116),(.135,.003)],16,c=.9,warp=.011)
    f.ring('CreamSlip',0,0,.189,.135,.006,16,5)
    f.drum('ClayLoam',0,0,.163,.119,.028,n=14,c=.4)
    posy(f.sub(z=.179),colour)


def skeins(f, colours):
    """A group of loose coloured hanks hung over a rod in a local XZ plane."""
    for i,colour in enumerate(colours):
        q=f.sub((i-(len(colours)-1)/2)*.184,0,0)
        h=q.rng.uniform(.35,.535)
        for j in range(4):
            def path(t):
                a=tau*t/20
                return (.051*cos(a)+.012*sin(j*1.5+4*a),
                        .048*sin(a)+.014*cos(j*1.5+3*a),-.5*h*(1-cos(a))+.025)
            for k in range(20):
                q.rod('Linen',path(k),path(k+1),.014,n=5,c=dim(shade(colour),.71+j*.086))
        q.rod('Flax',(-.06,0,-.095),(.06,0,-.095),.021,n=6)
