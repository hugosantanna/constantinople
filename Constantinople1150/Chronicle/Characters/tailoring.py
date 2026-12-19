"""Finish the shared work tunic, adapting the District patterns in place."""
from __future__ import annotations

from math import tau
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

from contact import Surface
from kit import colour, ease, tailor, unit


def refit(o, number, new_grid, attached):
    """Move an existing patterned panel and keep its bindings on the new edge."""
    material,old,w,uv,f,shade,n = o.buffers[number]
    updated = new_grid.reshape(-1,3)
    normal = tailor.normals(updated,f).reshape(new_grid.shape)
    seam = unit(normal[:,0]+normal[:,-1])
    normal[:,0] = seam
    normal[:,-1] = seam
    o.buffers[number] = (material,updated,w,uv,f,shade,normal.reshape(-1,3))
    if attached:
        nearby = cKDTree(old)
        shift = updated - old
        for slot in attached:
            m,v,b,t,i,c,n = o.buffers[slot]
            dist, closest = nearby.query(v)
            moved = v + shift[closest]*ease((.02 - dist)/.009)[:,None]
            o.buffers[slot] = (m,moved,b,t,i,c,tailor.normals(moved,i))


def reshape(o):
    k = o.k
    neck = o.a.joint('neck_01')[2]/k
    arm = o.a.joint('upperarm_l')[2]/k
    upper = o.pieces['tunic'][0]
    material,v,w,uv,f,c,N = o.buffers[upper]
    p = v.reshape(-1,int(f[0,2]),3).copy()/k
    nb = p.shape[1]
    theta = np.linspace(0.,tau,nb)
    y = np.cos(theta)
    # A single shaped yoke instead of overlapping cone-shaped collar shells.
    # Lower at the front, with a rolled linen inner turn facing the neck.
    for j,(zfront,zback,zside) in enumerate((
        (arm-.002,arm+.002,arm-.013),
        (neck-.069,neck-.056,arm+.023),
        (neck-.054,neck-.036,arm+.046),
        (neck-.043,neck-.022,neck-.028),
        (neck-.037,neck-.014,neck-.017),
        (neck-.033,neck-.008,neck-.011),
        (neck-.022,neck+.001,neck-.002),
        (neck-.031,neck-.013,neck-.016)
    )):
        edge = np.where(y>0,zfront,zback)
        p[-8+j,:,2] = zside + (edge - zside)*y*y + .0023*np.sin(6*theta-.35*j)
    p[-1,:,:2] = (p[-2,:,:2]-[0.,.025])*.74 + [0.,.025]
    # A short shoulder sweep gives a continuous silhouette at the sleeve head.
    p[-7,:,0] *= .94
    p[-6,:,0] *= 1.055
    p[-4:,:,1] -= .0058*np.maximum(0.,y)[None,:]
    p[-3:,:,0] *= .956
    p[-1,:,2] -= .006
    # One panel of the ankle-length version can land almost exactly on the
    # next graded row. Preserve its seam but remove the reversed strip.
    d = np.diff(np.mean(p[:,:,2],axis=1))
    for j in np.flatnonzero(d < .004):
        if .12 < p[j,0,2] < .88 and j>10:
            p[j] = .5*(p[j-1]+p[j+1])
    refit(o,upper,p*k,o.pieces['braid'] + o.pieces['clavi'])
    # A slightly darker binding at the neck. Use the same weights as the yoke.
    W = w.reshape(len(p),nb,-1)
    for j,r,tint in ((-5,.00175,.54),(-2,.00238,1.15)):
        o.tube('Brocade',p[j]*k,W[j],k*r,o.band*tint,n=6,tag='braid')
    # The District sleeve has a deliberately strong concertina effect. Retain
    # gathering at the elbows and rolled cuff while easing the shoulder caps.
    for number in o.pieces['sleeves']:
        m,v,w,t,i,c,n = o.buffers[number]
        p = v.reshape(-1,int(i[0,2]),3).copy()
        axis = p[:,:-1].mean(1,keepdims=True)
        rib = p-axis
        for _ in range(3):
            rib[9:-3] = .23*rib[8:-4]+.54*rib[9:-3]+.23*rib[10:-2]
        gather = np.interp(np.arange(len(p)),[0,2,8,16,25,32,36,len(p)-1],
                           [.97,.91,.89,.89,.94,.88,.96,1.])
        p = axis + rib*gather[:,None,None]
        p[-2:,:,2] -= .004*k
        refit(o,number,p,o.pieces['cuff'])


