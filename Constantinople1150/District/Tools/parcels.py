"""Compare near house footprints including the original echelon rows.
Report walls and projected eaves separately. Depth is the minimum 2-D
translation along a normal of either rectangle needed to separate them.
This is a conservative plan test, especially when the roofs differ in height.
"""
from stonework import *
from neighbours import HOMES
from shapely.geometry import Polygon,Point,LineString
from shapely.strtree import STRtree
from shapely.ops import unary_union
from collections import Counter
def localize(x,y,a,poly):
    return [[round(u+x,4),round(v+y,4)] for u,v in (rot(xx,yy,a) for xx,yy in poly)]
def block(x,y,a,l,r,rear,front):return localize(x,y,a,[(l,rear),(r,rear),(r,front),(l,front)])
def old(actors):
    walls={(n[:-5],x,y) for n,x,y,*_ in actors if n.endswith('_Wall')}
    rows=[]
    for n,x,y,z,yaw,sx,sy,sz,*rest in actors:
        if not re.fullmatch(r'Domus_\d+',n):continue
        k=int(n[6:]);w,d,count,b,u,l,t=HOMES[k]
        w=w*.5*sx;d=d*sy;over=(.366+.041*(k%4));front=(l+max(0,count-1)*.127)*sy
        volume=block(x,y,yaw,-w,w,-d,0.)
        top=block(x,y,yaw,-w-over*sx,w+over*sx,-d-over*sy,front+over*sy)
        door=0 if t in ('arch','low') else (-1 if k%2 else 1)*(w-sx*1.619)
        entry=localize(x,y,yaw,[(door,.246),(door,1.981)])
        rows.append(dict(name=f'{n}_{len(rows):03}',model=n,home=k,stage=(n,x,y) not in walls,origin=[x,y,z,yaw],width=2*w,depth=d,stretch=sx,scale=sz,plan=volume,roof=top,entry=entry,kind='hip'))
    return rows
def penetration(a,b):
    out=999.
    for pts in (a,b):
        e=np.diff(pts,axis=0)[:2]
        ns=e[:,::-1]*[1,-1]/np.linalg.norm(e,axis=1)[:,None]
        one=a@ns.T;two=b@ns.T
        out=min(out,float(np.min(one.max(0)-two.min(0))),float(np.min(two.max(0)-one.min(0))))
    return round(out,4)
def checks(rows,field):
    outlines=[Polygon(row[field]) for row in rows]
    tree=STRtree(outlines)
    result=[]
    for i,p in enumerate(outlines):
        for j in tree.query(p,predicate='intersects'):
            if j<=i:continue
            area=p.intersection(outlines[j]).area
            if area<.002:continue
            depth=penetration(np.array(rows[i][field]),np.array(rows[j][field]))
            if depth>.002:result.append([i,int(j),round(area,4),depth])
    return sorted(result,key=lambda t:-t[-1])
def thresholds(rows):
    plan=[Polygon(r['plan']) for r in rows]
    tree=STRtree(plan)
    bad=[]
    for i,row in enumerate(rows):
        if not row['entry']:continue
        swept=LineString(row['entry']).buffer(.339,cap_style=2)
        for j in tree.query(swept,predicate='intersects'):
            if i!=j:bad.append([i,int(j),round(swept.intersection(plan[j]).area,4)])
    return bad
def survey(rows,file):
    r=dict(walls=checks(rows,'plan'),eaves=checks(rows,'roof'),doors=thresholds(rows),parcels=rows)
    print('Near houses',len(rows),'solid',sum(not x['stage'] for x in rows),'template widths stretched over 15%',sum(abs(x['stretch']-1.)>.150001 for x in rows),'bounds', [round(f(x['stretch'] for x in rows),3) for f in (min,max)])
    print('Roofs',dict(Counter(t['kind'] for t in rows)),'blocked forward door strips',len(r['doors']))
    for k,depth in [('walls',.3),('eaves',1.)]:
        pairs=r[k]
        print(k,'all',len(pairs),'deeper than',depth,'m',sum(d>depth for a,b,c,d in pairs),'area over',depth,'m2',sum(c>depth for a,b,c,d in pairs),'area sum',round(sum(c for a,b,c,d in pairs),3))
        for a,b,c,d in pairs[:4]:
            print(' ',a,b,'depth',d,'area',c,'at',tuple(round(k,1) for k in rows[a]['origin'][:2]))
    emit(file,r)
    return r
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--before',action='store_true')
    parser.add_argument('--out',type=Path,default=OUT/'Parcels.json')
    args=parser.parse_args()
    base=(OUT/'61_Doors'/'Scene') if args.before else DATA
    world=json.loads((base/'world.json').read_text('utf8'))
    plots=world['parcels'] if 'parcels' in world else old(world['actors'])
    survey(plots,args.out)
