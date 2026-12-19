"""Four integrated, repeatable tasks in a Constantinopolitan bakehouse.

A baked action is an ordinary skeletal clip with the prop in extra joints.
All trajectories are local metres. Work and food use one clock, including
the instant of a transfer between the seller and customer. No per-tick IK.
"""
from wardrobe import Person
from ensemble import *
from bread import PEOPLE,COUNTER,BOARD,PAIR,LOT,OVEN,grain_finish,peel,loaf
from mason import Frame
import visitor,atelier,portrait
from footwork import Footwork,room_to_local,local_to_room,plant
from functools import lru_cache

CREW={
'Kneader':Person('Kneader',32,1.738,2,0x965338,.513,0x422519,0x4e341d,hat=0xe9d8b3,linen=True,mass=.181,muscle=.373,beard=.277,trim=0xecce95,rolled=True),
'OvenHand':Person('OvenHand',47,1.775,4,0xb49768,.413,0x74533e,0x4a3726,form=(.736,.051,.213),hat=0x864126,linen=True,trim=0x51331e,mass=.24,beard=.783,muscle=.262,rolled=True),
'BreadSeller':Person('BreadSeller',32,1.71,0,0x426668,.374,0x342416,0x493423,trim=0xe9b87e,boot=.196,mass=.182,border=True,beard=.272,rolled=True),
'BreadBuyer':Person('BreadBuyer',29,1.712,0,0x805133,.317,0x4b2e19,0x413622,form=(.656,.244,.10),trim=0xe5b276,beard=.168,hat=0x65402c,purse=True,boot=.214)
}
# Clip duration, samples, start phase. Seller and customer act in concert.
CYCLES={'Kneader':(5.28,158,.05),'OvenHand':(26.8,804,.0),
        'BreadSeller':(10.8,324,.0),'BreadBuyer':(10.8,324,.0)}
V=np.array
def axis(forward,up):
    y=unitrow(V(forward,dtype='f8'))
    x=unitrow(np.cross(y,V(up,dtype='f8')))
    return np.column_stack([x,y,np.cross(x,y)])
def reach(p,s,g,at,direction,back,curl=25.,elbow=0.,thumb=0.,lower=0.):
    """Two segment solve with arm twist carried into the wrist.
    Target at the heel of the palm. Back = dorsal vector. The hand keeps
    its actual length, including the fingers that curl around the handle.
    """
    h=p.rig;a=h.a
    A,B,C='upperarm'+s,'lowerarm'+s,'hand'+s
    U=a.joint(B)-a.joint(A);L=a.joint(C)-a.joint(B)
    target=axis(direction,back)
    met=a.joint('middle_01'+s)-a.joint(C)
    across=g*(a.joint('pinky_01'+s)-a.joint('index_01'+s))
    rest=axis(met,np.cross(across,met))
    orient=target@rest.T
    wrist=V(at)-target@V([0.,.063,-.019])*h.k
    shoulder=p.pos(A)
    delta=wrist-shoulder
    a1=np.linalg.norm(U);a2=np.linalg.norm(L)
    dist0=np.linalg.norm(delta)
    p.errors.append((float(dist0-a1-a2),s))
    goal=shoulder+unitrow(delta)*min(a1+a2-.00016,dist0)
    pole=V([(.621+elbow)*g,-.83+.28*lower,-.651-lower])
    pivot=twobone(shoulder,goal,pole,a1,a2)
    source=np.cross(U,L)
    normal=np.cross(pivot-shoulder,goal-pivot)
    p.bone(A,basis(pivot-shoulder,normal)@basis(U,source).T,world=True)
    p.bone(B,basis(goal-pivot,normal)@basis(L,source).T,world=True)
    p.bone(C,orient,world=True)
    for finger,mul in [('index',.89),('middle',.96),('ring',1.061),('pinky',1.083)]:
        for j,k in enumerate([.52,.861,.412]):
            key=finger+'_0'+str(j+1)+s
            p.bone(key,rest@angle(-curl*mul*k,'X')@rest.T)
    for j,amp in enumerate([.471,.671,.413]):
        p.bone('thumb_0'+str(j+1)+s,rest@angle(-amp*thumb,'X')@angle(-g*amp*thumb*.56)@rest.T)
    p.targets[s]=V(at)
    return p.pos(C)+target@V([0.,.063,-.019])*h.k
