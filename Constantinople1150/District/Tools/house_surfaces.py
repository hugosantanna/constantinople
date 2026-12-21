"""Dress First Hill's housing while leaving the master survey untouched.

Run after grouping the campaign actors. A local mesh can be instanced by
many households. Split only by ward, sharing the expensive material maps
and rendering recipes. The original mesh, hinge, triangle order, collision,
actor position and style tag stay unchanged.
"""
from collections import Counter, defaultdict
import json
import re
import struct

import numpy as np

import east_house_finish as craft
from campaign_mesh import load
from district_surfaces import material
from mesh_record import matches_piece
from quarters_palette import WALLS, PANS, SHOP_WASH
import stonework as sw


PREFIX = 'FH_Dwelling'
# These are craft groupings within the campaign only, not period boundaries.
REGION = {'Mangana':'Dyers', 'Marmara':'Porters', 'East gardens':'Gardens',
          'First hill':'Market', 'Mese':'Mese'}
LOCAL = re.compile(r'FH_(House|Joinery)(?:East|Marmara|Mangana)?[123][0-7]')
SLOPE = re.compile(r'Quarter(Home|Hill|Joinery)(?:[a-zA-Z]+)?[123][0-7]')
GROVE = re.compile(r'GroveFront[0-5]')
SHOP = re.compile(r'Weather_House_(0[1-9]|1[012])(_Trim)?')
SHUTTER = ('FH_ShutterL','FH_ShutterR')

# Linear tints multiply the physically shared surfaces, including the
# existing per-vertex darkening on hand-made frames and shop fronts.
WALL = {
    'Porters': ((.86,.96,1.),(.56,.80,.91),(.84,.82,.69),(1.,.98,.93)),
    'Dyers': ((.70,.83,.98),(.99,.70,.71),(.66,.90,.82),(.99,.98,.94)),
    'Gardens': ((.91,.98,.88),(1.,.89,.83),(.82,.96,1.),(.99,.98,.97)),
    'Cypress': ((.83,.94,1.),(.73,.83,.79),(1.,.90,.69),(.77,.90,.68)),
    'Market': ((1.,.97,.91),(.78,.96,.83),(.77,.87,1.),(.98,.75,.76)),
    'Mese': ((.68,.83,1.),(1.,.99,.93),(.76,.89,.72),(.97,.74,.69)),
}
LACQUER = {
    'Porters': ((.24,.65,.74),(.42,.59,.76),(.74,.48,.34)),
    'Dyers': ((.25,.37,.82),(.79,.29,.32),(.39,.71,.56)),
    'Gardens': ((.28,.65,.66),(.64,.56,.35),(.42,.59,.48)),
    'Cypress': ((.24,.43,.36),(.61,.68,.39),(.36,.43,.54)),
    'Market': ((.79,.36,.22),(.56,.65,.30),(.22,.55,.61)),
    'Mese': ((.22,.40,.65),(.68,.36,.32),(.55,.67,.59)),
}
# Weights for dressed ashlar, salvaged stone and levelling courses on the
# street storey. A shop plinth can use a different batch than the house.
LOWER = {
    'Porters': ('Bond','Rake','Rake','Ashlar','Rake'),
    'Dyers': ('Bond','Ashlar','Rake','Bond','Rake'),
    'Cypress': ('Rake','Bond','Rake','Ashlar','Rake'),
    'Market': ('Ashlar','Rake','Bond','Rake','Bond'),
    'Mese': ('Ashlar','Bond','Ashlar','Rake','Ashlar'),
}
STONE_TINT = {
    'Porters': (.90,.96,1.), 'Dyers': (.98,.925,.93),
    'Gardens': (.95,.99,.94),
    'Cypress': (.78,.84,.75), 'Market': (1.,.97,.89), 'Mese': (.985,.972,.998),
}
PAN_COLOUR = {
    'RosePans': (.94,1.,1.), 'UmberPans': (.52,.79,.91),
    'MarlPans': (.92,1.,.83), 'RussetPans': (.69,.54,.55),
    'WeatheredPans': (.59,.93,1.), 'PanCovers': (.98,.91,.89),
    'BurntTiles': (.52,.64,.87),
}
assert set(PANS)==PAN_COLOUR.keys()
RECIPES = {**dict.fromkeys(craft.common.WASH,1024), 'Rake':1024, 'Bond':1024, 'Ashlar':1024,
           'Kiln':2048, 'Shutters':1024, 'Door':1024, 'DoorPlain':1024,
           'Screen':1024, 'Valance':1024, **craft.EXTRA}


