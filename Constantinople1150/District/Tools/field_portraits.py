"""Native camera checks at speaking distance. Use the real street rigs."""
import struct
from math import radians, degrees, cos, sin, atan2
import json
import numpy as np
from stonework import DATA, OUT, inspection, stop

# Prioritize stationary people. Side angles avoid their partners' shoulders.
SUBJECTS=(
    ('Buyer','Drawloom Buyer',-31),('Dyer','Drawloom Dyer',34),
    ('Spinner','Well Spinner',32),('Carver','Masons Carver',-32),
    ('Gardener','Masons Gardener',34),('Reader','Meeting Reader',36),
    ('Clerk','Traders Clerk',33),('Widow','Statue Widow',-26),
    ('Spice','Patrons Spice',-30),('Guest','Gate Guest',36),
    ('Potter','Yarn Potter',27),('Seller','Yarn Seller',-41),
    ('Pilgrim','Narthex',-21),('Courier','Sentinel',27),
    ('Shade','Traders Clerk',-24,True),('Evening','Meeting Guest',-35,True))

def repairs():
    # Use positions in metres, with the native 1.699 m camera offset.
    views=(
        ('Yard',10.9217,156.5499,5.8954,-18.3105,-37.8494),
        ('Door',-11.3525,157.5903,1.2465,-5.8961,35.1825),
        ('Tile',-14.6302,53.4787,11.7757,-31.119,-135.5333),
        ('Wall',0.3401,62.968,36.2347,-34.4244,-89.2075),
        ('Shop',-139.6238,95.6654,5.7193,-8.8432,-133.3722),
        ('Corner',-86.5973,135.5157,4.6946,10.578,135.5775),
        ('EastPier',10.7733,-10.0807,17.007,7.4723,-55.9056),
        ('WestPier',-23.6662,-4.3229,16.9164,3.1626,-54.9069),
    )
    inspection('RepairFlight',[stop(label,x,y,z-1.699,pitch,yaw,2.1)+[82.]
                               for label,x,y,z,pitch,yaw in views])

def cameras(records,visits,people):
    repairs()
    from ensemble import PERSON
    book={r['label']:v for r,v in zip(records,visits,strict=True)}
    shots=[]
    for key,name,angle,*night in SUBJECTS:
        raw=book[name]
        model,_,day,n,yaw,_,_,_,scale,_,_=struct.unpack_from('<4i7f',raw)
        x,y,z=np.array(struct.unpack_from('<3f',raw,44))*.01
        assert n==1 and not (day and night),name
        rec=people[model]
        with (DATA/(rec['key']+'.person')).open('rb') as f:
            version,bones,_,_=struct.unpack('<4i',f.read(16))
            assert version==115071
            f.seek(48*bones,1)
            nv,nf=struct.unpack('<2i',f.read(8))
            v=np.fromfile(f,PERSON,nv)['corner']['pos']
            t=np.fromfile(f,'<i4',nf*4).reshape((-1,4))
        iris=rec['materials'].index('Iris')
        face=v[np.unique(t[t[:,3]==iris,:3])]
        centre=face.mean(axis=0)*scale
        a=radians(yaw+angle)
        focus=np.array([x+cos(radians(yaw))*centre[1],y+sin(radians(yaw))*centre[1],z+centre[2]-.041])
        eye=focus+np.array([.942*cos(a),.942*sin(a),.047])
        shots.append(stop(key,eye[0],eye[1],eye[2]-1.699,-degrees(atan2(.047,.942)),
                          yaw+angle+180.,2.5 if not shots else 1.66,True,bool(night))+[43.])
    inspection('FaceFlight',shots)
    return shots

if __name__=='__main__':
    records=json.loads((OUT/'Neighbours.json').read_text('utf8'))
    people=json.loads((DATA/'world.json').read_text('utf8'))['people']
    raw=(DATA/'Visits.regiapath').read_bytes()
    rows=[]
    off=8
    for rec in records:
        n=struct.unpack_from('<i',raw,off+12)[0]
        rows.append(raw[off:off+44+20*n])
        off+=44+20*n
    print(len(cameras(records,rows,people)),'in-game face views')
