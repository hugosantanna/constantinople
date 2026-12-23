"""Measured plan and elevation schedules for scheme B. Drafting coordinates only."""
from survey import *
from math import tan,atan,pi
from scipy.optimize import brentq
from scipy.interpolate import RegularGridInterpolator
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
from collections import Counter
import shapely as sh

S=BASE/'schedules'
S.mkdir(exist_ok=True)
PATH=np.loadtxt(SITE/'Bank.csv',skiprows=1,delimiter=',')
METRIC=read(SRC/'Controls.json')
EYES={k:np.array([x,y,z-WATER])for k,(x,y,z)in read(SITE/'Eyes.json').items()}
EYE=EYES['Jetty']
BEAR=read(SITE/'Barrier.json')
PENINSULA=LineString(PATH[PATH[:,0]<=5600,1:3])
BAR=[Polygon(a['envelope']) for a in BEAR['Actors']]
LOCK=unary_union(BAR)
T=np.load(SRC/'Contours.npz')
ALT=RegularGridInterpolator((T['y'],T['x']),T['h'],bounds_error=False,fill_value=-99)
def terrain(p):return ALT(np.array(p)[...,::-1])
def angle(v):return degrees(atan2(v[1],v[0]))
def ray(p,eye=EYE):
    d=np.asarray(p)-eye
    r=hypot(*d[:2])
    return angle(d),degrees(atan2(d[2],r)),r
def pixel(a):return 991.5+991.5*tan(radians(a-51))/tan(radians(33))
def vector(yaw):return np.array([cos(radians(yaw)),sin(radians(yaw))])
def coast(s):return np.stack([np.interp(s,PATH[:,0],PATH[:,i])for i in (1,2)],axis=-1)
def frame(s,span=18.):
    d=coast(s+span)-coast(s-span)
    t=d/np.linalg.norm(d,axis=-1,keepdims=True)
    return -t,np.stack((-t[...,1],t[...,0]),axis=-1)
def pos(s,u=0,v=0):
    U,V=frame(s)
    return coast(s)+u*U+v*V
def loop(s,l,r,b,t):
    return np.array([pos(s,u,v)for u,v in [(l,b),(r,b),(r,t),(l,t)]])
def axis(s,v):
    """Smooth normal for curtain chainages, broader than a single shed lot."""
    return coast(s)+v*frame(s,27.)[1]
def target(x,v,u=0):
    phi=51+degrees(atan((x/991.5-1)*tan(radians(33))))
    return brentq(lambda s:angle(pos(s,u,v)-EYE[:2])-phi,3900,4750)
def vec(a):return tuple(float(x) for x in np.round(a,4))
def tup(a):return [vec(p)for p in a]
def depth(s):return np.interp(s,[0,3600,3860,4110,4260,4400,4550,4610,4720,4860,5120,5550],
                                   [24,23,22,26,24,24,26,23,20,9,10,8])
def axis_pt(s):return axis(s,depth(s))
def s_gate(x):
    return brentq(lambda s:pixel(angle(axis_pt(s)-4.58*frame(s,27)[1]-EYE[:2]))-x,3800.,4700.)
def code(f,k):return f+str(k).zfill(2)
VDECK=-8.6;VAP=-2.0;HDECK=1.35;HAP=3.55
# ID, centre chainage, frontage, occupied roof widths, orientation, vessel.
# W and E name the two entrances in the hero sector. U and D are wings.
# Lamp targets belong to outer timber posts. The sail beyond is already in the game.
SET=[
 ('U1',1231.,29.,[12.,8.],'GX',0),('U2',1837.,25.,[11.,7.],'XG',0),
 ('U3',2284.,32.,[9.,14.],'GG',0),('U4',2741.,26.,[12.,7.],'XG',0),
 ('U5',3082.,34.,[13.,11.],'GX',0),('U6',3427.,25.,[8.,8.],'GG',0),
 ('U7',3650.,32.,[13.,10.],'XG',0),('U8',3704.,24.,[16.],'G',0),
 ('U9',3840.,34.,[9.,8.,7.],'XGG',15.8),('U10',3884.,33.,[14.,10.],'GX',0),
 ('U11',3931.,27.,[10.,8.],'GG',0),('U12',3984.,29.,[8.,13.],'XG',0),
 ('W6',4046.,31.,[14.,8.],'GX',0),('W5',4080.,23.,[15.],'G',0),
 ('W4',4111.,25.,[8.,8.5],'XX',12.2),
 ('W3',target(1766,-7.97,-5.0),25.,[9.,8.],'XG',0),
 ('W2',target(1693,-7.97,3.),22.,[14.],'G',13.2),
 ('W1',target(1591,-7.97,-2.),24.,[6.,10.],'XG',0),
 ('M5',4232.,25.,[9.,8.],'GG',0),('M4',4269.,23.,[8.,7.],'XG',0),
 ('M3',4307.,32.,[10.,12.],'GX',15.7),('M2',4343.,22.,[13.],'G',0),
 ('M1',4381.,29.,[13.,7.],'GX',0),
 ('E5',4440.,22.,[13.],'G',0),('E4',4465.,19.,[11.],'X',0),
 ('E3',target(790,-7.97,3.),18.5,[12.],'G',0),
 ('E2',target(731,-7.97,0.),18.,[5.65,5.45],'GX',0),
 ('E1',target(669,-7.97,-1.),20.,[14.35],'G',0),
 ('D1',4706.,25.,[13.],'G',0)]
