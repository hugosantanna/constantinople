"""Flat geometry tests on proposed stations. No collision, lighting or runtime test."""
from bank import *
def footprints(lots,nodes,towers):
    built={k:Polygon(q['apron']).union(Polygon(q['landing']))for k,q in lots.items()}
    walls={k:LineString([[r['x'],r['y']]for r in nodes if r['run']==k]).buffer(1.29)for k in ['West','East']}
    stands={}
    for r in towers:
        p=np.array([r['x'],r['y']]);U=vector(r['yaw']);V=vector(r['yaw']-90)
        stands[r['id']]=Polygon([p+i*r['span']*.5*U+j*r['depth']*.5*V for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    vessels={k:Polygon(loop(r['station'],q['u']-q['length']*.5,q['u']+q['length']*.5,q['v']-q['beam']*.5,q['v']+q['beam']*.5))for k,r in lots.items() if (q:=r.get('hull'))}
    return built,walls,stands,vessels
def gap(x,y):
    values=[]
    for k,r in x.items():
        for j,m in y.items():
            if x is not y or k!=j:values.append((r.distance(m),k,j))
    d,a,b=min(values)
    return dict(clear_m=round(d,4),id1=a,id2=b)
def distances(lots,nodes,towers,lamps):
    a,b,c,d=footprints(lots,nodes,towers)
    dims=[]
    for k,q in lots.items():
        u,v=np.asarray(q['u_axis']),np.asarray(q['v_axis'])
        dims.append(abs(u@v))
        for r in q['sheds']:
            w=np.array(r['walls'])
            dims.extend([abs(np.linalg.norm(w[0]-w[1])-r['width']),abs(np.linalg.norm(w[1]-w[2])-r['depth'])])
    return dict(
        plinth_to_wall=gap(a,b),plinth_to_tower=gap(a,c),plinths=gap(a,a),boats=gap(d,d),boats_to_pier=gap(d,a),
        barrier_clearance=gap({**a,**b,**c,**d},{'barrier':LOCK}),
        axis_or_dimension_max_error=round(float(max(dims)),7),
        largest_lamp_error_px=max(abs(l['paint_px']-l['view_px'])for l in lamps if l['paint_px']),
        counts=dict(yards=len(a),sheds=sum(len(q['sheds'])for q in lots.values()),moored=len(d),towers=len(c),gates=sum(r['gate']for r in towers),
                    spans=len(nodes)-2,lights=len(lamps),lights_in_view=sum(1 for r in lamps if r['view_px']!='')))
if __name__=='__main__':
    a,n,t,l=publish()
    print(distances(a,n,t,l))
    aa,bb,cc,dd=footprints(a,n,t)
    for k,m in aa.items():
        for j,q in {**bb,**cc}.items():
            if q.distance(m)<1.5:print('Review',k,j,q.distance(m))
