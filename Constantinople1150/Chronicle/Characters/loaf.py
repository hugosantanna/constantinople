"""Close-up preparation for the six-cut district loaf in Anna's hands and Zoe's basket.

Work in the district's Z-up metres. Model.primitive performs the axis swap.
The original bake, crust texture, relief and fingers' contact vertices stay put.
"""
from dataclasses import dataclass

import numpy as np
from scipy.sparse import coo_matrix, diags, eye
from scipy.sparse.linalg import spsolve


@dataclass
class Mesh:
    points: np.ndarray
    faces: np.ndarray
    colour: np.ndarray
    uv: np.ndarray
    normals: np.ndarray


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1.e-13)


def rings_for(p):
    """Identify the sweep in bread.loaf, sharing every repeated corner."""
    q = p.reshape(-1, 4, 3)
    seam = np.flatnonzero(np.linalg.norm(q[:,1]-q[0,0], axis=1) < 1.e-7)
    if len(seam) != 1:
        raise ValueError('Recheck the crust sweep in bread.loaf')
    sectors = seam[0]+1
    q = q.reshape(-1, sectors, 4, 3)
    if not (np.allclose(q[:-1,:,3], q[1:,:,0], atol=1.e-7) and
            np.allclose(q[:,:,1], np.roll(q[:,:,0], -1, axis=1), atol=1.e-7) and
            np.allclose(q[:,:,2], np.roll(q[:,:,3], -1, axis=1), atol=1.e-7)):
        raise ValueError('Unexpected corner order on the crust')
    rings = np.arange((len(q)+1)*sectors).reshape(-1, sectors)
    a, b = rings[:-1], rings[1:]
    lookup = np.stack((a, np.roll(a,-1,axis=1), np.roll(b,-1,axis=1), b), axis=2)
    return rings, lookup.ravel()


def crown_faces(p, rings):
    # A twisted quad on the torn lip has two possible diagonals. Only
    # above the grip, prefer the one that reduces the abrupt normal jump.
    a, d = rings[:-1].ravel(), rings[1:].ravel()
    b, c = np.roll(rings,-1,axis=1)[:-1].ravel(), np.roll(rings,-1,axis=1)[1:].ravel()
    standard = np.column_stack((b,c,a,c,d,a)).reshape(-1,3)
    other = np.column_stack((b,c,d,b,d,a)).reshape(-1,3)

    def agreement(faces):
        x, y, z = p[faces].transpose(1,0,2)
        n = unit(np.cross(y-x,z-x))
        return (n[::2]*n[1::2]).sum(1)

    change = (p[a,2]>.067) & (agreement(other)>agreement(standard)+.035)
    return np.where(np.repeat(change,2)[:,None], other, standard)


def crust_normals(p, faces):
    # The first triangle's normal can point behind the other half of a
    # folded quad. Accumulate the areas of the actual incident triangles.
    a, b, c = p[faces].transpose(1,0,2)
    area = np.cross(b-a, c-a)
    normal = np.zeros_like(p)
    for ids in faces.T:
        np.add.at(normal,ids,area)
    normal = unit(normal)
    # At the deepest cuts, an area average can still lie behind a smaller
    # face. The crown faces upwards. Lift a failing vertex just far enough
    # to clear all of its incident faces.
    fn = unit(area)
    lift = np.zeros(len(normal))
    for ids in faces.T:
        dot = (normal[ids]*fn).sum(1)
        target = np.minimum(.09,.81*fn[:,2])
        bad = (fn[:,2]>0) & (dot<target)
        np.maximum.at(lift,ids[bad],(target[bad]-dot[bad])/(fn[bad,2]-dot[bad]))
    return unit(normal*(1.-lift[:,None])+[0.,0.,1.]*lift[:,None])


