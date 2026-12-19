"""Routing for individual home-based errands. Built from the same collision
survey as the player map. A path may cross a door only on connected paving.
Lengths are metres, pauses are seconds, poses are part of the skeletal rig.
"""
import json,math,random
from math import sin,cos,pi
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from mason import Frame
from stonework import rot,OUT,TESTS,emit,inspection,stop
from street import streetFrame
from neighbours_cast import inhabitants

HOME,WORK,YARD,WELL,CALL,MARKET=range(1,7)
STOPS=('walking','home','work','yard','well','neighbour','market')
DUTIES=('vegetables','poultry','weaving','pottery','provisions','errands','housework','shipping','cloth_trade')
RHYTHMS={
    'early':   ('well','work','call','errand'),
    'market':  ('market','work','well','errand'),
    'midday':  ('work','well','errand','call'),
    'visiting':('call','well','work','errand'),
    'late':    ('work','call','errand','well')
}

def dist(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
def facing(a,b):return math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
def pt(frame,p):return frame.pt(*p,0.)[:2]
def local(frame,xy):return rot(xy[0]-frame.x,xy[1]-frame.y,-frame.a)

class Routes:
    def __init__(self,c,points):
        self.c=c
        # Limit the graph to this neighbourhood plus the approach to its
        # market. Prefer the centres of lanes, even when a corner is clear.
        bounds=(np.asarray(points)-c.origin)/c.step
        lo=np.floor(bounds.min(0)-7./c.step).astype(int).clip(0)
        hi=np.ceil(bounds.max(0)+7./c.step).astype(int)
        self.origin=c.origin+lo*c.step
        self.k=c.step*2
        view=np.s_[lo[1]:hi[1]:2,lo[0]:hi[0]:2]
        field=c.clear[view]
        h=c.z[view]
        self.valid=field>=.189
        self.size=field.shape
        self.XY=np.column_stack(np.nonzero(self.valid))[:,::-1]*self.k+self.origin
        ids=np.full(self.size,-1,'i')
        ids[self.valid]=np.arange(len(self.XY))
        # Penalize hugging walls, and discard slopes too steep for a step.
        cost=1.+.26/np.maximum(.09,field)**1.51
        arcs=[]
        for j,i in ((1,0),(0,1),(1,1),(1,-1)):
            dst=np.roll(ids,(j,i),axis=(0,1))
            mask=(ids>=0)&(dst>=0)
            if i==1:mask[:,0]=False
            if i==-1:mask[:,-1]=False
            if j:mask[0]=False
            if i and j:mask&=np.roll(self.valid,j,0)&np.roll(self.valid,i,1)
            delta=np.abs(h-np.roll(h,(j,i),axis=(0,1)))
            mask&=delta<.21
            weight=(cost+np.roll(cost,(j,i),axis=(0,1)))*(.5*math.hypot(i,j))
            arcs.append((ids[mask],dst[mask],weight[mask]))
        a,b,w=[np.concatenate(q) for q in zip(*arcs)]
        self.graph=coo_matrix((w,(a,b)),shape=(len(self.XY),)*2).tocsr()
        self.graph+=self.graph.T
        self.trees={}
        from scipy.spatial import cKDTree
        self.nearest=cKDTree(self.XY)
    def node(self,q):
        d,k=self.nearest.query(q)
        if d>.31:raise ValueError(('no place for feet',q,d))
        return int(k)
    def free(self,p,q):
        xy=np.linspace(p,q,2+int(dist(p,q)/.045))
        z,d=self.c.terrain(xy)
        return float(d.min()) if np.all(abs(np.diff(z))<.205) else 0.
    def path(self,p,q):
        if self.free(p,q)>=.36:return [p,q]
        first,last=self.node(p),self.node(q)
        if first not in self.trees:
            self.trees[first]=dijkstra(self.graph,indices=first,return_predecessors=True)[1]
        pred=self.trees[first]
        back=[last]
        while back[-1]!=first:
            a=int(pred[back[-1]])
            if a<0:raise ValueError(('No connected route',p,q))
            back.append(a)
        A=[p]+[tuple(x) for x in self.XY[back[::-1]][1:-1]]+[q]
        result=[p];i=0
        while i<len(A)-1:
            j=min(len(A)-1,i+121)
            # Every chord has its own check. Keep the centre line at
            # pinch points and room for a detour in the open street.
            while j>i+1:
                if self.free(A[i],A[j])>=min(.38,.158+.047*(j-i)):break
                j-=max(1,(j-i)//8)
            if self.free(A[i],A[j])<.124:
                raise ValueError(('blocked chord',A[i],A[j],self.free(A[i],A[j])))
            result.append(A[j]);i=j
        return result
def origin(row):
    return Frame(None,*row['origin'])

def lane_points(c,rows):
    from headland_plan import WELL as north_well
    street=streetFrame(None)
    upper=rows[0]['section']=='UpperWard'
    well=north_well if upper else pt(street,(-57.944,28.893))
    entries=list(inhabitants(rows))
    doors={h['key']:pt(origin(row),h['at']['door']) for row,h,_,_ in entries}
    market=(81.09,-160.) if upper else pt(street,(-54.,3.8))
    positions=list(doors.values())+[market,well]
    nav=Routes(c,positions)
    assigned=[]
    details=[]
    for number,(row,h,other,member) in enumerate(entries):
        rng=random.Random(member['seed'])
        f=origin(row)
        aim=lambda k:pt(f,h['at'][k])
        door=aim('door')
        # Both residents must leave the door and the middle of the entry
        # aisle free. Use the edge of the household mat for a second person.
        home=aim('home')
        own=aim('work')
        face=f.a+h['face']
        if other:
            x,y=h['at']['middle']
            offset=math.copysign(min(1.47,abs(x)+.317),x)
            home=pt(f,(x-offset,y+.362))
            own=pt(f,(x-offset,-2.216))
            face=f.a+90.
            if min(nav.free(q,q) for q in (home,own))<.48:
                raise ValueError((h['key'],'second resident needs clear floor'))
        otherdoors=[(k,v) for k,v in doors.items() if k!=h['key'] and 4.7<dist(v,door)<18.5]
        otherdoors.sort()
        k,target=rng.choice(otherdoors)
        partner=next(r for r in rows if r.get('household',{}).get('key')==k)
        call=pt(origin(partner),(partner['household']['at']['door'][0],1.517))
        if nav.free(call,call)<.31:call=target
        a=(number*2.4+1.76)%(2.*pi)
        water=tuple(well+np.array([math.cos(a),math.sin(a)])*1.677)
        if nav.free(water,water)<.37:water=(62.21,-161.) if upper else pt(street,(-56.3,28.67))
        if upper:
            stall=(81.11,rng.choice([-156.47,-157.21,-158.32,-161.43,-162.58,-163.42]))
        else:
            mx=rng.choice([-58.2,-53.78,-50.81,-48.52,-61.437,-55.118])
            stall=pt(street,(mx,4.26))
            if nav.free(stall,stall)<.36:stall=pt(street,(mx,3.057))
        site={'home':(home,f.a+90,HOME),'work':(own,face,WORK),
              'well':(water,facing(water,well),WELL),
              'market':(stall,0. if upper else street.a+88,MARKET),
              'call':(call,origin(partner).a-90,CALL)}
        if 'yard' in h['at']:
            site['yard']=(aim('yard'),facing(aim('yard'),pt(f,h['yardCenter'])),YARD)
        order=list(RHYTHMS[member['rhythm']])
        for i,name in enumerate(order):
            if name=='errand':order[i]='yard' if 'yard' in site and not other else ('market' if 'market' not in order else 'call')
        if 'yard' in site and not other:order.insert(order.index('work')+1,'yard')
        # Return through the actual threshold after each errand. Repeated
        # home keys give us a short valid way back if dusk falls mid-route.
        stages=['home']
        for activity in order:stages.extend([activity,'home'])
        stages.pop()
        dwell={'home':6.4,'work':23.,'yard':16.2,'call':10.3,'market':12.5,'well':8.7}
        route=[];tasks={};summary=[]
        for i,act in enumerate(stages):
            start,yaw,kind=site[act]
            target=site[stages[(i+1)%len(stages)]][0]
            if dist(start,target)<.3:raise ValueError((h['key'],act,'overlapping posts'))
            at=len(route)
            tasks[at]=(kind,float(yaw))
            duration=dwell[act]*rng.uniform(.72,1.31)
            if act==member['rhythm']:duration*=1.42
            summary.append([at,act,round(duration,3)])
            group=nav.path(start,target)
            for j,(a,b) in enumerate(zip(group,group[1:])):
                route.append((*a,duration if not j else 0.))
        # The coarse route is densified by Streets.pathway. Start each
        # person on a different leg before building the final time records.
        choice=member['phase']
        wanted='yard' if ('yard' in site and not other and number%3!=1) else 'work' if number%4==0 else 'well' if number%3 else 'market'
        if wanted not in stages:wanted='call'
        leg=stages.index(wanted)
        idx=summary[leg][0]
        first=summary[leg-1][0] if leg else 0
        candidates=[]
        if number%4!=0 and wanted!='yard':
            # A mix of stationary and already walking figures so that even a
            # short first visit shows life around the well and side entries.
            end=np.array([q[:2] for q in route[first:idx+1]])
            length=np.linalg.norm(np.diff(end,axis=0),axis=1)
            table=np.r_[0.,np.cumsum(length)]
            frac=.27+.7*choice
            for offset in (0.,.15,-.19,.35,-.39,.54,-.61):
                s=max(.085,min(.968,frac+offset))*table[-1]
                j=np.searchsorted(table,s)-1
                if j<0:continue
                mix=(s-table[j])/length[j]
                xy=tuple(end[j]+(end[j+1]-end[j])*mix)
                if min(dist(xy,end[j]),dist(xy,end[j+1]))>.125:
                    candidates.append((first+j+1,xy))
        candidates.extend([(idx,None),(0,None)])
        for index,extra in candidates:
            start=extra or route[index][:2]
            if all(dist(otherstart,start)>1.23 for otherstart in assigned):break
        else:raise ValueError(('startup overlap',h['key']))
        assigned.append(start)
        if extra is not None:
            route.insert(index,(*extra,0.))
            tasks={j+(j>=index):v for j,v in tasks.items()}
        # Rotate the route and preserve all task markers at the matching
        # coordinates including the repeated returns to the home.
        route=route[index:]+route[:index]
        tasks={(j-index)%len(route):v for j,v in tasks.items()}
        refined={}
        j=0
        for i,xy in enumerate(route):
            if i in tasks:refined[j]=tasks[i]
            j+=max(1,math.ceil(dist(xy,route[(i+1)%len(route)])/.826))
        starts=tasks.get(0)
        details.append(dict(house=h['key'],id=member['id'],name=member['name'],role=member['role'],
                 district=row['section'],datum=0. if row['section']=='SouthLane' else float(f.z),
                 pace=member['pace'],scale=member['scale'],rhythm=member['rhythm'],
                 initial=(starts[1] if starts else None),delay=route[0][2]*rng.uniform(.42,.98),
                 schedule=refined,course=route,count=j,peer=k,seed=member['seed']))
        # Keep the path-search working set independent of district size.
        if len(nav.trees)>16:nav.trees.clear()
    return details

def populate(c,rows,first):
    # Keep markets, calls and wells local. The cast is still keyed by
    # household address in inhabitants(), independent of the route graphs.
    groups={}
    for row in rows:
        if row.get('household'):groups.setdefault(row['section'],[]).append(row)
    records={r['id']:r for group in groups.values() for r in lane_points(c,group)}
    people=[records[m['id']] for _,_,_,m in inhabitants(rows)]
    for i,r in enumerate(people):
        c.pathway(r['id'],first+i,r['course'],facing=r['initial'],day=False,delay=r['delay'],scale=r['scale'],pace=r['pace'])
        info=c.records[-1]
        if info['count']!=r['count'] or info['warning'] or info['minFree']<.115:raise ValueError((info['label'],r['count'],info['count'],info['minFree']))
        # Header and sparse data are appended only for inhabited homes.
        c.routines.append((len(c.visits)-1,r))
    emit(OUT/'RoutinePlan.json',people)
    return len(people)

def local_ground(records):
    """One surveyed floor per group of homes, with 5 mm cells in height.
    Encode only local traffic, so a far-away district doesn't make the city
    between them part of the passing graph. Zero marks an obstruction."""
    from struct import pack
    groups={}
    for _,r in records:
        groups.setdefault((r['district'],r['datum']),[]).extend(q[:2] for q in r['course'])
    if not 1<=len(groups)<=64:raise ValueError('Invalid floor count')
    data=bytearray(pack('<i',len(groups)))
    with np.load(OUT/'MapAll.npz') as m:
        zero=np.array([m['x'],m['y']])
        step=float(m['unit'])
        field,reach=m['z'],m['reach']
    size=np.array(field.shape[::-1])
    for (district,datum),points in sorted(groups.items()):
        paths=np.array(points)
        lo=np.floor((paths.min(0)-5.4-zero)/step).astype(int).clip(0)
        hi=np.minimum(size,np.ceil((paths.max(0)+5.4-zero)/step).astype(int))
        region=np.s_[lo[1]:hi[1],lo[0]:hi[0]]
        valid=reach[region]
        z=field[region]-datum
        value=np.rint((np.where(valid,z,0.)-.004)*200.+152)
        if not valid.any() or value[valid].min()<1 or value[valid].max()>255:
            raise ValueError(('Ground outside encodable height',district))
        code=np.where(valid,value,0.).astype('u1')
        if code.size>=4_000_000:raise ValueError(('Walking grid too large',district))
        data+=pack('<f2i3f',datum*100.,*code.shape[::-1],*((zero+lo*step)*100.),step*100.)+code.tobytes()
    return data

def timetable(records):
    from struct import pack
    out=bytearray(pack('<i',len(records)))
    for index,who in records:
        label=who['name'].encode('utf-8')
        plan=who['schedule']
        out+=pack('<5i',index,who['seed'],DUTIES.index(who['role']),len(plan),len(label))+label
        for idx,(task,heading) in sorted(plan.items()):out+=pack('<iif',idx,task,heading)
    return out

def views(rows):
    p=streetFrame(None)
    def visit(label,x,y,heading,pitch=-3.65,wait=1.875,night=False,fov=72.,z=-.045):
        return stop(label,*p.pt(x,y,z),pitch,heading+p.a,wait,True,night)+[fov]
    # M then 0 brings the player to the north edge of the court rather
    # than inside an occupied house. The other points are QA cameras.
    inspection('WellLane',[
        visit('Arrival',-53.684,23.561,133.15,-4.5,1.45),
        visit('Court',-54.62,26.28,149.,-5.,1.91,False,76),
        visit('Crossing',-58.,21.716,171.,-1.,1.37),
        visit('Gardens',-68.,21.456,24.,-6.,1.57),
        visit('Hens',-74.416,20.922,66.,-13.,1.79,False,63),
        visit('Workers',-72.31,20.728,171.,-1.,1.68,False,56),
        visit('Water',-54.747,30.884,201.,-6.,1.4),
        visit('Lane',-71.1,34.95,182.,-3.,1.77),
        visit('Colour',-54.35,32.47,10.,-3.,1.24),
        visit('Homeward',-56.26,24.67,101.,-2.,3.15,True),
        visit('Lamps',-56.11,31.54,308.,-3.,2.,True)])
    houses=[]
    for row in rows:
        if not row.get('household'):continue
        h=row['household']
        f=origin(row)
        a=h['at']['inside'];b=h['at']['work']
        label=h['trade'].title()+row['name'][-2:]
        xy=f.pt(a[0],a[1]-.08,.08)
        yaw=facing(xy,pt(f,b))
        houses.append(stop(label,*xy,-7.,yaw,1.734,True)+[74.])
    inspection('Doorways',houses)
    walking=[]
    for row in sorted((r for r in rows if r.get('household')),key=lambda r:r['name']):
        h=row['household'];a=h['at'];f=origin(row)
        seq=['door','inside','middle','inside','door']
        for i,key in enumerate(seq):
            foot=f.pt(*a[key],-.046 if key=='door' else .066)
            yaw=f.a+(-90 if i<2 else 90)
            walking.append(stop('_'+row['name'][-2:]+str(i),*foot,-4.,yaw,.14,i==0))
    inspection('WalkHouses',walking)
    # These are repeatable diagnostic stops. Preserve normal collision,
    # time, lighting and greeting behaviour on the route.
    inspection('Neighbour',[visit('Met',-66.534,21.78,24.,-5.,1.23),
                             visit('Goodbye',-66.54,20.719,45.,-7.,5.2)])
    night=[visit('Water',-54.85,27.48,153.,-2.,11.2),
        visit('Street',-62.95,20.93,156.,-3.,16.2),
        visit('Traders',-68.,35.,187.,-3.,21.34),
        visit('Fires',-53.78,23.324,121.,-2.,98.,True)]
    inspection('Supper',night)
    inspection('WellWalk',[
        visit('First',-53.674,16.2,91.7,-2.,1.57),
        visit('Court',-54.474,22.,121.,-6.,1.72),
        visit('Coop',-63.58,20.238,116.,-8.,1.73),
        visit('Garden',-82.24,21.,156.,-7.,1.56),
        visit('Forecourt',-55.23,25.468,115.,-7.,1.58),
        visit('Backlane',-71.1,34.95,182.,-3.,1.77)])

    day=[visit('Well',-55.42,22.74,109.,-4.,24.),
        visit('Trade',-63.39,20.67,167.,-3.,22.),visit('Visits',-60.,35.,180.,-5.,16.)]
    evening=visit('Evening',-53.76,25.94,141.,-4.,91.,True)
    inspection('LaneTime',day+[evening,visit('FirstLight',-55.1,31.3,236.,-3.,12.)])
    # A motionless visitor at the back lane corner used to stop eight
    # residents for minutes. Keep normal collision throughout, then check
    # that the entire household cast returns at dusk.
    inspection('LaneWatch',[[p[0]+str(i),*p[1:6],90.,*p[7:]]
                            for i,p in enumerate(day*4)]+[evening])
