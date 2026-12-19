"""Measure presentation grips on the exact skin and prop triangles in the GLBs.

Like District's gripcheck, this samples contact by ray tracing from mesh
vertices. Multiple short directions work on the board and tablet as well as
on a convex loaf. The result estimates local gaps. It cannot establish that
every point inside a triangle is clear of the article.
"""
from itertools import product

from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
import numpy as np


class Surface:
    """A static sample of an article or several posed garment panels."""
    def __init__(self, parts, sheet=False):
        self.scene = rtcore_scene.EmbreeScene()
        self.meshes = []
        bounds = []
        for points,faces in parts:
            self.meshes.append(TriangleMesh(self.scene,points.astype('f'),faces.astype('i')))
            bounds.append([points.min(0),points.max(0)])
        self.bounds = np.asarray(bounds)
        directions = np.array([p for p in product((-1.,0.,1.),repeat=3) if any(p)])
        self.rays = directions/np.linalg.norm(directions,axis=1)[:,None]
        self.sheet = sheet

    def gaps(self, points):
        directions = np.tile(self.rays,(len(points),1)).astype('f')
        origins = np.repeat(points,len(self.rays),axis=0).astype('f')
        hit = self.scene.run(origins,directions,output=True)
        valid = hit['geomID']>=0
        length = np.where(valid,hit['tfar'],np.inf)
        nearest = length.reshape(len(points),-1).argmin(1)+np.arange(len(points))*len(self.rays)
        # Back-face hits on a solid estimate penetration. Either face of the
        # thin tape is a valid contact, including the individual frays.
        if self.sheet:
            return length[nearest]
        # A grazing ray can enter the open end of the stylus or a twisted
        # lanyard and see a back face from outside. The origin must at least
        # lie inside the bounds of the particular mesh it struck.
        mesh = np.where(valid[nearest],hit['geomID'][nearest],0)
        lo,hi = self.bounds[mesh].transpose(1,0,2)
        possible = ((points>=lo) & (points<=hi)).all(axis=1)
        behind = (hit['Ng'][nearest]*directions[nearest]).sum(1)>0.
        signed = np.where(valid[nearest] & possible & behind,-1.,1.)
        return length[nearest]*signed


class Article(Surface):
    def __init__(self, model):
        xyz,rot = model.transforms()
        parts = []
        for node,attr,faces in model.meshes():
            i = model.nodes[node['name']]
            parts.append((attr['POSITION'] @ rot[0,i].T+xyz[0,i],faces))
        super().__init__(parts,sheet=model.key.startswith('selvedge'))