def settle(p,t,lean,offset,twist=0.,roll=0.,gaze=(0,-21),stance=.116,fore=.048):
    u=t*tau
    p.errors=[];p.targets={}
    h=p.rig
    p.bone('pelvis',angle(twist*.164)@angle(roll*.177,'Y')@angle(-lean*.113,'X'),V(offset))
    for k,amt in enumerate([.209,.267,.411]):
        p.bone('spine_0'+str(k+1),angle(twist*amt*.946)@angle(-lean*amt,'X')@angle(roll*amt*.927,'Y'))
    blink=lambda t0:ease((t-t0+.008)/.008)*(1.-ease((t-t0)/.021))
    p.look(gaze[0],gaze[1]+lean*.67,-roll*.44+1.67*sin(u),2.4*cos(8*u),blink(.307)+blink(.817)+blink(.137))
    portrait.expression(p,t,'working')
    if hasattr(p,'plants'):plant(p)
    else:p.legs([V([stance*h.k*g,fore*g+.008,h.a.joint('foot'+s)[2]+.012*h.k]) for s,g in LR],8.75,[0.,0.])
    for j in range(8):
        v=tau*j/8
        p.bone('fold_'+str(j),angle(3.11*sin(v)+.81*sin(2*u-v)+.12*lean,'X')@angle(.437*cos(4*u+v),'Y'))
    for s,g in LR:
        p.bone('clavicle'+s,angle(g*(6.5+.187*lean))@angle(g*(3.1+.097*lean),'Y'))
def extra(o,joints):
    h=o.rig
    n=len(joints)
    assert len(h.H)+n<255
    for k in joints:
        h.b[k]=len(h.names);h.names.append(k)
    h.P=np.r_[h.P,np.zeros(n,dtype='i')]
    h.H=np.vstack([h.H,np.zeros((n,3))])
    h.offsets=np.vstack([h.offsets,np.zeros((n,3))])
    o.buffers=[(m,v,np.pad(w,((0,0),(0,n))),uv,f,c,nm)for m,v,w,uv,f,c,nm in o.buffers]
def tool(o,key,fn):
    m=Piece('HandTool',df=False)
    fn(Frame(m));m.flush()
    for geo,idx in m.batches:
        for k,mat in enumerate(m.surfaces):
            faces=idx[idx[:,3]==k,:3][:,::-1]
            if not len(faces):continue
            keep,ids=np.unique(faces,return_inverse=True)
            part=geo[keep]
            handmat='Held'+mat if 'Held'+mat in surfaces else mat
            assert surfaces[handmat].get('person'),handmat
            o.emit(handmat,part['pos'].astype('f8'),key,part['uv'],ids.reshape(-1,3),
                   part['rgba'][:,:3].astype('f')/255.,part['normal'].astype('f8'),tag='tool')
def cloth(o):
    # Take a continuous panel of the tunic's actual rings across its UV
    # seam. Keep the original skin weights and finish all three edges.
    _,v,w,tex,f,_,n=o.buffers[o.pieces['tunic'][0]]
    width=int(f[0,2])
    grid=np.arange(len(v)).reshape(-1,width)
    stop=np.argmin(abs(v[grid[:,0],2]-(o.a.joint('pelvis')[2]+.134*o.k)))
    keep=grid[5:stop+1][:,np.arange(-16,17)%(width-1)]
    pos=v[keep]+n[keep]*.0082
    s=np.linspace(-1.,1.,pos.shape[1])[None,:]
    pos[:,:,2]+=.0061*np.cos(6.4*s+.173)*(1.-np.linspace(.0,1.,pos.shape[0])[:,None])
    tone=.873+.062*np.sin(pos[:,:,0]*49.)+.048*np.sin(31*pos[:,:,2])+.037*np.sin(17*pos[:,:,1]+88.*pos[:,:,0])
    tint=color(0xdbc18e if o.name=='OvenHand' else 0xf0e3bf)
    c=tint*tone[:,:,None]
    c[2:3]*=V([.373,.231,.176])
    c[4:5]*=V([.711,.501,.362])
    c[:,[0,-1]]*=.693
    o.sheet('Homespun',pos,w[keep],c,cyclic=False,tag='flour')
    for sel in [(0,slice(None)),(slice(None),0),(slice(None),-1)]:
        idx=keep[sel]
        o.tube('Homespun',pos[sel],w[idx][:,None,:],.0039,0xbba47e,n=5,tag='hem')


# A small deformation lattice for the proofed dough. The bottom of the
# lump stays in contact with the board. It spreads under both palms, is
# gathered from the far side, turned and folded back on itself.
NX=5;NY=5;NZ=3
def lump_name(i,j,k):return f'Fold{i}{j}{k}'
def nodes():
    for i in range(NX):
        for j in range(NY):
            for k in range(NZ):
                yield lump_name(i,j,k),V([i*.5-1,j*.5-1,k*.5])
