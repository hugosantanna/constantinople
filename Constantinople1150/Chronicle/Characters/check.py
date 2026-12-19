"""Exercise the GLB data a player actually loads. Run after build.py."""
from __future__ import annotations

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import struct

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation

from contact import Article, Hands, portrait_contact, rail_contact, shaft_clearance
from speech_check import speech
import load_check
import charge_check
import defence_check
import catch_check
import bowl_check
import post_check
import haul_check
import watch_check
import weigh_check
import drill_check

OUTPUT = Path(__file__).resolve().parents[3] / 'Work' / 'Characters'
CAST = ('player', 'anna', 'irene', 'leon', 'zoe', 'stranger')
WEAPONS = {'staff': (-.50,1.1), 'sword': (-.14,.83), 'baton': (-.10,.56)}
SWATCHES = {'dye','trim','hose','leather','hair','eyes','accent'}
FITTINGS = {
    'quilted': ('player','quilted','armor',None),
    'sash': ('player','sash','accessory','linen'),
    'sash_quilted': ('player','sash','accessory','quilted'),
    'wraps': ('player','wraps','accessory',None),
    'wraps_view': ('player_view','wraps','accessory',None),
}
GESTURES = ('idle','talk','interact','point','inspect','walk','run')
DUEL = ('ready','armed_walk','armed_run','guard','attack','heavy','dodge','hit','yield')
PRESENT = {'anna': ('show_tape','show_loaf'), 'leon': ('show_tape',),
           'irene': ('show_tape','show_tablet','show_board'),
           'zoe': ('show_tablet','show_board'), 'stranger': ('show_tape',),
           'changer': ('show_purse','rub_coin'), 'maria': ('show_purse','return_purse')}
ARTICLES = {'show_tape':['selvedge_a','selvedge_b','selvedge'], 'show_loaf':['loaf'],
            'show_tablet':['tablet'], 'show_board':['board']}
CONTACTS = {'interact': .79,'point': .83,'inspect': 1.19,'attack': .32,'heavy': .60,'yield': .45}
COMPONENTS = {5121: 'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
WIDTHS = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}


def expect(ok, message):
    if not ok:
        raise ValueError(message)


def close(a, b, tol=2.e-5):
    return np.allclose(a, b, atol=tol, rtol=tol)


def length(a):
    return np.linalg.norm(a, axis=-1)


def distance(start, end, grip, shaft):
    """Minimum joint-line to shaft-axis gap, sampled across each moving limb."""
    relative = np.linspace(start,end,51) - grip
    along = np.sum(relative*shaft,axis=-1).clip(-.50,1.10)
    return length(relative - along[:,:,None]*shaft).min(0)


