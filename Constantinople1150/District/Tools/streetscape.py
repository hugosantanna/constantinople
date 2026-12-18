"""Place trades and pedestrians against a measured walkable grid.
Paths follow actual surveyed paving. See bounds.py for the metric sampling
contract and limits of the ground-floor check. Art grades are recorded in Docs.
"""
from ensemble import *
from street import streetFrame,market_blocks
from sight import Probe
import cv2
cv2.setNumThreads(1)
class Streets(Roster):
    def __init__(self,geometry=True):
        super().__init__()
        walk=np.load(OUT/'MapAll.npz')
        self.step=float(walk['unit']);self.origin=np.array([walk['x'],walk['y']])
        self.z=walk['z']
        self.free=walk['reach']
        self.clear=cv2.distanceTransform(self.free.astype('u1'),cv2.DIST_L2,5)*self.step
        self.rng=np.random.default_rng(117665)
        current=dict(meshes=mesh_records,actors=chunks) if chunks else None
        self.probe=Probe(False,manifest=current) if geometry else None
        self.records=[]
        self.faults=0
    def terrain(self,xy):
        i,j=np.rint((xy-self.origin)/self.step).astype('i').T
        return self.z[j,i],self.clear[j,i]
    def inspect(self,xy,loop):
        p=np.asarray(xy,dtype='f8')
        if loop:p=np.vstack((p,p[:1]))
        points=[p[0]]
        for a,b in zip(p,p[1:]):
            points.extend(np.linspace(a,b,max(1,ceil(dist(a,b)/.139))+1)[1:])
        pts=np.array(points)
        z,D=self.terrain(pts)
        sample=pts[D.argmin()]
        note=''
        if np.any(D<.108):
            fault=pts[D<.108]
            note+='blocked '+str(fault[0].round(2))+' to '+str(fault[-1].round(2))
        elif len(p)>1 and np.max(abs(np.diff(z)))>.205:note+='ledge '+str(pts[np.argmax(abs(np.diff(z)))].round(2))
        return float(D.min()),note
    def pathway(self,label,model,coords,facing=None,frame=None,talk=False,day=False,delay=None,pace=None,clearance=None,scale=None):
        if frame:
            coord=[frame.pt(*p[:2],0.)[:2] for p in coords]
            if facing is not None:facing+=frame.a
        else:coord=[p[:2] for p in coords]
        pauses=[p[2] if len(p)>2 else 0. for p in coords]
        D,note=self.inspect(coord,len(coord)>1)
        if note:
            print('check',label,note,flush=True)
            self.faults+=1
        reserve=max(.0,min(.871,D-.035))
        if clearance is not None:reserve=min(reserve,clearance)
        # Record the ground line frequently enough that changes of slope
        # cannot leave the swing foot above an edge.
        fine=[]
        for i,start in enumerate(coord):
            fine.append((*start,pauses[i]))
            if len(coord)<2:break
            target=coord[(i+1)%len(coord)]
            for pt in np.linspace(start,target,max(2,ceil(dist(start,target)/.826)+1))[1:-1]:
                fine.append((*pt,0.))
        xy=np.array([q[:2] for q in fine])
        base,_=self.terrain(xy)
        if self.probe:
            points=np.column_stack((xy,base+.213))
            if np.all(points[:,2]<1.6):
                d,_=self.probe.cast(points,[0,0,-1])
                if not np.any(d>.473):base=points[:,2]-d
        route=[(x,y,float(z)-.004,t) for z,(x,y,t) in zip(base,fine)]
        rng=self.rng
        prop=scale if scale else rng.uniform(.964,1.042)
        speed=pace if pace else rng.uniform(.871,1.171)
        # Sideways room is local. A narrow passage elsewhere on a loop
        # should not prevent two people from passing in an open street.
        # Sample the whole segment, including its two ends. Look two
        # segments ahead so a detour can ease back before a narrow door.
        prev=np.roll(xy,1,axis=0)
        sample=(xy[:,None,:]+(prev-xy)[:,None,:]*np.linspace(0.,1.,11)[None,:,None])
        local=self.terrain(sample.reshape(-1,2))[1].reshape(len(xy),11).min(1)-.061
        margins=np.minimum(local,np.minimum(np.roll(local,-1),np.roll(local,-2)))
        margins=np.maximum(reserve,np.minimum(.982 if clearance is None else clearance,margins))
        self.add(model,route,facing,talk,day,speed,rng.random(),rng.random(),prop,delay or 0.,reserve,margins)
        self.records.append(dict(label=label,model=model,xy=coord,minFree=round(D,3),space=round(reserve,3),ground=[float(np.min(base)),float(np.max(base))],day=day,count=len(route),speed=round(speed,3),warning=note))
    def fixed(self,label,model,x,y,angle,frame=None,talk=False,day=True,**options):
        self.pathway(label,model,[(x,y)],angle,frame,talk,day,**options)
    def save(self):
        emit(OUT/'Neighbours.json',self.records)
        print(len(self.records),'visits',sum(q['count']>1 for q in self.records),'circulating',self.faults,'faults')
        if self.faults:raise ValueError('Check blocked routes')
        return super().save()

