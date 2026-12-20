"""Build streamed interiors independently from the persistent street map."""
from contextlib import contextmanager
import hashlib

import stonework as sw
from basilica_site import LEVEL,SITE,DECK,STAIR,STREET,INSIDE,register


def inspections():
    from math import atan2,degrees
    approach=[(-141.62,128.72,-.458),(-140.88,127.28,-.47),(-140.88,123.68,-.47),
              (-130.56,113.36,-.45),(-130.56,111.92,-.45),(-124.08,105.44,-.45),
              (-124.08,91.76,-.45),(-122.16,89.84,-.45),(-122.4,87.2,-.45),
              (-124.8,84.8,-.45),STREET]
    walk=[]
    for i,(x,y,z) in enumerate(approach):
        a,b,_=approach[i+1] if i+1<len(approach) else (x,y+2.,z)
        walk.append(sw.stop(f'Court{i}',x,y,z,2.,degrees(atan2(b-y,a-x)),.61,i==0))
    sw.inspection('BasilicaApproach',walk)
    for name,night,short in [('CisternWalk',False,False),('CisternDusk',True,False),
                             ('CisternViews',False,True),('CisternReturn',False,True)]:
        stops=[]
        def street(label,warp=False):
            stops.append(sw.stop(label,*STREET,5.,90. if label.startswith('Use') else -90.,.72,warp,night))
        def visit(label,x,y,yaw=180.,pitch=3.,z=DECK,pause=.48,warp=None):
            if warp is None:warp=short and not label.startswith(('UseExit','Dry','Drop','Entry'))
            stops.append(sw.stop(label,*SITE.pt(x,y,z),pitch,yaw+SITE.a,
                                 2.16 if name=='CisternViews' else pause,warp,night)+[78])
        def landing(label):
            visit(label,*INSIDE[:2],180.,-9.,INSIDE[2])
        if name=='CisternViews':
            stops.append(sw.stop('Rings',STREET[0],STREET[1]-.81,STREET[2],-4.,90.,2.16,True,False)+[84])
        street('UseDoor',True)
        if name=='CisternReturn':
            landing('Drop')
            landing('Dry')
            landing('UseExit')
            street('Street1')
            night=True
            street('UseDoor2')
            landing('UseExit2')
            street('Street2')
        else:
            landing('Entry')
            visit('Steps',22.81,0.,180.,-17.,STAIR[0][1])
            visit('Vaults',14.36,0.,180.,12.)
            visit('Fork',4.8,0.,-90.)
            for i,(s,side) in enumerate([(1,'South'),(-1,'North')] if night else [(-1,'North'),(1,'South')]):
                visit('Turn'+side,4.8,19.2*s,180.,7.)
                if s>0:
                    visit('Knot',-1.,19.2,-121.,13.)
                # Hold the north prompt before Review turns the first wheel.
                if short and not i:visit('AtWheel',-4.8,19.2*s,90.*s,-16.)
                if short and s>0:visit('SecondWheel',-4.8,18.47,90.,-14.)
                visit('Use'+side,-4.8,19.2*s,90.*s,-16.)
                visit('Basin'+side,-9.6,19.2*s,-90.*s,3.)
                visit('Junction'+side,-9.6,0.,180. if i else 0.,4.)
                if not i:visit('Bridge',4.8,0.,90.*(-s),7.)
            visit('Span',-13.7,0.,180.,-7.)
            visit('Across',-25.4,0.,180.,4.)
            visit('Corner',-33.6,0.,-90.,1.)
            visit('Silence',-33.6,-14.4,180.,6.)
            visit('FarArch',-52.8,-14.4,-90.,7.)
            visit('Medusa',-52.8,-19.2,180.,-6.)
            visit('ViewHeads',-62.4,-19.2,-90.,-15.)
            if short:visit('AtHeads',-62.4,-21.57,-90.,-23.)
            visit('UseStone',-62.4,-21.57,-90.,-23.)
            visit('Stones',-62.4,-21.86,-90.,-25.)
            if short:
                visit('Sideways',-61.91,-22.15,-60.,-25.)
                visit('Inverted',-62.89,-22.15,-120.,-25.)
            visit('TurnBack',-62.4,-19.2,0.,-2.)
            visit('ReturnTurn',-52.8,-19.2,90.,6.)
            visit('LastRow',-52.8,0.,0.,9.)
            visit('ReturnBridge',-25.38,0.,0.,2.)
            visit('Foot',14.39,0.,0.,19.)
            visit('Top',22.81,0.,0.,3.,STAIR[0][1])
            if short:visit('Upper',24.,0.,0.,0.,INSIDE[2])
            visit('UseExit',24.,0.,0.,0.,INSIDE[2])
            street('Street')
        sw.inspection(name,stops)


@contextmanager
def room_scope():
    # Each manifest must be a closed set of placements and assets. Leaking
    # one decoration back into the parent keeps it resident for the whole game.
    prior=sw.mesh_records,sw.chunks,sw.lights
    sw.mesh_records,sw.chunks,sw.lights={},[],[]
    try:
        yield
    finally:
        sw.mesh_records,sw.chunks,sw.lights=prior


def interiors(world):
    from basilica_hall import build_hall
    from basilica_works import entrance,build_works
    register()
    entrance()
    inspections()
    with room_scope():
        details={**build_hall(),**build_works()}
        hall=dict(meshes=sw.mesh_records,actors=sw.chunks,lights=sw.lights,details=details)
        assert all(a[0] in hall['meshes'] for a in hall['actors'])
        assert not set(hall['meshes']).intersection(world['meshes'])
        from surface_policy import check_architecture
        check_architecture(hall['meshes'],world['materials'])
        assert all(n.startswith('FH_Basilica') for n in hall['meshes'])
        path=sw.DATA/(LEVEL+'.json')
        sw.emit(path,hall)
        world['interiors']={LEVEL:hashlib.sha256(path.read_bytes()).hexdigest()}
    assert not set(hall['meshes']).intersection(sw.mesh_records)
    print('Streamed Basilica',details)
