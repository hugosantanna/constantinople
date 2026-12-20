"""Surface choices for rebuilt lots and individual monuments, in metric UVs.

The street survey supplies a district label. Its association with a particular
craft, wall wash or pavement is artistic. Historic sites keep independent
material slots even when the unweathered substrate is similar.
"""
from pathlib import Path
import json

import numpy as np

from stonework import DATA, TEXTURES, OUT, digest, emit, mesh_records, surfaces
from finishes import maps
from transfer import writeimage

REGIONS = {'Blachernae':'blachernai', 'Western gardens':'western', 'Mese':'mese',
           'Golden Horn':'horn', 'Lykos':'lykos', 'Stoudios':'stoudios',
           'Marmara':'marmara', 'First hill':'firsthill', 'Mangana':'mangana',
           'Acropolis':'acropolis', 'East gardens':'east'}
TAGS = tuple(REGIONS.values())
FAMILIES = ('Plaster','Timber','Cloth','Paving')
_VERSION = b'district-uv-2'
_CACHE = OUT/'DistrictRecipes'


def name(family, key):
    return 'Ward'+key.capitalize()+family


def variant(lot):
    # Keep each district a mix of local and pan-city construction. Select
    # three out of eight plan families on each level to bound draw groups.
    key = REGIONS[lot.zone]
    return key if (lot.seed+lot.levels*3+TAGS.index(key))%8<3 else ''


def wall(lot, base, upper):
    key = variant(lot)
    if key:
        render = name('Plaster',key)
        if lot.levels==1:
            base = render
        else:
            upper = render
    return base, upper


def material(module, key, label, size, **flags):
    # Cache by recipe and validate the actual three files. A changed model
    # never invalidates unrelated texture families.
    paths=[TEXTURES/(label+'_'+suffix+'.png') for suffix in 'CNM']
    stamp=_CACHE/(label+'.json')
    token=digest(_VERSION+Path(module.__file__).read_bytes()+
                 Path(__file__).with_name('finishes.py').read_bytes()+
                 repr((key,size)).encode())
    cache=json.loads(stamp.read_text('utf8')) if stamp.exists() else {}
    if cache.get('token')==token and all(p.exists() for p in paths) and (
            cache.get('png')==[digest(p.read_bytes()) for p in paths]):
        repeat=cache['repeat']
    else:
        *imgs,repeat=module.make(key,size)
        if len(imgs)!=3 or len(repeat)!=2 or min(repeat)<=0:
            raise ValueError('Invalid texture recipe '+label)
        for p,img in zip(paths,imgs):
            if img.shape!=(size,size,3) or img.dtype!=np.uint8:
                raise ValueError('Invalid map '+str(p))
            writeimage(p,img)
        _CACHE.mkdir(exist_ok=True)
        emit(stamp,dict(token=token,png=[digest(p.read_bytes()) for p in paths],
                        repeat=tuple(map(float,repeat))))
    return maps(label,1.,1.,tuple(map(float,repeat)),**flags)


def register():
    import regional_cloth, regional_paving, regional_plaster, regional_timber
    for family,module,flags in (
            ('Plaster',regional_plaster,dict(weathered=True)),
            ('Timber',regional_timber,{}),
            ('Cloth',regional_cloth,dict(both=True)),
            ('Paving',regional_paving,{})):
        for key in TAGS:
            material(module,key,name(family,key),1024 if key=='lykos' else 512,**flags)


def dress_prop(mesh, key, variant, offset=(0.,0.,0.)):
    """Limit weaving to the cloth in a mixed Linen slot on a local prop."""
    if 'Linen' not in mesh.surfaces:
        return 0
    from regional_cloth import cloth_mask
    mesh.flush()
    cloth=mesh.surfaces['Linen']
    pos=np.concatenate([v['pos'] for v,_ in mesh.batches])
    groups=[(f,np.flatnonzero(f[:,3]==cloth)) for _,f in mesh.batches]
    faces=np.concatenate([f[ids,:3] for f,ids in groups])
    mask=cloth_mask(key,pos-np.asarray(offset),faces,variant)
    if not mask.any():
        return 0
    district={'shortage':'mese','repair':'firsthill','landing':'horn'}.get(key,key)
    new=name('Cloth',district)
    if mask.all():
        mesh.surfaces={(new if k=='Linen' else k):i for k,i in mesh.surfaces.items()}
    else:
        index=mesh.slot(new)
        first=0
        for group,ids in groups:
            group[ids[mask[first:first+len(ids)]],3]=index
            first+=len(ids)
    return int(mask.sum())