# precise flame site in the approved sketch, u from lot centre
WICKS={'E1':[(-1,669)],'E2':[(0,731)],'E3':[(3,790)],
       'W1':[(-2,1591)],'W2':[(3,1693)],'W3':[(-5,1766),(2.83,1794)],
       'U3':[(-5,None)],'U5':[(7,None)],'U9':[(-1,None)],'U10':[(5,None)]}
GATES={'G1':s_gate(570),'G2':s_gate(963),'G3':3764.,'G4':3342.,'G5':2834.,'G6':1940.,'G7':1090.,'G8':5081.}
def lamps(walls):
    rows=[]
    for area,us in WICKS.items():
        _,s,b,*_=next(x for x in SET if x[0]==area)
        for u,x in us:
            p=pos(s,u,-7.97)
            rows.append((area,s,u,-7.97,p,4.92,'post',x))
    for k,x in [('G1',570),('G2',963),('G4',None),('G6',None)]:
        s=GATES[k]; p=axis_pt(s)-4.58*frame(s,27)[1]
        rows.append((k,s,0,depth(s)-4.58,p,8.94,'arch',x))
    ret=[]
    for n,(code_,s,u,v,p,h,face,x) in enumerate(sorted(rows,key=lambda r:r[7] or 50000-r[1])):
        a,ph,d=ray([*p,h]);colour='Watch' if face=='arch'else 'Oil'
        ret.append(dict(id=code('L',n+1),host=code_,s=round(s,3),u=u,v=round(v,4),x=round(p[0],4),y=round(p[1],4),h=h,
                        anchor=face,kind=colour,paint_px=x or '',view_px=round(pixel(a),2) if 18<a<84 else '',yaw=round(a,4),pitch=round(ph,4),range_m=round(d,2)))
    return ret
def lots():
    ret={}
    for i,(k,s,w,widths,orient,vessel) in enumerate(SET):
        # Soil on the inside of an upper-Horn bend needs a shallower yard.
        back=min(12.25 if k in ("U2","D1") else 14.4,depth(s)-3.5)
        a0=-w/2
        U,V=frame(s)
        plan=dict(station=round(s,5),origin=vec(coast(s)),u_axis=vec(U),v_axis=vec(V),span=w,
                  apron=tup(loop(s,-w/2,w/2,VAP,back)),apron_back=round(back,3),
                  landing=tup(loop(s,-w/2+.35,w/2-.35,VDECK,VAP)),sheds=[],posts=[])
        # The side return is an uninterrupted access from the quay to the street.
        stair_c=w*.5-2.35
        plan['stair_u']=stair_c
        plan['stair']=tup(loop(s,stair_c-1.2,stair_c+1.2,-5.85,-2))
        gap=(w-4.-sum(widths))/(len(widths)+1)
        for j,(ww,family) in enumerate(zip(widths,orient)):
            lo=a0+gap;hi=lo+ww
            front=[.42,1.12,.84,1.51,.91][(i+2*j)%5] if back>=11 else -.72
            dep=min(back-front-1,[7.8,8.4,9.2,7.2][(i+j)%4])
            e=round(HAP+[3.15,3.6,3.35,3.7,3.02][(2*i+j)%5],2)
            rise=round(.5*(ww if family=='X' else dep)*(.32 if ww<10 else .29),2)
            # Dark recessed threshold on the seaward face.
            opening=min(2.75,round(ww*.29,2))
            plan['sheds'].append(dict(id=f'{k}.{j+1}',u0=round(lo,5),u1=round(hi,5),front=front,depth=round(dep,4),width=ww,
                                      walls=tup(loop(s,lo,hi,front,front+dep)),ridge_along='v' if family=='X' else 'u',
                                      eave=e,ridge=round(e+rise,2),door_width=opening,door_height=2.52,material=['Pale','Umber','Rose','Clay'][(i+j*2)%4]))
            a0=hi
        if vessel:
            # Slim hull on the outer face. Furled yard stays below the hill line.
            plan['hull']=dict(length=vessel,beam=3.72,centre=vec(pos(s,-.7,-11.24)),u=-.7,v=-11.24,rail=1.78,mast=round(vessel*.73+1.4,2),yard_length=round(vessel*.66,2),slope=21.)
        ret[k]=plan
    return ret
