"""First Hill overlay only. Grass, fruit and shade under the Hippodrome.

Keep a way through the belt against the wall and openings to the workshops.
Trees are composed in small, deliberately uneven stands. All clearances
include the crowns, not just the feet. No replacement ground is emitted.
"""
from math import cos, hypot, sin, sqrt, tau
from random import Random
from collections import Counter
from shapely.geometry import Point, Polygon, box, LineString
from shapely.affinity import rotate, translate
from shapely.ops import unary_union
import stonework as sw
from mason import Frame, circle
from east_grove_site import ground
from east_grove_botany import CYPRESS, FIG, _spray
from east_grove_canopy import CROWN
from east_grove_trails import pathbed
from east_westwood_plants import OLIVE, MEADOW, BRUSH, botanical_models, rooted
from east_westwood_vines import PLOTS, PITCH, EDGE, PICKING, build_rows

CAMERAS={
    'WestwoodGrapes':((-47.1,566.996,-8.948),(-64.66,573.17,-8.152),65),
    'WestwoodArbour':((-71.68,576.64,-8.139),(-61.2,571.8,-8.178),70),
    'WestwoodSorting':((-53.669,565.051,-8.41),(-56.018,566.556,-9.012),65),
    'WestwoodYoke':((-108.743,648.615,-10.89),(-108.447,646.288,-11.511),67),
    'WestwoodStands':((-116.5,666.7,-13.031),(-124.,640.17,-6.544),73)
}

# All dimensions follow the district mesh rather than a rectangular plot.
# X at the eastern faces of the arches and retaining masonry, plus a small
# allowance for the curvature between sections. Leave the street at Y676.
WALL=((-124.84,440.),(-127.34,628.),(-127.37,632.),(-127.68,636.),
      (-128.12,640.),(-128.89,644.),(-129.96,648.),(-131.30,652.),
      (-133.05,656.),(-135.13,660.),(-137.62,664.),(-140.53,668.),
      (-143.96,672.),(-148.34,676.))
SITE=Polygon((*WALL,(-25.16,676.),(-25.16,509.7),(-98.8,509.7),(-98.8,440.)))

# Hands off all workshops, including the outside rails of the five ways
# between them, the descending service stair and the approach to Marmara.
SHOPS=((-114.,484.,-92.,556.),(-76.,522.,-36.,550.),(-100.,600.,-48.,625.))
ROADS=(
    ((-89.482,449.445),(-97.,453.),(-101.4,462.),(-101.,471.),(-98.5,478.),(-98.5,484.)),
    ((-92.,541.),(-76.,541.)),
    ((-96.6,556.),(-96.6,600.)),
    ((-43.,550.),(-43.,561.),(-40.,572.),(-40.,581.),(-44.,592.),(-44.,617.),(-48.,617.)),
    ((-73.5,625.),(-73.5,638.),(-79.,652.),(-81.5,666.),(-79.,679.),(-78.,692.15))
)
KEEP=unary_union([box(*r).buffer(1.05) for r in SHOPS]+
                 [LineString(road).buffer(3.15) for road in ROADS])
# These are walking lines on natural soil, with no new corridor or ground
# material. Preserve views through gaps and room to turn around a tree.
SHADE_WALK=LineString(((-109.6,440.),(-109.3,469.),(-117.5,482.),(-117.4,552.),
                       (-114.4,569.),(-112.2,593.),(-113.4,617.),(-117.7,637.),
                       (-121.2,653.),(-118.9,668.),(-116.5,676.)))


def _plot(x,y,yaw,n):
    r=PITCH*n*.5
    return translate(rotate(box(-r-2.38,-EDGE-2.09,r+2.38,EDGE+2.09),
                            yaw,origin=(0.,0.)),x,y)


CLEAR=SITE.difference(unary_union([KEEP,LineString(PICKING).buffer(1.523),
                                   *(_plot(*row) for row in PLOTS)]))


def room(x,y):
    """Conservative distance to buildings, streets, vines and the stands."""
    pt=Point(x,y)
    return pt.distance(EDGE_LINES) if CLEAR.contains(pt) else 0.


EDGE_LINES=CLEAR.boundary

# Name, crown radius, foot collider radius and visibility in metres.
TREES={
    'shade':(CROWN,6.01,.386,465.),
    'spire':(CYPRESS,1.4,.188,465.),
    'high':('GroveCypressHigh',2.04,.296,342.),
    'lean':('GroveCypressLean',1.95,.236,328.),
    'fig':(FIG+'1',3.42,.239,216.),
    'young':(FIG+'0',3.16,.213,193.),
    'olive':(OLIVE,2.793,.317,246.)
}