def relax(p, t, faces, free):
    """Harmonic UVs with a fixed rim and a soft preference for the initial grain scale."""
    i, j, k = faces.T
    a, b, c = p[faces].transpose(1,0,2)
    area = np.linalg.norm(np.cross(b-a,c-a),axis=1)
    n = len(p)
    # A cotangent opposite each edge compensates for the very different
    # triangle shapes at the lip of a cut and the broad sides.
    weights = []
    for x, y, z in ((i,j,k),(j,k,i),(k,i,j)):
        cot = ((p[y]-p[x])*(p[z]-p[x])).sum(1)/area
        weights.append(coo_matrix((cot,(y,z)),shape=(n,n)))
    edge = sum(weights)
    edge += edge.T
    laplace = (diags(np.asarray(edge.sum(axis=1)).ravel())-edge).tocsr()
    fixed = np.setdiff1d(np.arange(n),free)
    pull = .025
    rhs = pull*t[free]-laplace[free][:,fixed]@t[fixed]
    t[free] = spsolve(laplace[free][:,free]+pull*eye(len(free)),rhs)


def finish_crust(source):
    rings, lookup = rings_for(source.points)
    take = np.unique(lookup,return_index=True)[1]
    p, t = source.points[take], source.uv[take]
    faces = crown_faces(p,rings)
    # The original flour tint can disagree slightly at the azimuth seam.
    colour = np.zeros((len(p),3))
    np.add.at(colour,lookup,source.colour)
    colour /= np.bincount(lookup)[:,None]
    # Hold a little warm shadow inside the six cuts.
    z = p[rings,2]
    lip = (np.roll(z,-1,axis=1)+np.roll(z,1,axis=1))*.5
    recess = np.clip((lip-z)*165.,0,1)*np.clip((z-.047)*24.,0,1)
    colour[rings] *= 1.-recess[:,:,None]*[.25,.35,.43]
    # Seal the tiny centre hole and the wider one visible below the loaf.
    top = len(p)
    for ring, bottom in ((rings[-1], False),(rings[0], True)):
        cap = np.column_stack((np.full(len(ring),len(p)),ring,np.roll(ring,-1)))
        faces = np.vstack((faces,cap[:,::-1] if bottom else cap))
        p = np.vstack((p,[0.,0.,p[ring,2].mean()]))
        t = np.vstack((t,t[ring].mean(axis=0)))
        colour = np.vstack((colour,colour[ring].mean(axis=0)))
    normal = crust_normals(p,faces)
    # Follow the mean radial section in metres from crown to foot.
    # Keep the flat underside on a separate chart with the same normals.
    radius = np.linalg.norm(p[rings,:2],axis=2).mean(axis=1)
    height = z.mean(axis=1)
    arc = np.hypot(np.diff(radius),np.diff(height))
    distance = radius[-1]+np.r_[np.cumsum(arc[::-1])[::-1],0.]
    foot = np.flatnonzero(height>.006)[0]
    rim = rings[foot]
    underside = np.max(faces,axis=1)<=rim[-1]
    underside[-len(rim):] = True
    saved = t[rim].copy()
    t[top] = [.5,.43]
    t[rings[foot:]] = t[top]+unit(p[rings[foot:],:2])*distance[foot:,None,None]/.353
    relax(p,t,faces[~underside],np.r_[rings[foot+1:].ravel(),top])
    split = np.arange(len(p))
    split[rim] = np.arange(len(p),len(p)+len(rim))
    faces[underside] = split[faces[underside]]
    return Mesh(np.vstack((p,p[rim])),faces,np.vstack((colour,colour[rim])),
                np.vstack((t,saved)),np.vstack((normal,normal[rim])))


def elevation(crust):
    """Project a small batch of grain hulls onto the actual upper triangles."""
    a, b, c = crust.points[crust.faces].transpose(1,0,2)
    u, v = b-a, c-a
    nz = np.cross(u,v)[:,2]
    top = (nz>1.e-11) & (a[:,2]>.052)
    a, u, v, det = a[top], u[top], v[top], nz[top]

    def sample(points):
        out = []
        flat = points.reshape(-1,3)
        for start in range(0,len(flat),80):
            q = flat[start:start+80]
            x, y = q[:,0,None]-a[:,0], q[:,1,None]-a[:,1]
            j = (x*v[:,1]-y*v[:,0])/det
            k = (y*u[:,0]-x*u[:,1])/det
            valid = (j>=-1.e-8) & (k>=-1.e-8) & (j+k<=1.00000001)
            h = np.where(valid,a[:,2]+j*u[:,2]+k*v[:,2],-np.inf).max(axis=1)
            if not np.isfinite(h).all():
                raise ValueError('Expected every grain over the crown')
            out.append(h)
        return np.concatenate(out).reshape(points.shape[:-1])
    return sample