from wardrobe import TAILORS
INDEX={name:j for j,name in enumerate(TAILORS)}
def traders(city):
    p=streetFrame(None)
    # Each table is along the local -Y wall. A merchant stands on the
    # inside face, leaving the till and doorway clear.
    keepers=['Clerk','Dyer','Potter','Baker','Spice','Clerk','Tavern','Visitor','Spinner','Carver','Buyer','Cloth']
    for (x,y,a,w,d,i,kind),model in zip(market_blocks(),keepers):
        room=p.sub(x,y,0,a)
        city.fixed('Shop '+str(i)+' '+kind,INDEX[model],-1.655,-1.684,89.-(i%4-2)*7.,room,talk=i%3!=0)
    from roadworks import TABLES
    places=[(x,y+copysign(.84,y),-88 if y>0 else 92,name) for (x,y,k),name in
            zip(TABLES,['Seller','Gardener','Guest','Courier','Ceramist','Buyer','Widow','Cook','Tavern','Clerk'])]
    places.extend([(-106.32,-25.091,67,'Potter'),(-107.071,28.598,105,'Dyer'),(-110.741,23.238,-124,'Spinner')])
    for i,(x,y,face,model) in enumerate(places):
        city.fixed('Stall '+str(i),INDEX[model],x,y,face,p,talk=i%2==0)
    for name,model,x,y,facing,talk in [
        ('Price','Visitor',-23.83,5.313,113,True),('Measure','Spinner',-47.897,5.181,114,True),
        ('Share','Carver',-38.738,-5.221,-114,False),('Fruit','Dyer',-110.763,-6.172,-91,True),
        ('Look','Cloth',-65.011,-5.183,-96,False),('Shuttle','Baker',-105.347,5.956,81,False),
        ('Bronze','Clerk',-75.896,5.218,62.,True),('Jug','Pilgrim',-120.154,-6.022,-98.,False)]:
        city.fixed(name,INDEX[model],x,y,facing,p,talk=talk)
    # Separate opposing streams allow passing on either side of the road.
    for j,(name,x,y,dest,start,rate) in enumerate([
        ('Dyer',-55.71,-1.32,-19.28,-85.64,.907),
        ('Visitor',-34.06,1.24,-89.71,-14.68,1.076),
        ('Spice',-66.64,-1.27,-10.713,-90.82,1.046),
        ('Seller',-89.757,1.33,-13.848,-102.56,.966),
        ('Tavern',-24.431,-.961,-78.438,-12.278,.946),
        ('Reader',-72.099,.91,-98.385,-12.317,1.014),
        ('Cook',-100.157,.31,-41.455,-105.292,.813),
        ('Guest',-17.91,1.374,-65.609,-13.129,.962),
        ('Pilgrim',-47.183,-1.36,-88.071,-21.192,.88),
        ('Widow',-81.887,-.11,-40.304,-98.051,.714),
        ('Potter',-34.99,-1.458,-17.267,-51.648,1.151),
        ('Courier',-56.443,1.071,-10.823,-95.224,1.253)]):
        # The two directions use separate sides of the road. Take a short
        # arc before turning back to avoid head-on crossings and long queues.
        sign=1 if dest>x else -1
        offset=sign*(.718+.039*(j%4))
        def arc(at,direction,dwell):
            inside=offset*direction/sign
            shoulder=1.783*direction
            return [(at-1.46*direction,inside),(at-.497*direction,shoulder*.874),
                    (at,shoulder,dwell),(at+.577*direction,shoulder*.871),
                    (at+1.033*direction,inside),(at+1.146*direction,0.),
                    (at+.936*direction,-.635*inside),(at+.594*direction,-inside)]
        path=[(x,offset),*arc(dest,sign,1.95+.237*j),*arc(start,-sign,2.771+.321*j)]
        if (x-start)*sign<.5 or (dest-x)*sign<1.46:raise ValueError(name)
        city.pathway('Mese '+str(j),INDEX[name],path,frame=p,pace=rate,day=j%4!=2)
    city.pathway('Houses north',INDEX['Ceramist'],[(-88.,-21.3),(-58.,-21.3,1.4),(-92.,-21.3,3.5)],frame=p)
    city.pathway('Houses south',INDEX['Baker'],[(-56.,21.53),(-94.4,21.53,3.1),(-43.5,21.53,2.86)],frame=p)
    city.pathway('North well',INDEX['Cook'],[(-54.55,-17.),(-54.55,-34.29,9.67),(-54.55,-5.7,3.7)],frame=p)
    city.pathway('West crossing',INDEX['Spinner'],[(-92.61,13.76),(-92.61,-20.34,2.7),(-92.61,20.36,3.4)],frame=p)

