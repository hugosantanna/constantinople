"""Check the three-dimensional Mangana walk in the First Hill overlay."""
from argparse import ArgumentParser
import json

import numpy as np
from campaign_life import sample
from monastery_site import ORIGIN, point, COURT, UPPER
from monastery_vaults import DESCENT, LOWER, WATER_WALK, CRYPT, CISTERN, SOUTH
from sight import Probe
import stonework as sw


def paths():
    return {
        'ClosedWing':DESCENT+LOWER[1:], 'Reservoir':WATER_WALK,
        'WestStair':((-44.4,0.,0.),(-50.,0.,UPPER),(-53.,0.,UPPER)),
        'WineStair':((-75.,19.60,0.),(-75.,14.,UPPER),(-75.,12.25,UPPER))
    }


def walk(view,name,route,visual):
    pos=sample(np.asarray(route),.065)
    pts=np.stack(point(*pos.T),axis=-1)
    down,hit=view.cast(pts+[0,0,.371],(0.,0.,-1.))
    err=np.abs(down-.371)
    j=err.argmax()
    # Treads sit above the walkable incline by at most a riser.
    if err[j]>(.184 if visual else .119):
        raise ValueError(('floor',name,pos[j],err[j],view.names[hit[j]]))
    up,hit=view.cast(pts+[0.,0.,.248],[0.,0.,1.])
    i=up.argmin()
    if up[i]<1.8:
        raise ValueError(('lintel',name,pos[i],up[i],view.names[hit[i]]))
    t=np.arange(32)*np.pi/16.
    dirs=np.c_[np.cos(t),np.sin(t),np.zeros_like(t)]
    gap=999.
    for h in (.431,1.08,1.714):
        radius,hit=view.cast((pts+[0.,0.,h])[:,None,:],dirs)
        j,k=np.unravel_index(radius.argmin(),radius.shape)
        gap=min(gap,float(radius[j,k]))
        if gap<.35:
            raise ValueError(('width',name,pos[j],h,gap,view.names[hit[j,k]]))
    return dict(samples=len(pts),step=round(float(err.max()),4),
                overhead=None if up[i]>1e6 else round(float(up[i])+.248,3),radius=round(gap,3))


def vaults(probe):
    a,t=np.mgrid[1.:90.:.8,-180.:180.:.69]
    elev,az=np.deg2rad(a),np.deg2rad(t)
    dx,dy,dz=np.cos(az)*np.cos(elev),np.sin(az)*np.cos(elev),np.sin(elev)
    rays=np.stack((ORIGIN.c*dx-ORIGIN.s*dy,ORIGIN.s*dx+ORIGIN.c*dy,dz),axis=-1)
    total=0
    for x,y,z in ((COURT-7.,-2.,CISTERN),(COURT,0.,CISTERN),(COURT+8.,0.,CISTERN),
                  (-2.6,0,CRYPT),(-2.55,8.,CRYPT),(-2.55,25.,SOUTH),(-5.,40.,SOUTH),(6.,34.,SOUTH)):
        _,j=probe.cast(point(x,y,z+1.6),rays)
        miss=(j<0)|np.isin(probe.names[j],['FH_GeorgePlateaux','FH_GeorgeButtressedWalls'])
        if miss.any():
            raise ValueError(('gap above vault',x,y,int(miss.sum())))
        total+=int(j.size)
    return total


def isolated():
    from campaign import SOURCE
    import mangana_finishes
    import monastery_craft
    import monastery_terraces
    import monastery_vaults
    sw.DATA=sw.OUT/'Campaign'/'Supports'/'Scene'
    sw.DATA.mkdir(parents=True,exist_ok=True)
    world=json.loads((SOURCE/'world.json').read_bytes())
    sw.surfaces.update(world['materials'])
    mangana_finishes.register(world)
    monastery_craft.register()
    monastery_terraces.build()
    monastery_vaults.build()
    sw.emit(sw.DATA/'world.json',dict(actors=sw.chunks,lights=sw.lights,
            meshes={**world['meshes'],**sw.mesh_records},materials=sw.surfaces))
    return sw.DATA


def public_walks(world):
    from monastery_court import COURT_WALK
    from monastery_church import WALK
    from monastery_vine import PICK,AISLE
    from monastery_wine import PICK_UP,PROCESS
    from monastery_wing import WALK as SOUTH_WALK, ENTRY, GHOST
    from monastery_garden import PILGRIM,PARK,GARDEN_WALK
    from monastery_lane import LANE,sections
    from monastery_press import JACK,AXLE,FOLLOWER,OUTLET,JUG,LIFT,PITCH
    from monastery_site import PRESS
    origins=dict(Screw=JACK,Beam=AXLE,Platen=FOLLOWER,Flow=OUTLET,Bowl=JUG)
    for key,offset in origins.items():
        row,=[a for a in world['actors'] if a[-1]=='Vintage'+key]
        assert not row[-2] and not world['meshes'][row[0]]['collision']
        x,y,z=offset
        assert np.allclose(row[1:4],point(x+PRESS[0],y+PRESS[1],z),atol=.00002,rtol=0)
    travel=np.tan(np.radians(LIFT))
    assert .149<(AXLE[0]-FOLLOWER[0])*travel<.153
    assert 3.3<(AXLE[0]-JACK[0])*travel/PITCH<3.4
    assert .34<OUTLET[2]-JUG[2]-.233<.36
    return dict(Font=COURT_WALK,Church=WALK,Vines=AISLE,Press=PROCESS,Cellar=PICK_UP,
                Grapes=[p[:3] for p in PICK],Garden=GARDEN_WALK,
                SouthRange=SOUTH_WALK,Entrance=ENTRY,EndBay=GHOST,
                Pilgrim=[p[:3] for p in PILGRIM],Orchard=[p[:3] for p in PARK],
                Ramp=[tuple((a+b)*.5 for a,b in zip(u,v)) for u,v in sections()]+
                     [(-113.125,112.12,0.),(-102.,112.12,0.)]+[(x,y,0.) for _,x,y in LANE],
                Treading=[(-50.01,54.95,0.),(-48.196,54.95,.866),(-46.34,54.95,.866)])