def dough(o):
    extra(o,[k for k,_ in nodes()])
    rows=26;n=48
    phases=np.arange(n)[None,:]*tau/n
    levels=np.linspace(-pi*.5+.018,pi*.5-.018,rows)[:,None]
    shape=np.cos(levels)**.61
    H=np.sin(levels)+0.*phases
    z=.5+.518*H
    z=np.clip(z,0,1.)
    dot=.037*np.sin(3*phases+.277)+.021*np.sin(2*phases-9*levels)+.009*np.sin(11*phases-3*levels)
    dx=shape*np.cos(phases)*(1.+dot)
    dy=shape*np.sin(phases)*(1.+dot)-.024*np.sin(4*levels)
    v=np.stack((dx,dy,z),-1)
    w=np.zeros((rows,n,len(o.rig.H)),'f')
    for key,pos in nodes():
        w[:,:,o.rig.b[key]]=np.prod(np.maximum(0.,1.-np.abs(v-pos)*2.),axis=-1)
    v*=V([.174,.133,.122])
    v+=V([0.,.437,BOARD])
    tint=(.852+.069*np.cos(phases*3+levels*12)+.041*np.sin(7*phases-10*levels))
    o.sheet('HeldWheaten',v,w,color(0xfff6ee)*tint[:,:,None],scale=.377,tag='dough')
def knead(p,t):
    u=t*tau
    a=u*4+.13*sin(u*2)
    push=.5-.5*cos(a)
    fold=max(0.,-sin(a))
    press=ease(.5+.58*sin(a-.087))
    lean=14.+10.*push+2.3*press
    side=.017*sin(u*2.0-.24)
    settle(p,t,lean,[side,.018+.043*push,-.028-.041*press-.009*push],
           -3.5*sin(u*2.),1.9*cos(u*2.),(4.3*sin(u),-46.+4.*cos(a)),.143,.089)
    dx=.029*sin(2*u-.48)
    cy=.398+.102*push
    turn=angle(27.*sin(2*u-.47))
    thick=.124-.052*press+.024*fold
    width=.164+.03*press-.011*fold
    depth=.131+.037*press-.012*fold
    for key,(x,y,z) in nodes():
        v=turn@V([x*width,y*depth,0.])
        shape=1.-.068*press*cos(x*pi*2.)*(1.-abs(y))
        disp=V([dx+v[0],cy+v[1]+z*(.039*press-.054*fold),BOARD+z*thick*shape])
        disp+=V([0.,-.013*fold*z*z,.014*fold*z*y])
        p.bone(key,np.eye(3),disp-V([.174*x,.437+.133*y,BOARD+.122*z])-p.rig.H[0])
    for s,g in LR:
        fore=.021*g*sin(2*u-.317)*(1.-fold)
        at=[dx+g*(.098+.004*fold),cy-.038+.044*press-.013*fold+fore,
            BOARD+thick+.007+.004*fold]
        reach(p,s,g,at,[-g*(.075+.031*fold),1.,.118-.245*fold],[g*(.164+.149*fold),0.,1.],
              -3.+10.*fold+.6*g,elbow=.077,thumb=-20.+7.*fold)
    return p.solve()
# One complete charge. The proofing board and the hearth have the same
# working height. The two covers on the board have room for the peel.
@lru_cache(None)
def oven_path(k):
    x,y,yaw=PEOPLE['OvenHand']
    marks=[
        (2.85,3.29, 1, .042,-5.071,229.,.127,.042),
        (3.29,3.72,-1, .137,-5.118,251.,.119,.009),
        (3.72,4.10, 1, .507,-5.201,264.,.118,.006),
        (4.10,4.49,-1, .838,-5.227,268.,.113,.003),
        (4.49,4.88, 1,1.214,-5.252,270.,.111,.003),
        (4.88,5.26,-1,1.542,-5.286,270.,.119,.002),
        (5.26,5.69, 1,1.782,-5.354,270.,.162,.126),
        (5.69,6.08,-1,1.782,-5.354,270.,.162,.126)]
    return Footwork(k,(x,y,yaw,.179,.181),marks)

