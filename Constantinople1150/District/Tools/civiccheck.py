"""Check generated palace fittings, clearance above the cap and audience ridge.

Run after Bake. Use --study for the isolated architectural test scene.
This is a design regression check, not proof of the building's 1150 form.
"""
from collections import Counter
import argparse
import json
import struct
import numpy as np
from stonework import DATA, OUT, VERTEX, digest
from joins import source_mesh

def read(scene,key,record):
    data=(scene/(key+'.regia')).read_bytes()
    fields=dict(record)
    if fields.pop('hash')!=digest(json.dumps(fields,sort_keys=True).encode()+data):
        raise ValueError('Stale model '+key)
    magic,nv,nf,nm=struct.unpack_from('<4i',data)
    if magic!=115023 or nf!=record['triangles'] or nm!=len(record['materials']):
        raise ValueError('Bad header '+key)
    v=np.frombuffer(data,VERTEX,nv,16)['pos']
    f=np.frombuffer(data,'<i4',4*nf,16+VERTEX.itemsize*nv).reshape(nf,4)
    return v,f

def check(study=False):
    scene=OUT/'StudyBlock'/'Scene' if study else DATA
    def load(file):return json.loads(file.read_text('utf8'))
    world=load(scene/'world.json')
    if study:
        additions=world['actors']
    else:
        before=load(OUT/'Stages'/'Southern.json')['actors']
        after=load(OUT/'Stages'/'Palace.json')['actors']
        if after[:len(before)]!=before:
            raise ValueError('Mismatched palace stages')
        additions=after[len(before):]
    counts=Counter(a[0] for a in additions)
    forbidden=('SpindleLamp','Metalwork','CourtLight','CourtVeins','CivicGreen','CivicPale',
               'Naos_','Aisle_','Narthex','Church','StoneBench','SpineBench','Sanctuary')
    old=[k for k in counts if k.startswith(forbidden)]
    if old:raise ValueError('Check reused church or public furnishings '+str(old))
    need={'CourtLeaf'+leaf:2 for leaf in ('Chalke','GardenHall','Consistorium','WatchDoor')}
    need.update({'MarbleOfSenate':6,'HallIvory':4,'HallVeined':2})
    for k,n in need.items():
        if counts[k]!=n:raise ValueError((k,counts[k],n))
    for k in ['CivicBench'+s for s in ('Hall','Garden','Lane','Guard','Senate')]+[
              'PalaceLampBoughs','CourtIvory','CourtVeined','PalaceLampHood','AudienceRoof','ChalkePiers']:
        if not counts[k]:raise ValueError('Missing '+k)
    # A shaft cut at its base may have a unique mesh at each placement.
    # Count the family, then validate the bytes of every placed variant.
    placed=Counter(a[0] for a in world['actors'])
    for k in need:
        variants=[key for key in placed if source_mesh(key)==k]
        if sum(placed[key] for key in variants)!=counts[k]:
            raise ValueError('Fitting count differs in exported world '+k)
        for key in variants:
            record=world['meshes'][key]
            read(scene,key,record)
            if k=='MarbleOfSenate' and not study and 'SenateShaft' not in record['materials']:
                raise ValueError('Lost Senate shaft finish on '+key)
    def mesh(key):return read(scene,key,world['meshes'][key])
    v,f=mesh('AudienceRoof')
    ridge=v[v[:,2]>v[:,2].max()-.18]
    length=float(np.ptp(ridge[:,0]))
    if length<20. or np.ptp(ridge[:,1])>.9 or v[:,2].max()>19.65:
        raise ValueError('Check for a finial, central dome or broken ridge')
    v,f=mesh('ChalkePiers')
    if v[:,2].max()>21.89:raise ValueError('Unexpected object above the gate roof')
    order=world['meshes']['ChalkePiers']['materials']
    t=v[f[f[:,3]==order.index('Lead'),:3]].astype(float)
    # Probe the four haunches against the actual exported lead deck. All
    # samples are well outside the copper drum and inside the parapet.
    deck=17.218-.298
    t=t[(np.abs(t[:,:,2]-deck)<.002).all(1),:,:2]
    samples=0
    for i in (-1,1):
        for j in (-1,1):
            for x in np.arange(4.888,7.79,.236):
                for y in np.arange(4.913,7.79,.236):
                    pt=[47.8+i*x,138.07+j*y]
                    a=t-pt
                    b=a[:,[1,2,0]]
                    cross=a[:,:,0]*b[:,:,1]-a[:,:,1]*b[:,:,0]
                    hits=((cross>1.e-7).all(1)|(cross<-1.e-7).all(1)).sum()
                    if hits!=1:raise ValueError(('Check gate deck',pt,hits))
                    samples+=1
    print(f'Four portal pairs, five bench designs, six Senate columns, {length:.2f} m ridge, '
          f'{samples} single-surface lead deck samples. All dimensions in the model.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study',action='store_true')
    check(parser.parse_args().study)