def kerchief_fit(o, p):
    """Seat the loose edge against the real forehead and upper temple."""
    k = o.k
    start = np.mean(o.a.eye,axis=0) + k*np.array([0.,-.062,.018])
    ray = unit(p-start)
    distance = o.cast(start,ray)
    # Keep a little room over the hair and leave the nape loose for the knot.
    crease = .0019*np.sin(np.arange(p.shape[1])*tau*13/(p.shape[1]-1))
    limit = distance + (.009 + crease)*k
    radius = np.linalg.norm(p-start,axis=2)
    phase = np.linspace(0.,1.,len(p))[:,None]
    influence = (1.-ease(phase/.68))*ease((ray[:,:,1]+.65)/.81)
    return p - np.maximum(0.,radius-limit)[:,:,None]*influence[:,:,None]*ray


def scarf(o, shade, trim):
    """A tucked shawl with the two fronts wrapped over a continuous collar."""
    # Retain the District crown, decorated border and nape. Replace the
    # three straight front pieces with a band following the tunic cross-section.
    old = o.pieces['veil']
    if old[5:] != list(range(len(o.buffers)-3,len(o.buffers))):
        raise ValueError('Unexpected District veil construction')
    del o.buffers[-3:]
    del old[5:]
    k = o.k
    slot = o.pieces['tunic'][0]
    mat,verts,weights,t,f,c,normals = o.buffers[slot]
    shell = verts.reshape(-1,int(f[0,2]),3)
    W = weights.reshape(*shell.shape[:2],-1)
    tuck_veil(o)
    # Cut a single closed ring at the shoulders. Front and back formerly
    # overlapped, exposing a triangle of the rear lining when she raised a hand.
    half = 80
    phi = np.arange(-half,half)[None,:]*(tau/(2.*half))
    t = np.linspace(0.,1.,23)[:,None]
    front = (35.-5.*t)*tau/(shell.shape[1]-1)
    rear = (31.+3.*t)*tau/(shell.shape[1]-1)
    x = np.clip(phi/front,-1.,1.)
    lon = np.clip((tau*.5-abs(phi))/rear,0.,1.)*np.sign(phi)
    split = ease((abs(phi)+rear-tau*.5)/(front+rear-tau*.5))
    def sides(a,b):
        return a + split*(b-a)
    row = sides(-2.6-6.43*t+.87*x-.83*np.cos(3.65*x+1.44*t),
                -3.26-(6.27+.92*np.cos(3.8*lon))*t+.59*lon-.63*np.sin(6*lon))
    # Lift the outer edge just above the sleeve. Blend across both
    # shoulders so the long end can still hang down across the chest.
    cap = np.sin(phi)**6*ease((t-.20)/.56)
    row += cap*(-2.96-3.92*t-row)
    # Keep the collar above the inward turn. The row indices count back
    # from the neck, so crossing -1 would interpolate towards the hem.
    row = -2.08 - np.logaddexp(0.,-4.*(row+2.08))*.25
    column = (-phi*(shell.shape[1]-1)/tau)%(shell.shape[1]-1)
    i,j = np.floor(row).astype(int),np.floor(column).astype(int)
    fy,fx = (row-i)[:,:,None],(column-j)[:,:,None]
    def at(data):
        a = data[i,j]*(1.-fx) + data[i,j+1]*fx
        b = data[i+1,j]*(1.-fx) + data[i+1,j+1]*fx
        return a*(1.-fy) + b*fy
    points = at(shell)
    wt = at(W)
    swell = .028 + .0055*np.cos(16*t-4*x) + .0028*np.sin(27*t+7*x)
    swell += .026*(1.-x*x)*np.sin(t*3.)
    fall = .052 + .018*np.cos(lon*4.7+t) + .0052*np.cos(19*lon-8*t)
    depth = sides(swell,fall)
    points[:,:,0] += k*depth*np.sin(phi)
    points[:,:,1] += k*depth*np.cos(phi)
    points[:,:,2] += k*sides(.013+.029*(1.-t)**2+.005*np.sin(11*t-4*x),
                             .007+.021*(1.-t)**2+.0032*np.sin(lon*28+3*t))
    points[:,:,2] += k*.014*cap
    sector = ease((abs(points[:,:,0])/k-.093)/.064)*ease((t-.44)/.46)
    for _ in range(4):
        smooth = (np.roll(points,-1,axis=1)+np.roll(points,1,axis=1))*.5
        points += .54*sector[:,:,None]*(smooth-points)
    seat_shawl(o,points,wt)
    weave = sides(.91+.072*np.sin(21*t-5*x)+.041*np.sin(28*t+4*x),
                  .95+.045*np.cos(17*lon-9*t))
    tint = colour(shade)*weave[:,:,None]
    tint[[1,-3]] *= [.72,.75,.78]
    o.sheet('Homespun',points,wt,tint,tag='veil')
    ring = np.arange(2*half+1)%(2*half)
    for edge in (0,-1):
        o.tube('Brocade',points[edge,ring],wt[edge,ring],k*.00182,trim,n=6,tag='veil')
    # A pin catches the folded edge on the left shoulder.
    a,b = 10,half+17
    pos = points[a,b] + [0.,.006*k,.002*k]
    w = wt[a,b]
    o.bead('CopperThin',pos,w,k*np.array([.014,.005,.015]),0xb8894a,n=19,m=10,tag='pin')
    o.bead('Iris',pos+[0.,.004*k,0.],w,k*np.array([.009,.004,.009]),0x3b625b,n=16,m=9,tag='pin')