# Upper lip and the sun-warmed length along the workshop backs.
UPPER=(
    ('shade',-117.2,451.7,1.087),('spire',-122.7,446.1,1.143),
    ('spire',-119.8,445.4,.844),('olive',-114.8,459.2,1.187),
    ('young',-121.4,468.1,1.013),('shade',-116.3,474.2,.977),
    ('spire',-122.4,475.7,1.398),('spire',-121.3,480.1,.928),
    ('olive',-106.3,478.1,1.011),('spire',-110.1,481.1,1.106),
    ('fig',-121.4,487.4,.948),('spire',-123.2,501.2,1.041),
    ('lean',-122.3,505.6,1.183),('spire',-121.9,509.1,.947),
    ('olive',-122.1,516.3,.976),('young',-121.1,529.1,1.159),
    ('spire',-123.4,536.7,.897),('spire',-121.6,540.9,1.364),
    ('shade',-120.89,549.9,.836),('olive',-122.6,557.7,.968)
)

# A denser cluster against the blank underside of the seating, with two
# open recesses before the curve of the Sphendone.
WALL_FOOT=(
    ('shade',-119.72,565.3,1.063),('fig',-108.9,565.6,1.062),
    ('spire',-124.01,569.1,.924),('spire',-122.3,573.7,1.361),
    ('olive',-110.2,578.1,1.121),('spire',-105.6,581.7,.938),
    ('shade',-119.1,585.7,1.182),('spire',-124.12,588.6,1.531),
    ('olive',-122.2,593.9,1.174),('high',-124.3,598.4,1.012),
    ('spire',-122.8,601.4,1.281),('shade',-117.7,603.8,1.162),
    ('olive',-123.9,608.3,.97),('fig',-118.1,612.6,1.137),
    ('lean',-123.7,614.8,1.166),('spire',-121.8,617.83,1.027),
    ('shade',-119.93,624.2,1.143),('spire',-124.21,628.8,1.542),
    ('olive',-123.63,633.76,1.167),('young',-123.41,642.17,.936),
    ('shade',-124.51,653.93,.987),('spire',-130.87,658.57,.924),
    ('spire',-129.66,661.82,1.351),('fig',-135.47,667.21,.911),
    ('olive',-126.34,670.22,1.014),('spire',-138.36,672.33,1.089),
    ('young',-106.83,593.14,1.064),('spire',-105.23,599.41,.831),
    ('olive',-107.24,612.03,.963),('spire',-106.70,620.47,1.127),
    ('fig',-108.13,625.66,1.017),('spire',-103.9,629.34,.917)
)

# Intermediate shelves. Keep windows through the trees to the lower row.
BANKS=(
    ('spire',-86.57,512.68,1.21),('young',-81.2,515.38,1.097),
    ('shade',-66.44,515.37,.887),('fig',-57.47,514.54,1.028),
    ('spire',-53.76,515.81,.804),('spire',-52.16,512.72,1.151),
    ('olive',-41.31,515.57,1.169),('young',-87.12,524.61,1.034),
    ('spire',-83.74,528.91,1.267),('spire',-85.29,532.71,.911),
    ('fig',-81.67,551.74,1.044),('spire',-87.81,557.93,1.169),
    ('olive',-88.94,562.71,1.113),('shade',-79.87,568.69,1.172),
    ('fig',-67.35,557.18,1.01),('young',-58.27,559.15,.911),
    ('spire',-53.04,555.14,1.143),('spire',-51.79,558.33,.921),
    ('fig',-48.53,575.88,1.02),('spire',-47.96,580.17,1.121),
    ('olive',-87.08,581.62,1.148),('spire',-89.88,585.72,1.272),
    ('young',-81.26,591.14,1.129),('spire',-74.02,586.63,.892),
    ('olive',-67.33,588.04,.971),('shade',-59.47,590.84,1.163),
    ('spire',-51.75,594.08,1.014)
)