def register():
    """Use the existing PBR import path and digest-checked surface cache."""
    recipes={}
    for key,n in RECIPES.items():
        flags={}
        if key in craft.WASH or key in ('Rake','Bond','Ashlar','Kiln','GardenBase'):
            flags['weathered']=True
        if key=='Valance':
            flags['both']=True
        name=PREFIX+key
        # Only the three East maps use the new source digest.
        module=craft if key in craft.EXTRA else craft.common
        material(module,key,name,n,**flags)
        recipes[name]=sw.surfaces[name]
    return recipes


def addresses(world,checks):
    """Find the actual parcel using the pivot in the baked pose.

    A district name inferred from the prototype misses shared types. The
    centre of a court plan and an actor pivot agree to five decimals.
    """
    def read(name):
        return json.loads((checks/(name+'.json')).read_text('utf8'))
    first={tuple(np.mean(p['plan'],axis=0).round(5)):p['ward']
           for p in read('Campaign/Courts')['plots']}
    older={tuple(q['pose'][:2]):q['zone'] for q in read('Quarters')['lots']
           if q['levels']}
    groups=defaultdict(list)
    homes=Counter()
    for i,row in enumerate(world['actors']):
        key=row[0]
        point=tuple(row[1:3])
        if LOCAL.fullmatch(key):
            ward=first[point]
            house=key.startswith('FH_House')
        elif SLOPE.fullmatch(key):
            ward=REGION[older[point]]
            house=not key.startswith('QuarterJoinery')
        elif SHOP.fullmatch(key):
            ward='Mese'
            house=not key.endswith('_Trim')
        elif GROVE.fullmatch(key):
            ward='Cypress'
            house=True
        elif key in SHUTTER:
            ward='Cypress'
            house=False
        else:
            continue
        if house:
            homes[ward]+=1
        groups[key,ward].append(i)
    return groups,homes


