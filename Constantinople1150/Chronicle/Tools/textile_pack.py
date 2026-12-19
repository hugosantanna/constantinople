"""Fit hand-rolled cloth to the three existing trestles in the browser build."""
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess

import cv2
import numpy as np
from PIL import Image

MESH = Path(__file__).with_name('textile_mesh.mjs')
EXTRA = ('MarketLinen', 'MarketDyes', 'MarketSpindles', 'MarketBoxes')
CLOTH = ('Cinnabar','Flax','Ivy','Saffron','Indigo','Lapis','Walnut','Turquoise','Mulberry')
WEAVES = (24, 25, 27, 26)  # Outer cloth, two cut ends, cordage.


def digest(data):
    return hashlib.sha256(data).hexdigest()[:24]


def noise(rng, n, width, height):
    a=rng.normal(0,1,(height,width)).astype('f')
    sample=(np.arange(n,dtype='f')+.5)/n
    u,v=np.meshgrid(sample*width-.5,sample*height-.5)
    return cv2.remap(a,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)


def plate(size, yarn, key):
    n=max(size*2,768)
    u=(np.arange(n,dtype='f')+.5)/n
    u,v=np.meshgrid(u,u)
    rng=np.random.default_rng(1019+key)
    def fibres(w,h):
        return noise(rng,n,w,h)
    fine=fibres(n,n)
    fleck=fibres(207,213)
    slub=fibres(44,47)
    bloom=fibres(11,12)
    linen=cv2.resize(yarn,(n,n),interpolation=cv2.INTER_CUBIC)
    if key in (25,27):
        # A continuous winding. A little of the same imperfection is picked
        # up on each turn under pressure from the next wrap.
        x=(u-.5)*2.3
        y=(v-.5)*2.3
        d=np.hypot(x,y)
        theta=np.arctan2(y,x)
        winding=33.13 if key==25 else 41.31
        w=d*winding+theta/(2*np.pi)
        w+=.459*np.sin(7.3*x+key+1.8*d)+.293*np.sin(11.23*y-3.4*x)+.134*np.cos(17.1*x+19.2*y)
        w+=.066*slub+.025*fleck+.134*bloom
        # Interpolate yarn tension over a few turns. Keep the integer
        # winding of the spiral across the negative x axis.
        layers=d*winding+.493*np.sin(y*4+x*8)+.077*slub
        volume=np.interp(layers,np.arange(0,90,2),rng.uniform(-1,1,45)).astype('f')
        phase=(w+.16*np.sin(layers*2+1.5)*np.sin(x*6.21+4.7*y))*2*np.pi
        valley=(.5+.5*np.cos(phase))**3.74
        peak=np.cos(phase+1.97)
        colour=.866-.317*valley+.111*peak+.128*volume+.032*slub+.038*fleck+.067*fine+.041*bloom
        height=-.20*valley+.099*peak+.362*volume+.061*slub+.023*fine+.032*fleck
        metres=(.27,.27)
    elif key==24:
        # A pair of dark weft picks next to the woven-in selvedge.
        margin=np.abs(np.abs(u-.5)-.45)
        stripe=np.exp(-((margin-.048)/.0047)**2) + .62*np.exp(-((margin-.056)/.0022)**2)
        tension=fibres(5,67)
        ridge=fibres(4,183)
        colour=1.-.395*stripe+.038*tension+.046*bloom+.014*ridge+.024*fleck+.036*fine
        height=.254*tension+.092*ridge+.038*fleck+.014*fine+.111*stripe
        metres=(.541,.375)
    else:
        # The centre of the chart also serves a single loose end.
        turn=3.*u
        rib=np.cos(2*np.pi*turn)
        pitch=np.sin(2*np.pi*(v*15.+1.121*turn))
        colour=.891-.137*rib+.179*pitch+.052*fleck+.071*fine
        height=-.542*rib+.212*pitch+.025*fleck
        metres=(.018,.13)
    raw=np.clip(linen*np.sqrt(np.maximum(colour,.075)),12,251)
    raw=cv2.resize(raw,(size,size),interpolation=cv2.INTER_AREA)
    pigment=np.repeat(np.rint(raw).astype('u1')[:,:,None],3,axis=2)
    pbr=size//2
    height=cv2.resize(height,(pbr,pbr),interpolation=cv2.INTER_AREA)
    slopes=[]
    for axis,m in zip((1,0),metres):
        diff=(np.roll(height,1,axis)-np.roll(height,-1,axis))*.5
        slopes.append(diff*(.001*pbr/m))
    normal=np.stack(slopes,axis=2)
    normal/=np.sqrt(1.+(normal*normal).sum(axis=2,keepdims=True))
    relief=np.zeros((pbr,pbr,4),'u1')
    relief[:,:,:2]=np.rint(128+normal*127).clip(0,255)
    relief[:,:,2]=207
    return pigment,relief


