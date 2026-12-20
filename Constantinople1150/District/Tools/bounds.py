"""Ground-level connectivity assessment using the full cooked collision input.
Run with 'road' for market coordinates. Upper floors require engine walks.
The ground envelope is deliberately generous, including small drop-offs.
"""
from sight import *
import cv2
cv2.setNumThreads(2)
from street import MILION,ANGLE
from headland_plan import datum
from palacewalk import raised_floors


def survey_level(x,y):
    # The headland rises north of the church and descends toward the sea.
    # Senate steps and the palace dais sit on separate, southern ground.
    return datum(x,y)+raised_floors(x,y)

def topology(road=False,unit=.1275,manifest=None):
    probe=Probe(visual=False,manifest=manifest)
    x0,x1,y0,y1=(-189.,37.,-93.,77.) if road else (-325.,515.,-480.,268.)
    origin=np.array(MILION) if road else np.array([0.,0.,0.])
    a=radians(ANGLE if road else 0.)
    c=cos(a);s=sin(a)
    def world(i,j):
        u=x0+i*unit;v=y0+j*unit
        return u*c-v*s+origin[0],v*c+u*s+origin[1]
    def pixel(x,y):
        u=x-origin[0];v=y-origin[1]
        return round((u*c+v*s-x0)/unit),round((v*c-u*s-y0)/unit)
    w=round((x1-x0)/unit);h=round((y1-y0)/unit)
    field=np.empty((h,w),'f');base=np.empty((h,w),'?')
    for j in range(0,h,96):
        t,u=np.mgrid[j:min(j+96,h),:w]
        x,y=world(u,t)
        level=survey_level(x,y)
        o=np.stack([x,y,level+1.367],axis=2)
        dep,index,N=probe.cast(o,[0.,0.,-1.],True)
        z=1.367-dep  # relative to the local street datum
        # Downward sight ray leaving the inside of a solid, or upward ray
        # leaving it towards the roof. Normals follow UE's reversed winding.
        o[:,:,2]=level+np.maximum(z,-.8)+.046
        up,i,ns=probe.cast(o,[0.,0.,1.],True)
        z[(N[:,:,2]>0)|(ns[:,:,2]<0)|(up<1.721)]=999.
        field[j:j+len(t)]=z
        base[j:j+len(t)]=np.isin(index,np.where(probe.names=='BaseGround')[0])|(index<0)
    # Tag raised obstacles by height above the locally lowest pavement.
    # Treat narrow gaps conservatively. Thin walls are also sampled by
    # horizontal rays at 92 cm where they might be thinner than the grid.
    pavement=np.clip(field,-.738,.29)
    step=cv2.erode(pavement,np.ones((5,5),'u1'))
    wall=(field>.344)|(field>step+.298)&(field>-.149)&(step>-.685)
    for j in range(0,h,101):
        t,u=np.mgrid[j:min(j+101,h),:w]
        x,y=world(u,t)
        level=survey_level(x,y)
        field[j:j+len(t)]+=level
        o=np.stack([x,y,level+.466],axis=2)
        for d in ([c,s,0.],[-s,c,0.]):
            dep,index=probe.cast(o,d)
            wall[j:j+len(t)] |= dep<unit
    clearance=cv2.distanceTransform((~wall).astype('u1'),cv2.DIST_L2,5)*unit
    free=clearance>.269
    seed=pixel(-171.,129.)
    def accessible(mask):
        path=mask.astype(np.uint8)
        assert path[seed[1],seed[0]],seed
        cv2.floodFill(path,None,seed,2,flags=8)
        return path==2
    reachable=accessible(free&(~base))
    breach=free&base&(cv2.dilate(reachable.astype('u1'),np.ones((3,3),'u1'))!=0)
    print('Area (single plane, m2)',round(reachable.sum()*unit**2),'open edge cells',int(breach.sum()))
    groups=cv2.connectedComponentsWithStats(cv2.dilate(breach.astype('u1'),np.ones((5,5),'u1')),8)
    for i,(left,top,width,height,N) in enumerate(groups[2][1:]):
        print(' >',round(x0+left*unit,2),round(y0+top*unit,2),'to',round(x0+(left+width)*unit,2),round(y0+(top+height)*unit,2))
    return field,base,wall,free,reachable,breach,pixel,x0,x1,y0,y1
def render(road=False,unit=.1275,name=None,manifest=None):
    field,base,wall,free,reachable,breach,pixel,x0,x1,y0,y1=topology(road,unit,manifest)
    grey=np.clip((field+.674)/.972,0.,1.)
    image=np.stack([125+grey*85,139+grey*74,166+grey*59],axis=2).astype('u1')
    image[base]=[91,80,76]
    image[wall]=[58,51,44]
    image[reachable]=np.stack([119+grey*77,184+grey*62,129+grey*57],axis=2)[reachable]
    image[cv2.dilate(breach.astype('u1'),np.ones((7,7),'u1'))!=0]=[17,39,248]
    for u in range(int(x0//10)*10,int(x1),10):
        for v in range(int(y0//10)*10,int(y1),10):
            x=int((u-x0)/unit);y=int((v-y0)/unit)
            cv2.circle(image,(x,y),2,(25,69,202),-1)
            if (u%20==0 and v%20==0) or road:
                cv2.putText(image,str(u)+','+str(v),(x+3,y-2),cv2.FONT_HERSHEY_SIMPLEX,.384,(28,79,178),1,cv2.LINE_AA)
    for route in (['Weavers','SideWalk','Exchange'] if road else ['Headway','Passage','Joined','ManganaWalk']):
        if not (TESTS/(route+'.json')).exists():continue
        specs=json.loads((TESTS/(route+'.json')).read_text())['stops']
        for j,l in enumerate(specs):
            t=pixel(*l[1:3])
            if j and not l[7]:cv2.line(image,prev,t,(142,92,22),2,16)
            cv2.circle(image,t,4,(176,67,42),-1)
            prev=t
    cv2.imwrite(str(OUT/((name or ('MarketPlan' if road else 'Plan'))+'.png')),image)
    np.save(OUT/('HeightRoad.npy' if road else 'HeightAll.npy'),field)
    np.savez_compressed(OUT/('MapRoad.npz' if road else 'MapAll.npz'),z=field,unit=unit,x=x0,y=y0,open=free,reach=reachable,edge=breach,base=base)
if __name__=='__main__':
    road='road' in sys.argv
    render(road,float(sys.argv[sys.argv.index('-u')+1]) if '-u' in sys.argv else (.098 if road else .144))
