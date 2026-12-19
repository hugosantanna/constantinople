"""Inhabitants of the lane. Clothes, builds, poses and faces keyed by address."""
from dataclasses import replace,asdict
import json, random,struct
from pathlib import Path
import ensemble
from households import seed
from wardrobe import TAILORS
from motion import LR,Pose,angle,motion,ease
from stonework import OUT,DATA,surfaces,digest,writebytes,emit
from math import pi,sin,cos
import numpy as np

DYES=(0x925739,0x733d34,0xaa7249,0x446053,0x746747,0xb78954,
      0x66424e,0x6e7d76,0x9a7034,0x3b5364,0x755846,0xb5a47d,
      0x77534f,0x465743,0x855937,0x664c3e,0x4f565d,0x675667,0x8e7352)
SCARVES=(0xddd0af,0xae7755,0xc29a56,0x3d4e55,0x8d6256,0xd0b683,0x79724d)
TRIM=(0xc2a26c,0x925435,0xb9a274,0x5b453b,0xaf9346,0xd5bd85)
def cut(member,h):
    k=member['id']
    base=TAILORS[member['model']]
    rng=random.Random(seed(k,'cut'))
    years=max(22,min(67,base.years+rng.randrange(-12,12)))
    richer=h['means']=='wealthy'
    female=base.portrait%2==1
    hair=rng.choice([0x35271b,0x392a20,0x653e22,0x5d4435,0x241e1c] if years<52 else [0x918879,0x584e43,0x726457])
    return replace(base,key='Lane_%08x'% (seed(k,'face')%2**32),years=years,
        portrait=((5 if female else 4) if years>53 else rng.choice([1,3,7] if female else [0,2,6])),
        height=round(base.height*rng.uniform(.973,1.029),4),dye=rng.choice(DYES),
        mass=rng.uniform(.015,.33),hair=hair,trim=rng.choice(TRIM),
        scarf=rng.choice(SCARVES) if base.scarf else 0,
        hat=rng.choice(SCARVES) if base.hat else 0,
        cloak=rng.choice(DYES) if base.cloak else 0,border=richer or (h['means']=='comfortable' and base.border),
        beard=(rng.uniform(.18,.68) if not female and rng.random()<.63 else 0.),
        purse=richer or base.purse)

def inhabitants(rows):
    for r in sorted((r for r in rows if r.get('household')),key=lambda r:r['household']['key']):
        h=r['household']
        for i,member in enumerate(h['members']):
            yield r,h,i,member

def work_pose(rig,phase,task):
    # Balance from the pelvis with both soles planted. The right and left
    # hands pass the invisible centre line on alternate beats at a loom.
    a=rig.a
    k=rig.k
    p=Pose(rig)
    u=phase*2.*pi
    slow=sin(u)
    beat=.5-.5*cos(2*u)
    ankles=[]
    for s,g in LR:
        ankles.append(np.array([.124*k*g,.012*k+.062*k*g,a.joint('foot'+s)[2]+.012*k]))
    garden=task in ('poultry','vegetables','draw')
    loom=task=='weaving'
    tilt=(18+9*beat if garden else 8+3*beat if loom else 12+4*beat)
    p.bone('pelvis',angle(-5*slow)@angle(-tilt*.17,'X'),np.array([.027*slow,-.038,-.041-.023*beat])*k)
    p.bone('spine_01',angle(-tilt*.53,'X'))
    p.bone('spine_02',angle(4*slow)@angle(-tilt*.31,'X'))
    p.bone('spine_03',angle(4.3*sin(u+.47)))
    p.look(-9.*sin(u+.51),-13.-5*beat+(11 if loom else 0),2.*slow,
            3.*sin(3*u),ease((phase-.32)/.016)*(1.-ease((phase-.336)/.021)))
    p.legs(ankles,10.,[0.,0.])
    for i,(s,g) in enumerate(LR):
        swing=.5+.5*sin(2*u+g*1.193+.39)
        if loom:
            p.arm(s,g,28.+swing*24,74.-swing*31,17.+5.*slow,22.+slow*10.,
                  roll=32.,curl=43.+9.*beat,wrist=-8.)
        elif garden:
            if i==0:
                p.arm(s,g,4.+swing*7,67.+swing*7,23.,39.,roll=-60.,curl=37.,wrist=-4.)
            else:
                p.arm(s,g,5.+swing*22,63.-swing*37,18.+swing*6.,39.-swing*28.,
                      roll=36.*swing,curl=44.-swing*32.,wrist=-19.*swing)
        else:
            p.arm(s,g,9.+swing*14,51.-19.*swing,16.,23.+slow*7*g,roll=46.,
                  curl=28.+12.*swing,wrist=-12.-7.*beat)
    for j in range(8):
        p.bone('fold_'+str(j),angle(3.*sin(j*pi/4)+1.8*slow,'X'))
    return p.solve()

def record(rows):
    # Keep the 20 street rigs and bakery cache independent. Neighbourhood
    # meshes and clips are cached per address so a new block or changed
    # clothes do not require rebaking every face in the city.
    folder=OUT/'Households'
    folder.mkdir(exist_ok=True,parents=True)
    here=Path(__file__).parent
    code=digest(b''.join((here/f).read_bytes() for f in (
        'neighbours_cast.py','wardrobe.py','ensemble.py','motion.py','tailor.py','figure.py')))
    people=[];keys=set()
    for r,h,i,m in inhabitants(rows):
        design=cut(m,h)
        name=design.key
        if name in keys:raise ValueError('duplicate identity')
        keys.add(name)
        task=m['role'] if i else h['trade']
        sig=digest((code+json.dumps(asdict(design),sort_keys=True)+task).encode())
        meta=folder/(name+'.json');track=folder/(name+'.anim');model=DATA/(name+'.person')
        cached=json.loads(meta.read_text('utf8')) if meta.exists() else {}
        if cached.get('request')!=sig or not model.exists() or not track.exists():
            from bakers import track as encode
            o=design()
            rec=ensemble.rig_mesh(o)
            motionbytes=(struct.pack('<if',len(o.rig.H),o.rig.stride*100.)+ensemble.clips(o)
                         +encode(task,84,4.52,lambda t:work_pose(o.rig,t,task))
                         +encode('well',66,3.74,lambda t:work_pose(o.rig,t,'draw')))
            writebytes(track,motionbytes)
            cached=dict(request=sig,rec=rec,task=task,
                  materials={k:surfaces[k] for k in rec['materials']},motion=digest(motionbytes))
            emit(meta,cached)
        rec=cached['rec']
        assert digest(model.read_bytes()+json.dumps(rec['materials']).encode())==rec['hash']
        assert digest(track.read_bytes())==cached['motion']
        surfaces.update(cached['materials'])
        people.append((rec,track))
    return people

def append_library(people,extras):
    raw=(DATA/people['motions']).read_bytes()
    magic,n=struct.unpack_from('<ii',raw)
    assert magic==115077 and n==len(people['people'])
    if extras:
        people['people'].extend(rec for rec,path in extras)
        people['motions']='Inhabitants.regiaanim'
        # 115078 retains the standard actors, then the original 6-clip
        # visitor and a final group with 5 clips per household member.
        content=struct.pack('<iii',115078,n+len(extras),n)+raw[8:]
        writebytes(DATA/people['motions'],content+b''.join(t.read_bytes() for _,t in extras))
    return people

if __name__=='__main__':
    sample=json.loads((OUT/'Stages'/'Blocks.json').read_text('utf8'))
    people=record(sample['parcels'])
    print(len(people),'neighbours ready')