def oven(p,t):
    sec=t*CYCLES['OvenHand'][0]
    # First draw the ripe loaf. After stocking the covered tray put
    # the blade under the waiting dough and walk back keeping it level.
    # Reverse steps to respect exactly the same planted marks.
    trip=min(sec,17.6-sec)
    path=oven_path(p.rig.k)
    root=path.apply(p,trip)
    E=lambda a,b:ease((sec-a)/(b-a))
    into=E(.22,1.139)-E(1.55,2.671)+E(6.252,7.173)-E(7.559,8.355)+E(9.183,10.066)-E(10.466,11.29)+E(14.87,15.943)-E(16.437,17.426)
    lift=E(1.133,1.548)-E(6.939,7.339)+E(8.263,8.55)-E(8.982,9.25)+E(10.101,10.494)-E(15.87,16.357)
    # Half a metre separates the cooling and proofing pockets. A
    # backwards step holds the load steady on the return trip.
    aim=.15+.85*E(2.49,3.413)-2.*E(8.331,9.15)+1.15*E(11.16,12.15)-.327*(E(19.77,21.14)-E(22.3,24.06))
    lean=12.+15.*into-3.24*abs(p.sway)+3.*(E(19.17,21.19)-E(21.887,24.35))
    twist=34.+3.1*cos(t*tau*5.)-2.8*aim+1.5*p.sway
    offset=[-.017+.044*aim+.039*p.sway,-.046+.179*into,-.04-.019*into+p.bob]
    glance=13.7*(E(20.3,21.23)-E(23.21,24.99))+36.*(E(2.07,2.87)-E(3.4,4.09))-47.*(E(10.64,11.311)-E(14.021,14.78))
    settle(p,t,lean,offset,twist,2.3+aim*1.87+1.9*p.sway,
           (-twist-3.*aim+glance,-26.+8.*into+3.*sin(t*tau)+8.*p.bob),.179,.181)
    # Pull the paddle right clear of the jamb before swinging it around.
    # The spine turns with the direction of travel. Elbows take up the rise.
    side=-.301
    tend=E(18.09,19.99)-E(24.153,25.95)
    y=1.012+.991*into+.26*tend
    yaw=atan((.307+aim*.241-.246*tend)/2.003)
    x=side+y*tan(yaw)
    height=OVEN[2]+.006+.119*lift+.041*lift*(1.-into)+.29*p.bob
    origin=V([x,y,height])
    R=angle(-degrees(yaw))
    p.bone('OvenPeel',R,origin-p.rig.H[0])
    # Two rounds live independently of the travelling root. A loaf on
    # the plate stays still while the peel is withdrawn. Transfer the
    # batch only out of sight beneath a cover or behind the hearth face.
    def at(which,across):
        return local_to_room(which,[.006+across*.241,2.003,OVEN[2]+.004])
    hearth=PEOPLE['OvenHand']
    station=path.sample(path.final)[0]
    ready=at(hearth,.15)
    done=at(station,1.)
    fresh=at(station,-1.)
    back=at(hearth,.15)
    support=local_to_room(root,origin+[0.,0.,.024])
    def round_on(joint,position,rotation):
        p.bone(joint,angle(rotation-root[2]),room_to_local(root,position)-p.rig.H[0])
    if sec<1.14:
        warm=between(ready,support,E(1.036,1.139)**2)
    elif sec<7.245:warm=support
    elif sec<12.71:
        warm=between(V([done[0],done[1],height+.024]),done,E(7.552,7.727))
    else:
        # Once delivered the loaf rests inside the cloth hood and the
        # baked surface returns to the hot stone while fully concealed.
        warm=between(done,ready,E(12.71,15.25))
    if sec<10.066:
        raw=between(fresh,support,E(9.973,10.065)**2)
    elif sec<16.314:raw=support
    elif sec<22.61:
        raw=between(V([back[0],back[1],height+.024]),back,E(16.419,16.601))
    else:raw=between(back,fresh,E(22.61,25.56))
    rot=hearth[2]+11.
    round_on('OvenBread',warm,rot+69.*(E(3.05,4.689)-E(12.71,15.25)))
    round_on('ProofRound',raw,rot+69.*(1.-E(12.194,14.514)+E(22.61,25.56)))
    # The darkening upper crust grows beneath the warm dough skin.
    # Fractional scales are sampled on the two food bones by Passers.
    brown=E(18.52,21.82)
    warm_visible=1.-E(12.283,12.673)+E(17.38,19.02)*(.812+.188*brown)
    fresh_visible=1.-.114*brown-E(21.161,22.52)*.886+E(25.652,26.208)
    p.visibility={'OvenBread':warm_visible,'ProofRound':fresh_visible}
    p.bone('Ripeness',np.eye(3),V([warm_visible*.1,fresh_visible*.1,0.]))
    for s,g in LR:
        near=g<0
        h=(-.128+.41*into) if near else (.318+.274*into)
        hand=V([side+h*tan(yaw),h,height+.031+.018*((y-h)/1.872)])
        dorsal=V([-.67,.0,.77]) if near else V([.39,.0,.93])
        across=V([.811,.176,.671]) if near else V([-.893,.145,.369])
        reach(p,s,g,hand+dorsal*.020,across,dorsal,62.,elbow=.314,thumb=36.)
    return p.solve()
