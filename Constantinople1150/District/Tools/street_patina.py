"""Ground cover for the playable city, in place on its existing street meshes.

The broad settlement field is a plan in metres, not a tile. It follows
actual road outlines and 3D surveyed runs. The small repeating soil maps
only supply the granular scale and relief. Unaffected places stay clear.
"""
from pathlib import Path
import json

import cv2
import numpy as np
import shapely as shp

import campaign_lanes
import court_paving
from court_paving import mix,noise,ramp,relief
import fig_paths
import hill_soil
import stonework as sw
import street_wear_plan as traces
from transfer import writeimage

# Left, lower, breadth in metres, sampling width. All charts have blank
# margins. Even the large terrain mesh must clamp outside its sheet.
CHARTS={'East':(0.,-448.,512.,4096), 'Mese':(-224.,96.,80.,1024), 'Mole':(-16.,800.,32.,512)}
BED='FH_WorkedEarth'
REPEAT=2.643
FLOW='FH_GroundTrace'
# Allow only these surfaces, down to the mesh slot. Do not repaint a shared
# limestone or the full-city material behind a campaign component.
SITES={
    'FH_PortersPaving':('East','FH_PavingPorters FH_LaneEdge'),
    'FH_DyersPaving':('East','FH_PavingDyers FH_LaneEdge'),
    'FH_CypressPaving':('East','FH_PavingCypress FH_LaneEdge'),
    'FH_Slopes':('East','FH_OrchardFloor'),
    'FH_GeorgeLane':('East','Setts'),
    'FH_GeorgeCauseway':('East','Setts'),
    'FH_SeaGrade11':('East','Setts Flags'),
    'FH_SeaGrade09':('East','Setts Flags'),
    'FH_Landing':('East','TideSetts TideFlags TideShady'),
    'FH_LowerWharf':('East','TideFlags'),
    'ManganaGate':('East','TidePaleFlags'),
    'SeaLane':('East','Setts'),
    'Weather_WornWay':('Mese','Shady'),
    'FH_BoukoleonLanding':('Mole','TideSetts'),
}
# R=loose earth, G=water or friction, B=sheltered joint growth.
TRACE={
    'salt':(.42,.37,.03), 'hoof':(.61,.42,.0), 'wheel':(.24,.73,.0),
    'moss':(.49,.74,1.), 'dust':(.63,.08,.0), 'dirt':(1.,.22,.0),
    'silt':(.65,.61,.38), 'water':(.53,.99,.05), 'chip':(.81,.14,.02),
    'meal':(.57,.02,.0), 'straw':(.65,.13,.0),
}


def soil(n=1024):
    """Crushed lime, fine sediment, damp loam and splintered inclusions."""
    rng=np.random.default_rng(1507115)
    metres=REPEAT
    bed,vein,earth,coarse,fine=(noise(n,k,rng) for k in (4,11,29,88,231))
    sand=rng.standard_normal((n,n),dtype='f')
    lime=hill_soil.scatter(rng,n,metres,2328,.0173)
    straw=hill_soil.scatter(rng,n,metres,432,.0271)
    dry=ramp(.596+.23*bed-.184*vein+.136*earth+.089*coarse)
    rgb=mix(np.array((89,73,55),'f'),np.array((151,126,91),'f'),dry)
    rgb+=(5*vein+5*earth+9*coarse+10*fine+6*sand)[...,None]
    rgb=mix(rgb,np.array((180,165,136),'f')+(9*sand+11*coarse)[...,None],lime)
    rgb=mix(rgb,np.array((158,123,65),'f')+(13*sand+8*earth)[...,None],straw)
    chip=ramp((fine+.7*sand-1.)*1.27)
    mm=1.1*bed+.94*vein+.84*earth+.62*coarse+.32*fine+.165*sand+4.33*lime+1.4*straw+1.31*chip
    ao=226+11*coarse+6*sand+14*lime-21*chip
    rough=187+30*dry+12*fine+8*sand-23*lime
    base,normal,mask,_=relief(rgb,mm,n,metres,ao,rough)
    # Bare soil has no metal. B carries an independent coverage breakup.
    mask[...,2]=np.rint(255*ramp(.49+.129*vein+.089*bed+.118*earth+.102*coarse+.072*fine+.044*sand))
    return base,normal,mask


def pattern(rng,h,w,scale):
    shape=(max(2,round(h/scale)),max(2,round(w/scale)))
    return cv2.resize(rng.standard_normal(shape,dtype='f'),(w,h),interpolation=cv2.INTER_CUBIC)


