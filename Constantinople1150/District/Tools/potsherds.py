"""Offline cuts for local market pottery. Units are metres.

Keep the source texture coordinates, normals, slip and separate handles.
Plane intersections supply the edges of a darker, unglazed fracture face.
Each piece has a local pivot for Chaos. No cutting or triangulation at play time.
"""
import json
import numpy as np
import mapbox_earcut as earcut
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull,cKDTree
from shapely.geometry import Polygon
from stonework import Piece,mesh_records,digest


def labels(count,edges):
    graph=coo_matrix((np.ones(len(edges)),edges.T),shape=(count,count))
    return connected_components(graph,directed=False)[1]


def measure(tris):
    a,b,c=tris[:,:,:3].transpose(1,0,2)
    return np.einsum('ij,ij->',a,np.cross(b,c))/6.


def connected(tris):
    """Weld positions at UV seams, retaining attributes per corner."""
    points=tris[:,:,:3].reshape(-1,3)
    _,inv=np.unique(points.round(9),axis=0,return_inverse=True)
    tag=inv.reshape(-1,3)
    sides=np.stack([tag,np.roll(tag,-1,1)],axis=-1).reshape(-1,2)
    adj=labels(int(inv.max())+1,sides)[tag[:,0]]
    return [tris[adj==i] for i in np.unique(adj)]


def closed(tris):
    points=tris[:,:,:3]
    _,inv=np.unique(points.reshape(-1,3).round(9),axis=0,return_inverse=True)
    tag=inv.reshape(-1,3)
    edges=np.stack([tag,np.roll(tag,-1,1)],axis=-1).reshape(-1,2)
    a,b,c=points.transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    return (np.min(area)>1.1e-8 and measure(tris)>1.e-8 and
            len(np.unique(edges,axis=0))==len(edges) and
            len(np.unique(np.sort(edges,axis=1),axis=0))*2==len(edges))


def caps(segments,normal):
    """Match the cut loops. Through a neck or handle the section has a hole."""
    coords=np.asarray(segments).reshape(-1,3)
    _,first,inv=np.unique(coords.round(9),axis=0,return_index=True,return_inverse=True)
    points=coords[first]
    graph=[[] for _ in points]
    for a,b in inv.reshape(-1,2):
        graph[a].append(b)
        graph[b].append(a)
    if any(len(g)!=2 for g in graph):return None
    todo=set(range(len(points)))
    rings=[]
    x=np.cross(normal,np.eye(3)[np.argmin(abs(normal))])
    x/=np.linalg.norm(x)
    y=np.cross(normal,x)
    uv=points@np.stack([x,y]).T
    while todo:
        path=[]
        j=min(todo)
        while j in todo:
            todo.remove(j)
            path.append(j)
            a,b=graph[j]
            j=a if a in todo else b
        if len(path)<3:return None
        poly=Polygon(uv[path])
        if not poly.is_valid or poly.area<1.e-8:return None
        rings.append((poly,path))
    rings.sort(key=lambda item:-item[0].area)
    output=[]
    while rings:
        outer,chain=rings.pop(0)
        ends=[len(chain)]
        holes=[]
        for poly,indices in rings[:]:
            if outer.contains(poly) and not any(h.contains(poly) for h in holes):
                holes.append(poly)
                rings.remove((poly,indices))
                chain.extend(indices)
                ends.append(len(chain))
            elif outer.overlaps(poly):return None
        indices=[]
        shorter=[]
        paths={}
        # The slice crosses diagonals on planar faces. Triangulate only
        # the bends, then restore each intermediate point on its own edge.
        start=0
        for stop in ends:
            ring=chain[start:stop]
            keep=list(range(len(ring)))
            while len(keep)>3:
                xy=uv[np.asarray(ring)[keep]]
                e=xy-np.roll(xy,1,axis=0)
                turn=abs(e[:,0]*np.roll(e[:,1],-1)-e[:,1]*np.roll(e[:,0],-1))
                if turn.min()>1.5e-8:break
                keep.pop(int(np.argmin(turn)))
            for j,k in enumerate(keep):
                prev=keep[j-1]
                if k-prev!=1:
                    row=ring[prev+1:k] if prev<k else ring[prev+1:]+ring[:k]
                    if row:
                        paths[ring[prev],ring[k]]=row
                        paths[ring[k],ring[prev]]=row[::-1]
            indices.extend(ring[k] for k in keep)
            shorter.append(len(indices))
            start=stop
        selection=earcut.triangulate_float64(uv[indices],np.array(shorter,dtype=np.uint32))
        if len(selection)!=3*(len(indices)-2+2*len(holes)):return None
        pending=list(np.asarray(indices)[selection].reshape(-1,3))
        while pending:
            tri=pending.pop()
            for k in range(3):
                a,b,c=tri[k-2],tri[k-1],tri[k]
                if (a,b) in paths:
                    line=[a]+paths[a,b]+[b]
                    pending.extend((j,l,c) for j,l in zip(line,line[1:]))
                    break
            else:output.append(tri)
    pos=points[output]
    normals=np.broadcast_to(normal,pos.shape)
    return np.concatenate([pos,normals,uv[output]*4.,np.broadcast_to([168.,146.,127.,255.],pos.shape[:2]+(4,))],axis=2)


