"""Lay out the residential plots before cutting any apertures.
Dimensions are real metres. Fittings and roofs are made after allocating
the street frontage. Anchors refer to the centre of the street elevation.
"""
from mason import *
from shapely.geometry import Polygon,LineString
from shapely.strtree import STRtree
from collections import Counter
from parcels import localize,block,checks,thresholds
from sight import Probe
REQUESTS=[]
PARCELS=[]
def queue(p,idx,x,y,z,yaw,w,d,style,light,stage,party,row=None):
    a=p.sub(x,y,z,yaw)
    key=p.mesh.name
    REQUESTS.append(dict(origin=[a.x,a.y,a.z,a.a],w=w*a.k,d=d*a.k,home=idx,style=style,
            section=key,light=light,party=list(party),stage=stage,row=row))
def rectangle(origin,x0,x1,y0,y1):
    x,y,z,a=origin
    return np.asarray(block(x,y,a,x0,x1,y0,y1))
class Lot:
    def __init__(self,index,rec):
        self.key=index
        self.house=rec
        self.orig=rec['origin']
        x,y,z,a=self.orig
        self.o=np.array([x,y])
        self.x,self.y=np.array([rot(1.,0.,a),rot(0.,1.,a)])
        self.axes=np.array([self.x,-self.x,self.y,-self.y])
        self.original=np.array([rec['w']*.5,rec['w']*.5,0.,rec['d']])
        self.m=self.original.copy()
        self.minimum=np.array((3.93,3.93,3.973,3.973)) if not rec['stage'] else np.array((3.68,3.68,3.581,3.581))
        self.outline=rec['stage']
        self.dead=False
        self.recalc()
    def recalc(self):
        r,l,f,b=self.m
        self.w=r+l;self.d=f+b
        self.size=np.array((self.w,self.w,self.d,self.d))
        self.xy=self.o+self.x*(r-l)*.5+self.y*f
        self.centre=self.xy-self.y*self.d*.5
        self.points=np.array([self.o+self.x*x+self.y*y for x,y in ((-l,-b),(r,-b),(r,f),(-l,f))])
        self.bounds=Polygon(self.points)
    def origin(self):
        return [*self.xy,*self.orig[2:]]
    def contact(self,other):
        # For each edge, project the neighbour's most intrusive vertex on
        # its outward normal. The smallest positive result is the overlap.
        need=self.m-((other.points-self.o)@self.axes.T).min(0)
        i=int(np.argmin(need))
        return i,need[i]
    def adjust(self,other):
        i,need=self.contact(other)
        j,d=other.contact(self)
        if min(need,d)<.00065:return
        if need>d+.0005:
            return other.adjust(self)
        rate=np.clip(-(self.axes[i]@other.axes.T),0.,1.)
        weight=[1.,1.,.058,1.36]
        required=need+.011
        # Move opposing side/rear boundaries. Retain the line of the road
        # wherever possible and prefer to trim a background court.
        def cost(a,k,factor=1.):
            room=max(0.,a.size[k]-a.minimum[k])
            return max(0.,room**.69*weight[k]*factor*(3.24 if a.outline else 1.))
        for _ in range(6):
            if required<.0001:return
            choices=[(self,i,1.,cost(self,i))]+[(other,k,rate[k],cost(other,k,rate[k]**2)) for k in range(4) if rate[k]>.031]
            total=sum(v for a,k,r,v in choices)
            if total<.0001:break
            remaining=required
            for a,k,r,v in choices:
                take=min(max(0.,a.size[k]-a.minimum[k]),remaining*v/(r*total))
                a.m[k]-=take
                required-=take*r
                a.recalc()
        if required>.0001:
            # No viable room remains in the footprint. Record the vacancy.
            loser=min([self,other],key=lambda a:((not a.outline),a.w*a.d))
            loser.dead=True
    def footprint(self,gap):
        l,r,b,f=gap
        return rectangle(self.origin(),-.5*self.w-l,.5*self.w+r,-self.d-b,f)
    def local(self,poly):
        return (poly-self.xy)@np.array([self.x,self.y]).T
    def record(self):
        h=self.house
        plan=block(*self.xy,self.orig[3],-.5*self.w,.5*self.w,-self.d,0.)
        return dict(name='Plot_%03d'%self.key,model='pending',home=h['home'],section=h['section'],
                  stage=self.outline,origin=self.origin(),width=self.w,depth=self.d,stretch=1.,scale=1.,
                  plan=plan,roof=self.footprint(self.eaves).round(4).tolist(),entry=[],kind=self.shape,
                  eaves=list(self.eaves),party=list(self.party),seed=self.seed,row=h['row'],light=h['light'],style=h['style'])