# Green beside the service stair and the sheltered pockets above Marmara.
# Deliberate breaks in the east edge expose the roofline from the steps.
LOWER=(
    ('spire',-31.34,515.47,1.085),('spire',-29.37,518.45,.767),
    ('olive',-30.65,527.3,1.029),('young',-29.65,542.74,.972),
    ('spire',-31.63,549.57,1.263),('spire',-29.07,552.28,.947),
    ('fig',-31.19,559.37,1.114),('spire',-29.13,574.63,1.137),
    ('olive',-32.46,578.19,.902),('shade',-32.24,590.14,.978),
    ('young',-34.17,603.38,1.127),('spire',-31.68,607.68,1.262),
    ('shade',-32.12,625.91,1.049),('lean',-36.53,633.61,1.126),
    ('spire',-37.44,637.14,.832),('olive',-31.82,645.84,.937),
    ('fig',-35.17,657.16,1.132),('spire',-30.19,661.29,1.217),
    ('spire',-32.46,663.91,1.013),('shade',-40.24,668.38,1.127),
    ('olive',-50.41,667.78,1.113),('young',-56.29,670.29,.868),
    ('spire',-61.64,664.43,1.416),('spire',-64.83,663.65,.891),
    ('olive',-71.72,670.17,1.053),('fig',-68.19,650.56,1.119),
    ('spire',-66.31,641.66,1.136),('young',-63.69,631.48,.936),
    ('shade',-54.43,634.77,1.099),('olive',-45.04,635.53,.977),
    ('spire',-82.33,632.66,.989),('fig',-90.49,632.45,1.079),
    ('olive',-93.16,642.72,1.083),('spire',-89.72,647.03,1.338),
    ('shade',-92.03,657.13,1.118),('young',-88.16,667.93,1.14),
    ('spire',-98.81,663.64,.964),('spire',-100.13,666.56,1.136),
    ('fig',-104.52,656.52,.988),('olive',-113.83,660.39,1.021),
    ('young',-108.86,670.83,1.072)
)
STANDS=UPPER+WALL_FOOT+BANKS+LOWER

# A few wider drifts of grasses and thorn at elbows, behind the trades and
# around the loose ends of the rows. The shape follows the slope rather
# than a regular band of alternating props.
DRIFTS=(
    (-118.1,456.,4.,9.),(-108.7,470.,4.,8.),(-123.7,497.,2.,7.),
    (-123.,543.,2.,8.),(-118.2,572.,5.,8.),(-123.,583.,3.,10.),
    (-123.1,595.,3.,8.),(-123.6,610.,2.,12.),(-123.4,624.,4.,9.),
    (-127.7,653.,5.,7.),(-132.,663.,5.,9.),(-109.7,619.,4.,12.),
    (-106.4,574.1,6.,9.),(-85.6,521.,6.,9.),(-44.8,515.5,8.,5.),
    (-87.,561.,6.,9.),(-75.2,561.3,6.,5.),(-51.2,570.4,4.,8.),
    (-90.4,577.,5.,10.),(-68.8,585.7,9.,5.),(-54.1,593.,6.,4.),
    (-29.65,545.4,3.,12.),(-30.7,581.,4.,11.),(-33.22,605.,5.,8.),
    (-29.7,617.,4.,6.),(-38.72,642.1,7.,7.),(-30.8,657.,4.,9.),
    (-38.1,669.,8.,6.),(-53.4,665.6,8.,5.),(-67.1,662.,6.,10.),
    (-65.6,641.5,5.,7.),(-51.2,633.2,9.,6.),(-89.5,637.8,6.,10.),
    (-89.4,658.4,5.,11.),(-105.2,667.3,9.,5.),(-114.6,656.5,6.,8.)
)


def _trees(p,q):
    rng=Random(60315)
    for kind,x,y,k in STANDS:
        key,radius,r,limit=TREES[kind]
        assert room(x,y)>radius*k and SHADE_WALK.distance(Point(x,y))>1.8,(kind,x,y)
        # Seat the broad buttress roots down the slope. Keep the thin
        # cypress trunk in the original soil even across a sharp grade.
        z=ground(x,y)
        grade=max(z-ground(x+dx*k,y+dy*k) for dx,dy in
                  ((1.,0.),(-1.,0.),(0.,1.),(0.,-1.)))
        sink=.061*k if kind in ('spire','lean','high') else max(.045*k,grade-.041*k)
        p.instance(key,x,y,z-sink,rng.uniform(0.,360.),k,limit=limit)
        q.drum('Collision',x,y,z-.32,r*k,2.83*k+.32,n=9,top=.781*r*k)