def schedule(t,lo,hi):return ease((t-lo)/(hi-lo))
def purchase(p,t,buyer):
    # Seller brings a round from one basket. The buyer takes its leading
    # edge and rests it in a second basket. The hands then exchange a coin.
    u=t*tau
    R=lambda lo,hi:schedule(t,lo,hi)
    raise1=R(.112,.183)-R(.534,.59)
    present=R(.178,.339);take=R(.416,.531)
    wait=R(.363,.421)-R(.532,.59)
    # Two cloth-lined baskets mask the batch handoff at the bottom.
    position=V([.366*(1.-present)-.367*take,.449+.138*present+.153*take,.911+.266*raise1+.038*wait])
    coin=R(.661,.764)-R(.834,.936)
    seller=not buyer
    lift=(R(.023,.115)-R(.364,.457)) if seller else (R(.253,.362)-R(.578,.653))
    lean=5.33+6.93*lift+6.3*coin
    glance=R(.07,.25)-R(.39,.52)
    twist=(-1 if buyer else 1)*4.33+(-22. if seller else -19.)*lift*(take if buyer else 1.-present)
    # The seller meets the customer's eye before and after counting
    # the coin. Tracking the loaf and following the buyer use separate beats.
    nod=(R(.361,.387)-R(.396,.438))+(R(.59,.624)-R(.633,.669))
    down=(R(.018,.099)-R(.26,.365))
    look=-twist*.62+3.55*cos(3*u)
    pitch=-6.-19.*coin-23.*lift+5.*glance
    if seller:
        look=-twist*.875-11.6*down*(1.-present)+2.*cos(3.*u)+2.24*coin
        pitch=4.3+1.97*lift-5.26*nod-31.*down-23.*coin-14.*(R(.431,.485)-R(.511,.592))
    settle(p,t,lean,[.013*sin(u)+.051*lift,.022+.061*lift+.051*coin,-.015-.016*lift],twist,
           1.314+3.27*lift,(look,pitch),.12,.063)
    if seller:portrait.expression(p,t,'sale')
    if seller:
        # Set the loaf down out of sight in the basket. Return underneath
        # the wooden counter to prepare the next order.
        hide=R(.628,.676)
        shift=R(.714,.884)
        travel=position+V([.733*shift,-.291*shift,-.294*(hide+1.-R(.038,.103))])
        p.bone('SaleBread',angle(-6.*present+8.*take-2.*shift),travel-p.rig.H[0])
    # The buyer reaches down to a purse. After delivery, both
    # palms arrive at the transfer point, the buyer turns their hand, and
    # the seller lowers the coin to the till. The paths stay coupled.
    def offer(owner):
        rise=R(.683,.731) if not owner else 1.-R(.879,.918)
        edge=.17 if not owner else .183
        present=R(.709,.769) if not owner else 1.-R(.822,.896)
        coming=between(V([-.187,edge,.836]),V([-.185,.255,1.08]),rise)
        target=between(coming,V([-.077,.578,1.225 if not owner else 1.135]),present)
        if owner:target[2]-=.050*(1.-R(.745,.771))
        else:target[2]+=.053*(R(.785,.807)-R(.853,.912))
        return target
    if seller:
        # A coin is kept against the leading hand until the other has it.
        left=offer(False);left[1]=PAIR-left[1];right=offer(True)
        drop=R(.77,.783)
        contact=between(left,right,drop)
        contact[1]+=(1.-drop)*.012-.004*drop
        horizontal=R(.932,.999)
        before=R(.636,.671)
        after=R(.919,.94)
        start=V([-.189,.996,.712])
        end=V([-.187,.175,.713])
        coin_pos=between(start,contact,before)
        coin_pos=between(coin_pos,end,after)
        coin_pos=between(coin_pos,start,horizontal)
        p.bone('Coin',angle(38.*coin)@angle(29.*(1.-coin),'X'),coin_pos-p.rig.H[0])
    visitor_role='HeldLoaf' in p.rig.b
    if buyer:
        margin=.032 if visitor_role else 0.
        position=V([-position[0],PAIR+margin-position[1],position[2]])
    for s,g in LR:
        home=V([.219*g,.241+.032*sin(3*u+g),1.008+.031*sin(2*u+.55*g)])
        if seller:
            # Hands come home beside each basket. The loose hand braces
            # on the timber with a relaxed palm, clear of the basket lining.
            if g>0:
                home=V([.132+.013*sin(u),.369+.016*cos(2*u),.932+.012*sin(2*u+.84)**2])
            else:
                home=V([-.21-.043*sin(u),.312+.02*sin(2*u),.935+.012*sin(3*u)**2])
        # Each person grips the near half, leaving the other clear.
        # Settle the palm around the curve before curling the fingers.
        open_hand=sin(pi*ease((1.-lift)/.72))
        at=position+V([g*.0957,-.1178,.068] if seller else [g*.1018,-.1134,.068])
        at[0]+=.073*g*open_hand
        at[1]-=.034*open_hand
        if buyer and .317<t<.362:
            at[1]-=.012*sin(pi*ease((t-.317)/.045))
            at[2]+=(.023 if g>0 else .011)*sin(pi*ease((t-.317)/.045))
        # Let the leading wrist travel behind the tray on the way down.
        if seller and t<.114 and g>0:
            at[0]+=.063*sin(pi*(1.-lift)/.37)*ease((.365-(1.-lift))/.216)
            at[1]-=.074*sin(pi*ease((1.-lift)/.261))
        if buyer and g==1 or not buyer and g<0:
            active=(R(.629,.731)-R(.921,.984)) if seller else (R(.605,.683)-R(.801,.912))
            palm=offer(seller)+V([.0,-.026 if seller else -.032,-.003 if seller else .006])
            if buyer:palm=V([-palm[0],palm[1]+margin,palm[2]])
            home=between(home,palm,active)
        elif buyer:
            home[2]+=.107*(.5+.5*sin(4*u+.76))*max(.0,1.-coin)
        target=between(home,at,lift)
        aim=between(V([-.254*g,.711,-.52]),V([1.105*g,1.,-.336] if seller else [.946*g,1.,-.295]),lift)
        up=between(V([g,0.,.191]),V([g,.0,-.118 if seller else -.082]),lift)
        if seller:
            # Roll palm over as the wrist lifts. A continuous sideways
            # component avoids a singular wrist when the palm faces up.
            rise=R(.625,.74)-R(.901,.981) if g<0 else 0.
            blend=ease(lift)+rise*(1.-ease(lift))
            aim=between(V([-.404*g,.907,-.152]),aim,blend)
            up=between(V([.29*g,.116,1.]),up,blend)
            target[2]+=(.161 if t<.135 else .049)*sin(pi*lift)+.042*sin(pi*rise)
            if .364<t<.457:
                target[1]-=.064*sin(pi*ease((1.-lift)/.45))
                target[2]+=.01*sin(pi*ease((t-.364)/.029))
        if buyer and g==1 or not buyer and g<0:
            aim=between(aim,V([-.21*g,1.,.186 if buyer else -.084]),coin)
            up=between(up,V([g*.138,0.,1. if buyer else -1.]),coin)
        curl=16.-lift*(4.24 if seller else 6.)+(coin*6. if buyer else 0.)
        if seller:
            # Slight flexion of the receiving fingers supports the coin.
            curl=8.6+(-.98 if g>0 else .12)*lift+(6.4*coin if g<0 else 0.)
            if g<0:up[0]-=.457*sin(coin*pi)
        reach(p,s,g,target,aim,up,curl,elbow=.061+.134*lift if seller else .263,thumb=7.+(19.77 if seller else 12.4)*lift)
    if visitor_role:
        # Exact counterpart of the seller's round in the visitor's basis.
        p.bone('HeldLoaf',angle(180.-6.*present+8.*take),position-p.rig.H[0])
    return p.solve()