class File:
    def __init__(self, folder, key, item):
        self.key = key
        self.item = item
        expect(item['file'] == key+'.glb' and Path(key).name == key, 'Unexpected file name')
        blob = (folder / item['file']).read_bytes()
        expect(len(blob)==item['bytes'] and sha256(blob).hexdigest()==item['sha256'],
               'Manifest does not match content')
        magic,version,size,n,tag = struct.unpack_from('<4sIIII',blob)
        expect((magic,version,size,tag)==(b'glTF',2,len(blob),0x4e4f534a),'Invalid GLB header')
        doc = self.doc = json.loads(blob[20:20+n])
        extras = doc['asset']['extras']
        expect(extras['id']==key and extras['forward']=='+Z' and extras['up']=='+Y'
               and extras['metres'], 'Wrong asset coordinates')
        if 'swatches' in item:
            palette = item['swatches']
            expect(palette==extras.get('swatches') and set(palette)==SWATCHES
                   and all(re.fullmatch(r'#[0-9a-fA-F]{6}',c) for c in palette.values()),
                   'Bad actor swatches')
        expect(len(doc['buffers'])==1 and 'uri' not in doc['buffers'][0], 'Expected one local buffer')
        nbytes,kind = struct.unpack_from('<I4s',blob,n+20)
        expect((kind,nbytes)==(b'BIN\0',size-28-n),'Invalid binary chunk')
        binary = self.binary = memoryview(blob)[28+n:]
        self.values = []
        for image in doc.get('images',()):
            expect('bufferView' in image and 'uri' not in image,'External image')
        for record in doc['accessors']:
            view = doc['bufferViews'][record['bufferView']]
            start = view.get('byteOffset',0)
            expect(start%4==0 and start+view['byteLength']<=nbytes, 'Unaligned or invalid view')
            data = np.frombuffer(binary[start:start+view['byteLength']],
                                 dtype=COMPONENTS[record['componentType']])
            expect(np.isfinite(data).all(), 'Nonfinite vertex or keyframe value')
            self.values.append(data.reshape((record['count'],WIDTHS[record['type']])))
        self.nodes = {node['name']: i for i,node in enumerate(doc['nodes'])}
        expect(len(self.nodes)==len(doc['nodes']), 'Duplicate node names')
        self.parent = np.full(len(self.nodes), -1, 'i')
        for i,node in enumerate(doc['nodes']):
            for j in node.get('children',()):
                expect(j>i and self.parent[j]==-1, 'Hierarchy must be parent first')
                self.parent[j]=i
        self.meta = item.get('clips',{})
        self.anim = {m['name']:m for m in doc.get('animations',())}
        expect(list(self.meta)==list(self.anim), 'Clip names differ from manifest')
        self.geometry()

    def meshes(self):
        for node in self.doc['nodes']:
            if 'mesh' not in node:
                continue
            mesh = self.doc['meshes'][node['mesh']]
            for prim in mesh['primitives']:
                attrib = {k:self.values[j] for k,j in prim['attributes'].items()}
                indices = self.values[prim['indices']].reshape(-1,3)
                yield node,attrib,indices

    def geometry(self):
        vertices = triangles = 0
        bounds = []
        roles = set()
        xyz,basis = self.transforms()
        for node,attr,index in self.meshes():
            j = self.nodes[node['name']]
            p = attr['POSITION'] @ basis[0,j].T + xyz[0,j]
            bounds.extend([p.min(0),p.max(0)])
            expect(int(index.max())<len(p),'Invalid triangle')
            expect(all(len(a)==len(p) for a in attr.values()),'Vertex count mismatch')
            vertices += len(p)
            triangles += len(index)
            normal = attr['NORMAL']
            expect(close(length(normal),1.),'Non-unit normal')
            if 'TANGENT' in attr:
                t = attr['TANGENT']
                expect(close(np.abs(t[:,3]),1.) and close(length(t[:,:3]),1.) and
                       close(np.sum(normal*t[:,:3],axis=1),0.),'Invalid tangent space')
            if self.anim or self.item['kind']=='fitting':
                roles.add(node['extras']['view'])
                expect(node['skin']==0 and attr['JOINTS_0'].max()<self.item['joints'],'Missing joint')
                expect(np.all(attr['WEIGHTS_0'].sum(1)==255),'Weights must add to 255')
        expect((vertices,triangles)==(self.item['vertices'],self.item['triangles']),'Geometry changed')
        expect(close([np.min(bounds,0),np.max(bounds,0)],self.item['bounds']),'Wrong metric bounds')
        if self.item['kind']=='actor':
            expect(roles=={'arms','body','head'},'Missing camera visibility tags')
        if self.item['kind']=='view':
            expect(roles=={'arms'}, 'A camera mesh includes non-arm geometry')
        if self.item['kind']=='fitting':
            expect(roles=={'arms' if self.item['gear']=='wraps' else 'body'},'Wrong fitting region')

    def transforms(self, name=None, midpoints=False, sample_times=None):
        """Decode parent-relative channels with unanimated rest offsets included."""
        n = self.meta[name]['frames'] if name else 1
        nodes = self.doc['nodes']
        xyz = np.tile(np.array([j.get('translation',[0.,0.,0.]) for j in nodes]),(n,1,1))
        quat = np.tile(np.array([j.get('rotation',[0.,0.,0.,1.]) for j in nodes]),(n,1,1))
        if name:
            animation = self.anim[name]
            info = self.meta[name]
            frames = np.linspace(0.,info['seconds'],n)
            seen = set()
            for channel in animation['channels']:
                j,kind = channel['target']['node'],channel['target']['path']
                expect((j,kind) not in seen and kind in ('translation','rotation'),'Duplicate or invalid channel')
                seen.add((j,kind))
                sampler = animation['samplers'][channel['sampler']]
                times = self.values[sampler['input']][:,0]
                expect(close(times,frames,1.e-6),'Invalid sample times')
                values = self.values[sampler['output']]
                if kind=='rotation':
                    expect(close(length(values),1.),'Non-unit quaternion')
                    expect((values[:-1]*values[1:]).sum(1).min()>=-1.e-6,'Quaternion discontinuity')
                    quat[:,j] = values
                else:
                    joint = nodes[j]['name']
                    if (self.item['kind']=='actor' and joint.startswith((
                            'clavicle_','upperarm_','lowerarm_','hand_','thumb_','index_',
                            'middle_','ring_','pinky_','thigh_','calf_','foot_','ball_'))):
                        expect(close(values,nodes[j]['translation'],.00005),
                               f'{name} detached {joint} from its parent')
                    xyz[:,j] = values
        if sample_times is not None:
            # Match two differently sampled performances on the same clock.
            # Interpolate in parent space, then solve the whole hierarchy.
            expect(name and not midpoints,'Use one sample clock')
            duration = self.meta[name]['seconds']
            times = np.asarray(sample_times)
            expect(times.ndim==1 and np.all((0.<=times)&(times<=duration)),
                   'Outside the motion timeline')
            phase = times*(n-1)/duration
            a = np.minimum(np.floor(phase).astype(int),n-2)
            u = (phase-a)[:,None,None]
            xyz = (1.-u)*xyz[a]+u*xyz[a+1]
            left,right = quat[a],quat[a+1]
            dot = np.sum(left*right,axis=-1,keepdims=True)
            right = np.where(dot<0.,-right,right)
            theta = np.arccos(np.minimum(1.,abs(dot)))/np.pi
            # sinc gives a continuous limit for near-identical rotations.
            quat = ((1.-u)*np.sinc((1.-u)*theta)*left+u*np.sinc(u*theta)*right)/np.sinc(theta)
            n = len(times)
        if midpoints:
            # At the halfway point the normalized short-arc quaternion sum
            # equals spherical interpolation. Blend locals before hierarchy.
            n = 2*n-1
            def halfway(values):
                out = np.empty((n,*values.shape[1:]),dtype=values.dtype)
                out[::2] = values
                out[1::2] = .5*(values[:-1]+values[1:])
                return out
            xyz,quat = halfway(xyz),halfway(quat)
        basis = Rotation.from_quat(quat.reshape(-1,4)).as_matrix().reshape(n,-1,3,3)
        for j,i in enumerate(self.parent):
            if i<0:
                continue
            xyz[:,j] = xyz[:,i] + np.einsum('nij,nj->ni',basis[:,i],xyz[:,j])
            basis[:,j] = basis[:,i] @ basis[:,j]
        if name and self.meta[name]['loop'] and sample_times is None:
            expect(close(xyz[0],xyz[-1]) and close(basis[0],basis[-1]),name+' does not loop')
        return xyz,basis

    def forearms(self, xyz, basis, rest):
        """The palm may turn while the solved elbow stays on its own plane."""
        for side in ('_l','_r'):
            a,b = self.nodes['lowerarm'+side],self.nodes['hand'+side]
            u = rest[0,b]-rest[0,a]
            axis = u/length(u)
            inv = np.swapaxes(basis[:,a],1,2)
            palm = Rotation.from_matrix(inv@basis[:,b]).as_quat()
            twist = (2*np.arctan2(palm[:,:3]@axis,palm[:,3])+np.pi)%(2*np.pi)-np.pi
            expect(np.max(np.abs(np.diff(twist)))<.89,'Abrupt forearm roll')
            for j,k in ((1,.43),(2,.91)):
                bone = self.nodes[f'forearm_roll_{j}'+side]
                expected = Rotation.from_rotvec(twist[:,None]*axis*k).as_matrix()
                expect(close(expected,inv @ basis[:,bone]),'Forearm roll differs from the palm')
                expect(close(xyz[:,bone],(1.-k)*xyz[:,a]+k*xyz[:,b]),'Wrist axis displaced')

    def paired(self,name,rest,full=False):
        """Test a shared shaft at exported keys and halfway between every pair."""
        basic = name.removeprefix('staff_')
        meta = self.meta[name]
        base = drill_check.timing(name,meta) if name in drill_check.DRILL else self.meta[basic]
        for field in ('seconds','loop','contact','speed','support','stride'):
            expect(meta.get(field)==base.get(field),f'{name} timing changed')
        expect(meta['grip']=='staff' and meta['spacing']==.255,'Unknown hand spacing')
        xyz,basis = self.transforms(name,midpoints=True)
        if basic=='yield':
            # After the concession the staff has fallen and the hands open.
            take = np.linspace(0.,meta['seconds'],len(xyz))<=meta['contact']+1.e-6
            xyz,basis = xyz[take],basis[take]
        right,left = self.nodes['grip_r'],self.nodes['grip_l']
        grip = xyz[:,right]
        shaft = basis[:,right,:,1]
        error = length(grip-.255*shaft-xyz[:,left])
        expect(error[::2].max()<.00002,f'{name} rear hand misses the wood')
        expect(error.max()<.0016,f'{name} rear hand slips {1000*error.max():.1f} mm between samples')
        expect(np.sum(shaft*basis[:,left,:,1],axis=1).min()>.99998,'Grip axes have diverged')
        camera = self.item['kind']=='view'
        if camera and basic in ('ready','guard','armed_walk','armed_run'):
            for hand in (right,left):
                x,y,z = xyz[:,hand].T
                expect((z>.20).all() and np.max(np.abs(x/z))<1.06 and np.max(np.abs(y/z))<.65,
                       f'{name} grip is outside the first-person frame')
        if basic in ('attack','heavy'):
            j = round(meta['contact']/meta['seconds']*(len(xyz)-1))
            x,y,z = grip[j]+shaft[j]*1.1
            if camera:
                expect(z>1.2 and abs(x/z)<.07 and abs(y/z)<.07,'Tip misses the aiming point')
            else:
                expect(abs(x)<.14 and 1.<y<1.48 and z>1.54,'Strike misses the target')
                expect(xyz[j,self.nodes['lowerarm_r'],1]<xyz[j,self.nodes['upperarm_r'],1],
                       'Raised elbow at impact')
        for side in ('_l','_r'):
            upper,elbow,wrist,middle = (xyz[:,self.nodes[n+side]] for n in
                                        ('upperarm','lowerarm','hand','middle_01'))
            a,b = wrist-elbow,middle-wrist
            bend = np.degrees(np.arccos(np.clip((a*b).sum(1)/(length(a)*length(b)),-1.,1.)))
            gap = min(distance(upper,elbow,grip,shaft).min(),
                      distance(elbow,.85*wrist+.15*elbow,grip,shaft).min())
            expect(bend.max()<48. and gap>.078,f'{name} wrist or elbow clearance')
        clothing = np.inf
        if not camera:
            gap = distance(xyz[:,self.nodes['pelvis']],xyz[:,self.nodes['neck_01']],grip,shaft)
            expect(gap.min()>.16,f'{name} butt passes through the torso')
            if full:
                clothing = shaft_clearance(self,xyz,basis,grip,shaft,rest)
                expect(clothing>.018,f'{name} staff centreline is {1000*clothing:.1f} mm from the clothes')
        return error.max(),clothing

    def lower(self,meta,hands,full):
        """Keep the tablet hanging from its loop all the way down to the street."""
        expect(meta['line']==dict(start='rope',end='cord',radius=.002),'Cord anchors changed')
        expect(meta['socket']=='item' and meta['props']==['tablet'] and not meta['loop'],
               'Invalid tablet attachment')
        expect(meta['seconds']==4.8 and meta['hold']==4.25,'Missing delivery hold')
        xyz,basis = self.transforms('lower_tablet',midpoints=full)
        item = self.nodes['item']
        start = xyz[:,self.nodes['rope']]
        end = xyz[:,item]+basis[:,item]@[0.,.117,.013]
        size = length(end-start)
        expect(np.all(start[:,1]>end[:,1]) and np.min(np.diff(size))>-.0002,'Cord pays out backwards')
        expect(np.min(end[:,2])>.49 and np.min(start[:,2])>.49,'Cord inside rail')
        frame = round(meta['hold']/meta['seconds']*(len(xyz)-1))
        expect(abs(xyz[frame,item,1]+2.05)<.03,'Tablet misses the street handoff')
        gap = hands.cord(xyz,basis,start,end,full)
        expect(gap<.0025,f'Fingertips are {1000*gap:.1f} mm off the cord')
        return gap

    def actor(self, article, full=False):
        # Stitching both panels with the very same weights prevents cracks at
        # the shoulder in any blended pose. The UV seam duplicates are fine.
        seams = {}
        for node,attr,_ in self.meshes():
            role = node['extras']['view']
            if node['extras']['finish']=='Homespun' and role in ('arms','body'):
                seams[role] = {v.tobytes(): (j.astype('<u2',copy=False).tobytes(),w.tobytes()) for v,j,w in zip(
                    attr['POSITION'],attr['JOINTS_0'],attr['WEIGHTS_0'])}
        shared = set(seams['arms']).intersection(seams['body'])
        expect(len(shared)>=72,'Expected two closed sleeve seams')
        expect(all(seams['arms'][s]==seams['body'][s] for s in shared),'Sleeve seam weights disagree')
        expected = set(GESTURES)
        if self.key == 'zoe':
            expected.update(('cough','lower_tablet'))
        if self.key=='petros':
            expected.update(charge_check.CLIPS)
        if self.key in watch_check.ROLES:
            expected.update(watch_check.DURATION)
        if self.key in ('player','leon'):
            expected.update(DUEL)
            expected.update('staff_'+k for k in DUEL)
            drill_check.assess(self,full)
        expected.update(PRESENT.get(self.key,()))
        expect(expected.issubset(self.meta),'Required clips missing')
        carry = self.key in PRESENT or 'check_letter' in self.meta
        slots = ['grip_r','grip_l','eyes']+(['item'] if carry else [])
        if self.key == 'zoe':
            slots.append('rope')
        if self.key=='petros' or self.key.startswith('watch_'):
            slots.extend(('palm_l','palm_r'))
        expect(slots==self.item['sockets'],'Unexpected attachment slots')
        for key in slots:
            node = self.doc['nodes'][self.nodes[key]]
            expect(node['extras']['socket']==key,'Missing socket metadata')
        rest,_ = self.transforms()
        skin = self.doc['skins'][0]
        inverse = self.values[skin['inverseBindMatrices']].reshape(-1,4,4)
        expect(len(inverse)==self.item['joints'] and
               close(-inverse[:,3,:3],rest[0,skin['joints']]),'Bad bind pose')
        min_gap = max_bend = max_tip = max_spacing = max_rail = max_line = 0.
        min_cloth = np.inf
        blink = opening = None
        hands = Hands(self,rest) if carry else None
        for name,meta in self.meta.items():
            xyz,basis = self.transforms(name)
            if name=='idle':
                blink = portrait_contact(self,xyz,basis,rest,full)
            elif name=='talk':
                opening = speech(self,xyz,basis,rest,full)
            self.forearms(xyz,basis,rest)
            if name.startswith('staff_'):
                error,clothing = self.paired(name,rest,full)
                max_spacing = max(max_spacing,error)
                min_cloth = min(min_cloth,clothing)
            if name in CONTACTS:
                expect(close(meta['contact'],CONTACTS[name]),'Unexpected contact time')
            if self.key=='zoe' and name not in ('walk','run'):
                braced = name not in ('show_board','show_tablet','lower_tablet','show_letter','lift_letter')
                gap = rail_contact(self,xyz,basis,rest,braced,full)
                expect(gap<.003,f'{name} loses contact with the rail by {1000*gap:.1f} mm')
                max_rail = max(max_rail,gap)
                if name=='lower_tablet':
                    max_line = self.lower(meta,hands,full)
            def get(j):
                return xyz[:,self.nodes[j]]
            if name in ARTICLES:
                expect(meta['props']==ARTICLES[name] and meta['socket']=='item','Wrong held article')
                expect(not meta['loop'] and 0.<meta['hold']<meta['seconds'],'Invalid hold cue')
                frame = round(meta['hold']/meta['seconds']*(len(xyz)-1))
                anchor = get('item')
                expect(anchor[frame,1]>anchor[0,1]+.06 and anchor[frame,2]>.37,
                       'Article is not lifted toward the listener')
                front = basis[frame,self.nodes['item'],:,2]
                if name in ('show_tape','show_tablet'):
                    expect(front[2]>.85,'The clue must face the listener')
                if name=='show_board':
                    expect(front[1]>.98,'The tray is too steep')
                for s in ('_r','_l'):
                    wrist = get('hand'+s)
                    a,b = wrist-get('lowerarm'+s),get('middle_01'+s)-wrist
                    bend = np.rad2deg(np.arccos(np.clip((a*b).sum(1)/(length(a)*length(b)),-1.,1.)))
                    expect(bend.max()<50.,f'{name} extreme wrist bend')
                max_tip = max(max_tip,hands.test(xyz,basis,meta,article,full))
            if (self.key,name) in weigh_check.ITEMS:
                max_tip = max(max_tip,weigh_check.assess(self,name,hands,article,full))
            if name.endswith(('run','walk')) or name in ('rush','brisk'):
                expect(close(meta['seconds']*meta['speed'],meta['stride']), 'Stride mismatch')
                stop = meta['support']
                u = np.linspace(0.,1.,meta['frames'])
                for side,offset in (('l',0.),('r',.5)):
                    phase = (u+offset)%1.
                    planted = phase<=stop
                    foot = self.nodes['foot_'+side]
                    ball = self.nodes['ball_'+side]
                    scale = self.item['height']/1.731
                    # Before toe-off the ankle tracks the ground. As the heel
                    # rises, test the loaded forefoot instead of the ankle.
                    raised = basis[:,foot,1,2]<-.02
                    pad = [0.,-.011*scale-rest[0,ball,1],.032*scale]
                    far = xyz[:,ball] + basis[:,ball] @ pad
                    for subset,mark in ((raised,far),(~raised,xyz[:,foot])):
                        live = planted & subset
                        if live.any():
                            z = mark[:,2] + phase*meta['stride']
                            expect(np.ptp(z[live])<.006, f'{name} support skate above 6 mm')
                    # Decode the actual weighted sole. A mathematically planted
                    # ankle can still leave the tip of its boot in midair.
                    soles = []
                    for node,attr,_ in self.meshes():
                        if node['extras']['finish']!='Cobbler':
                            continue
                        v = attr['POSITION']
                        visible = (v[:,1]<.015*scale) & ((v[:,0]>0)==(side=='l'))
                        if not visible.any():
                            continue
                        joints = attr['JOINTS_0'][visible]
                        weights = attr['WEIGHTS_0'][visible]/255.
                        relative = v[visible,None,:]-rest[0,joints]
                        y = np.einsum('nijd,ijd->nij',basis[:,joints,1,:],relative)
                        y += xyz[:,joints,1]
                        soles.append(np.sum(y*weights,axis=2).min(1))
                    height = np.min(soles,axis=0)
                    expect(np.abs(height[planted]).max()<.005 and height.min()>-.003,
                           f'{name} outsole loses contact with ground')
            if name not in DUEL or self.key=='petros':
                continue
            grip = get('grip_r')
            shaft = basis[:,self.nodes['grip_r'],:,1]
            expect(close(length(shaft),1.),'Scaled weapon socket')
            upper,elbow,wrist = (get(j+'_r') for j in ('upperarm','lowerarm','hand'))
            middle = get('middle_01_r')
            a,b = wrist-elbow,middle-wrist
            bend = np.rad2deg(np.arccos(np.clip((a*b).sum(1)/(length(a)*length(b)),-1.,1.)))
            max_bend = max(max_bend,bend.max())
            # Stop short of the wrist. The palm is deliberately touching wood.
            gap = min(distance(upper,elbow,grip,shaft).min(),
                      distance(elbow,.85*wrist+.15*elbow,grip,shaft).min())
            min_gap = min(min_gap or gap,gap)
            expect(gap>.078,f'{name} staff crosses the elbow or sleeve')
            expect(bend.max()<55.,f'{name} extreme wrist bend')
            if name in ('attack','heavy'):
                k = round(meta['contact']/meta['seconds']*(len(xyz)-1))
                tip = grip[k]+shaft[k]*WEAPONS['staff'][1]
                expect(abs(tip[0])<.14 and .9<tip[1]<1.52 and tip[2]>1.53,
                       f'{name} misses the contact target')
                expect(elbow[k,1]<upper[k,1] and length(wrist[k]-upper[k])>.41,
                       f'{name} elbow is high or folded at contact')
        line = f"{self.item['joints']} joints, {len(self.meta)} clips"
        if min_gap:
            line += f', staff axis to arm ≥ {min_gap*1000:.1f} mm, wrist ≤ {max_bend:.1f}°'
        if max_tip:
            line += f', sampled fingertip error ≤ {max_tip*1000:.1f} mm'
        if max_line:
            line += f', rail error ≤ {max_rail*1000:.2f} mm, cord error ≤ {max_line*1000:.2f} mm'
        if max_spacing:
            line += f', paired grip error ≤ {max_spacing*1000:.2f} mm'
        if np.isfinite(min_cloth):
            line += f', shaft axis to clothing ≥ {min_cloth*1000:.1f} mm'
        if self.key=='player':
            shell = load_check.assess(self,rest,full)
            if shell is not None:
                line += f', sampled willow clearance ≥ {shell*1000:.1f} mm'
            line += defence_check.assess(self,rest,full)
            line += catch_check.assess(self,rest,full)
        if self.key=='petros':
            line += charge_check.assess(self,rest,full)
        if self.key in watch_check.ROLES:
            line += watch_check.assess(self,rest,full)
        if self.key=='leon':
            line += bowl_check.actor(self,hands,article,full)
        line += post_check.actor(self,hands,article,full)
        if blink is not None:
            line += f', exposed eye at blink ≤ {blink:.2f} mm²'
        if opening is not None:
            line += f', speech seal to {opening:.2f} mm open'
        return line

    def prop(self):
        expect(self.item['unit']=='metre' and self.item['forward']=='+Z' and self.item['up']=='+Y',
               'Expected metric display axes')
        expect(self.item['inspect']['size']>0.,'Invalid inspection framing')
        if self.key in WEAPONS:
            lo,hi = WEAPONS[self.key]
            expect((lo,hi)==(self.item['tail'],self.item['tip']), 'Weapon grip placement')
            xyz,_ = self.transforms()
            for node,y in (('tip',hi),('butt',lo)):
                expect(close(xyz[0,self.nodes[node]],[0,y,0]), 'Weapon end marker')
        elif self.key=='board':
            self.table_game()
            return '30 counters, dice read 2, 6, 5'
        elif self.key=='tablet':
            xyz,_ = self.transforms()
            expect(self.item['sockets']==['cord'] and close(xyz[0,self.nodes['cord']],[0.,.117,.013]),
                   'The cord anchor must sit on the top loop')
        elif self.key=='coin':
            size = np.ptp(self.item['bounds'],axis=0)
            expect(np.all(np.abs(size[:2]-.016)<.001),'Coin size')
        elif self.key=='coin_bowl':
            bowl_check.prop(self)
            return 'closed metal dish and seven movable coins'
        elif self.key in ('letter','decoy'):
            return post_check.prop(self)
        return self.item['kind']

    def table_game(self):
        points = {'light':{6:7,9:1,10:2,23:2,24:2,1:1},
                  'dark':{8:2,11:2,12:2,13:1,14:2,15:2,18:2,20:2}}
        expect(len(self.item['stacks'])==sum(map(len,points.values())),'Wrong number of stacks')
        children = set()
        for stack in self.item['stacks']:
            i = self.nodes[stack['node']]
            entries = self.doc['nodes'][i]['children']
            expect(points[stack['side']].pop(stack['line'])==stack['count']==len(entries),
                   'A stack differs from the WellHouse board')
            children.update(entries)
        expect(len(children)==30 and self.item['pieces']==[15,15],'Missing counter meshes')
        for i in children:
            expect('mesh' in self.doc['nodes'][i],'Expected a movable checker')
        xyz,basis = self.transforms()
        throw = {}
        for node,attr,index in self.meshes():
            name = node['name']
            if name not in self.item['dice']:
                continue
            # Count the actual visible pips. A changed yaw, swapped die or
            # incorrect handedness must fail even if the labels still match.
            i = self.nodes[name]
            p = attr['POSITION'] @ basis[0,i].T
            expect(abs(xyz[0,i,2]+p[:,2].min()-.014)<.0005,'Floating die')
            active = (p[:,2]>.010) & (attr['COLOR_0'][:,0]<80)
            edges = np.concatenate([index[:,[0,1]],index[:,[1,2]],index[:,[2,0]]])
            graph = coo_matrix((np.ones(len(edges)),edges.T),shape=(len(p),len(p)))
            _,labels = connected_components(graph,directed=False)
            throw[name] = len(np.unique(labels[active]))
        expect([throw[k] for k in self.item['dice']]==self.item['throw']==[2,6,5],
               'The thrown dice do not match the story')

    def camera(self, player):
        expect(self.meta==player.meta,'World and camera clips are out of step')
        defence_check.camera(player,self)
        for field in ('swatches','appearance'):
            if field in self.item:
                expect(self.item[field]==player.item[field],f'Camera {field} differs from player')
        expect(self.item['anchor']=='camera','Unexpected camera anchor')
        slots = ['grip_r','grip_l']+(['item'] if 'check_letter' in self.meta else [])
        expect(self.item['sockets']==slots,'Missing camera attachment')
        post_check.camera(player,self)
        drill_check.camera(player,self)
        grip = self.nodes['grip_r']
        rest,_ = self.transforms()
        for name in self.anim:
            xyz,basis = self.transforms(name)
            self.forearms(xyz,basis,rest)
            if name.startswith('staff_'):
                self.paired(name,rest)
            # A camera-space adjustment may change the shoulder mount. From
            # elbow to tip the hand and staff must still move as one unit.
            if name not in ('armed_run','armed_walk'):
                world,rot = player.transforms(name)
                a,b = self.nodes['upperarm_r'],player.nodes['upperarm_r']
                g = player.nodes['grip_r']
                ours = np.einsum('nji,nj->ni',basis[:,a],xyz[:,grip]-xyz[:,a])
                theirs = np.einsum('nji,nj->ni',rot[:,b],world[:,g]-world[:,b])
                expect(close(ours,theirs),'Camera arm length or wrist path changed')
            load_check.check_camera(name,xyz,basis,grip)
            if name in ('ready','guard','armed_run','armed_walk'):
                x,y,z = xyz[:,grip].T
                expect((z>.20).all(),'Grip behind camera')
                expect((np.abs(x/z)<1.04).all() and (np.abs(y/z)<.64).all(),
                       f'{name} has an off-screen grip at 16:9 and 67 degrees')
        return f"{self.item['joints']} joints, {len(self.meta)} synced camera clips"

    def fitting(self, host, full):
        """Retarget the mesh to the wearer's animated skeleton by index."""
        owner,gear,slot,over = FITTINGS[self.key]
        fields = ('actor','gear','slot','over','recipe','appearance')
        extras = self.doc['asset']['extras']
        expect(all(self.item.get(k)==extras.get(k) for k in fields),'Fitting metadata changed')
        expect(tuple(self.item.get(k) for k in fields[:4])==(owner,gear,slot,over)
               and owner==host.key,'Wrong actor, garment or slot')
        expect(self.item['appearance']==host.item['appearance'],'Stale pattern for this body')
        expect(not self.anim and self.item['maxDroppedInfluence']<.015,'Overloaded fitting skin')
        a,b = self.doc['skins'][0],host.doc['skins'][0]
        expect(a['joints']==b['joints'] and self.item['joints']==host.item['joints']
               and all(self.doc['nodes'][i]['name']==host.doc['nodes'][i]['name'] for i in a['joints']),
               'Different fitting skeleton')
        expect(np.array_equal(self.values[a['inverseBindMatrices']],host.values[b['inverseBindMatrices']]),
               'Incompatible inverse binds')
        rest,_ = host.transforms()
        own,_ = self.transforms()
        expect(close(own[:,a['joints']],rest[:,a['joints']]),'Wrong rest pose')
        result = f"{owner} {slot}, {len(a['joints'])} matching joints"
        if gear=='wraps':
            return result
        nearest = np.inf
        takes = ['staff_'+key for key in DUEL]
        takes.extend(k for k in drill_check.DRILL if k in host.meta)
        for name in (takes if full else ['staff_attack']):
            xyz,basis = host.transforms(name,midpoints=full)
            times = np.linspace(0.,host.meta[name]['seconds'],len(xyz))
            if not full:
                take = (times>=.24)&(times<=.36)
                xyz,basis = xyz[take],basis[take]
            elif name=='staff_yield':
                take = times<=host.meta[name]['contact']+1.e-6
                xyz,basis = xyz[take],basis[take]
            i = host.nodes['grip_r']
            gap = shaft_clearance(self,xyz,basis,xyz[:,i],basis[:,i,:,1],rest)
            expect(.018<gap<np.inf,f'{name} shaft is {1000*gap:.1f} mm from {self.key}')
            nearest = min(nearest,gap)
        return result+f', tested shaft gap ≥ {1000*nearest:.1f} mm'

    def camera_wrap(self, world):
        """Match every vertex, triangle and weighted bone, in both views."""
        a,b = list(self.meshes()),list(world.meshes())
        expect(len(a)==len(b) and self.item['recipe']==world.item['recipe'],'Mismatched wraps')
        def origin(model):
            rest,_ = model.transforms()
            return rest[0,model.nodes['hand_r']]
        mapping = np.array([world.nodes[self.doc['nodes'][i]['name']]
                            for i in self.doc['skins'][0]['joints']])
        delta = origin(self)-origin(world)
        for (_,first,faces),(_,third,indices) in zip(a,b):
            expect(np.array_equal(faces,indices) and close(first['POSITION'],third['POSITION']+delta),
                   'Camera wrap does not follow the same pattern')
            expect(np.array_equal(mapping[first['JOINTS_0']],third['JOINTS_0']) and
                   np.array_equal(first['WEIGHTS_0'],third['WEIGHTS_0']),'Camera wrap weights diverge')