def marketviews():
    from street import view
    inspection('People',[
        view('First',-47.,1.,0,2,-14,2.2),
        view('Along',-53.12,-1.249,0,2,-5),
        view('Pair',-39.822,.083,0,-7.,-99.,1.844)+[58.],
        view('Weaver',-44.86,.363,0,-4.,76.)+[53.],
        view('Baker',-24.831,1.477,0,-3.,113.),
        view('Looking',-45.49,-4.045,0,-2.,-98.),
        view('Counter',-47.869,-11.494,.058,-4.,151.)+[46.],
        view('Buyer',-50.99,1.846,0,-6.,56.)+[57.],
        view('Cart',-60.657,.361,0,1.,164.),
        view('Silver',-70.14,5.42,.05,1.,77.)+[47.],
        view('Jugs',-76.03,1.303,0,-6.,49.)+[54.],
        view('Spices',-83.351,-.821,0,-7.,-112.)+[52.],
        view('Market',-94.967,0.,0,1.,187.),
        view('Goods',-100.964,-1.268,0,-6.,-131.)+[65.],
        view('End',-108.,.828,0,-4.,186.),
        view('Fruit',-111.472,-.981,0,-6.,163.)+[47.],
        view('Night',-47.,1.,0,2.,-14.,3.71,True,True)])
def street_test():
    from world import restore
    restore('Silk')
    p=streetFrame(None);c=Streets()
    traders(c)
    count=c.save();marketviews()
    people=library(list(TAILORS.values()))
    publish(p.pt(-47.,1.,0.),(4,-14),(-35,-71),dict(people,population=count))