def portrait_contact(actor, xyz, rot, rest, full):
    """Test the rigged skin against the actual eyeballs, including catchlights.

    Work in the head's local frame and cast through both eyes in one scene.
    Weld coincident positions only for the ear check. UV seams may legitimately
    duplicate positions. Do not count a hair strand as a successful blink.
    """
    active = {c['target']['node'] for c in actor.anim['idle']['channels']
              if c['target']['path']=='translation'}
    lids = {actor.nodes['lid_l'],actor.nodes['lid_r']}
    if not active & lids:
        return None  # earlier libraries used rotation alone
    if not lids <= active:
        raise ValueError('Asymmetric eyelid tracks')
    head = actor.nodes['head']
    eyes = rest[0,[actor.nodes['globe_l'],actor.nodes['globe_r']]]
    components = {}
    for node,attr,faces in actor.meshes():
        if node['extras']['view']!='head':
            continue
        finish = node['extras']['finish']
        if finish.startswith('Portrait'):
            # Missing outer ear faces leave an open edge well outside the
            # anatomical openings of the eye sockets, neck or mouth.
            points,ids = np.unique(np.rint(attr['POSITION']*1e6).astype('i'),
                                   axis=0,return_inverse=True)
            edge = ids.ravel()[faces[:,[[0,1],[1,2],[2,0]]]].reshape(-1,2)
            pair,n = np.unique(np.sort(edge,axis=1),axis=0,return_counts=True)
            border = points[pair[n==1]].mean(1)*1.e-6-eyes.mean(0)
            x,y,z = (border*1731./actor.item['height']).T
            if np.any((abs(x)>76.) & (y>-74.) & (y<56.) & (z<-34.)):
                raise ValueError('Open outer ear seam')
            components['skin'] = attr,faces
        elif finish=='Iris':
            components['eye'] = attr,faces
    if not full:
        return None
    step = .18
    u,v = np.meshgrid(np.arange(-17.,17.,step),np.arange(-10.,8.,step))
    angle = np.deg2rad([-25.,0.,25.])
    forward = np.stack([np.sin(angle),angle*0.,-np.cos(angle)],-1)
    right = np.stack([np.cos(angle),angle*0.,np.sin(angle)],-1)
    offset = u.ravel()[:,None]*right[:,None]+v.ravel()[:,None]*[0.,1.,0.]
    origin = (eyes-rest[0,head])[:,None,None,:]+.001*(offset-93.*forward[:,None])
    direction = np.broadcast_to(forward[:,None],origin.shape)
    origins = np.ascontiguousarray(origin.reshape(-1,3),'f')
    rays = np.ascontiguousarray(direction.reshape(-1,3),'f')

    def visible(points,bases):
        scene = rtcore_scene.EmbreeScene()
        keep = []
        for name in ('skin','eye'):
            attr,faces = components[name]
            j = attr['JOINTS_0']
            p = attr['POSITION'][:,None]-rest[0,j]
            q = points[j]+np.einsum('vjab,vjb->vja',bases[j],p)
            world = np.einsum('vja,vj->va',q,attr['WEIGHTS_0'])/255.
            local = (world-points[head]) @ bases[head]
            keep.append(TriangleMesh(scene,local.astype('f'),faces.astype('i')))
        found = scene.run(origins,rays,output=True)['geomID']
        return np.sum(found.reshape(2,3,-1)==1,axis=-1)*step**2

    frames = (round(phase*(len(xyz)-1)) for phase in (.11,.27))
    opened,closed = (visible(xyz[i],rot[i]) for i in frames)
    if np.any(opened<45.) or np.any(closed>.005*opened):
        raise ValueError(f'Idle blink exposes {closed.max():.2f} mm², minimum open {opened.min():.2f} mm²')
    # Older libraries only named the first idle blink by convention. New
    # clips carry both selected moments to sample with glTF interpolation.
    if any('blinks' in actor.meta[name] for name in ('idle','talk')):
        for name in ('idle','talk'):
            clip = actor.meta[name]
            marks = clip.get('blinks',[])
            if len(marks)!=2 or not (.2 < marks[0] and marks[1] > marks[0]+.45
                                    and marks[1] < clip['seconds']-.2):
                raise ValueError(f'{name} needs two separated blink times in seconds')
            poses = actor.transforms(name,sample_times=marks)
            for t,(x,r) in zip(marks,zip(*poses)):
                area = visible(x,r)
                if np.any(area>.005*opened):
                    raise ValueError(f'{name} at {t:.3f} s exposes {area.max():.2f} mm² during a blink')
                closed = np.maximum(closed,area)
    return closed.max()


class Hands:
    def __init__(self, actor, rest):
        self.item = actor.nodes['item']
        v,j,w = [],[],[]
        for node,attr,_ in actor.meshes():
            if node['extras']['view']=='arms' and node['extras']['finish'].startswith('Portrait'):
                v.append(attr['POSITION'])
                j.append(attr['JOINTS_0'])
                w.append(attr['WEIGHTS_0'])
        joints = np.vstack(j)
        hand = {i for name,i in actor.nodes.items() if
                name.startswith(('hand_','thumb_','index_','middle_','ring_','pinky_'))}
        active = np.isin(joints[:,0],list(hand))
        self.j = joints[active]
        self.w = np.vstack(w)[active]/255.
        self.p = np.vstack(v)[active,None,:]-rest[0,self.j]
        self.tips = {}
        for digit in ('thumb','index'):
            for side in ('l','r'):
                name = f'{digit}_03_{side}'
                subset = self.j[:,0]==actor.nodes[name]
                if np.count_nonzero(subset)<10:
                    raise ValueError('Missing fingertip skin on '+name)
                self.tips[name] = subset

    def world(self, xyz, rot, frame):
        at = xyz[frame,self.j]+np.einsum('vjad,vjd->vja',rot[frame,self.j],self.p)
        return np.sum(self.w[:,:,None]*at,axis=1)

    def relative(self, xyz, rot, frame):
        skin = self.world(xyz,rot,frame)
        return (skin-xyz[frame,self.item]) @ rot[frame,self.item]

    def test(self, xyz, rot, meta, article, full=False):
        hold = round(meta['hold']/meta['seconds']*(len(xyz)-1))
        worst = 0.
        for frame in range(len(xyz)) if full else (0,hold,len(xyz)-1):
            skin = self.relative(xyz,rot,frame)
            for key in meta['props']:
                gaps = article(key).gaps(skin)
                if gaps.min()<-.0035:
                    raise ValueError(f'Hand passes {-1000*gaps.min():.1f} mm through {key} at frame {frame}')
                for tip,subset in self.tips.items():
                    gap = gaps[subset].min()
                    if gap>.0035:
                        raise ValueError(f'{tip} is {gap*1000:.1f} mm off {key} at frame {frame}')
                    worst = max(worst,abs(gap))
        return worst

    def cord(self,xyz,rot,start,end,full):
        """Compare thumb and index pads with the actual moving cord segment."""
        worst = 0.
        for t in range(0,len(xyz),1 if full else 6):
            a,b = start[t],end[t]
            p = self.world(xyz,rot,t)-a
            axis = b-a
            nearest = np.clip((p@axis)/(axis@axis),0.,1.)
            distance = np.linalg.norm(p-nearest[:,None]*axis,axis=1)
            for name,tip in self.tips.items():
                if name.endswith('_l') and t<.875*len(xyz):
                    continue  # the braking hand opens between turns
                worst = max(worst,abs(distance[tip].min()-.002))
        return worst


