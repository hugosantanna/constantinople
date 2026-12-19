"""Create the motion library, mesh LODs and curves for the native crowd."""
from pedestrians import *
import street_faces
sys.path.insert(0,str(OUT/'libraries'))
import fast_simplification as fs
PERSON=np.dtype([('corner',VERTEX),('bones','8u1'),('weights','8u1')])
assert PERSON.itemsize==60
def street_recipe(*extra_files):
    """Everyone who wears a street outfit shares this dependency list."""
    here=Path(__file__).parent
    files=('figure.py','motion.py','tailor.py','costume.py','pedestrians.py',
           'wardrobe.py','ensemble.py','atelier.py','portrait.py','street_faces.py')+extra_files
    return digest(b'\0'.join((here/name).read_bytes() for name in files))

def attributes(pos,w,t,c,n):
    a=np.empty(len(pos),dtype=PERSON)
    v=a['corner']
    v['pos']=pos;v['normal']=n;v['uv']=t;v['detail']=t;v['rgba']=c
    i=np.argsort(-w,axis=1,kind='stable')[:,:8]
    p=quatrow(np.take_along_axis(w,i,axis=1))
    weights=np.rint(255*p).astype('i')
    weights[:,0]+=255-weights.sum(1)
    assert (weights>=0).all() and (weights<=255).all()
    assert np.isfinite(pos).all() and np.isfinite(t).all()
    a['bones']=i;a['weights']=weights
    return a
def clean_geo(V,F):
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]
    geo=np.cross(b-a,c-a)
    return F[np.einsum('ij,ij->i',geo,geo)>1.e-18].copy()
def packed(src,level=0,landmarks=None):
    mats=[];verts=[];faces=[];offset=0
    for mat,V,W,T,F,C,N in src:
        if level:
            F=clean_geo(V,F)
            fraction=(.346,.094,.034)[level-1]
            if mat in ('Lock','Brocade','CopperThin','Iris'):fraction*=.54 if level==1 else .29
            if mat.startswith('Portrait'):fraction*=.78
            if mat in ('Homespun','Cobbler'):fraction*=1.33
            # Collapse geometric adjacencies across circumferential seams.
            # On the skin, preserve discontinuous UV edges at close range.
            preserve=mat.startswith('Portrait') and level==1
            if preserve:geo,ids=V,F
            else:
                _,keep,rev=np.unique(np.round(V,6),axis=0,return_index=True,return_inverse=True)
                geo,ids=V[keep],rev[F].astype('i')
            reduced,idx=fs.simplify(geo.astype('f8'),ids,target_count=max(48,int(len(F)*fraction)),agg=8.8,preserve_border=preserve)
            if len(idx)>4:
                # Map the collapsed topology to attributes on the nearest
                # original element in the same material family.
                near=cKDTree(V).query(reduced)[1]
                V=reduced;F=idx
                N,T,W,C=N[near],T[near],W[near],C[near]
        F=clean_geo(V,F)
        keep,indices=np.unique(F,return_inverse=True)
        f=np.zeros((len(F),4),dtype='<i4')
        f[:,:3]=indices.reshape(-1,3)[:,::-1]+offset;f[:,3]=len(mats)
        packed_vertices=attributes(V[keep],W[keep],T[keep],C[keep],N[keep])
        if mat.endswith('_Near') and landmarks is not None:
            eyes,scale=landmarks[:2]
            # A metric chart centred on the line through both eyes.
            # Smoothly close it in front of the ears. The outside border
            # of the field is neutral on the neck and both hands.
            x,y,z=((V[keep]-eyes)/scale).T
            near=np.clip((y+.031)/.046,.0,1.)
            if len(landmarks)>2 and landmarks[2] is not None:
                uv=street_faces.chart(x,z,landmarks[2])
            else:
                uv=np.column_stack((.5+x/.194,.358-z/.194))
                uv=np.clip(uv,.003,.997)
            packed_vertices['corner']['detail']=uv
            alpha=packed_vertices['corner']['rgba'][:,3]
            alpha[:]=np.rint(near*alpha).astype('u1')
        verts.append(packed_vertices)
        faces.append(f);mats.append(mat);offset+=len(keep)
    return mats,np.concatenate(verts),np.concatenate(faces)

