"""A plan of the walkable lower floor for the corner map.

Slice the collision mesh just above the floor. Flood from the centre bay
to keep the solid piers, the tombs and the two screens out of the route.
"""
import json
import cv2
import numpy as np
from PIL import Image, ImageDraw
from stonework import DATA, VERTEX, TESTS
import grove_crypt as crypt
from grove_site import X, Y

# The top of the square lies 2 m before the door. Keep the two flights
# at the same scale as the hall and leave room for the direction arrow.
SPAN = 40.
SIZE = 1024
SCALE = SIZE/SPAN
ORIGIN = np.array([X-SPAN/2,Y-2.])


def projection():
    return 'constexpr float CryptX=%.3ff,CryptY=%.3ff,CryptSpan=%.2ff;\n'%(*ORIGIN,SPAN)


def pixel(x,y):
    return round(SIZE*.5+x*SCALE), round((y+2.)*SCALE)


def floor_mask():
    file = DATA/'GroveCryptVaultsBody.regia'
    version, n, faces, _ = np.fromfile(file, dtype='<i4', count=4)
    if version != 115023:
        raise ValueError('Unknown collision mesh format')
    vertices = np.fromfile(file, dtype=VERTEX, count=n, offset=16)['pos']
    index = np.fromfile(file, dtype='<i4', count=4*faces, offset=16+n*VERTEX.itemsize)
    triangles = vertices[index.reshape(-1,4)[:,:3]].astype(float)
    z = crypt.FLOOR+.412
    cuts = np.zeros((SIZE,SIZE),dtype=np.uint8)
    for face in triangles[(triangles[:,:,2].min(1)<z) & (triangles[:,:,2].max(1)>=z)]:
        points = []
        for p,q in zip(face,face[[1,2,0]]):
            if (p[2]<z) != (q[2]<z):
                u = (z-p[2])/(q[2]-p[2])
                points.append(pixel(*(p[:2]+u*(q[:2]-p[:2]))))
        cv2.line(cuts,*points,1,2)
    # Close the stair portal before finding the connected floor.
    cv2.line(cuts,pixel(-2.6,14.23),pixel(2.6,14.23),1,2)
    cv2.floodFill(cuts, None, pixel(0,18), 2)
    plan = np.uint8(cuts==2)
    if not 310 < plan.sum()/SCALE**2 < 415:
        raise ValueError('Check the outside walls of the lower map')
    half, near, _ = crypt.OPENING
    cv2.rectangle(plan,pixel(-half+.145,near),pixel(half-.145,14.73),1,-1)
    # Both circuits and their approaches must lie in the connected area.
    for name in ('CryptWalk','CryptNight'):
        stops = json.loads((TESTS/(name+'.json')).read_text('utf8'))['stops']
        for a,b in zip(stops,stops[1:]):
            for x,y,z in np.linspace(a[1:4],b[1:4],80):
                if z >= -13.:
                    continue
                u,v = pixel(x-X,y-Y)
                if not (0<=u<SIZE and 0<=v<SIZE and plan[v,u]):
                    raise ValueError(f'{name} leaves the lower map at {x:.2f}, {y:.2f}')
    return plan


def chart():
    mask = floor_mask()
    distance = cv2.distanceTransform(1-mask, cv2.DIST_L2, 5)
    art = Image.new('RGB',(SIZE,SIZE),'#102829')
    draw = ImageDraw.Draw(art)
    for side in (-1,1):
        for k in range(3,10):
            x = side*k*2.1
            draw.line((pixel(x,1),pixel(x,36.)),fill='#183333',width=2)
    for k in range(2,37,3):
        draw.line((pixel(-19.,k),pixel(19.,k)),fill='#183333',width=2)
    for d,col in ((.89,'#a98052'),(.74,'#3d3a31'),(.25,'#735835'),(0.,'#ead8ae')):
        art.paste(col, (0,0,SIZE,SIZE), Image.fromarray(np.uint8(distance<=d*SCALE)*255))
    # Distinguish the stair from the floor, with a gap at the landing.
    for start in (crypt._START, crypt._LOWER):
        for j in range(crypt._COUNT):
            y = start+j*crypt._TREAD
            draw.line((pixel(-1.95,y),pixel(1.95,y)),fill='#89643d',width=4)
    for y in (18.,25.,32.):
        for x in (-7.,0.,7.):
            def diamond(r):
                return [pixel(x-r,y),pixel(x,y-r),pixel(x+r,y),pixel(x,y+r)]
            draw.polygon(diamond(.94), fill='#a87c48')
            draw.polygon(diamond(.68), fill='#f5e7c9')
    # A turquoise chevron directs the player up to the street.
    draw.line([pixel(-1.8,.99),pixel(0,-.45),pixel(1.8,.99)], fill='#6adacc',width=16,joint='curve')
    return art.resize((512,512),Image.Resampling.LANCZOS)


def bake(folder):
    chart().save(folder/'CryptPlan.png',compress_level=3)