def wing_windows(view):
    """Each grille has five bars. Confirm the four gaps pass through the jambs."""
    origins=[]
    rays=[]
    for parent,centres,width in (
        (ORIGIN.sub(-18.112,31.55,0.,90.),(-8.6,-4.1,.7,5.94,9.16),1.12),
        (ORIGIN.sub(-13.889,31.55,0.,90.),(-8.6,-4.1),1.12),
        (ORIGIN.sub(0.,43.705),(-11.52,-7.12,-2.72,1.68,6.08,10.48),1.396),
        (ORIGIN.sub(13.194,39.46,0.,90.),(-2.47,1.86),1.587)):
        for centre in centres:
            for dx in (-.276,-.092,.092,.276):
                for sign in (-1,1):
                    origins.append(parent.pt(centre+dx*width,-.484*sign,1.927))
                    rays.append((-parent.s*sign,parent.c*sign,0.))
    distances,ids=view.cast(np.asarray(origins),np.asarray(rays))
    if distances.min()<.968:
        j=distances.argmin()
        raise ValueError(('blocked grille',origins[j],distances[j],view.names[ids[j]]))
    return len(origins)

def roofs(view,visual):
    """Sample the four hip faces at the eaves, over the walk and at the ridge."""
    from mangana_home import site,EAVES,FLOOR
    from home_shop import FLUE_TOP,HEARTH
    from monastery_site import PRESS
    surfaces=[
        (site().sub(z=FLOOR),9.44,6.44,EAVES,.493,.412),
        (ORIGIN.sub(*PRESS),22.763,9.01,4.652,.398,.376),
        *((ORIGIN.sub(-31.95,side*11.31),24.99,4.21,5.046,.498,.408) for side in (-1,1))]
    count=0
    for frame,w,d,h,over,pitch in surfaces:
        w,d=w*.5+over,d*.5+over
        r=max(.16,w-.92*min(w,d))
        x,y=np.mgrid[-w+.2:w-.2:29j,-d+.2:d-.2:17j]
        roof=h+.14+pitch*d*np.minimum((w-np.abs(x))/(w-r),1-np.abs(y)/d)
        if not count:
            # The oven passes through one pitch. Test the top of its cap.
            chimney=(abs(x+3.588)<.535*HEARTH[4])&(abs(y-.497)<.5595*HEARTH[4])
            assert chimney.any() and FLUE_TOP-np.max(roof[chimney])>.49
            roof=np.where(chimney,FLUE_TOP,roof)
        points=np.stack(frame.pt(x,y,roof),axis=-1)
        drop,hit=view.cast(points+[0.,0.,.39],[0.,0.,-1.])
        # Ridge caps project above the pitched surface only in the visible mesh.
        err=np.abs(drop-.39)
        j=np.unravel_index(np.argmax(err),err.shape)
        if err[j]>(.16 if visual else .007):
            raise ValueError(('roof',points[j],err[j],view.names[hit[j]]))
        count+=int(drop.size)
    return count

def audit(folder):
    world=json.loads((folder/'world.json').read_bytes())
    assert sum(a[0]=='FH_GeorgeSail' for a in world['actors'])==21
    routes=paths()
    if 'monastery' in world:
        routes.update(public_walks(world))
    bounds=np.array([point(x,y,z) for x in (-137.,26.) for y in (-27.,146.) for z in (-11.,5.)])
    report={}
    for visual in (False,True):
        probe=Probe(visual=visual,manifest=world,folder=folder,bounds=(bounds.min(axis=0),bounds.max(axis=0)))
        kind='visible' if visual else 'walkable'
        report[kind]={k:walk(probe,k,line,visual) for k,line in routes.items()}
        if 'monastery' in world:report[kind+'HipRays']=roofs(probe,visual)
        if visual and 'monastery' in world:report['wingLights']=wing_windows(probe)
        if visual:report['vaultRays']=vaults(probe)
    print(json.dumps(report,ensure_ascii=False))
    sw.emit(folder.parent/'FoundationCheck.json',report)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--isolated',action='store_true',help='Rebuild and inspect the supporting terraces alone')
    args=cli.parse_args()
    audit(isolated() if args.isolated else sw.OUT/'Campaign'/'Scene')