def sections(o):
    # Keep the tunic, wrists and trade props on their existing rig. A
    # local actor can supply just the head. The original face, hair and
    # eyes remain available at a distance and on a clean checkout.
    for source in o.data():
        mat,V,W,T,F,C,N=source
        if o.name not in ('BreadSeller','Clerk') or mat!=o.skin:
            yield source
            continue
        centre=np.abs(V[:,0])<.18*o.k
        cap=centre[F]
        assert np.all(cap.all(axis=1)==cap.any(axis=1)),o.name
        for label,mask in ((mat,~cap[:,0]),('PortraitHead_'+mat,cap[:,0])):
            assert mask.any(),label
            # Simplification works on each section independently so
            # distant hands cannot collapse into a cheek or a neck.
            idx,tri=np.unique(F[mask],return_inverse=True)
            surfaces[label]=dict(surfaces[mat])
            yield label,V[idx],W[idx],T[idx],tri.reshape(-1,3).astype('i'),C[idx],N[idx]

def rig_mesh(o,levels=4):
    h=o.rig
    src=list(sections(o))
    geo=bytearray(struct.pack('<4i',115071,len(h.names),len(src),levels))
    for i,name in enumerate(h.names):
        assert len(name)<32
        geo+=struct.pack('<32si3f',name.encode('ascii'),int(h.P[i]),*list(h.offsets[i]*100.))
    counts=[]
    for level in range(levels):
        mats,v,f=packed(src,level,street_faces.landmarks(o))
        geo+=struct.pack('<2i',len(v),len(f))+v.tobytes()+f.tobytes()
        counts.append([len(v),len(f)])
    writebytes(DATA/(o.name+'.person'),bytes(geo))
    report=dict(key=o.name,hash=digest(bytes(geo)+json.dumps(mats).encode()),materials=mats,lods=counts,bones=len(h.names))
    print(o.name,counts,flush=True)
    return report
def clips(o):
    h=o.rig
    b=bytearray()
    for name,frames,seconds in [('Idle',116,6.2),('Talk',109,5.95),('Walk',36,1.047)]:
        poses=np.stack([motion(h,i/frames,name,o.name).local() for i in range(frames)])
        # Quaternion slerp on the engine side chooses the shortest arc.
        assert np.isfinite(poses).all()
        b+=struct.pack('<if',frames,seconds)+poses.tobytes()
    return b
def library(makers):
    motions=bytearray(struct.pack('<2i',115073,len(makers)));people=[]
    material_set=set()
    for factory in makers:
        o=factory()
        rec=rig_mesh(o)
        people.append(rec)
        material_set.update(rec['materials'])
        motions+=struct.pack('<if',len(o.rig.H),o.rig.stride*100.)
        motions+=clips(o)
    writebytes(DATA/'Motions.regiaanim',bytes(motions))
    # Child faces retain the original chart and can arrive from the
    # independent square cache without re-registering their pigments.
    material_set.update(k for k in surfaces if k.startswith('Portrait') and k[8:].isdigit())
    emit(OUT/'Residents.json',dict(people=people,materials={q:surfaces[q] for q in sorted(material_set)},
                                   motion=digest(bytes(motions)),source=street_recipe()))
    return dict(people=people)
def prior_library():
    report=json.loads((OUT/'Residents.json').read_text('utf8'))
    from wardrobe import TAILORS
    # The opt-in two-person trial writes to this directory as well.
    if report.get('source')!=street_recipe() or len(report['people'])!=len(TAILORS):
        return library(list(TAILORS.values()))
    assert digest((DATA/'Motions.regiaanim').read_bytes())==report['motion']
    for rec in report['people']:
        assert digest((DATA/(rec['key']+'.person')).read_bytes()+json.dumps(rec['materials']).encode())==rec['hash'],rec['key']
    surfaces.update(report['materials'])
    return dict(people=report['people'])