def seat_shawl(o,points,weights):
    """Fit the moving hems to the assembled sleeve cap and yoke."""
    k = o.k
    top = o.pieces['tunic'][0]
    layers = [o.buffers[s] for s in [top,*o.pieces['sleeves']]]
    torso = Surface((v,f) for m,v,w,u,f,c,n in layers)
    centre = np.array([0.,.024*k,o.a.joint('upperarm_l')[2]-.074*k])
    direction = unit(points-centre)
    rays = -direction.reshape(-1,3)
    start = points.reshape(-1,3) - .09*k*rays
    hit = torso.scene.run(start.astype('f'),rays.astype('f'),output=True)
    # Preserve the same minimum gap on glancing hits without stretching
    # the cloth when the ray skims an edge of the armhole.
    projection = abs((unit(hit['Ng'])*rays).sum(1))
    shift = .09*k-hit['tfar'] + k*.012/np.clip(projection,.55,1.)
    shift = np.where(hit['geomID']<0.,0.,shift)
    # Pull the hem with the sleeve beneath it as the arm comes up.
    w = weights.copy()
    for layer,(_,_,influence,_,faces,_,_) in enumerate(layers):
        samples = np.flatnonzero(hit['geomID']==layer)
        ids = faces[hit['primID'][samples]]
        u,v = hit['u'][samples],hit['v'][samples]
        bary = np.column_stack((1.-u-v,u,v))
        w.reshape(-1,w.shape[-1])[samples] = np.einsum('ni,nij->nj',bary,influence[ids])
    step = np.linspace(0.,1.,len(points))[:,None]
    active = ease((step-.45)/.48)*ease((abs(points[:,:,0])/k-.067)/.076)
    correction = gaussian_filter(shift.reshape(points.shape[:2]),(.62,.93),mode=('nearest','wrap'))
    points += direction*(correction*active)[:,:,None]
    w = gaussian_filter(w,(.56,.82,0.),mode=('nearest','wrap','nearest'))
    weights += (w-weights)*active[:,:,None]


def tuck_veil(o):
    """Turn the long ends under the shawl and keep a soft fold under the chin."""
    k = o.k
    neck = o.a.joint('neck_01')[2]/k
    # The three strips between these slots are the bound edge at the face.
    for piece in (0,4):
        slot = o.pieces['veil'][piece]
        mat,v,w,uv,f,c,n = o.buffers[slot]
        p = v.copy()/k
        x,y,z = p.T
        if piece==0:
            # Keep the three bound strips around the face in place.
            rows = p.reshape(-1,85,3)
            guards = rows[:6,15:-15].copy()
            edge = ease((neck+.031-z)/.086)
            x *= 1.-.34*edge*ease((abs(x)-.089)/.074)
            y -= .084*ease((neck+.014-z)/.094)*ease((y-.136)/.100)
            side = ease((y-.038)/.081)*ease((neck-.028-z)/.112)
            z += .047*side
            y -= .009*side
            rows[:6,15:-15] = guards
        else:
            y += .031
            x *= .77
        o.buffers[slot] = mat,p*k,w,uv,f,c,tailor.normals(p,f)