def attend(o,t):
    # The next customer has a few seconds to approach. One hand rests at
    # the edge of the bench, the other straightens the corner of the cloth.
    # This uses the sale's exact position for bread and coin out of sight.
    p=Pose(o.rig);u=t*tau
    wipe=schedule(t,.166,.38)-schedule(t,.69,.88)
    nod=schedule(t,.301,.428)-schedule(t,.515,.653)
    settle(p,t,4.61+4.67*wipe,[.029*sin(u)-.053*wipe,.017+.044*wipe,-.016-.008*nod],
           2.15+4.*cos(u+.743)-8.*wipe,.912-1.551*sin(u),
           (3.47*sin(2*u-.28)-9.57*wipe,-5.-16.*nod+2.1*cos(3*u)),.12,.063)
    portrait.expression(p,t,'waiting')
    p.bone('SaleBread',angle(-2.),V([.366,.449,.587])-p.rig.H[0])
    p.bone('Coin',angle(29.,'X'),V([-.189,.996,.712])-p.rig.H[0])
    for s,g in LR:
        if g==1:
            at=V([.208+.018*sin(u),.287+.009*cos(2*u),.924+.009*sin(u)**2])
            reach(p,s,g,at,[-.449,1.,-.158],[.153,.126,1.],11.,elbow=.031,thumb=13.)
        else:
            at=V([-.178-.092*wipe+.023*sin(u),.292+.098*wipe,.928-.009*wipe+.006*cos(u)])
            reach(p,s,g,at,[.361,1.,-.185],[-.222,.014,1.],9.2,elbow=.01,thumb=10.3)
    return p.solve()
