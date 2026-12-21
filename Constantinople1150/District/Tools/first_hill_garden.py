"""First Hill garden threshold kit. See Docs/FirstHillGardens.md.

Coordinates are in the same local metres and yaw as mason.Frame. The
campaign creates the kit after the monastery's vine material is registered.
"""
from collections import Counter

import stonework as sw
from first_hill_garden_art import PREFIX, POTS, VINES, mesh
from mason import Frame


def _body(kind):
    key=PREFIX+kind+'Body'
    if key not in sw.mesh_records:
        q=Frame(sw.Piece(key,'Proxy'))
        if kind=='grape':
            q.box('Collision',0.,.21,-.025,.708,.396,.306)
        else:
            r,h={'rose':(.273,.437),'iris':(.245,.37),'herbs':(.238,.308)}[kind]
            q.drum('Collision',0.,0.,-.015,r*.66,h+.015,10,top=r)
        q.mesh.save(False)
    return key


def pot(p,x,y,z,kind='rose',yaw=0.,scale=1.,body=True):
    """Set the foot on grade. Leave a 0.5 m radius and 1.3 m overhead at scale 1."""
    if kind not in POTS or scale<=0.:
        raise ValueError((kind,scale))
    p.instance(mesh(kind),x,y,z,yaw,scale,limit=43.)
    if body:
        p.instance(_body(kind),x,y,z,yaw,scale)


def vine(p,x,y,z,yaw=0.,scale=1.,kind='grape',body=True):
    """Put the root on grade against a wall facing +Y. Keep ±1.18 m free."""
    if kind not in VINES or scale<=0.:
        raise ValueError((kind,scale))
    p.instance(mesh(kind),x,y,z,yaw,scale,limit=69.)
    if body and kind=='grape':
        p.instance(_body(kind),x,y,z,yaw,scale)


def overgrown(p,x,y,z,yaw=0.,scale=1.,variant=0):
    """Place a curtain of ivy on the outer top lip of a wall facing +Y."""
    from first_hill_garden_ivy import mass
    if scale<=0.:
        raise ValueError(scale)
    p.instance(mass(variant),x,y,z,yaw,scale,limit=89.)


def cloister():
    # Follow the surviving eave above the open arcade and spill over the
    # shuttered store where the roof has gone. Keep the middle door legible.
    from monastery_site import ORIGIN
    p=ORIGIN
    for x,y,z,yaw,k,choice in (
        (-11.9,29.49,4.705,180.,.552,1),
        (-8.98,29.49,4.705,180.,.661,0),
        (-1.008,29.49,4.705,180.,.642,2),
        (2.433,29.49,4.705,180.,.577,1),
        (5.186,34.381,4.879,180.,.998,0),
        (8.331,34.493,4.68,180.,.616,2),
        (-3.346,34.48,4.643,180.,.755,1),
        (13.574,39.591,4.73,-90.,.634,2),
        (8.394,44.14,4.729,0.,.733,1),
        (-9.48,44.236,4.896,0.,.638,0),
        (-36.092,58.664,5.439,0.,.471,0),
        (-31.933,58.664,5.439,0.,.478,2),
    ):
        overgrown(p,x,y,z,yaw,k,choice)
    vine(p,4.01,34.548,-.022,180.,.794,'ivy')
    vine(p,-4.989,34.548,-.022,180.,.841,'ivy')
    vine(p,13.551,39.27,-.022,-90.,.82,'ivy')


