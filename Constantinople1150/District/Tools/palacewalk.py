"""Survey control surfaces and repeatable tests for the eastern square.

Use relative heights only for classifying obstacles. Return the actual
sampled floor to guide signs, walkers and the output elevation survey.
"""
import numpy as np

# A build choice for the dry carving, its stand, collision and sign.
SHOW_CARVING=True
ROUTES=('Senate','Council','Chalke','Enclosure','Embassy',
        'Garden','Porters','Audience')+(('Lapidary',) if SHOW_CARVING else ())

def raised_floors(x,y):
    """Local offsets for the three stair landings above the street survey.

    Use a ramp across each run, with the same drop at the side returns.
    These are reference planes for the height sampler, never walk meshes.
    """
    if np.max(y)<78. or np.min(y)>224. or np.max(x)<33. or np.min(x)>99.:
        return np.zeros_like(x)
    def ramp(cx,cy,w,d,run,lift):
        dx=np.abs(x-cx)-w*.5
        dy=np.abs(y-cy)-d*.5
        return lift*np.clip(1.-np.maximum(dx,dy)/run,0.,1.)
    # The five steps of the Senate turn three corners. From the doorway
    # the nave level continues all the way to the back wall of the hall.
    porch=ramp(48.86-5.783,94.18,13.762,26.086,1.96,.376)
    hall=np.where((x>48.7)&(x<78.49)&(np.abs(y-94.18)<14.91),.376,0.)
    tribunal=ramp(48.86+(21.211+26.682)/2,94.18,26.682-21.211,10.854,1.221,.41)
    seat=ramp(80.24+(9.658+15.905)/2,216.6,15.905-9.658,7.935,1.712,.505)
    return np.maximum(porch,hall)+tribunal+seat

def check():
    import footcheck
    from sight import Probe,OUT
    probe=Probe(visual=False)
    paths={name:footcheck.path(name) for name in ROUTES}
    manifest=probe.world
    errors=[]
    for key,seq in paths.items():
        if not seq[0][7] or any(v[7] for v in seq[1:]):
            errors.append(key+' uses a position reset')
        if len({row[0] for row in seq})!=len(seq):
            errors.append(key+' has duplicate capture names')
        if not footcheck.examine(probe,key):errors.append(key+' has blocked spans')
    walk=paths['Enclosure']
    if walk[0][0]!='FromChurch' or walk[-1][0]!='Church':
        errors.append('Enclosure must start and end by the church stair')
    for name in ('Threshold','Watch','GardenDoor','AudienceHall','Throne',
                 'Return','GateReverse','InnerReverse','OuterReverse','Senate'):
        if name not in {r[0] for r in walk}:errors.append('Missing stop '+name)
    from joins import source_mesh
    columns=[row for row in manifest['actors'] if source_mesh(row[0])=='MarbleOfSenate']
    if len(columns)!=6:errors.append('Senate needs six columns')
    elif sorted([sum(abs(r[1]-u)<.005 for r in columns) for u in {round(row[1],3) for row in columns}])!=[2,4]:
        errors.append('Senate bearings have drifted')
    # Measure actual treads independently of the guide projection.
    for name,x,y,end,n in [('Porch',33.61,94.182,37.338,5),
                           ('Hall',59.44,216.602,61.155,3),
                           ('Dais',88.291,216.603,90.197,4)]:
        xx=np.linspace(x,end,601)
        eyes=np.column_stack((xx,xx*0+y,xx*0+1.65))
        depth,_=probe.cast(eyes,[0.,0.,-1.])
        delta=-np.diff(depth)
        risers=delta[delta>.061]
        print(name,len(risers),'risers',np.round(risers,4))
        if len(risers)!=n or (risers>.158).any() or (delta<-.013).any():
            errors.append(name+' has unexpected stair runs')
    with np.load(OUT/'MapAll.npz') as survey:
        unit=float(survey['unit'])
        reach=survey['reach']
        for x,y in [(29.47,94.56),(39.07,94.18),(57.977,94.19),(71.41,94.23),
                    (47.8,150.161),(26.1,169.37),(47.81,186.5),(47.8,216.6),
                    (80.24,216.6),(91.21,216.42),(47.8,239.87)]:
            i=round((x-float(survey['x']))/unit)
            j=round((y-float(survey['y']))/unit)
            if not (0<=j<reach.shape[0] and 0<=i<reach.shape[1] and reach[j,i]):
                errors.append('Map disconnected at '+str((x,y)))
    if errors:raise SystemExit('\n'.join(errors))
    print('Palace route and landing checks passed.')

if __name__=='__main__':check()