def mantle_clasp(o):
    """Fasten both sides of the traveller's mantle at the neckline."""
    m,v,w,t,f,c,n = o.buffers[o.pieces['mantle'][0]]
    k = o.k
    width = 113
    x = np.linspace(0.,1.,24)[:,None]
    path = v[0] + x*(v[width-1]-v[0])
    path += k*np.sin(x*np.pi)*np.array([0.,.028,-.038])
    wt = w[0] + x*(w[width-1]-w[0])
    o.tube('Cobbler',path,wt,k*.0051,0x572e21,n=7,tag='brooch')
    for j in (0,-1):
        o.bead('CopperThin',path[j],wt[j],k*np.array([.008,.004,.008]),
               0xb27f3c,n=12,m=8,tag='brooch')
    base = path[11]+[0.,.005*k,0.]
    o.bead('CopperThin',base,wt[11],k*np.array([.021,.005,.021]),0xa17135,n=24,m=10,tag='brooch')
    a = np.linspace(0.,tau,29)
    circ = np.column_stack((np.sin(a),np.zeros_like(a),np.cos(a)))
    for r in (.012,.019):
        o.tube('CopperThin',base+[0.,.0041*k,0.]+k*r*circ,wt[11],k*.0014,
               0xd4a15f,n=5,tag='brooch')
    o.bead('Iris',base+[0.,.0044*k,0.],wt[11],k*np.array([.009,.004,.009]),0x436177,
           n=16,m=7,tag='brooch')


def collar_fit(o):
    """Turn the lower neck under the binding even when the actor looks aside."""
    slot = o.pieces['visible'][0]
    mat,v,w,t,f,c,n = o.buffers[slot]
    k = o.k
    neck = o.a.joint('neck_01')[2]/k
    points = v.copy()/k
    x,y,z = points.T
    rim = np.array([0.,.022])
    radii = np.array([.045,.038])
    offset = points[:,:2] - rim
    length = np.linalg.norm(offset/radii,axis=1)
    fade = ease((neck+.041-z)/.047) * ease((.14-np.abs(x))/.042)
    correction = np.maximum(0.,1.-1./np.maximum(1.,length))*fade
    points[:,:2] -= offset*correction[:,None]
    o.buffers[slot] = mat,points*k,w,t,f,c,n


def armhole(v, f, count, sign):
    """Cut a 36-edge seam with the sleeve's exact vertex count."""
    width = int(f[0,2])
    # The sleeve grid runs up the arm. The top edge runs in reverse order,
    # so its last ring follows the opposite winding of the removed triangles.
    row = f.min(1)//width
    col = np.min(f%width,axis=1)
    mid = (width-1)*(3 if sign>0 else 1)//4
    start = len(v)//width - 10
    inside = np.zeros(len(f),bool)
    for i,span in enumerate((5,7,7,5)):
        inside |= (row==start+i)&(col>=mid-span)&(col<mid+span)
    links = set()
    for face in f[inside]:
        for a,b in zip(face,np.roll(face,-1)):
            if (b,a) in links:
                links.remove((b,a))
            else:
                links.add((a,b))
    chain = dict(links)
    if len(chain)!=count or len(links)!=count:
        raise ValueError('Sleeve and armhole have different seam lengths')
    loop = [min(chain)]
    while len(loop)<count:
        loop.append(chain[loop[-1]])
    if chain[loop[-1]]!=loop[0] or len(set(loop))!=count:
        raise ValueError('Armhole is not a closed ring')
    return np.asarray(loop[::-1]), inside


def shoulder_weights(o, v, w):
    x,y,z = (v/o.k).T
    for s,g in (('_l',1),('_r',-1)):
        h = o.a.joint('upperarm'+s)[2]/o.k
        reach = ease((g*x-.068)/.105)*ease((z-h+.245)/.127)
        reach *= ease((h+.12-z)/.056)
        cap = o.rig.weight('clavicle'+s)*.86 + o.rig.weight('upperarm'+s)*.14
        w = w + (.81*reach)[:,None]*(cap-w)
    return w


