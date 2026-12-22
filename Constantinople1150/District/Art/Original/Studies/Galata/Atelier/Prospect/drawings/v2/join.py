"""Two original 2D tie-in studies. All heights H from the local sea datum.
No output outside this directory. The v1 drawing package is an input.
"""
import argparse,csv,hashlib,json,math,sys
from pathlib import Path
import numpy as np
import shapely as sh
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import unary_union
OUT=Path(__file__).resolve().parent
PRIOR=OUT.parent/'v1'
SITE=OUT.parents[1]/'Site'
PLAN=PRIOR/'schedules'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def emit(name,obj):(OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=1,allow_nan=False)+'\n',encoding='utf8')
def table(name,records):
    with (OUT/name).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,list(records[0]),lineterminator='\n')
        w.writeheader();w.writerows(records)
def scan(p,exclude=()):
    with p.open(encoding='utf-8-sig') as f:
        return [{k:(v if k in exclude else float(v))for k,v in r.items()}for r in csv.DictReader(f)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def neat(a):return np.round(np.array(a,dtype=float),7).tolist()
def ran(a):return neat([min(a),max(a)])
def norm(a):return np.linalg.norm(a,axis=-1)
def unit(d):return d/norm(d)
def side(d):return np.array([-d[1],d[0]])
def vec(a):
    a=math.radians(a)
    return np.array([math.cos(a),math.sin(a)])
def angle(d):return math.degrees(math.atan2(d[1],d[0]))
def yaw(p,e):return angle(p-e[:2])
def rowxy(r):return np.array([r['x'],r['y']])
def order(x):return x/abs(x)
def coords(v):return np.asarray(v.exterior.coords)[:-1]
def matrix(a):return np.stack([vec(a),vec(a+90.)])
B=read(SITE/'Barrier.json')
K=next(r for r in B['Actors']if r['model']=='Kentenarion')
X,Y,Z,A=K['pose'][:4]
O=np.array([X,Y]);M=matrix(A);U,V=M
LEVEL=B['Sea']
EYES={k:np.array([x,y,z-LEVEL])for k,(x,y,z)in read(SITE/'Eyes.json').items()}
NODES=scan(PLAN/'Curtain.csv',['run'])
OLD={name:[r for r in NODES if r['run']==name]for name in ['West','East']}
END={1:(OLD['West'][-1],OLD['West'][-2]),-1:(OLD['East'][0],OLD['East'][1])}
WD=2.42
LAP=.24
def wxy(a):return O+np.asarray(a)@M
def local(a):return (np.asarray(a)-O)@M.T
def station(s,j,u,v):
    """Head of each return is F.sub(8.571,s*6.03,0,s*4.7).
    All offsets rotate in the subframe, including the .419 m stagger.
    """
    return wxy([8.571,6.03*s])+np.array([j*.419+u,s*(8.1+j*16.2)+v])@matrix(A+4.7*s)
def returns():
    data=[]
    for s,name in [(1,'W'),(-1,'E')]:
        for j in range(3):
            p=station(s,j,0,0);axis=vec(A+4.7*s+90*s)
            top=8.406-.119*j
            data.append(dict(id='R'+name+str(j+1),side=s,j=j,centre=neat(p),yaw=round(A+4.7*s,5),
                direction=neat(axis),rubble=neat([station(s,j,u,v)for u,v in [(-1.3195,-8.115),(1.3195,-8.115),(1.3195,8.115),(-1.3195,8.115)]]),
                start=neat(p-axis*8.115),outer=neat(p+axis*8.115),h_base=-3.814,h_body=round(top,5),
                h_sill=round(top+.026,5),h_merlon=round(top+1.539,5)))
    return data
def joinring(points,width):
    t=np.diff(np.array(points),axis=0);t=t/norm(t)[:,None]
    offset=[side(t[0])]
    for a,b in zip(t,t[1:]):
        offset.append(side(a+b)/(1.+a@b))
    offset.append(side(t[-1]))
    offset=np.array(offset)*width*.5
    return np.array(points)+offset,np.array(points)-offset
def slab(l,r):return Polygon(np.vstack([l,r[::-1]]))
def rect(p,q,width):
    a,b=joinring([p,q],width)
    return slab(a,b)
def make(s):
    # Start just inside the old return, end just inside the v1 wall.
    name='West'if s==1 else'East'
    x,y=END[s];k=station(s,2,0,s*8.115);b=rowxy(x)
    d=vec(A+4.7*s+90*s);e=unit(b-rowxy(y))
    i=k+d*1.85;o=b+e*1.85
    bearing=unit(o-i);run=norm(o-i)
    # The riser at 0.32 clears both the band and wall-walk lip.
    seq=[('A',k-LAP*d),('B',k),('C',k+.32*d),('D',i),('E',i+run*.46*bearing),('F',i+run*.70*bearing),('G',o),('H',b),('I',b-LAP*e)]
    p=np.stack([z for _,z in seq]);l,r=joinring(p,WD)
    at=np.cumsum(np.r_[0,norm(np.diff(p,axis=0))])-LAP
    htop=[8.12,8.12,9.65,9.65,x['crown']-.06,x['crown']-.06,x['crown']-.06,x['crown']-.06]
    low=[-1.36]*8 if s==1 else [-4.90]*4+[-2.74,-1.48,-1.48,-1.48]
    rows=[]
    for j,((code,m),left,right)in enumerate(zip(seq,l,r)):
        rows.append(dict(run=name,mark=code,along=round(float(at[j]),6),x=round(m[0],7),y=round(m[1],7),plusX=round(left[0],7),
                         plusY=round(left[1],7),minusX=round(right[0],7),minusY=round(right[1],7),
                         forward_H=round(htop[j],4)if j<8 else None,forward_toe=low[j] if j<8 else None))
    poly=slab(l,r);host=rect(b,rowxy(y),x['width']);old=Polygon(next(t['rubble']for t in returns()if t['side']==s and t['j']==2))
    assert poly.is_valid and host.is_valid and old.is_valid
    assert abs(poly.intersection(host).area-WD*LAP)<.00001
    assert abs(poly.intersection(old).area-WD*LAP)<.00001
    assert all(slab(l[j:j+2],r[j:j+2]).is_valid for j in range(len(l)-1))
    assert abs(sum(slab(l[j:j+2],r[j:j+2]).area for j in range(len(l)-1))-poly.area)<.0001
    return dict(id='K-'+name[0],host=name,s=x['station'],face_centres=neat([k,b]),axis_gap=round(float(norm(b-k)),6),
          nearest_rubble_m=round(host.distance(old),6),clear_path=round(float(at[-2]),6),cut_length=round(float(at[-1]+LAP),6),
          end_lap=LAP,old_wall_H=x['crown'],old_return_H=8.168,old_merlons_H=9.707,width=WD,
          width_insets_m=[.1095,.08],old_wall_lap_m2=round(poly.intersection(host).area,6),old_return_lap_m2=round(poly.intersection(old).area,6),
          plan=neat(coords(poly)),sections=rows,leg_yaws=neat([angle(d),angle(bearing),angle(-e)]))
def section(q,j):
    t=q['sections'][j:j+2]
    return Polygon([[z['plusX'],z['plusY']]for z in t]+[[z['minusX'],z['minusY']]for z in reversed(t)])
def watch():
    return Polygon(wxy([[.0015,-6.0565],[12.0225,-6.0565],[12.0225,6.0565],[.0015,6.0565]]))
def arms():
    return [make(s)for s in [1,-1]]
def origin_plan():
    return dict(reference='Church metres. X and Y in game, H above sea. Map to Blender (X,-Y,H) once.',
              source_version='Unchanged Working Harbour issue 1',
              design='Two curtain ties only. A and I are buried ends. B and H are existing stone faces. Each forward level applies up to the next station. Keep paired plan edges exactly at mitres.',
              width=WD,lap=LAP,base_crest_notch_H=8.12,new_parapet_H=9.65,wall_crest_inset=.06,
              materials=['TideRubble','TideOldBrick','TideLimestone','TideRedBrick'],
              retained={'tower':'Kentenarion','pose':K['pose'],'sea_game_z':LEVEL,'lookout_core':neat(coords(watch())),
                        'old_returns':returns(),'old_wall_ends':[END[s][0] for s in [1,-1]]},ties=arms())
if __name__=='__main__':
    emit('Overlay.json',origin_plan())
    table('Ends.csv',[z for q in arms() for z in q['sections']])
    for q in arms():print(q['id'],q['axis_gap'],q['nearest_rubble_m'],q['clear_path'],q['cut_length'],q['leg_yaws'])