def motion_reference(model):
    """World bounds and centroid at ready, staff contact and recovery in metres.

    Comparing unordered geometry aggregates survives a DCC importer's vertex
    reordering at UV seams. Check every mesh, including the tiny brass studs.
    """
    name = 'staff_attack'
    clip = model.meta[name]
    xyz,basis = model.transforms(name)
    skin = model.doc['skins'][0]
    rest = -model.values[skin['inverseBindMatrices']].reshape(-1,4,4)[:,3,:3]
    poses = []
    for t in (0.,clip['contact'],.55):
        j = round(t/clip['seconds']*(len(xyz)-1))
        result = {}
        for node,a,_ in model.meshes():
            joints = a['JOINTS_0']
            rel = a['POSITION'][:,None,:]-rest[joints]
            p = xyz[j,joints]+np.einsum('vjkl,vjl->vjk',basis[j,joints],rel)
            v = np.sum(p*a['WEIGHTS_0'][:,:,None],axis=1)/255.
            result[node['name']] = np.stack([v.min(0),v.max(0),v.mean(0)]).round(6).tolist()
        poses.append(dict(seconds=t,meshes=result))
    return dict(clip=name,statistics=['min','max','centroid'],poses=poses)


def mesh_finishes(model):
    """Resolve remapped textures before comparing glTF materials."""
    doc = model.doc
    result = {}
    for node in doc['nodes']:
        if 'mesh' not in node:
            continue
        primitives = doc['meshes'][node['mesh']]['primitives']
        expect(len(primitives)==1,'Expected one finish per garment mesh')
        material = deepcopy(doc['materials'][primitives[0]['material']])
        for fields in (material,material.get('pbrMetallicRoughness',{})):
            for name,value in fields.items():
                if name.endswith('Texture'):
                    texture = doc['textures'][value['index']]
                    value['index'] = doc['images'][texture['source']]['name']
        result[node['name']] = material
    return result