def action(o,t):
    p=Pose(o.rig)
    if o.name=='Kneader':return knead(p,t%1.)
    if o.name=='OvenHand':return oven(p,t%1.)
    return purchase(p,t%1.,o.name=='BreadBuyer')
def outfit(name):
    grain_finish()
    o=visitor.TRAVELLER() if name=='Wayfarer' else CREW[name]()
    portrait.dress(o,extra)
    if name=='Wayfarer':
        extra(o,['gore_'+str(j) for j in range(5)])
        extra(o,['wool_%02d_%02d'%(i,j) for i in range(13) for j in range(13)])
        visitor.travelling_clothes(o)
        extra(o,['HeldLoaf'])
        tool(o,'HeldLoaf',lambda q:loaf(q,1))
    if name=='BreadBuyer':extra(o,['StationRoot'])
    if name in ('Kneader','OvenHand'):cloth(o)
    if name=='Kneader':dough(o)
    if name=='OvenHand':
        extra(o,['OvenPeel','OvenBread','ProofRound','StationRoot','Ripeness'])
        tool(o,'OvenPeel',peel)
        tool(o,'OvenBread',lambda q:loaf(q,3))
        tool(o,'ProofRound',lambda q:loaf(q,3,True))
    if name=='BreadSeller':
        extra(o,['SaleBread','Coin'])
        tool(o,'Coin',lambda q:q.lathe('CopperThin',0,0,0,[(0,.009),(.001,.014),(.004,.014),(.002,.008)],17,c=.83))
        tool(o,'SaleBread',lambda q:loaf(q,1))
    atelier.fitted(o)
    portrait.finish_skin(o)
    return o


def source_id():
    here=Path(__file__).parent
    return digest(b''.join((here/name).read_bytes() for name in
                           ('bakers.py','bread.py','footwork.py','visitor.py','motion.py','wardrobe.py','ensemble.py','tailor.py','atelier.py','portrait.py')))
def track(label,count,seconds,fn):
    frames=[];reach_error=[]
    for i in range(count):
        p=fn(i/count)
        frames.append(p.local())
        reach_error.extend(x for x,_ in getattr(p,'errors',[]))
    frames=np.stack(frames)
    assert np.isfinite(frames).all(),label
    print(label,len(frames),'samples','arm reserve (mm)',round(-max(reach_error,default=0.)*1000,3),flush=True)
    assert not reach_error or max(reach_error)<.001,label
    return struct.pack('<if',count,seconds)+frames.tobytes()
def pack_crew(folder):
    # Close faces temporarily use the base portrait when fitted. Restore
    # the base finish before merging the cached materials of the artisans.
    originals={k:dict(v) for k,v in surfaces.items() if k.startswith('Portrait') and not k.endswith('_Near')}
    try:_pack_crew(folder)
    finally:surfaces.update(originals)
def _pack_crew(folder):
    """Cache the four artisan costumes and motions independently of the
    walkers. Makes animation-only revisions cheap. No file is read in game.
    """
    import ensemble as engine
    folder.mkdir(exist_ok=True,parents=True)
    reports=[];actions=bytearray()
    old=engine.DATA
    try:
        engine.DATA=folder
        for key,(seconds,frames,start) in CYCLES.items():
            o=outfit(key)
            report=rig_mesh(o)
            reports.append(report)
            actions+=struct.pack('<if',len(o.rig.H),o.rig.stride*100.)
            samples=[];tips=[];error=[];joints=[]
            for j in range(frames):
                p=action(o,j/frames)
                p0=p.local()
                assert np.isfinite(p0).all()
                error.append(max(k for k,s in p.errors))
                samples.append(p0)
                tips.append(np.stack([p.pos('hand'+s) for s,g in LR]))
                # Measure frame deltas in shop coordinates. A planted loaf
                # can be several metres from a fast turning root. Its
                # actor-local change includes that rotation.
                placed=p.J.copy()
                if hasattr(p,'floor'):
                    placed=placed@angle(p.floor[2]).T+V([*p.floor[:2],0.])
                    placed[o.rig.b['StationRoot']]=[*p.floor[:2],0.]
                joints.append(placed)
            tips=np.array(tips)
            delta=np.diff(np.stack(joints+[joints[0]]),axis=0)
            norms=np.linalg.norm(delta,axis=-1)
            k,i=np.unravel_index(norms.argmax(),norms.shape)
            peak=float(norms[k,i])
            log=dict(frames=frames,seconds=seconds,minimumArmReserveMm=round(-1000*max(error),3),
                     worstStepMm=round(peak*1000.,3),joint=o.rig.names[i],step=int(k))
            print(key,log,flush=True)
            report['motion']=log
            assert max(error)<.001 and peak<.13,(key,log)
            actions+=struct.pack('<if',frames,seconds)+np.stack(samples).tobytes()
            stub=struct.pack('<if',2,seconds)+np.stack([samples[0],samples[1]]).tobytes()
            actions+=stub
            if key=='BreadBuyer':
                actions+=track(key+' at the window',192,6.4,lambda t:visitor.customer(o,t))
            elif key=='BreadSeller':
                actions+=track('At the counter',165,5.5,lambda t:attend(o,t))
            else:actions+=stub
        o=outfit('Wayfarer')
        reports.append(rig_mesh(o))
        actions+=struct.pack('<if',len(o.rig.H),visitor.WALK*100.*o.rig.k)
        actions+=track('Wait',105,5.8,lambda t:atelier.garment(motion(o.rig,t,'Idle','Wayfarer'),t,idle=True))
        actions+=track('Run',48,.548,lambda t:visitor.stride(o.rig,t,True))
        actions+=track('Walk',48,.83,lambda t:visitor.stride(o.rig,t))
        actions+=track('Offer',324,10.8,lambda t:purchase(Pose(o.rig),t,True))
        actions+=track('Examine',41,1.,lambda t:visitor.hold(o,t*41./40.*2.-1.))
        actions+=track('SetDown',41,1.,lambda t:visitor.hold(o,0.,t*41./40.*2.-1.))
    finally:engine.DATA=old
    writebytes(folder/'Bakers.anim',bytes(actions))
    used={k for r in reports for k in r['materials']}
    emit(folder/'Bakers.json',dict(people=reports,materials={k:surfaces[k] for k in sorted(used)},
                                  motion=digest(bytes(actions)),source=source_id()))