class Surface:
    """Change only colour, UV0 and material slots on pre-existing corners."""
    def __init__(self,src,name,meta,ward,materials):
        self.name,self.ward=name,ward
        self.meta=meta
        self.source=src/(name+'.regia')
        self.v,self.f=load(self.source)
        self.p=self.v['pos']
        self.uv=self.v['uv']
        self.colour=self.v['rgba'][:,:3]
        self.keys=np.asarray(meta['materials'],dtype=object)[self.f[:,3]]
        self.modified=Counter()
        self.seed=sw.seedfor(name+'/'+ward)
        self.salt=(self.seed%137)/137.
        self.dye=LACQUER[ward][self.seed%3]
        self.wash=WALL[ward][(self.seed//7)%4]
        self.base=GROVE.fullmatch(name)
        self.shop=SHOP.fullmatch(name)
        if self.shop:
            # The merchant row stores the pigment in the material instance,
            # not in the old grey corner colours. Transfer it to this mesh
            # before replacing the instance with the common Mese substrate.
            old=SHOP_WASH[int(self.shop[1])]
            self.wash=materials[old]['color']
        self.joinery='Joinery' in name
        self.generic=bool((SLOPE.fullmatch(name) or LOCAL.fullmatch(name)) and not self.joinery)
        self.kind=int(name[-1]) if self.generic else -1
        self.stories=int(name[-2]) if self.generic else 1

    def set(self,faces,k,tint=None):
        ids=np.unique(self.f[faces,:3])
        self.keys[faces]=PREFIX+k
        if tint is not None:
            self.colour[ids]=np.clip(self.colour[ids]*tint+.5,0.,255.)
        self.modified[k]+=len(faces)
        return ids

    def scale(self,ids,repeat,phase):
        self.uv[ids]=self.v['detail'][ids]/repeat+phase

    def stringers(self,faces):
        # The narrow vertical faces of the storey beam and eaves wrap a
        # whole house. Orient their timber with the span, as on the sills.
        # Keep the undersides and vertical jambs on the original mapping.
        size=np.ptp(self.p[self.f[faces,:3]],axis=1)
        strip=(size[:,:2].max(1)>7.)&(size[:,2]>.12)&(size[:,2]<.23)
        if strip.any():
            ids=np.unique(self.f[faces[strip],:3])
            along,down=self.v['detail'][ids].T
            self.uv[ids,0]=-down/.48+self.salt
            self.uv[ids,1]=along/1.81+self.salt
            self.modified['Stringer']+=int(strip.sum())

    def plaster(self,faces):
        # A painted course belongs near a wall head. Keep it off the
        # gables, low walls and short trims. Plainer limewash cuts through
        # the field without crossing the border even below street grade.
        name=self.ward
        ids=self.set(faces,name,self.wash)
        z=self.p[ids,2]
        if self.generic:
            edge=3.37+(self.stories-1)*2.92+.14*((self.kind*5)%4)-.088
            lower=3.26 if self.stories>1 else -2.49
            repeat=2.92 if self.stories>2 else edge-lower
        elif self.base:
            edge=6.516 if self.name[-1] in '0235' else 3.547
            lower=3.267 if z.min()>3. else -.098
            repeat=3.249
        else:
            # Existing Mese shops already carry elaborate relief work.
            # Keep the upper washes plain with their original pigments.
            edge=z.max()
            lower=z.min()
            repeat=max(edge-lower,1.)
        # Choose by plan and ward, not by face. Never carry the eave band
        # through the middle of an upper-storey window.
        band=(self.seed//13)%5<2 and not self.shop and self.stories<3
        top=.005 if band else .171
        metric=self.v['detail'][ids,0]
        self.uv[ids,0]=metric/(4.36+.49*self.salt)+self.salt
        v=top+(.982-top)*(edge-z)/repeat
        if self.generic and self.stories==3:
            # The two upper storeys share one polygon. Run the upper
            # wash between eave and beam without repeating a stripe.
            v=top+(.985-top)*(edge-z)/(edge-lower)
        # Select whole polygons above the eave to avoid dragging the trim
        # up a gable, including short sides of the masonry profile.
        gable=self.p[self.f[faces,:3],2].min(axis=1)>edge-.139
        high=np.unique(self.f[faces[gable],:3])
        above=np.isin(ids,high)
        v[above]=.68+(edge-z[above])*.183
        # Project horizontal sills and reveal caps in plan. A vertical
        # projection here would collapse their UV triangle to a line.
        n=np.abs(self.v['normal'][ids])
        ledge=n[:,2]>=np.max(n,axis=1)
        self.uv[ids[ledge],0]=self.p[ids[ledge],0]/4.5+self.salt
        v[ledge]=.51+self.p[ids[ledge],1]/33.
        self.uv[ids,1]=v
        if band:
            self.modified['Corniced']+=1

    def awning(self,faces):
        # The old horizontal and vertical projections met at different
        # phases on the fold. Follow both panels with a single loom draft.
        ids=self.set(faces,'Valance')
        x,y,_=self.p[ids].T
        self.uv[ids,0]=(x-x.min())*2./np.ptp(x)
        self.uv[ids,1]=np.interp(y,[3.509,4.273,4.321],[.011,.797,.996])
        # Use deliberately deeper thread dyes than the earlier lime-white
        # awnings, with a lighter warp so shaded sides retain their colour.
        self.colour[ids]=np.round(255.*(.091+.865*np.array(self.dye)))

    def panels(self,faces,old):
        """Recognise the flat architectural leaves in the house library.
        A Wood or Char slot can include doors, shutters and other timbers.
        Preserve all three silhouettes and the existing physical supports.
        """
        # Panels produced by Frame.face have four dedicated consecutive
        # vertices and triangular faces (0,2,1), (0,3,2).
        tri=self.f[:,:3]
        starts=faces[faces<len(tri)-1]
        x=tri[starts,0]
        good=((tri[starts,1]==x+2)&(tri[starts,2]==x+1)&
              (tri[starts+1,0]==x)&(tri[starts+1,1]==x+3)&
              (tri[starts+1,2]==x+2)&(self.keys[starts+1]==old))
        for fi,start in zip(starts[good],x[good]):
            ix=slice(start,start+4)
            p=self.p[ix]
            size=np.ptp(p,axis=0)
            dim=int(size[1]>size[0])
            w,h=size[dim],size[2]
            if w<.33 or h<.58 or size[1-dim]>.0001:
                continue
            a=(p[:,dim]-p[:,dim].min())/w
            b=(p[:,2].max()-p[:,2])/h
            two=[fi,fi+1]
            if old in ('Char','OldDoor') and 1.<w<1.75 and 2.1<h<2.28:
                k='Door' if self.kind in (1,3,7) and self.seed%3 else 'DoorPlain'
                self.set(two,k)
                tint=np.array(self.dye) if self.kind in (0,1,4,6) else (.94,.71,.56)
                self.colour[ix]=np.rint(np.multiply(tint,215.))
                self.uv[ix]=np.stack((.003+.994*a,.004+.992*b),axis=1)
            elif old in ('Dark','Char') and .64<w<1.04 and .665<h<1.26:
                self.set(two,'Screen')
                # Stay inside a 2x2 atlas cell even with bilinear sampling.
                idx=(start//4*7+self.seed//3)%4
                self.uv[ix]=np.stack((idx%2*.5+.009+.482*a,
                                      idx//2*.5+.009+.482*b),axis=1)
            elif .41<w<.45 and abs(h-1.164)<.002 and p[:,2].min()>4.:
                self.set(two,'Shutters',self.dye)
                self.uv[ix]=np.stack((.49*a+self.salt,.72*b+.15),axis=1)

    def dress(self):
        for i,old in enumerate(self.meta['materials']):
            faces=np.flatnonzero(self.f[:,3]==i)
            if not len(faces):
                continue
            if old in PANS:
                self.set(faces,'Kiln',PAN_COLOUR[old])
                # Offset by whole channels. Preserve the slope direction,
                # joint at the gutter and the existing 4.2 metre pan count.
                ids=np.unique(self.f[faces,:3])
                self.uv[ids,0]+=(self.seed%12)/12.
            elif ((self.generic or self.base) and
                  (old in WALLS or old.endswith('Plaster'))):
                self.plaster(faces)
            elif self.shop and old==SHOP_WASH[int(self.shop[1])]:
                self.plaster(faces)
            elif self.joinery and (old=='Linen' or old.endswith('Cloth')):
                self.awning(faces)
            elif self.ward=='Gardens' and old in ('Battered','Blocks','Rubble','OldBrick','PaleBrick'):
                # Include the broad brick ground storeys. Keep brick arches,
                # jambs and stone caps in their original, much finer bond.
                span=np.ptp(self.p[self.f[faces,:3]],axis=1)
                broad=faces[(span[:,:2].max(1)>1.74)&(span[:,2]>.31)]
                if len(broad):
                    ids=self.set(broad,'GardenBase',STONE_TINT[self.ward])
                    self.scale(ids,craft.BASE,(self.salt,.53+self.salt*.61))
            elif (self.joinery and old=='Rubble' or
                  (self.generic or self.base) and old in ('Battered','Blocks','Rubble')):
                # Preserve the fine dressed stone on the jambs. Only broad
                # masonry and a low rubble backing receive a new bond.
                if not self.joinery:
                    span=np.ptp(self.p[self.f[faces,:3]],axis=1)
                    faces=faces[(span.max(1)>2.45)&(span[:,2]>.31)]
                if len(faces):
                    k=LOWER[self.ward][(self.seed//29)%5]
                    ids=self.set(faces,k,STONE_TINT[self.ward])
                    self.scale(ids,(3.15,3.15),(self.salt,.12+self.salt*.69))
            elif self.generic and (old in ('Dark','Char','OldDoor','Wood','Cedar','Shutter')
                                   or old.endswith('Timber')):
                if old=='Wood' or old.endswith('Timber'):
                    self.stringers(faces)
                self.panels(faces,old)
            elif self.name in SHUTTER and old.endswith('Timber'):
                ids=self.set(faces,'Shutters',(.67,.82,.74))
                self.scale(ids,(1.08,1.95),(.01,.67))
        if self.ward=='Gardens':
            # The carved doors and closed panels have just been separated.
            # Preserve their UVs and the existing cross-grain beam correction.
            wood=np.flatnonzero(np.isin(self.keys,('Wood','WardEastTimber')))
            if len(wood):
                self.set(wood,'GardenTimber',craft.PAINT[(self.seed//17)%4])
        return self

    def write(self,directory,name):
        """Keep every original index, position, normal and metric UV. The
        model cache is keyed on geometry and the actual final material table.
        """
        slots={k:i for i,k in enumerate(dict.fromkeys(self.keys))}
        f=self.f.copy()
        f[:,3]=[slots[k] for k in self.keys]
        if not np.isfinite(self.uv).all():
            raise ValueError(name+' invalid UVs')
        meta=dict(self.meta)
        signature=meta.pop('hash')
        if not matches_piece(self.name,meta,self.source.read_bytes(),signature):
            raise ValueError('Stale campaign house '+self.name)
        meta['materials']=list(slots)
        payload=(struct.pack('<4i',115023,len(self.v),len(f),len(slots))+
                 self.v.tobytes()+f.tobytes())
        meta['hash']=sw.digest(json.dumps(meta,sort_keys=True).encode()+payload)
        sw.writebytes(directory/(name+'.regia'),payload)
        return meta


def views():
    """Ground positions checked against the campaign clearance field."""
    stops=[]
    for name,x,y,z,pitch,yaw,fov,dark in (
            ('Porters',403.92,-136.72,-28.869,11.5,-104.84,72,False),
            ('Weave',401.04,-141.04,-28.565,8.,-93.,64,False),
            ('Dyers',377.04,-126.16,-26.471,16.67,-127.40,78,False),
            ('Cypress',178.08,-51.28,-9.381,21.10,84.65,78,False),
            ('Carving',180.48,-47.92,-8.805,-4.1,94.5,61,False),
            ('CypressDark',178.08,-51.28,-9.381,21.10,84.65,78,True),
            ('Market',-88.56,-329.20,1.995,8.95,-146.72,67,False),
            ('Mese',-214.32,14.,-.738,11.08,-165.21,74,False),
            ('MeseDark',-214.32,14.,-.738,11.08,-165.21,74,True)):
        stops.append(sw.stop(name,x,y,z,pitch,yaw,2.1,True,dark)+[fov])
    sw.inspection('HouseViews',stops)


def dress(world, *, source=None, scene=None, checks=None):
    """Assign new assets to the First Hill manifest only."""
    source=source or sw.ROOT/'Art'/'Scene'
    checks=checks or sw.OUT
    scene=scene or checks/'Campaign'/'Scene'
    if scene.resolve()==source.resolve():
        raise ValueError('Campaign houses require their own folder')
    groups,homes=addresses(world,checks)
    recipes=register()
    current=world['meshes']
    targets={}
    seen=set()
    changes=Counter()
    indexed={}
    instances=0
    for (original,ward),indices in groups.items():
        meta=current[original]
        if meta['collision'] or meta['proxy']:
            raise ValueError('Unexpected collision on '+original)
        src=scene if original.startswith('FH_') else source
        painter=Surface(src,original,meta,ward,world['materials']).dress()
        if not painter.modified:
            continue
        key='FH_'+original.removeprefix('FH_')+'_'+ward
        if key in current or key in targets:
            raise ValueError('Ambiguous building '+key)
        targets[key]=painter.write(scene,key)
        indexed[key]=original
        seen.add(original)
        changes.update(painter.modified)
        instances+=len(indices)
        for i in indices:
            world['actors'][i][0]=key
    # Some small original shop trims do not use the old roof material.
    # Keep them intact, including trim labels and the working-window data.
    for key in seen-{r[0] for r in world['actors']}:
        del current[key]
    current.update(targets)
    used={k for rec in targets.values() for k in rec['materials'] if k.startswith(PREFIX)}
    world['materials'].update({k:v for k,v in recipes.items() if k in used})
    # Grouped working households, garden returns and court furniture are
    # generated campaign pieces. They have no full-city prototype to clone.
    if 'eastHouseholds' in world:
        from east_house_finish_work import workshops
        workshops(world,scene,Surface,recipes,PREFIX)
    sw.emit(scene.parent/'HouseSurfaces.json',
            dict(areas=homes,instances=instances,models=len(targets),usage=changes,sources=indexed,
                 textures={k:RECIPES[k[len(PREFIX):]] for k in sorted(used)}))
    views()
    return dict(homes=sum(homes.values()),areas=dict(homes),instances=instances,
                models=len(targets),finishes=len(used))