class Roster:
    def __init__(self):
        self.visits=[]
        self.routines=[]
    def add(self,model,route,facing=0.,talk=False,sun=False,pace=1.,rest=.427,stride=.134,scale=1.,delay=0.,clearance=.84,margins=None):
        assert route and len(route)<8096
        if facing is None:
            dv=np.subtract(route[1][:2],route[0][:2]);facing=degrees(atan2(dv[1],dv[0]))
        row=bytearray(struct.pack('<4i7f',model,int(talk),int(sun),len(route),facing,pace,rest,stride,scale,delay,100*clearance))
        for j,stop0 in enumerate(route):
            x,y,z=stop0[:3];dwell=stop0[3] if len(stop0)>3 else 0.
            radius=clearance if margins is None else margins[j]
            row+=struct.pack('<5f',100*x,100*y,100*z,dwell,100*radius)
        self.visits.append(row)
    def save(self):
        header=115081 if self.routines else 115075
        b=struct.pack('<2i',header,len(self.visits))+b''.join(self.visits)
        if self.routines:
            from routines import timetable,local_ground
            b+=timetable(self.routines)+local_ground(self.routines)
        writebytes(DATA/'Visits.regiapath',b)
        return len(self.visits)
def trial():
    from world import restore
    from street import streetFrame
    restore('Silk')
    road=streetFrame(None)
    people=library([merchant,carver])
    crowd=Roster()
    crowd.add(0,[road.pt(-35.7,-.43,-.028)],road.a+94.,True,rest=.044)
    crowd.add(1,[road.pt(-31.,.57,-.031)],road.a+117.,False,rest=.576)
    crowd.add(1,[(*road.pt(u,v,-.032),2.97 if u in (-24.,-48.) else 0.) for u,v in [(-43.6,-2.35),(-24.,-2.35),(-48.,-2.35)]],None,False,False,1.08,.271,.039)
    crowd.add(0,[(*road.pt(u,v,-.034),1.72 if u in (-21.,-53.) else 0.) for u,v in [(-27.6,2.35),(-53.,2.35),(-21.,2.35)]],None,False,False,.9,.614,.198)
    people.update(population=crowd.save())
    shots=[]
    for name,x,y,z,view,lens in [('Buyer',-35.7,-.43,1.587,4.,38.),('BuyerSide',-35.7,-.43,1.438,45.,56.),('Tunic',-35.7,-.43,.98,-12.,75.),('Carver',-31.,.57,1.514,22.,43.),('Beard',-31.,.57,1.451,-27.,38.)]:
        d=.702 if lens<49. else 1.318 if lens<68 else 2.653
        pos=road.sub(x,y,0.,view).pt(0,d,-.041)
        shots.append(stop(name,*pos,degrees(atan2(z-1.72,d)),road.a+view-90.,wait=1.721)+[lens])
    for j,d in enumerate([2.8,6.15,11.,17.,28.,42.,55.]):
        w=road.pt(-35.7-d,-.67,-.039)
        shots.append(stop('Road'+str(j),*w,degrees(atan2(-.57,d)),road.a,1.553)+[77.])
    inspection('Folk',shots)
    foot=[]
    for i in range(12):
        foot.append(stop('Step'+str(i),*road.pt(-42.,.26,-.027),-7.,road.a+10.,.137 if i>0 else 1.764,i==0)+[58.])
    for i in range(19):
        foot.append(stop('Pass'+str(i),*road.pt(-41.1+i*.985,2.31,-.044),-3.,road.a,.209,False)+[79.])
    inspection('Procession',foot)
    publish(road.pt(-47.,1.,0.),(4,-14),(-35,-71),people)
if __name__=='__main__':trial()