def frontages(requests):
    lots=[Lot(i,rec) for i,rec in enumerate(requests)]
    # Reserve the roof overhangs of both walkable houses. Include their
    # upper galleries and gable projections even when the ground plan clears.
    from domestic import W,D,home_frame
    from fireside import ORIGIN
    from street import streetFrame
    reserves=[]
    for f,w,d in [(home_frame(),W,D),(streetFrame(None).sub(*ORIGIN),17.603,6.533)]:
        origin=(*f.pt(0.,.595,0.),f.a)
        mask=Lot(-1,dict(origin=origin,w=w+1.222,d=d+1.14,stage=False))
        mask.minimum=mask.size.copy()
        reserves.append(mask)
        for lot in lots:
            if mask.bounds.intersects(lot.bounds):
                lot.adjust(mask)
                if mask.dead:raise ValueError('Reserved gallery lost')

    tree=STRtree([a.bounds for a in lots])
    for lot in lots:
        for j in sorted(tree.query(lot.bounds,predicate='intersects')):
            if j<=lot.key or lot.dead or lots[j].dead:continue
            lot.adjust(lots[j])
    kept=[a for a in lots if not a.dead]
    print(len(kept),'plots;',sum(a.size.sum()<a.original.sum()*2-.015 for a in kept),'adjusted;',len(lots)-len(kept),'vacancies',[(a.key,a.house['section']) for a in lots if a.dead])
    tree=STRtree([a.bounds for a in kept])
    for i,a in enumerate(kept):
        h=a.house
        a.seed=seedfor(h['section']+'_'+str(a.key)+'_'+str(h['home']))
        rng=random.Random(a.seed)
        a.eaves=np.array([rng.uniform(.192,.422),rng.uniform(.192,.422),rng.uniform(.127,.461),rng.uniform(.258,.541)])
        a.party=set()
        a.near=sorted(int(k) for k in tree.query(a.bounds.buffer(2.968)) if k!=i)
        for j in a.near:
            pts=a.local(kept[j].points)
            left,back=pts.min(0);right,front=pts.max(0)
            for s in (-1,1):
                dist=left-.5*a.w if s>0 else -right-.5*a.w
                if -.241<=dist<.75 and front>-.82*a.d and back<-.91:
                    a.party.add(s)
                    a.eaves[int(s>0)]=0.
        for guard in reserves:
            if not guard.bounds.intersects(a.bounds.buffer(.652)):continue
            coords=a.local(guard.points)
            for s in (-1,1):
                edge=(s*coords[:,0]).min()-.5*a.w
                if -.256<edge<.67:
                    a.eaves[int(s>0)]=0.
                    a.party.add(s)
            if guard.bounds.intersects(Polygon(a.footprint(a.eaves))):
                a.eaves[:]=0.
        # Party walls use copings at the gable ends and carry tiles only to
        # the edge. Free-standing houses can shed on more than two sides.
        if len(a.party)==2:choices=['gable','gable','gable','shed','offset','offset']
        elif a.party:choices=['gable','gable','offset','hip','shed','gable','offset']
        else:choices=['gable','offset','hip','hip','cross','hip','cross']
        a.shape=rng.choice(choices)
        if a.d>7.25 and a.shape=='shed':a.shape='offset'
    # The rectangle is an upper bound over all roof skins and ridges.
    # Trim only the relevant eave, even if the neighbour faces across us.
    for i,a in enumerate(kept):
        for j in a.near:
            b=kept[j]
            if j<=i:continue
            def shape(u):
                r=Lot(u.key,u.house)
                r.m=u.m.copy()+u.eaves[[1,0,3,2]]
                r.recalc()
                return r
            ra,rb=shape(a),shape(b)
            for k in range(12):
                u,p=ra.contact(rb);v,q=rb.contact(ra)
                if min(p,q)<.0005:break
                if q<p:ra,rb,u,p=rb,ra,v,q
                need=p+.011
                for lot,direction,rate in [(s,t,r) for s,t,r in [(ra,u,1.)]+[(rb,h,-ra.axes[u]@rb.axes[h]) for h in range(4)] if r>.001]:
                    src=kept[i] if lot.key==a.key else kept[j]
                    ix=[1,0,3,2][direction]
                    take=min(src.eaves[ix],need/rate)
                    src.eaves[ix]-=take
                    lot.m[direction]-=take
                    lot.recalc()
                    need-=take*rate
                    if need<.0001:break
                if need>.0001:
                    a.eaves[:]=0.;b.eaves[:]=0.
                    break
    return [a.record() for a in kept]

