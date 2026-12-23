"""Shared inputs and helpers. Blender 5.3 Python only (bpy, mathutils, numpy). Paths are relative to this file."""
import csv, json, math, os
import numpy as np
SOURCE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(SOURCE)
DRAW=os.path.normpath(os.path.join(ROOT,'..','..','drawings','v1')); SITE=os.path.normpath(os.path.join(ROOT,'..','..','Site'))
MASTER=os.path.join(ROOT,'GoldenHorn_v2.blend')
def rows(n):
    out=[]
    for r in csv.DictReader(open(os.path.join(DRAW,'schedules',n+'.csv'),encoding='utf-8-sig')):
        for k,v in r.items():
            try: r[k]=float(v)
            except ValueError: pass
        out.append(r)
    return out
def load(*p): return json.load(open(os.path.join(*p),encoding='utf-8-sig'))
def B(x,y,h): return (float(x),-float(y),float(h))      # the single reflection of game Y
EYES={r['origin']:B(r['x'],r['y'],r['h']) for r in rows('Eyes')}
EYES['Ridge389']=B(-1327.91015,-1430.24784,37.76046)       # rider's eye on the real road, Rise/sketches/v1/Ride.csv
_z=np.load(os.path.join(DRAW,'measurements','Contours.npz')); GX,GY,GH=_z['x'],_z['y'],_z['h']
def ground(x,y):
    """Bilinear Contours height at a BLENDER x, y."""
    u=np.clip((np.asarray(x,float)-GX[0])/8,0,len(GX)-1.001); v=np.clip((-np.asarray(y,float)-GY[0])/8,0,len(GY)-1.001)
    i=u.astype(int); j=v.astype(int); a=u-i; b=v-j
    return GH[j,i]*(1-a)*(1-b)+GH[j,i+1]*a*(1-b)+GH[j+1,i]*(1-a)*b+GH[j+1,i+1]*a*b
def yaw(eye,p): return math.degrees(math.atan2(-(p[1]-eye[1]),p[0]-eye[0]))     # game yaw
def pitch(eye,p): return math.degrees(math.atan2(p[2]-eye[2],math.hypot(p[0]-eye[0],p[1]-eye[1])))
ASSET='GOLDEN_HORN_ASSET'; STAGE='STAGING_DO_NOT_EXPORT'
TIES='GOLDEN_HORN_TIES'; DRAW2=os.path.normpath(os.path.join(ROOT,'..','..','drawings','v2')); BASE=os.path.normpath(os.path.join(ROOT,'..','v1','GoldenHorn_v1_wider.blend'))
def ends():
    out={'West':[],'East':[]}
    for r in csv.DictReader(open(os.path.join(DRAW2,'Ends.csv'),encoding='utf-8-sig')): out[r['run']].append({k:(v if k in('run','mark') else float(v) if v else None) for k,v in r.items()})
    return out