def trace_run(sheet,chart,key,finish,width,path):
    """Broken lines in small windows so the full sheet need not be float."""
    x0,y0,breadth,n=CHARTS[chart]
    rate=n/breadth
    rng=np.random.default_rng(sw.seedfor((key+str(path[0]))))
    for i,(a,b) in enumerate(zip(path,path[1:])):
        pad=max(.4,2*width)
        u0,v0=np.floor((np.minimum(a,b)-pad-(x0,y0))*rate).astype(int)
        u1,v1=np.ceil((np.maximum(a,b)+pad-(x0,y0))*rate).astype(int)
        assert u0>=0 and v0>=0 and u1<=n and v1<=n,(chart,key,a,b)
        patch=sheet[v0:v1,u0:u1]
        h,w=patch.shape[:2]
        u=(np.arange(u0,u1,dtype='f')[None,:]+.5)/rate+x0-a[0]
        v=(np.arange(v0,v1,dtype='f')[:,None]+.5)/rate+y0-a[1]
        vec=np.subtract(b,a)
        length=np.linalg.norm(vec)
        dx,dy=vec/length
        t=u*dx+v*dy
        cross=v*dx-u*dy
        drift=pattern(rng,h,w,max(2.,rate*.58))
        broken=pattern(rng,h,w,max(2.,rate*.95))
        r=max(.74/rate,width*.57)
        error=(cross+drift*.172*r)/r
        growth=ramp(1.43-np.abs(error)+.30*drift)
        fade=.19 if chart=='Mese' else min(.61,.25*length)
        wa=0. if not i else .74*r
        wb=0. if i==len(path)-2 else .74*r
        ends=ramp(np.minimum(t+wa,length-t+wb)/fade)
        settled=growth*ends*ramp(.678+broken*.29+.161*drift)
        if finish=='wheel':
            # A broad, shallow worn edge either side of the surviving line.
            settled*=.4+.6*ramp(.52+broken*.61)
        art=settled[...,None]*np.array(TRACE[finish],'f')
        np.maximum(patch,np.rint(art*255).astype('u1'),out=patch)


def margins(sheet,plan,lanes,fig=False):
    """Fray the continuous engineered edge, including the ground outside it.

    Use distance to the union rather than every line separately. Otherwise
    strips of green and dust would continue across the middle of a junction.
    """
    x0,y0,breadth,n=CHARTS['East']
    rate=n/breadth
    left,bottom,right,top=plan.buffer(3.).bounds
    u0,v0=np.floor((np.array([left,bottom])-(x0,y0))*rate).astype(int)
    u1,v1=np.ceil((np.array([right,top])-(x0,y0))*rate).astype(int)
    assert 0<u0<u1<n and 0<v0<v1<n,(u0,v0,u1,v1)
    dst=sheet[v0:v1,u0:u1]
    h,w=dst.shape[:2]
    def pixels(points):
        coords=np.array(points)[:,:2]
        return np.rint((coords-(x0,y0))*rate-(u0+.5,v0+.5)).astype('i')
    inside=np.zeros((h,w),'u1')
    for part in shp.get_parts(plan):
        cv2.fillPoly(inside,[pixels(r.coords) for r in (part.exterior,*part.interiors)],1)
    away=cv2.distanceTransform(inside,cv2.DIST_L2,5)/rate
    away-=cv2.distanceTransform(1-inside,cv2.DIST_L2,5)/rate
    # Include the approaches and each Y junction, not the entire court.
    route=np.full((h,w),255,'u1')
    for line in lanes:
        cv2.polylines(route,[pixels(line)],False,0,1)
    traffic=cv2.distanceTransform(route,cv2.DIST_L2,5)/rate
    # Bounded working set even on the 4K atlas. Disturbance spans multiple
    # stone repeats, as well as individual chips and the lip of the kerb.
    rng=np.random.default_rng(111605 if fig else 111607)
    broad=pattern(rng,h,w,rate*3.84)
    small=pattern(rng,h,w,rate*.554)
    grit=pattern(rng,h,w,rate*.219)
    for row in range(0,h,192):
        k=slice(row,row+192)
        lo,mid,hi=broad[k],small[k],grit[k]
        d=away[k]
        foot=ramp(1.56-traffic[k]+mid*.113)
        gross=ramp(d*3.+1.)
        if fig:
            # One continuous floor. A compacted centre gives way to mixed
            # earth at a ragged shoulder. Let traffic round off the forks.
            edge=d+.072*lo+.147*mid+.072*hi
            rim=ramp(1.18-np.abs(edge+.15)*1.74)
            grit_line=ramp(.704+1.068*edge+.107*foot)
            loose=grit_line*(.862+.043*lo+.072*mid+.095*foot)+.145*rim
            wet=rim*ramp(.27+lo*.24+.18*mid)+.072*grit_line*ramp(.7+.3*lo)
            green=rim*ramp(.23+.29*lo+.25*mid)*(1.-foot)
        else:
            rim=ramp(1.19-np.abs(d-.033)*1.53+.22*lo+.31*mid+.154*hi)
            residue=gross*ramp(.52+.237*lo+.18*mid+.135*hi)
            loose=rim*(.817+.25*mid+.17*hi)+residue*(.48-.29*foot)
            wet=(rim*.32+residue*.29)*ramp(.51-.18*mid+.42*lo)+foot*gross*.085
            green=rim*ramp(.38+.34*lo+.32*mid+.14*hi)*(1.-foot)*.77
        field=np.stack([loose,wet,green],axis=2)
        np.maximum(dst[k],np.rint(np.clip(field,0.,1.)*255).astype('u1'),out=dst[k])