def reserves():
    # The public rights of way include the measured walks. Keep the center
    # of these routes empty of fixed actors. Add all occupied test cameras.
    samples=[]
    for route in ('Circuit','Trades','EastCoast','Zeuxippos','Chalke','Yarns','Artisans','Enter','Senate','Clerks','Joined','Through','Passage','Copyist','Weavers','WalkEast','People','Shops','Beyond','Market','Shuttles','Stones','Courts','Square','Workstations'):
        file=TESTS/(route+'.json')
        if not file.exists():continue
        steps=json.loads(file.read_text('utf8'))['stops']
        for j,d in enumerate(steps):
            a=np.array(d[1:4])
            if not j or d[7]:samples.append(a)
            else:
                b=np.array(steps[j-1][1:4])
                samples.extend(np.linspace(b,a,max(1,ceil(dist(a,b)/.167))+1))
    return cKDTree(np.array(samples))
def seating(c):
    # Nearest clear position for each pair, preserving the conversation and
    # heading. Standing depth from axes and survey is in metres.
    avoid=reserves()
    walking=[]
    for r in c.records:
        if r['count']<2:continue
        for a,b in zip(r['xy'],r['xy'][1:]+r['xy'][:1]):
            walking.extend(np.linspace(a,b,max(1,ceil(dist(a,b)/.113))+1))
    axes=cKDTree(walking)
    placed=[]
    offsets=np.arange(-25,26)*.082
    i,j=np.meshgrid(offsets,offsets)
    uv=np.stack((i,j),-1).reshape(-1,2)
    d=np.linalg.norm(uv,axis=-1)
    pairs=set()
    for item in c.records:
        if item['count']==1 and ' ' in item['label']:pairs.add(item['label'].rsplit(' ',1)[0])
    p=0
    while p<len(c.records):
        r=c.records[p]
        if r['count']!=1:
            p+=1;continue
        group=[p]
        # Combine exactly the couples in the commons.
        if p+1<len(c.records) and ' ' in r['label'] and not r['label'].startswith(('Shop','Stall')):
            prefix=r['label'].rsplit(' ',1)[0]
            if prefix in pairs and c.records[p+1]['label'].startswith(prefix+' '):group.append(p+1)
        candidate=d.copy()
        for index in group:
            rec=c.records[index];base=rec['xy'][0]
            trial=uv+base
            high,space=c.terrain(trial)
            pts=np.column_stack((trial,high))
            route=avoid.query(pts,distance_upper_bound=1.13)[0]
            foot=axes.query(trial,distance_upper_bound=1.08)[0]
            candidate+=2.*np.maximum(.826-foot,0.)+8.*np.maximum(.677-foot,0.)
            if placed:
                others=cKDTree(np.array(placed)).query(pts,distance_upper_bound=1.22)[0]
                route=np.minimum(route,others*.79)
            candidate+=2.3*np.maximum(.912-route,0.)+7.*np.maximum(.698-route,0.)
            candidate+=1.27*np.maximum(.366-space,0.)+10.*np.maximum(.183-space,0.)
            candidate+=np.where((high>.22)|(high<-.622),300.,.0)
        best=candidate.argmin()
        adj=uv[best]
        for index in group:
            item=c.records[index]
            n=item['label']
            x,y=item['xy'][0]+adj
            z,clear=c.terrain(np.array([[x,y]]))
            z=float(z[0])
            item.update(xy=[[float(x),float(y)]],minFree=float(clear[0]),ground=[z,z],shift=round(float(d[best]),3))
            if d[best]>.02:
                if d[best]>.775:print('moved',n,round(float(d[best]),2),'m',np.round([x,y],2))
                row=c.visits[index]
                struct.pack_into('<3f',row,44,100*x,100*y,100*(z-.004))
            if clear[0]<.15 or avoid.query([x,y,z])[0]<.623:
                print('insufficient clearance',n,round(float(clear[0]),2),round(float(avoid.query([x,y,z])[0]),3))
                c.faults+=1
            placed.append([x,y,z])
        p+=len(group)

if __name__=='__main__':street_test()