def shoulders(o):
    """Sew each sleeve into the yoke with a shared, moving ring.

    Leave the original cuffs and forearm panels intact. The shaped shoulder
    replaces the district's rounded sleeve cap. No hidden ball joint remains.
    """
    slot = o.pieces['tunic'][0]
    mat,v,w,uv,f,c,n = o.buffers[slot]
    w = shoulder_weights(o,v,w)
    v = v.copy()
    seams = []
    hidden = np.zeros(len(f),bool)
    for sleeve in o.pieces['sleeves']:
        m,sv,sw,st,sf,sc,sn = o.buffers[sleeve]
        sign = 1 if sv[0,0]>0 else -1
        width = int(sf[0,2])
        vert = sv.reshape(-1,width,3).copy()
        weights = sw.reshape(*vert.shape[:2],-1).copy()
        rim,cut = armhole(v,f,width-1,sign)
        hidden |= cut
        edge = v[rim]
        for _ in range(3):
            edge = .54*edge + .23*(np.roll(edge,1,axis=0)+np.roll(edge,-1,axis=0))
        v[rim] = edge
        # Orient both rings in the plane perpendicular to the biceps.
        start = -12
        section = vert[start,:-1]
        u = unit(section-section.mean(0))
        outward = unit(edge-edge.mean(0))
        score = [np.sum(u*np.roll(outward,j,axis=0)) for j in range(len(rim))]
        if max(score)<.35*len(rim):
            raise ValueError('Sleeve orientation mismatch')
        rim = np.roll(rim,int(np.argmax(score)))
        edge = v[rim]
        # Follow the arm toward the shoulder, then turn over into the yoke.
        sweep = np.linspace(0.,1.,-start)[:,None]
        a = np.linspace(0.,tau,len(rim),endpoint=False)[None,:]
        ridge = .0098 + .0037*np.sin(6*a + 4*sweep + .23*sign)
        ridge += .0026*np.cos(13*a-7*sweep) + .0015*np.sin(16*sweep-5*a)
        rise = np.sin(np.pi*sweep)*ridge*o.k
        join = section + sweep[:,:,None]*(edge-section) + rise[:,:,None]*u
        vert[start:,:-1] = join
        vert[start:,-1] = join[:,0]
        blend = ease(sweep)[:,:,None]
        ring = weights[start,:-1]
        joined = ring + blend*(w[rim]-ring)
        weights[start:,:-1] = joined
        weights[start:,-1] = joined[:,0]
        # Each paired vertex must agree exactly after GLB weight quantisation.
        weights[-1,:-1] = w[rim]
        weights[-1,-1] = w[rim[0]]
        reshaped = weights.reshape(sw.shape)
        o.buffers[sleeve] = m,sv,reshaped,st,sf,sc,sn
        refit(o,sleeve,vert,[])
        seams.append((sleeve,rim))
    faces = f[~hidden]
    normal = tailor.normals(v,faces)
    unlit = np.linalg.norm(normal,axis=1)<.1
    normal[unlit] = n[unlit]
    # The UV split on the chest still needs one continuous normal.
    column = int(f[0,2])
    grid = normal.reshape(-1,column,3)
    end = unit(grid[:,0]+grid[:,-1])
    grid[:,0] = grid[:,-1] = end
    for sleeve,rim in seams:
        m,sv,sw,st,sf,sc,sn = o.buffers[sleeve]
        idx = np.arange(len(sv)-len(rim)-1,len(sv)-1)
        shared = unit(normal[rim] + sn[idx])
        normal[rim] = unit(.72*shared+.28*normal[rim])
        sn[idx] = unit(.71*shared+.29*sn[idx])
        sn[-1] = sn[idx[0]]
        line = v[rim] + .00095*o.k*shared
        o.tube('Homespun',np.vstack([line,line[:1]]),np.vstack([w[rim],w[rim[:1]]]),
               .00145*o.k,o.dye*.87,n=5,tag='shoulder')
    o.buffers[slot] = mat,v,w,uv,faces,c,normal
    for tag in ('clavi','braid'):
        for index in o.pieces[tag]:
            m,a,b,t,i,d,n = o.buffers[index]
            o.buffers[index] = m,a,shoulder_weights(o,a,b),t,i,d,n