def generate(chart,lines,lanes,ward,foot):
    n=CHARTS[chart][-1]
    sheet=np.zeros((n,n,3),'u1')
    if chart=='East':
        margins(sheet,ward,lanes)
        s=fig_paths
        margins(sheet,foot,[s.CROSS,s.UPHILL,s.EAST,*s.SPURS],True)
    for space,key,finish,width,path in lines:
        if space==chart:
            trace_run(sheet,chart,key,finish,width,path)
    assert not sheet[:2].any() and not sheet[-2:].any()
    assert not sheet[:,:2].any() and not sheet[:,-2:].any()
    return sheet


def bake():
    receipts=sw.OUT/'Campaign'/'Wear'
    receipts.mkdir(exist_ok=True,parents=True)
    lines=list(traces.layout())
    ward=shp.union_all(list(campaign_lanes.precincts().values()))
    lanes=[line for routes in campaign_lanes.paths().values() for _,line in routes]
    foot=fig_paths.paths()
    source=b''.join(Path(f).read_bytes() for f in
                   (__file__,traces.__file__,court_paving.__file__,hill_soil.__file__))
    stamp=sw.digest(source+ward.wkb+foot.wkb+repr((lines,lanes)).encode())
    def product(name,keys,make):
        file=receipts/(name+'.json')
        paths=[sw.TEXTURES/(k+'.png') for k in keys]
        old=json.loads(file.read_text('utf8')) if file.exists() else {}
        if old.get('source')!=stamp or not all(p.exists() for p in paths) or (
                old.get('bytes')!=[sw.digest(p.read_bytes()) for p in paths]):
            output=make()
            assert len(output)==len(paths)
            for p,a in zip(paths,output):
                assert a.dtype==np.uint8 and a.shape[2]==3 and a.any()
                writeimage(p,a)
            old=dict(source=stamp,bytes=[sw.digest(p.read_bytes()) for p in paths])
            sw.emit(file,old)
        return old['bytes']
    textures=product(BED,[BED+'_'+s for s in 'CNM'],soil)
    for name in CHARTS:
        textures+=product(FLOW+name,[FLOW+name],lambda: [generate(name,lines,lanes,ward,foot)])
    return dict(runs=len(lines),source=stamp,maps=checked(textures))


def checked(digests):
    if len(digests)!=len(set(digests)):
        raise ValueError('Duplicated wear maps')
    return len(digests)


def install(world):
    """Add campaign-only instances after the existing local material passes."""
    report=bake()
    targets=world['surfaceOverrides']
    used=set()
    for name,(space,keys) in SITES.items():
        for slot in keys.split():
            assert slot in world['meshes'][name]['materials'],(name,slot)
            assert slot not in targets.get(name,{}),(name,slot)
            key='FH_Wear'+space+'_'+slot
            src=world['materials'][slot]
            assert all(k in src for k in ('armMap','normalMap','colorMap')),slot
            spec=dict(chart=FLOW+space,bed=BED,extent=CHARTS[space][:3],repeat=REPEAT)
            world['materials'][key]=dict(src,laneWear=spec)
            targets.setdefault(name,{})[slot]=key
            used.add(key)
    return dict(report,models=len(SITES),finishes=len(used))