def compare_motion(ref,computed):
    expect(ref['clip']==computed['clip'] and ref['statistics']==computed['statistics'] and
           len(ref['poses'])==len(computed['poses']),'Changed motion reference')
    for a,b in zip(ref['poses'],computed['poses']):
        left,right = a['meshes'],b['meshes']
        expect(a['seconds']==b['seconds'] and left.keys()==right.keys() and
               all(close(left[k],right[k],tol=2.e-6) for k in left),'Unexpected clothing deformation')


def check_kit(folder, manifest, full=False):
    """Prove that a dressed export still contains the exact original meshes and clips."""
    kit = manifest['kit']
    armor,accessory = kit['armor'],kit['accessory']
    expect(armor in ('linen','quilted') and accessory in ('none','sash','wraps'),'Unknown kit')
    body = ['quilted'] if armor=='quilted' else []
    if accessory=='sash':
        body.append('sash_quilted' if armor=='quilted' else 'sash')
    if accessory=='wraps':
        body.append('wraps')
    expected = dict(player=body,player_view=['wraps_view'] if accessory=='wraps' else [])
    expect(kit['layers']==expected,'Wrong layers for outfit')
    folder_parts = folder/'Parts'
    modular = json.loads((folder_parts/'manifest.json').read_text('utf8'))['assets']
    expect(set(modular)=={*expected,*body,*expected['player_view']},'Missing original parts')
    expect(set(manifest['assets'])=={*expected,*WEAPONS},'Missing dressed character or weapon')
    source = {key:File(folder_parts,key,item) for key,item in modular.items()}
    output = {key:File(folder,key,item) for key,item in manifest['assets'].items()}
    for key in WEAPONS:
        source[key] = output[key]
        output[key].prop()

    hashes = kit['provenance']
    expect(hashes['sourceGLBs']=={k:m.item['sha256'] for k,m in source.items()},
           'Provenance does not match the modular originals')
    required = {'Body.json','Portraits.json','MPFB_LICENSE.md'}
    expect(required<=hashes['records'].keys()<=required|{'Traveller.json'},'Wrong rights records')
    for key,wanted in hashes['records'].items():
        expect(sha256((folder/key).read_bytes()).hexdigest()==wanted,'Changed source record '+key)
    if 'Traveller.json' in hashes['records']:
        recipe = json.loads((folder/'Traveller.json').read_text('utf8'))
        encoded = json.dumps(recipe,sort_keys=True,ensure_ascii=False).encode('utf8')
        expect(sha256(encoded).hexdigest()==source['player'].item['appearance'],'Stale traveller recipe')
    def textures(models):
        entries = {}
        for model in models.values():
            for im in model.doc.get('images',[]):
                view = model.doc['bufferViews'][im['bufferView']]
                start = view.get('byteOffset',0)
                payload = model.binary[start:start+view['byteLength']]
                key = im['name']
                checksum = sha256(payload).hexdigest()
                expect(entries.setdefault(key,checksum)==checksum,'Conflicting texture name '+key)
        return entries
    expect(textures(source)==hashes['embeddedImages']==textures(output),'Texture data changed')
    for key,parts in expected.items():
        model,base = output[key],source[key]
        expect(len(model.doc['skins'])==1 and model.doc['skins']==base.doc['skins'],
               'Export needs one original skeleton')
        expect(model.anim==base.anim and model.binary[:len(base.binary)]==base.binary,
               'A clip or the original binary was altered')
        expect(model.item['fitted']==parts==model.doc['asset']['extras']['fitted'],'Stale fitting list')
        compare_motion(kit['motion'][key],motion_reference(model))
        for part in parts:
            source[part].fitting(base,False)
        originals = [(p,node,a,f) for p in [key,*parts] for node,a,f in source[p].meshes()]
        finishes = {name:value for p in [key,*parts] for name,value in mesh_finishes(source[p]).items()}
        expect(finishes==mesh_finishes(model),'A fitted material or texture changed')
        joined = list(model.meshes())
        expect(len(originals)==len(joined),'Missing or duplicate mesh')
        for (part,node,a,indices),(merged,b,faces) in zip(originals,joined):
            expect(merged['extras'].get('fitting',key)==part and node['name']==merged['name']
                   and a.keys()==b.keys() and all(np.array_equal(a[k],b[k]) for k in a)
                   and np.array_equal(indices,faces),'Dressed mesh differs from original '+part)
        if key=='player':
            report = model.actor(None,full)
        else:
            report = model.camera(output['player'])
        print(f'OK  {key} + {", ".join(parts) or "base clothing"}, {report}')
    if 'wraps_view' in source:
        source['wraps_view'].camera_wrap(source['wraps'])
    print('OK  Single rig, all original mesh data, animations, textures and source records')