def seat(p, centre, normal, crust):
    height = elevation(crust)
    # Move grains on a steep lip a few millimetres up the slope before
    # fitting a local support plane to each footprint.
    for step in range(4):
        h = height(p)
        slope = np.linalg.pinv(p[:,:,:2]-centre[:,None,:2])@(h-h.mean(axis=1,keepdims=True))[:,:,None]
        slope = slope[:,:,0]
        move = (np.linalg.norm(slope,axis=1)>1.) | (np.ptp(h,axis=1)>.0045)
        if not move.any() or step == 3:
            break
        offset = .0019*unit(slope[move])
        p[move,:,:2] += offset[:,None,:]
        centre[move,:2] += offset
    plane = unit(np.column_stack((-slope,np.ones(len(p)))))
    axis = np.cross([0.,0.,1.],plane)[:,None,:]

    def incline(x):
        q = np.cross(axis,x)
        return x+q+np.cross(axis,q)/(1.+plane[:,None,2:])

    p = incline(p-centre[:,None,:])+centre[:,None,:]
    p[:,:,2] -= (np.median(p[:,:,2]-height(p),axis=1)-.00017)[:,None]
    return p, incline(normal)


def kernels(source, crust):
    # Reuse the centre, azimuth, length and tint of each five-sided rod.
    # Two rounded shoulders and two tips keep its budget of 16 triangles.
    points = source.points.reshape(-1,30,3)
    a, b = points[:,:5].mean(1), points[:,5:10].mean(1)
    centre = (a+b)*.5
    along = unit((b-a)*[1.,1.,0.])
    side = np.cross([0.,0.,1.],along)
    up = np.broadcast_to([0.,0.,1.],along.shape)
    phase = np.arange(len(points))*.796
    scale = .91+.115*np.cos(phase*1.355)
    half = np.linalg.norm((b-a)[:,:2],axis=1)*.5*scale
    width = (.00127+.000115*np.sin(phase))*scale
    depth = (.00075+.00008*np.cos(phase))*scale
    angle = .51+np.pi*.5*np.arange(4)
    x = np.r_[-1.,np.full(4,-.27),np.full(4,.4),1.]
    y = np.r_[0.,np.cos(angle),.84*np.cos(angle),0.]
    z = np.r_[0.,np.sin(angle),.84*np.sin(angle),0.]
    local = np.array([x,y,z]).T
    lengths = np.stack((along*half[:,None], side*width[:,None], up*depth[:,None]),axis=1)
    p = centre[:,None,:]+local@lengths
    normal = unit(local@np.stack((along*.79,side,up*1.46),axis=1))
    p, normal = seat(p,centre,normal,crust)
    triangles = []
    for j in range(4):
        k = (j+1)%4
        triangles.extend(((0,1+k,1+j),(9,5+j,5+k),(1+j,1+k,5+j),(5+j,1+k,5+k)))
    faces = np.asarray(triangles)[None,:,:]+np.arange(len(p))[:,None,None]*10
    toast = (.78+.16*np.cos(phase+.93))[:,None]*(1.+z[None,:]*.16)
    tint = source.colour.reshape(-1,30,3)[:,0]
    colour = tint[:,None,:]*toast[:,:,None]*[1.,.91,.81]
    p = p.reshape(-1,3)
    return Mesh(p,faces.reshape(-1,3),colour.reshape(-1,3),p[:,:2]/.38,normal.reshape(-1,3))


def held_loaf(batch):
    vertices = np.concatenate([q for q,_ in batch.batches])
    faces = np.concatenate([f for _,f in batch.batches])
    sources = {}
    for i, name in enumerate(batch.surfaces):
        # Piece stores clockwise indices for the Unreal renderer.
        triangles = faces[faces[:,3]==i,:3][:,::-1]
        keep, local = np.unique(triangles,return_inverse=True)
        v = vertices[keep]
        sources[name] = Mesh(v['pos'].astype('f8'),local.reshape(-1,3),v['rgba'][:,:3]/255.,
                             v['uv'].astype('f8'),v['normal'].astype('f8'))
    crust = finish_crust(sources['HotCrust'])
    sources['HotCrust'] = crust
    sources['Wheaten'] = kernels(sources['Wheaten'],crust)
    return sources.items()