def facades(row):
    w,d=row['width'],row['depth']
    x,y,z,a=row['origin']
    f=Frame(None,x,y,z,a)
    return [(f,w),(f.sub(0,-d,0,180),w),(f.sub(.5*w,-.5*d,0,-90),d),(f.sub(-.5*w,-.5*d,0,90),d)]
def entrances(rows,manifest):
    """Test thresholds before placing the joinery. Require a human-scale
    approach clear of neighbouring houses and the walls of other precincts.
    Some groups of rooms are reached internally from the adjoining property.
    """
    solid=Probe(False,filter=lambda k,desc:not k.startswith('Domus_'),manifest=manifest)
    plans=[Polygon(r['plan']) for r in rows]
    tree=STRtree(plans)
    counts=Counter()
    for i,row in enumerate(rows):
        rng=random.Random(row['seed']+456)
        options=[]
        exposure=[]
        for k,(f,w) in enumerate(facades(row)):
            outward=f.dir(0.,1.,0.)
            free=Polygon([f.pt(u,v,0.)[:2] for u,v in ((-.45*w,.131),(.45*w,.131),(.45*w,.96),(-.45*w,.96))])
            busy=0.
            for j in tree.query(free,predicate='intersects'):
                if j!=i:busy+=plans[j].intersection(free).area
            exposure.append(1.-busy/free.area)
            if exposure[-1]<.184 or k>1 and (1 if k==2 else -1) in row['party']:continue
            n=max(3,round((w-1.98)/.394))
            us=np.linspace(-w*.5+1.139,w*.5-1.139,n)
            starts=np.asarray([[[f.pt(u+dx,.052,z) for z in (.355,.975,1.763)] for dx in (-.526,-.327,0,.327,.526)] for u in us])
            ahead,ids=solid.cast(starts,outward)
            approach=ahead.min((1,2))
            origins=np.asarray([[[f.pt(u+dx,d,.481) for d in (.324,.77,1.312,1.928)] for dx in (-.361,0,.361)] for u in us])
            ground,labels,norms=solid.cast(origins,[0,0,-1],True)
            height=.481-ground
            blocked=norms[:,:,0,2]>0.
            step=np.max(np.abs(height),axis=(1,2))
            firm=np.mean(np.where((np.abs(height)<.279)&(solid.names[labels]!='BaseGround')&(labels>=0),1.,0.),axis=(1,2))
            for b,u in enumerate(us):
                if approach[b]<2.021 or blocked[b].any():continue
                strip=Polygon([f.pt(u+v,d,0)[:2] for v,d in ((-.546,.059),(.546,.059),(.546,2.143),(-.546,2.143))])
                if any(j!=i for j in tree.query(strip,predicate='intersects')):continue
                if step[b]>.856 and not row['stage']:continue
                at_edge=(abs(abs(u)-.5*w+1.607)<.443)
                quality=1.39*min(1.,approach[b]/5.)+[2.65,1.3,.92,.92][k]+1.53*firm[b]+.45*at_edge-1.9*min(1.,float(step[b]))+rng.random()*1.143
                options.append((quality,k,float(u),float(firm[b]),float(step[b]),float(min(approach[b],25.))))
        row['exposure']=exposure
        if not options:
            row['door']=None
            counts['rooms from adjacent court']+=1
            continue
        value,k,u,firm,delta,free=max(options)
        f=facades(row)[k][0]
        row['door']=dict(face=k,x=u,firm=round(firm,2),delta=round(delta,3),free=round(free,3))
        row['entry']=[list(f.pt(u,d,0)[:2]) for d in (.236,2.023)]
        counts[('front','rear','right','left')[k]]+=1
    print('Entrance survey',dict(counts))
def setting(requests,manifest):
    rows=frontages(requests)
    entrances(rows,manifest)
    from parcels import survey
    result=survey(rows,OUT/'Parcels.json')
    if result['walls'] or result['eaves'] or result['doors']:raise ValueError('Check the residential plan')
    return rows