def vines_lane():
    from monastery_site import ORIGIN
    from mangana_home import site
    home=site()
    # The two walls face different ways. The vine is on the blank end of
    # the bakery, away from the loft window and the sign over the shop.
    vine(home,-4.779,.328,-.024,90.,.946)
    pot(home,-3.984,3.724,-.024,'rose',17.,1.026)
    pot(home,-4.306,4.219,-.024,'herbs',-11.,.654)
    pot(home,4.138,3.726,-.024,'iris',-7.,.937)
    p=ORIGIN
    for x,y,yaw,k,kind in (
        (-96.014,110.332,0.,.816,'ivy'),
        (-108.933,89.458,180.,.863,'grape'),
        (-108.781,74.046,0.,.899,'ivy'),
        (-55.963,56.546,0.,.944,'grape'),
        (-49.904,56.552,0.,.869,'ivy'),
        (-43.586,52.631,-90.,.856,'grape'),
        (-76.573,27.623,180.,.872,'ivy'),
    ):
        vine(p,x,y,-.025,yaw,k,kind)
    for x,y,k,kind,yaw in (
        (-96.986,104.41,.81,'herbs',84.),
        (-106.994,92.779,.877,'iris',-78.),
        (-106.322,92.443,.666,'herbs',-109.),
        (-97.627,92.33,.813,'rose',78.),
        (-96.687,83.28,.891,'herbs',106.),
        (-96.784,71.481,.776,'herbs',81.),
        (-74.11,47.704,.824,'herbs',15.),
        (-71.816,27.19,.882,'iris',169.),
        (-53.365,56.938,.961,'rose',-19.),
        (-120.883,108.904,.877,'iris',19.),
    ):
        pot(p,x,y,-.025,kind,yaw,k)
    pot(p,-95.599,123.201,.019,'herbs',97.,.817)
    pot(p,-98.722,124.147,.019,'iris',170.,.867)


def harbour_wall():
    from shore_plan import GATE,HIGH,YAW
    p=Frame(None,*GATE,HIGH,YAW)
    # Wind-exposed face and sheltered returns of the existing sea wall.
    # Clear both gate leaves, the cross tablet, towers and the working pier.
    for x,y,z,yaw,k,choice in (
        (-17.27,1.38,7.717,0.,.852,1),
        (-7.644,1.38,7.717,0.,1.162,2),
        (10.17,1.381,7.717,0.,1.075,0),
        (14.312,1.38,7.717,0.,.871,2),
        (22.164,1.38,7.717,0.,.817,0),
        (-22.60,-1.381,7.771,180.,.776,2),
        (-10.03,-1.381,7.771,180.,.925,1),
        (10.436,-1.381,7.771,180.,1.014,0),
        (23.853,-1.381,7.771,180.,.849,2),
    ):
        overgrown(p,x,y,z,yaw,k,choice)


def market_lanes():
    """A damp return beside the dyers, sunlit pots on the commercial street."""
    from street import streetFrame
    p=streetFrame(None)
    for x,y,z,a,k,v in (
        (-113.701,21.856,3.164,-90.,.51,1),
        (-113.701,29.292,3.164,-90.,.713,2),
        (-99.607,27.349,3.192,90.,.693,1),
        (-99.607,34.092,3.192,90.,.602,2),
        (-63.186,-25.983,2.921,-90.,.593,2),
        (-63.186,-34.492,2.921,-90.,.67,0),
        (-43.756,-27.495,2.735,90.,.564,0),
    ):
        overgrown(p,x,y,z,a,k,v)
    for x,y,z,a,k,kind in (
        (-99.455,27.301,-.029,90.,.779,'ivy'),
        (-110.071,20.286,-.029,0.,.764,'ivy'),
        (-113.74,22.769,-.029,-90.,.83,'grape'),
        (-99.074,43.823,-.057,90.,.756,'grape'),
        (-63.237,-27.325,-.059,-90.,.699,'ivy'),
        (-63.234,-36.718,-.059,-90.,.712,'ivy'),
        (-62.043,28.364,-.03,-90.,.791,'ivy'),
    ):
        vine(p,x,y,z,a,k,kind)
    for x,y,z,k,kind,a in (
        (-45.559,-9.51,.111,.711,'herbs',87.),
        (-23.058,8.809,.001,.808,'rose',158.),
        (-62.955,10.175,.061,.741,'iris',14.),
        (-98.183,11.706,.005,.92,'rose',171.),
        (-102.988,11.728,.005,.674,'herbs',194.),
        (-96.977,15.864,-.048,.841,'iris',-78.),
        (-94.504,24.674,-.048,.849,'herbs',171.),
        (-98.471,25.135,-.032,.829,'rose',-102.),
        (-76.602,24.98,-.057,.857,'iris',178.),
        (-67.346,24.828,-.057,.766,'herbs',187.),
        (-62.893,-22.85,-.023,.844,'rose',-92.),
    ):
        pot(p,x,y,z,kind,a,k)