def posts(a):
    for k,row in a.items():
        w=row['span']
        p=[-w/2+.78,w/2-.78]+[x[0] for x in WICKS.get(k,[])]
        p.sort()
        # Deliberate silhouettes at the corners plus one visible mooring post.
        row['posts']=[dict(u=round(float(u),3),v=-7.97,h=4.47 if u in [x[0] for x in WICKS.get(k,[])]else 2.21)for u in p]
def wall():
    # Leave the whole original chain and its curtain in place. Both wall runs stop short.
    nodes=[];posts=[];i=0
    for bank,a,b in [('West',560.,4795.),('East',4936.,5530.)]:
        gates=sorted(s for s in GATES.values()if a<s<b)
        towers=[]
        for aa,bb in zip([a]+gates,gates+[b]):
            n=max(1,round((bb-aa)/(76 if aa>3000 else 116)))
            ss=np.linspace(aa,bb,n+1)[1:-1]
            towers.extend([s+min((bb-aa)/n*.08,5.4)*sin(s*.201)for s in ss])
        tours=sorted((s,k)for k,s in GATES.items() if a<s<b)
        for s in towers:
            i+=1;tours.append((s,f'T{i:02}'))
        tours.sort()
        for j,(s,k) in enumerate(tours):
            p=axis_pt(s);U,V=frame(s,27)
            w,d,h=(10.8,9.,14.52)if k.startswith('G')else(7.8,6.7,round(13.45+sin(s*.08)*.81,2))
            posts.append(dict(id=k,station=round(float(s),5),x=round(p[0],5),y=round(p[1],5),
                              yaw=round(angle(U),5),span=w,depth=d,crown=h,gate=k.startswith('G')))
        stops=[a]+[s for s,k in tours]+[b]
        for n,(aa,bb) in enumerate(zip(stops,stops[1:])):
            for s in np.linspace(aa,bb,int(np.ceil((bb-aa)/(28 if aa>3000 else 46)))+1)[0 if n==0 else 1:]:
                p=axis_pt(s)
                nodes.append(dict(run=bank,station=round(float(s),5),x=round(p[0],5),y=round(p[1],5),
                                  base=-1.2,crown=round(10.25+.28*sin(.009*s)+.22*sin(.019*s),2),width=2.58))
    return nodes,posts
def records(path,rows):
    fields=list(rows[0])
    table(path,' '.join(fields),[[r[k] for k in fields] for r in rows])
def publish():
    built=lots();posts(built)
    nodes,arms=wall()
    l=lamps(nodes)
    emit(S/'Landings.json',built)
    for n,d in [('Curtain',nodes),('Towers',arms),('Lamps',l)]:
        records(S/(n+'.csv'),d)
    cut=PATH[(PATH[:,0]<=5575)]
    table(S/'Shore.csv','station_m x y inland_x inland_y jetty_yaw',cut)
    return built,nodes,arms,l
if __name__=='__main__':
    a,n,t,l=publish()
    print('Lots, curtain nodes, towers, lights',len(a),len(n),len(t),len(l))
    for w in l:print(w['id'],w['host'],w['paint_px'],w['view_px'],w['s'])
    for one,two in zip(list(a),list(a)[1:]):
        p,q=a[one],a[two]
        gap=q['station']-p['station']-(q['span']+p['span'])/2
        if gap<4: print('gap',one,two,round(gap,2))