def _groundcover(p,anchors):
    rng=Random(624193)
    patches=[]
    def plant(x,y,k,kind):
        pt=Point(x,y)
        space=room(x,y)
        if kind==BRUSH:
            if SHADE_WALK.distance(pt)<(1.35+2.299*k):return
            k=min(k,space/2.299)
            if k<.63:return
        else:
            if SHADE_WALK.distance(pt)<1.23+2.252*k:return
            k=min(k,space/2.252)
            if k<.501:return
        if any((x-u)**2+(y-v)**2<(.821*(k+w))**2 for u,v,w in patches):return
        rooted(p,x,y,kind,k,rng,anchors)
        patches.append((x,y,k))
    def accent(x,y):
        key=rng.choice(('GroveRush','GroveFern','GroveGrass','GroveRush','GroveFern',
                        'ReedTuft1','ReedTuft3'))
        k=rng.uniform(.896,1.719)
        if room(x,y)<1.038*k or SHADE_WALK.distance(Point(x,y))<1.21+1.038*k:return
        p.instance(key,x,y,ground(x,y)-.043,rng.uniform(0.,360.),k,limit=54.)
    for j,(_,x,y,k) in enumerate(STANDS):
        a=j*2.39987
        plant(x+.683*cos(a),y+.671*sin(a),rng.uniform(.671,1.386),BRUSH if j%3 else MEADOW)
        for i in range(3):
            d=a+2.04*i
            t=rng.uniform(1.289,3.191)*k
            plant(x+t*cos(d),y+t*sin(d),rng.uniform(.712,1.352),MEADOW)
        if j%2:accent(x+.983*sin(a),y+.767*cos(a))
    for j,(x,y,w,h) in enumerate(DRIFTS):
        for i in range(13):
            phi=j*1.237+i*2.3998
            d=sqrt(i/13.)
            u=x+w*cos(phi)*d
            v=y+h*sin(phi)*d
            if i in (3,6,9):accent(u,v)
            else:plant(u,v,rng.uniform(.86,1.529),BRUSH if i in (0,1,4,7) else MEADOW)
    return patches


def _floor(patches):
    """Leaf litter, broken edges and fine grass between the bigger tussocks.

    Keep these low meshes local so the north verge need not render when
    walking through the lower street. Reuse the neighbouring grove soil.
    """
    for j in range(4):
        y0=440.+59.*j
        ctr=(-87.,y0+29.5,ground(-87.,y0+29.5))
        t=Frame(sw.Piece('FH_WestwoodSoil'+str(j),cast=False,df=False),*(-c for c in ctr))
        f=Frame(sw.Piece('FH_WestwoodVerge'+str(j),cast=False,df=False,nanite=False),
                *(-c for c in ctr))
        for i,(_,x,y,k) in enumerate(STANDS):
            if not y0<=y<y0+59.:continue
            near=min(hypot(x-u,y-v) for _,u,v,_ in STANDS if (u,v)!=(x,y))
            radius=.784*min(room(x,y),.496*near,2.867*k)
            pathbed(t,x,y,radius,.874*radius,265+i)
        rng=f.rng
        for x,y,k in patches:
            if not y0<=y<y0+59.:continue
            # Short, irregular seams of rye-coloured stems and cool grass.
            # Carry the skirts away from the centre in separate tufts.
            phi=rng.uniform(0.,tau)
            for i in range(8):
                a=phi+i*.517
                u=x+cos(a)*rng.uniform(1.313,2.928)*k
                v=y+sin(a)*rng.uniform(1.089,2.693)*k
                if room(u,v)<.611 or SHADE_WALK.distance(Point(u,v))<1.65:continue
                h=rng.uniform(.161,.419)
                base=(u,v,ground(u,v)-.067)
                tip=circle(u,v,.44*h,a,base[2]+h)
                width=rng.uniform(.396,.789)
                tint=(174,203,126) if i%3 else (206,196,152)
                _spray(f,'GroveHerbage',base,tip,a+1.571,width,2,tint,13)
                if i%2:
                    _spray(f,'GroveHerbage',base,tip,a+.293,width*.79,3,tint,15)
        t.mesh.save(at=ctr,limit=237.)
        f.mesh.save(at=ctr,limit=102.)


def build(world):
    """Call after east_grove.build. Reuse its stock and St George's grapevines."""
    first=len(sw.chunks)
    anchors=botanical_models()
    p=Frame(None)
    q=Frame(sw.Piece('FH_WestwoodStems','Proxy'))
    _trees(p,q)
    q.mesh.save()
    _floor(_groundcover(p,anchors))
    build_rows()
    counts=Counter(row[0] for row in sw.chunks[first:])
    return dict(trees=len(STANDS),rows=2*len(PLOTS),shoots=4*sum(r[-1] for r in PLOTS),
                grass=sum(v for k,v in counts.items() if k.startswith(MEADOW)),
                thorn=sum(v for k,v in counts.items() if k.startswith(BRUSH)),
                placements=sum(counts.values()))