def bake_textiles(data, folder, publish, image):
    models = data['models']
    source = models.get('MerchantStands')
    crate = models.get('PlankBox')
    counter = models.get('OilTable')
    atlas = data['atlas']
    names = [r['name'] for r in data['surfaces']]
    if (not source or not crate or not counter or any(k in models for k in EXTRA)
            or atlas['count'] + len(WEAVES) > 256
            or any(f'Bolt{k}_{dye}' in names for k in WEAVES for dye in CLOTH + ('Rope',))
            or not set(CLOTH + ('Rope', 'Wood', 'Char', 'Setts')).issubset(names)):
        print('Keeping the source market stock for this district.')
        return
    rows = []
    finishes = {}
    for j, key in enumerate(WEAVES):
        finishes[key] = {}
        for name in (('Rope', 'Flax') if key == 26 else CLOTH):
            i = names.index(name)
            finishes[key][i] = len(names) + len(rows)
            dye = data['surfaces'][i]['rgb']
            if key in (25, 27):
                dye = [.884*c+s for c, s in zip(dye, [.046, .035, .024])]
            rows.append(dict(data['surfaces'][i], name=f'Bolt{key}_{name}', rgb=dye, layer=atlas['count']+j))

    brief = dict(folder=str(folder), source=source, crates=crate['instances'], tables=counter['instances'],
                 names=names, finishes=finishes)
    process = subprocess.run(['node', str(MESH)], input=json.dumps(brief).encode(),
                             stdout=subprocess.PIPE, check=True)
    result = json.loads(process.stdout)
    if not result:
        print('Market layout changed. Keeping the original displays and their supports.')
        return
    for model in result['models'].values():
        for level in model['levels']:
            raw = base64.b64decode(level.pop('content'))
            level['id'] = digest(raw)
            level['kb'] = (len(gzip.compress(raw, 4, mtime=0))+1023)//1024
            publish('models/'+level['id']+'.bin.gz', raw)

    size = atlas['size']
    resolution = max(1024, size)
    fabric = image('Linen_C', resolution)[:, :, 0].astype('f')
    # Match the district packer's attenuation from Linen_M's occlusion.
    cavity = image('Linen_M', resolution)[:, :, 0].astype('f')/255.
    yarn = fabric*(.52+.48*cavity)
    pigment, relief = zip(*(plate(size, yarn, k) for k in WEAVES))
    art = Image.fromarray(np.concatenate(pigment))
    stream = io.BytesIO()
    art.save(stream, 'WEBP', quality=97, method=5, exact=True)
    raw = stream.getvalue()
    colour = 'materials/'+digest(raw)+'.webp'
    publish(colour, raw)
    raw = np.stack(relief).tobytes()
    normal = 'materials/'+digest(raw)+'.bin'
    publish(normal+'.gz', raw)

    # Appending the rows keeps all existing material indices, including the
    # resident palettes. The original models stay available for comparisons.
    data['textiles'] = dict(version=1, source=dict(MerchantStands=source, PlankBox=crate),
                            added=EXTRA, layers=atlas['count'], surfaces=len(names))
    atlas['chunks'].append(dict(first=atlas['count'], count=len(WEAVES), color=colour, pbr=normal))
    atlas['count'] += len(WEAVES)
    data['surfaces'].extend(rows)
    models.update(result['models'])
    matched = set(result['boxes'])
    models['MarketBoxes'] = dict(crate, levels=crate['levels'][:1],
                                 instances=[p for i, p in enumerate(crate['instances']) if i in matched])
    models['PlankBox'] = dict(crate, instances=[p for i, p in enumerate(crate['instances']) if i not in matched])
    print('Fitted the market cloth to six crates and one trestle.')