def lanes(mesh, points, faces, lots):
    """Use neighbouring street fronts for the pavement on each hillside."""
    from scipy.spatial import cKDTree
    if not lots:
        return
    g=np.array([TAGS.index(REGIONS[q.zone]) for q in lots],dtype='u1')
    tree=cKDTree([(q.x,q.y) for q in lots])
    centres=points[faces,:2].mean(axis=1)
    # The nearest seven houses normally share a street. A majority filter
    # keeps a solitary corner house from changing the entire junction.
    k=min(len(lots),7)
    indices=tree.query(centres,k=k)[1].reshape(-1,k)
    votes=np.empty((len(centres),len(TAGS)),dtype='u1')
    nearest=g[indices]
    for i in range(len(TAGS)):
        votes[:,i]=(nearest==i).sum(axis=1)
    win=votes.argmax(axis=1)
    # Partitions share points, normals and UVs at every material seam.
    mesh.flush()
    if len(mesh.batches)!=1 or len(mesh.batches[0][1])!=len(faces):
        raise ValueError('Lane mesh contract changed')
    slots=mesh.batches[0][1]
    mesh.surfaces.clear()
    for i,key in enumerate(TAGS):
        use=win==i
        if np.any(use):
            slots[use,3]=mesh.slot(name('Paving',key))


def buildings():
    """Override only a specific (mesh, material) pair, after mesh trimming."""
    import royal_finishes, monument_finishes
    from collections import defaultdict
    from joins import source_mesh
    from mesh_record import matches_piece
    variants=defaultdict(list)
    for mesh in mesh_records:
        variants[source_mesh(mesh)].append(mesh)
    assignments=[]
    affected=set()
    for module,prefix in ((royal_finishes,''),(monument_finishes,'Site')):
        groups={k:list(v) for k,v in module.TARGETS.items()}
        if not prefix:
            groups['SenateLattice'] += [('WatchRoom','Samite0'),('CourtHanging0','Samite0')]
            groups['PalaceBraid'] += [('CourtHanging'+str(i),'GoldBand') for i in range(4)]
        for key,targets in groups.items():
            label=prefix+(''.join(t.capitalize() for t in key.split('_')) if prefix else key)
            size=1024 if not prefix or key in ('marcian','obelisk','galata','kastellion') else 512
            flags=('both','weathered','patina','growth','fine')
            base=surfaces[targets[0][1]]
            settings={k:base[k] for k in flags if k in base}
            material(module,key,label,size,**settings)
            for obj,old in targets:
                if obj not in variants:
                    raise ValueError('Missing landmark '+obj)
                slots=mesh_records[obj]['materials']
                if old not in slots:
                    raise ValueError('Lost surface '+obj+'.'+old)
                recipe=surfaces[old]
                if not np.allclose(recipe['metres'],surfaces[label]['metres'],atol=.001):
                    raise ValueError('Wrong UV repeat '+obj+'.'+old)
                # One mesh can have more than one source slot for a finish.
                # Preserve sections and any renderer flags scoped by source.
                extra={k:recipe[k] for k in flags if k in recipe}
                target=label
                if settings!=extra or label in slots:
                    target=label+old
                    surfaces[target]={**{k:v for k,v in surfaces[label].items() if k not in flags},**extra}
                index=slots.index(old)
                for name in variants[obj]:
                    meta=mesh_records[name]
                    if name not in affected:
                        previous=dict(meta)
                        signature=previous.pop('hash')
                        if not matches_piece(name,previous,(DATA/(name+'.regia')).read_bytes(),signature):
                            raise ValueError('Stale landmark before finishing '+name)
                    if meta['materials'][index]!=old:
                        raise ValueError('Mismatched variant slot '+name+'.'+old)
                    meta['materials'][index]=target
                    assignments.append([name,index,old,target])
                    affected.add(name)
    for obj in affected:
        meta=mesh_records[obj]
        del meta['hash']
        meta['hash']=digest(json.dumps(meta,sort_keys=True).encode()+(DATA/(obj+'.regia')).read_bytes())
    emit(OUT/'SiteSurfaces.json',dict(slots=assignments))
    print('Independent landmark finishes',len(assignments),'slots on',len(affected),'meshes',flush=True)