def cut(tris,point,normal):
    distance=(tris[:,:,:3]-point)@normal
    if np.min(abs(distance))<.00015:return None
    front=distance>0
    partial=np.nonzero(front.any(1)&~front.all(1))[0]
    if len(partial)<3:return None
    parts=[list(tris[~front.any(1)]),list(tris[front.all(1)])]
    segments=[]
    for t in partial:
        halves=[[],[]]
        edge=[]
        for j in range(3):
            a,b=tris[t,j-1],tris[t,j]
            if front[t,j-1]!=front[t,j]:
                m,n=distance[t,j-1],distance[t,j]
                h=(m*b-n*a)/(m-n)
                h[3:6]/=max(.00001,np.linalg.norm(h[3:6]))
                edge.append(h[:3])
                for side in halves:side.append(h)
            halves[int(front[t,j])].append(b)
        segments.append(edge)
        for side,quad in zip(parts,halves):
            for i in range(1,len(quad)-1):
                side.append([quad[0],quad[i],quad[i+1]])
    lid=caps(segments,normal)
    if lid is None:return None
    a=np.concatenate([np.asarray(parts[0]),lid])
    lid=lid[:,::-1,:].copy()
    lid[:,:,3:6]*=-1.
    b=np.concatenate([np.asarray(parts[1]),lid])
    pieces=connected(a)+connected(b)
    if not all(closed(t) for t in pieces):return None
    if min(map(measure,pieces))<.05*measure(tris):return None
    return pieces


def split(name,pos,norm,uv,faces,rgba):
    raw=np.c_[pos,norm,uv,rgba]
    pairs=cKDTree(pos).query_pairs(1.e-6,output_type='ndarray')
    tag=labels(len(pos),pairs)
    raw[:,:3]=pos[np.unique(tag,return_index=True)[1][tag]]
    source=raw[faces]
    pieces=connected(source)
    if not all(closed(t) for t in pieces):raise ValueError(name+' open source')
    # Start with the largest remaining part. Tilt the cuts to avoid a
    # regular pattern. Keep narrow pieces such as handles in one piece.
    goal=6 if np.ptp(pos,axis=0).max()<.15 else 10
    rng=np.random.default_rng(1150+sum(map(ord,name)))
    for _ in range(goal):
        if len(pieces)>=goal:break
        pieces.sort(key=measure,reverse=True)
        tris=pieces[0]
        p=tris[:,:,:3].reshape(-1,3)
        extent=np.ptp(p,axis=0)
        centre=(p.max(0)+p.min(0))*.5
        for attempt in range(25):
            axis=rng.normal(size=3)*extent**1.65
            axis/=np.linalg.norm(axis)
            point=centre+extent*rng.uniform(-.105,.105,3)
            result=cut(tris,point,axis)
            if result and len(pieces)+len(result)-1<=12:
                pieces[:1]=result
                break
        else:break
    volume=measure(source)
    if len(pieces)<5 or abs(sum(map(measure,pieces))-volume)>volume*.0001:
        raise ValueError(name+' invalid section volumes, '+str(len(pieces))+' parts')
    return pieces,volume


def bake(name,mat,*geometry):
    pieces,volume=split(name,*geometry)
    result=[]
    for index,t in enumerate(pieces):
        data=t.reshape(-1,12)
        points=data[:,:3].copy()
        pivot=(points.max(0)+points.min(0))*.5
        points-=pivot
        part=Piece('Sherd_'+name+'_'+str(index),df=False,nanite=False)
        part.raw(mat,points,data[:,3:6],data[:,6:8],np.arange(len(data)).reshape(-1,3),data[:,8:12])
        part.save(False)
        pts=np.unique(points.round(6),axis=0)
        pts=pts[ConvexHull(pts).vertices]
        if len(pts)>64:
            # Retain the extrema, then the vertices furthest from this set.
            ids=list(np.unique(np.r_[pts.argmin(0),pts.argmax(0)]))
            while len(ids)<64:
                ids.append(int(np.argmax(cKDTree(pts[ids]).query(pts)[0])))
            pts=pts[ids]
        rec=mesh_records[part.name]
        hulls=[pts.tolist()]
        rec['convex']=hulls
        rec['hash']=digest((rec['hash']+json.dumps(hulls,separators=(',',':'))).encode())
        result.append(dict(mesh=part.name,at=pivot.round(7).tolist(),fraction=round(measure(t)/volume,8)))
    return result