def check(folder, full=False):
    manifest = json.loads((folder/'manifest.json').read_text('utf8'))
    expect((manifest['unit'],manifest['up'],manifest['forward'])==('metre','+Y','+Z'),'Axes')
    if 'kit' in manifest:
        return check_kit(folder,manifest,full)
    assets = manifest['assets']
    required = {*CAST,*WEAPONS,'player_view','loaf','selvedge','selvedge_a','selvedge_b',
                'board','tablet','coin','figs'}
    expect(required.issubset(assets), 'Build the full cast and props before checking')
    if FITTINGS.keys() & assets.keys():
        expect(FITTINGS.keys()<=assets.keys(),'Build all five fittings with the player')
        expect(assets['sash']['recipe']==assets['sash_quilted']['recipe'],'Mismatched sashes')
    if {'changer','maria'} & assets.keys():
        expect({'purse_light','purse_heavy'}<=assets.keys(),'Build the matching purses')
    if {'purse_light','purse_heavy'}<=assets.keys():
        weigh_check.pair(*(File(folder,key,assets[key]) for key in ('purse_light','purse_heavy')))
    if any(drill_check.DRILL.keys() & assets[k]['clips'].keys() for k in ('player','leon')):
        drill_check.pair(*(File(folder,k,assets[k]) for k in ('player','leon','staff')),full=full)
    if 'petros' in assets:
        guard = File(folder,'petros',assets['petros'])
        defence_check.pair(File(folder,'player',assets['player']),guard,full)
        bowl_check.pair(File(folder,'leon',assets['leon']),guard,full)
    if {'coin_bowl','purse_light'}<=assets.keys():
        bowl_check.covered(*(File(folder,key,assets[key]) for key in ('coin_bowl','purse_light')))
    if {'letter','decoy'} & assets.keys() or 'check_letter' in assets['player']['clips']:
        expect({'letter','decoy'}<=assets.keys(),'Build both private packets')
        post_check.pair(*(File(folder,key,assets[key]) for key in
                          ('player','irene','zoe','stranger','letter')))
        if 'lift_letter' in assets['zoe']['clips']:
            sender,reader,packet = (File(folder,k,assets[k]) for k in ('player','zoe','letter'))
            haul_check.pair(sender,reader,packet,full)
    if any(key in assets for key in watch_check.ROLES):
        patrol = [File(folder,k,assets[k]) for k in watch_check.ROLES if k in assets]
        gear = [File(folder,k,assets[k]) for k in ('wraps','quilted') if k in assets]
        courier = File(folder,'player',assets['player'])
        watch_check.pair(courier,patrol,gear,full)
        catch_check.pair(courier,patrol,gear,full)
    tape = {}
    articles = {}
    def article(key):
        if key not in articles:
            articles[key] = Article(File(folder,key,assets[key]))
        return articles[key]
    for key,item in assets.items():
        try:
            model = File(folder,key,item)
            if item['kind']=='view':
                detail = model.camera(File(folder,'player',assets['player']))
            elif key in FITTINGS:
                source = FITTINGS[key][0]
                detail = model.fitting(File(folder,source,assets[source]),full)
                if key=='wraps_view':
                    model.camera_wrap(File(folder,'wraps',assets['wraps']))
            else:
                detail = model.actor(article,full) if item['kind']=='actor' else model.prop()
            if key.startswith('selvedge'):
                tape[key] = np.concatenate([a['POSITION'] for _,a,_ in model.meshes()])
            print(f"OK  {key:13} {item['triangles']:6} triangles, {detail}")
        except Exception as error:
            raise ValueError(f'{key} failed verification') from error
    # Both torn edges have one common origin. Compare the exact position
    # multiset, including stray threads and the weaver's extended sixth stitch.
    def sorted_points(v):
        return v[np.lexsort(v.T)]
    expect(np.array_equal(sorted_points(tape['selvedge']),
                          sorted_points(np.vstack([tape['selvedge_a'],tape['selvedge_b']]))),
           'Torn evidence does not reconstruct the original tape')
    print('OK  Torn halves reconstruct the evidence at the same origin')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=OUTPUT)
    parser.add_argument('--all-frames',action='store_true',
                        help='Sample fingertip contact and staff clearance against skinned clothing')
    args = parser.parse_args()
    check(args.folder,args.all_frames)