def library_folder():return OUT/'Bakehouse'
def join_crew(people,folder=None):
    folder=folder or library_folder()
    record=folder/'Bakers.json'
    meta=json.loads(record.read_text('utf8')) if record.is_file() else {}
    if meta.get('source')!=source_id():
        pack_crew(folder)
        meta=json.loads(record.read_text('utf8'))
    source=(folder/'Bakers.anim').read_bytes()
    assert digest(source)==meta['motion']
    for rec in meta['people']:
        file=rec['key']+'.person'
        blob=(folder/file).read_bytes()
        assert digest(blob+json.dumps(rec['materials']).encode())==rec['hash']
        writebytes(DATA/file,blob)
    # Format 115077 adds three tracks only to the player model, identified
    # by the HeldLoaf bone. Ambient workers keep the same memory layout.
    # Leave the base library and its manifest available for older studies.
    motions=(DATA/'Motions.regiaanim').read_bytes()
    magic,count=struct.unpack_from('<ii',motions)
    assert magic==115073 and count==len(people['people'])
    assert [q['key'] for q in meta['people']]==list(PEOPLE)+['Wayfarer']
    writebytes(DATA/'District.regiaanim',struct.pack('<ii',115077,count+len(meta['people']))+motions[8:]+source)
    surfaces.update(meta['materials'])
    people['people'].extend(meta['people'])
    people['motions']='District.regiaanim'
    return people
def position(c,start):
    from street import streetFrame
    base=streetFrame(None).sub(*LOT)
    for k,(name,(x,y,angle0)) in enumerate(PEOPLE.items()):
        pose=base.sub(x,y,0.,angle0)
        seconds,frames,t=CYCLES[name]
        # Expression 2 marks a job. The joint library is rooted to the
        # bench top instead of a randomised conversation point.
        c.add(start+k,[pose.pt(0,0,-.004)],pose.a+90,2,False,1.,t,.0,1.,clearance=0.)
        c.records.append(dict(label=name,model=start+k,xy=[[pose.x,pose.y]],minFree=0.,
                              space=0.,ground=[pose.z,pose.z],day=False,count=1,speed=0.,warning=''))
def pose_group(frame,times):
    for j,(name,(x,y,yaw)) in enumerate(PEOPLE.items()):
        o=outfit(name)
        p=action(o,times[j])
        m=Piece('Acting'+name,nanite=False,df=False)
        for key,scale in getattr(p,'visibility',{}).items():
            p.R[p.rig.b[key]]*=max(scale,.0001)
        for mat,v,w,uv,f,c,n in o.data():
            v1,n1=p.transform(v,n,w)
            m.raw(mat,v1,n1,uv,f,colors=c)
        m.save(False)
        x,y,yaw=getattr(p,"floor",(x,y,yaw))
        frame.instance(m.name,x,y,-.004,yaw)
if __name__=='__main__':
    from finishes import external
    external()
    pack_crew(library_folder())