def orchard():
    """Broken curtains of ivy follow the capped brick garden walls."""
    from headland_plan import LEVEL
    p=Frame(None,z=LEVEL)
    for x,y,z,a,k,v in (
        (88.774,-113.561,3.024,90.,.682,0),
        (88.774,-121.054,3.024,90.,.602,1),
        (88.774,-124.402,3.024,90.,.711,2),
        (75.148,-111.815,3.704,180.,.783,1),
        (71.334,-111.815,3.704,180.,.663,2),
        (64.082,-111.815,3.704,180.,.72,0),
        (99.548,-132.534,2.454,90.,.577,2),
        (99.548,-149.437,2.454,90.,.543,0),
        (99.548,-213.586,2.572,90.,.581,0),
        (99.548,-216.293,2.572,90.,.546,2),
    ):
        overgrown(p,x,y,z,a,k,v)


def houses():
    # Individual thresholds in the city coordinate frame. These streets
    # descend steeply and have separate plinth heights at each house.
    p=Frame(None)
    for x,y,z,a,k,kind in (
        # Lower quay
        (408.712,-400.032,-31.005,-69.83,0.793,'herbs'),
        (402.885,-396.770,-31.015,-15.05,0.712,'iris'),
        (378.409,-388.585,-29.041,-38.05,0.890,'grape'),
        (373.822,-364.041,-27.719,-128.05,0.820,'ivy'),
        # Upper quay
        (333.717,-372.110,-23.785,73.14,0.720,'ivy'),
        (370.289,-375.712,-27.259,18.00,0.714,'rose'),
        # Fig Court
        (234.867,-398.908,-15.572,-67.70,0.790,'grape'),
        (249.370,-385.086,-16.508,105.00,0.880,'herbs'),
        # Porters
        (410.399,-313.278,-30.778,-112.88,0.805,'ivy'),
        (410.314,-300.839,-30.758,-144.89,0.776,'iris'),
        (405.957,-293.269,-30.619,29.11,0.852,'herbs'),
        (411.132,-247.264,-30.558,88.31,0.845,'grape'),
        (412.751,-240.018,-30.535,-127.43,0.856,'rose'),
        (385.542,-191.406,-27.361,95.57,.871,'rose'),
        (376.785,-195.495,-26.708,-65.2,.725,'herbs'),
        # Dyers
        (339.979,-155.273,-23.133,91.77,.79,'iris'),
        (354.518,-120.483,-24.672,17.21,.836,'herbs'),
        (337.003,-81.386,-23.552,-91.25,.862,'rose'),
        (345.316,-72.448,-24.444,114.95,.831,'iris'),
        (334.88,-66.474,-23.547,-62.47,.79,'herbs'),
        (318.454,-27.554,-22.227,132.59,.76,'iris'),
        # Cypress
        (275.554,-32.601,-17.833,-8.24,.87,'herbs'),
        (257.427,-26.351,-16.011,4.81,.845,'rose'),
        (225.738,-11.593,-12.946,169.49,.714,'iris'),
        # Headland wine shop
        (90.269,-148.737,2.120,180.00,0.903,'grape'),
        (91.482,-130.900,2.120,6.00,0.886,'herbs'),
    ):
        if kind in VINES:
            vine(p,x,y,z,a,k,kind)
        else:
            pot(p,x,y,z,kind,a,k)


def build(world):
    """Add the district pass once after architecture, before joining sw.chunks."""
    if 'ManganaVine' not in sw.surfaces:
        raise ValueError('Register the Mangana garden materials first')
    start=len(sw.chunks)
    cloister()
    vines_lane()
    harbour_wall()
    market_lanes()
    orchard()
    houses()
    placed=Counter(a[0] for a in sw.chunks[start:])
    # Distinguish pots set directly on the walking surface from the same
    # kit on a window sill, a solid plinth or a built-in garden bed.
    world['gardenThresholds']=[a[:8] for a in sw.chunks[start:]
                               if a[0][len(PREFIX):] in (*POTS,'grape')]
    return dict(placements=dict(placed),models=len(placed),
                plants=sum(n for k,n in placed.items() if not k.endswith('Body')),
                triangles=sum(sw.mesh_records[k]['triangles'] for k in placed))