def rail_contact(actor,xyz,basis,rest,braced,full):
    """Signed millimetre-scale contact with the gallery beam at local +Z .350.

    The cedar cap has a 12 mm bevel. A rounded corner gives a conservative
    bound. Keep one fingertip planted in braced takes and both sleeves clear.
    """
    frames = np.arange(0,len(xyz),1 if full else 8)
    clearance = np.full(len(frames),np.inf)
    for node,attr,_ in actor.meshes():
        if node['extras']['view']!='arms':
            continue
        finger = node['extras']['finish'].startswith('Portrait')
        j,w = attr['JOINTS_0'],attr['WEIGHTS_0']/255.
        rest_points = attr['POSITION'][:,None]-rest[0,j]
        for i in range(0,len(frames),12):
            group = frames[i:i+12]
            moved = np.einsum('nvjad,vjd->nvja',basis[group][:,j,1:,:],rest_points)
            point = np.einsum('nvja,vj->nva',moved+xyz[group][:,j,1:],w)
            d = np.abs(point-[.9325,.35])-[.0545,.0695]
            gap = np.linalg.norm(np.maximum(0.,d),axis=-1)+np.minimum(0.,d.max(axis=-1))-.012
            if gap.min()<-.003:
                raise ValueError(f'Gallery arm penetrates handrail by {-gap.min()*1000:.1f} mm')
            if finger:
                clearance[i:i+len(group)] = gap.min(1)
    return np.abs(clearance).max() if braced else 0.


def shaft_clearance(actor, xyz, basis, anchor, direction, rest):
    """Closest tunic, belt or accessory vertex to the moving shaft, in metres.

    Work in small strips so a high-resolution mantle can be inspected on a
    machine with modest memory. The staff faces forward during every take.
    Only the front part of the body at the height it sweeps can meet it.
    """
    nearest = np.inf
    for node,a,_ in actor.meshes():
        if node['extras']['view']!='body':
            continue
        p = a['POSITION']
        possible = np.flatnonzero((p[:,1]>.55) & (p[:,1]<1.58) & (p[:,2]>-.095))
        for first in range(0,len(possible),2048):
            active = possible[first:first+2048]
            joints = a['JOINTS_0'][active]
            weights = a['WEIGHTS_0'][active]/255.
            offset = p[active,None,:]-rest[0,joints]
            for j in range(0,len(xyz),12):
                ind = np.arange(j,min(j+12,len(xyz)))[:,None,None]
                posed = xyz[ind,joints]+np.einsum('tvjad,vjd->tvja',basis[ind,joints],offset)
                skin = np.sum(weights[None,:,:,None]*posed,axis=2)
                delta = skin-anchor[j:j+12,None,:]
                axis = direction[j:j+12,None,:]
                along = np.sum(delta*axis,axis=2).clip(-.5,1.1)
                d = delta-along[:,:,None]*axis
                nearest = min(nearest,float(np.min(np.sum(d*d,axis=2))))
    return float(np.sqrt(nearest))
