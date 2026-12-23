"""Trade vignettes. Linked props stand on the finished levels and outside every reserved strip.
with_(id) marks contents that belong to a turned house: they are written in the kit's own coordinates and moved once, like the walls."""
PM={}
def floorz(x,n):
    q=zone_at(x,n)
    if q:return q[1]
    for k,w in st.WALL.items():
        if inside(w,x,n):return st.B[k]['ffl']
    return soil(x,n)
CNT={}
def place(name,x,n,z=None,rz=0.,s=1.,c=None,rot=None,tag=''):
    global FRAME
    if name not in PM:
        keep,FRAME=FRAME,None;me=props.REG[name]().mesh('HB_Prop_'+name);PM[name]=me;v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
        if name not in('WeedTuft','Shavings','ClayLamp','RopeHank','MooringRing','PulleyBlock'):u=ucx('HB_Prop_'+name,(v.min(0),v.max(0)));u['schedule']='shared local proxy: instance at every object using mesh HB_Prop_'+name;PXC.objects.link(u);CU.objects.unlink(u)
        FRAME=keep
    CNT[name]=CNT.get(name,0)+1;o=bpy.data.objects.new(f'HB_{name}_{CNT[name]:03d}',PM[name]);(c or CP).objects.link(o)
    if z is None:z=floorz(*(st.turn(FRAME,x,n)if isinstance(FRAME,str)else(x,n)))
    o.location=(x,n,z);o.rotation_euler=rot or(0,0,rz);o.scale=(s,)*3;land(o)
    if tag:o['vignette']=tag
    return o
def with_(k):
    global FRAME
    FRAME=k
def front(k,dx,dep):b=st.B[k];return b['cx']+dx,b['n0']-dep
def fr(tag,k,*Q):
    """Loads set out from the front of a house: name, along the front from its centre, distance out, turn, scale."""
    with_(k)
    for q in Q:place(q[0],*front(k,q[1],q[2]),q[5] if len(q)>5 else None,q[3]if len(q)>3 else 0,q[4]if len(q)>4 else 1,tag=tag)
    with_(None)
PXC=coll('HB_PropProxySources',CU);h_=pi/2
# ---- quay and berth
for x,n in((-65.05,-3.05),(-57.95,-3.25)):place('Bollard',x,n,1.84,.4,tag='berth')
for x,n in((-73.6,-1.3),(-67.6,-1.65),(-54.8,-2.75),(-47.7,-4.40),(-38.7,-4.40),(-34.8,-2.7),(-25.6,-2.2),(-21.8,-.75)):place('MooringPost',x,n,1.84,x,tag='quay')
for x,n in((-69.4,-2.035),(-52.1,-3.86),(-44.5,-4.905),(-31.4,-2.98)):place('MooringRing',x,n-.10,1.30,0,1.3,tag='quay')
place('RopeCoil',-66.35,-2.35,1.84,.6,1.12,tag='berth');place('RopeCoil',-56.9,-1.9,1.84,2.,tag='berth');place('RopeCoil',-62.72,-14.35,1.32,1.,.62,tag='berth')
def P_(tag,*L):
    for q in L:place(q[0],q[1],q[2],q[5] if len(q)>5 else None,q[3]if len(q)>3 else 0,q[4]if len(q)>4 else 1,tag=tag)
# loading reserve in front of the factor. The house door, the side entry and the porter's line at X -50.95 stay open
LOAD=[('Amphora_A',-54.38,14.55),('Amphora_B',-53.86,14.62),('Amphora_C',-53.34,14.52),('Amphora_B',-54.30,14.02),('Amphora_Open',-53.72,14.05),('Amphora_C',-53.12,14.02)]
for i,(k,x,n) in enumerate(LOAD):place(k,x,n,None,i*1.3,(1,.94,1.04,.9,1.02,.88)[i],tag='M1 loading')
P_('M1 loading',('ReedPannier_Pair',-53.55,13.05,.2),('Basket_Olives',-54.3,12.35),('Pannier',-53.25,12.05,.25),('ReedPannier',-54.2,11.55,.4),('Canvas_Ochre',-53.25,12.05,-.3,.62,2.38),('Sack_A',-53.4,11.25,.3),('RopeCoil_Ash',-54.2,11.0,1,.55))
# hoop and barrel reserve below the turned cooper's hood
for i in range(4):place('Barrel',-71.35+.80*i,12.52+.05*math.sin(i*2),None,i*1.7,(1,.92,1,.86)[i],tag='W1 stock')
place('Barrel',-68.42,12.74,1.84+.27,rot=(h_,0,.5),tag='W1 stock')
P_('W1 stock',('HoopFlat',-71.0,11.98,.3,.62),('HoopFlat',-69.6,11.98,1.3,.55,1.84),('StavePile',-67.55,12.45,h_+.12,.62))
fr('W1 hood','W1',('RaisedStaves',-3.35,1.75,.2,.9),('RopeCoil_Ash',3.35,2.6,0,.62),('Shavings',1.2,2.2,1),('Shavings',.1,2.55,0,.8))
P_('quay west',('ReedPannier_Pair',-68.7,1.2,.3),('ReedPannier',-69.7,.75,1),('Pannier',-67.5,.35,-.2),('Pannier',-67.45,.4,.05,.84,2.42),('Sack_A',-68.4,.1,1),('Sack_B',-68.95,-.1,2),('Canvas_White',-66.9,2.3,.6,1.2),('Canvas_Ochre',-65.9,1.7,1.3,1.),('RopeCoil_Pale',-71.7,-.5,1,1.05),('RopeCoil_Ash',-70.2,2.1,2,1.),('Basket_Empty',-66.4,-.4,1),('Amphora_C',-70.6,.0,1),('Amphora_A',-70.2,-.35,2),('Amphora_B',-70.75,-.55,0,.9),('RopeCoil_Ash',-75.2,1.8,1,.9),('Basket_Onions',-65.6,-.9,1))
P_('quay centre',('ReedPannier',-55.9,2.6,.2),('ReedPannier',-55.25,2.35,1.4,.9),('Pannier',-54.2,1.4,.2),('Sack_A',-55.0,1.5,.2),('Sack_B',-54.6,.85,1),('Canvas_Ochre',-53.0,.6,.4,1.15),('Canvas_White',-54.2,1.4,.3,.62,2.37),('RopeCoil_Ash',-52.4,-.9,2,1.),('RopeCoil_Pale',-50.6,-2.6,0,.95),('Barrel',-56.4,1.0,0,.95),('Barrel',-57.1,1.35,2,.9),('Amphora_B',-52.0,-2.1,0),('Amphora_C',-51.5,-1.9,1,.92),('Basket_Empty',-53.4,-1.7,0),('HoopFlat',-56.6,.25,0))
P_('east quay',('HandCart',-33.2,3.3,2.7),('Sack_A',-33.35,3.35,.4,.9,2.41),('Pannier',-31.2,1.2,.4),('Pannier',-30.1,1.45,.1),('Canvas_White',-30.1,1.45,.4,.62,2.38),('Sack_A',-29.2,1.0),('Sack_B',-28.75,1.35,1),('Basket_Wool',-28.3,.7),('ReedPannier_Pair',-30.4,.1,.2),('Amphora_A',-26.6,3.9),('Amphora_B',-26.15,4.2,1),('Amphora_C',-26.75,4.4,2),('Amphora_Open',-26.2,4.7,2,.9),('Barrel',-24.4,5.6),('Barrel',-23.6,5.75,1),('RopeCoil_Pale',-37.2,-1.6,1),('RopeCoil_Ash',-36.1,-1.3,2,.85),('Basket_Empty',-35.4,-.6),('PlankStack',-21.6,5.6,.05),('NetRack',-31.0,5.9,.06),('NetRack',-37.0,3.2,1.25,.9),('Canvas_Ochre',-34.6,5.9,.4,1.1),('ReedPannier',-34.9,.6,.4),('ReedPannier',-34.4,.25,1,.9),('Basket_Onions',-24.7,1.6,.4),('RopeCoil_Ash',-23.0,1.7,.4),('Sack_B',-25.3,1.3,.4))
Z_=1.84;place('Boat_SkiffRepair',-73.1,6.2,Z_+.50,.32,c=CBT,tag='hull repair');place('SawHorse',-73.52,7.35,Z_,.32,.706);place('SawHorse',-72.75,4.95,Z_,.32,.732)
P_('hull repair',('PitchPot',-71.1,5.3),('Shavings',-71.7,6.7),('Shavings',-74.4,5.9,1),('Basket_Empty',-69.6,6.2),('PlankStack',-70.35,8.0,1.3,.62),('Stool',-71.5,7.8),('RopeCoil_Pale',-75.6,8.7,0,.8),('Canvas_White',-75.25,4.75,1.2,.8));place('Oar',-75.4,6.8,1.88,h_+.2);place('Oar',-75.65,6.9,1.88,h_+.12)
place('Boat_Coaster',-57.72,-11.55,-.52,0.,c=CBT,tag='berth');place('Boat_Skiff',-65.6,-9.6,-.16,.22,c=CBT,tag='berth')
lines=MB('mooring')
def sag(a,b,d,m=lines,r=.021,n=14):a,b=A(*a),A(*b);m.tube([a+(b-a)*t-A(0,0,d*4*t*(1-t))for t in np.linspace(0,1,n)],r,'Rope',6,.85)
sag((-57.95,-3.25,2.10),(-57.7,-7.1,1.12),.22);sag((-59.98,-15,1.60),(-58.0,-15.9,1.45),.16);sag((-65.05,-3.05,2.08),(-65.4,-7.75,.55),.32);put(lines,'HB_Berth_MooringLines',CBT)
fend=MB('fender') # timber rubbing strakes and rope fenders on the sea wall
for x,n in((-64.0,-4.0),(-59.1,-4.0),(-50.4,-4.24),(-41.,-4.9),(-36.4,-3.95)):fend.beam((x,n-.30,-.6),(x,n-.09,1.70),.20,.16,tint=.62,up=(0,1,0),bev=.015)
put(fend,'HB_Berth_WallFenders',CL)
with_('M1')
# ---- M1 factor
place('Counter',-53.1,20.5,None,0,tag='factor');z=1.84+.92;place('Scales',-53.7,20.5,z,.2);place('ClayLamp',-52.4,20.6,z,.5);place('OilJug',-52.2,20.35,z);place('Basket_Wool',-53.05,20.55,z,0,.62);place('StoreShelf',-57.05,20.95,None,-h_,tag='factor');place('Stool',-53.1,21.35)
for i,(x,n)in enumerate(((-50.0,18.3),(-49.85,18.85),(-50.35,18.72),(-49.9,19.4),(-50.4,19.3))):place('Amphora_'+'BAC'[i%3],x,n,None,i)
place('Pannier',-50.2,21.0,None,h_);place('Sack_A',-50.3,21.95);place('Sack_B',-56.2,21.95,None,1);place('Sack_A',-55.6,21.95,None,2)
z=5.14;place('WorkTable',-51.6,19.0,z,.0,tag='factor loft');place('SilkBolts_A',-51.75,19.0,z+.80,.0);place('ClayLamp',-50.95,18.85,z+.80);place('Stool',-51.6,19.8,z);place('Pannier',-56.9,20.2,z,h_);place('Pannier',-56.9,21.5,z,h_);place('Bench',-55.2,18.0,z,0);place('SilkBolts_B',-56.85,20.2,z+.57,h_)
with_(None)
with_('W1')
# ---- W1 cooper
place('ToolRack_Cooper',-69.5,23.115,1.84+1.35,tag='cooper');place('WorkTable',-68.4,22.4,None,0);place('RaisedStaves',-69.35,19.35,None,.3,tag='cooper');place('Shavings',-69.2,19.2);place('Stool',-70.15,19.5);place('Grindstone',-66.5,21.6,None,.4);place('RaisedStaves',-65.85,16.05,None,1.,.9,tag='cooper');place('Stool',-66.3,15.45);place('Shavings',-66.35,16.0,None,1,.7)
for x,n,z in((-72.35,22.9,None),(-71.7,23.0,None),(-72.35,22.2,None),(-72.3,22.85,1.84+.78),(-66.9,16.2,None)):
    if n>20:place('Barrel',x,n,z,x)
place('HoopBundle',-72.70,20.3,1.84,0,tag='cooper');place('HoopBundle',-65.67,19.2,1.84,pi);place('PlankStack',-71.95,20.4,1.84,h_,.62)
with_(None)
with_('W2')
# ---- W2 chandler
for x in(-72.0,-70.2,-68.4):place('StoreShelf',x,32.87,None,0,tag='chandler')
place('Counter',-68.4,30.3,None,.0,.9);z=2.68+.83
for i in range(5):place('ClayLamp',-69.1+.2*i,30.2+.06*(i%2),z,i)
for i in range(3):place('OilJug',-67.95+.17*i,30.42,z,i)
place('RopeCoil',-72.6,30.9);place('RopeCoil',-72.62,30.9,2.68+.16,1.,.92)
for i in range(4):place('RopeHank',-73.17,(29.25,29.62,31.3,31.7)[i],2.68+(1.95 if i%2 else 2.05),h_)
for i in range(3):place('PulleyBlock',-67.32,29.7+.4*i,2.68+2.0)
place('Amphora_C',-67.4,32.2);place('Amphora_B',-67.6,31.7)
for i in range(4):place('OilJug',-71.90+.19*i,28.10,2.69,i,1.15,tag='chandler')
with_(None)
with_('M3')
# ---- M3 twine
place('WorkTable',-52.4,42.6,None,0,tag='twine')
for i in range(4):place('CordReel',-53.0+.36*i,42.6,3.52+.80,i)
for i in range(5):place('RopeHank',-54.8+.9*i,43.49,3.52+1.95,0)
place('RopeCoil',-50.1,41.9);place('RopeCoil',-50.1,41.9,3.68,2,.9);place('Basket_Wool',-55.05,42.9);place('Basket_Wool',-55.0,42.2,None,1);place('CordReel',-50.2,43.1);place('Stool',-52.4,41.8)
tw=MB('twine');cx,cn=st.B['M3']['cx']-4.40,st.B['M3']['n0']+1.27;z=3.52 # reeling table, 1.06 x 0.59, under the lean-to
for sx in(-1,1):
    for sn in(-1,1):tw.beam((cx+sx*.46,cn+sn*.23,z),(cx+sx*.46,cn+sn*.23,z+.72),.07,.07,tint=.85)
    tw.beam((cx+sx*.42,cn,z+.76),(cx+sx*.42,cn,z+1.28),.06,.07,tint=.8)
tw.box((cx-.53,cn-.295,z+.72),(cx+.53,cn+.295,z+.77),'TimberAged',tint=.9,bev=.008);tw.beam((cx-.49,cn,z+1.25),(cx+.49,cn,z+1.25),.05,.06,tint=.85)
for i in range(6):q=-.15+.06*i;tw.tube([(cx+.36*(2*t-1),cn+q*(1-.3*abs(2*t-1)),z+1.10-.06*4*t*(1-t)+.02*i)for t in np.linspace(0,1,9)],.007,'Rope',5,1.)
for sx in(-1,1):tw.cyl((cx+sx*.36,cn-.20,z+1.15),(cx+sx*.36,cn+.20,z+1.15),.045,'TimberFresh',n=8)
put(tw,'HB_TwineReelingTable',CP);place('CordReel',cx-.18,cn+.1,z+.77,.3,.8,tag='twine');place('CordReel',cx+.2,cn-.08,z+.77,1.2,.8,tag='twine')
with_(None)
with_('B2')
# ---- B2 spars and oars
sp=MB('spars');r=seed('spars')
for x in(-86.6,-83.2,-79.9):
    for n in(38.35,39.4):sp.beam((x,n,3.52),(x,n,5.7),.13,.13,tint=.85)
    for h in(.45,1.15,1.85):sp.beam((x,38.25,3.52+h),(x,39.5,3.52+h),.12,.10,tint=.8)
for h in(.45,1.15,1.85):
    for i in range(4):
        L=r.uniform(3.2,3.9);q=r.uniform(.055,.085);n=38.55+.23*i;sp.tube([(-83.2-L+.3*r.random(),n,3.52+h+.05+q),(-83.2,n+.01,3.52+h+.055+q),(-83.2+L-.3*r.random(),n,3.52+h+.05+q)],[q*.65,q,q*.7],'TimberFresh' if r.random()<.6 else'TimberAged',9,r.uniform(.75,1))
sp.tube([(-86.0,36.25,4.24),(-83,36.25,4.25),(-80.3,36.25,4.24)],[.06,.09,.06],'TimberFresh',10);put(sp,'HB_SparRack',CP)
place('SawHorse',-84.7,36.25,None,h_,tag='spars');place('SawHorse',-81.6,36.25,None,h_);place('Shavings',-83,35.9)
for i in range(4):place('Oar',-87.2+.03*i,34.4+.32*i,3.52+1.72,rot=(0,1.45,0))
place('ToolRack_Wright',-79.07,35.6,3.52+1.35,-h_);place('PlankStack',-85.7,30.35,None,.03,tag='spars');place('RopeCoil',-86.75,31.55)
with_(None)
with_('T1')
# ---- T1 hides
hr=MB('hiderack');z=2.15
for x in(-105,-102.05,-99.1):hr.beam((x,16.1,z-.3),(x+.02,16.1,z+1.95),.10,.10);hr.beam((x,16.0,z+1.1),(x,16.75,z),.06,.06,tint=.8)
hr.tube([(-105.2,16.1,z+1.87),(-102,16.1,z+1.845),(-98.9,16.1,z+1.87)],.042,'TimberAged',7);r=seed('hr')
for i in range(4):
    x0=-104.7+1.42*i+(.14 if i>1 else 0);w=1.12;G_=[];tt=[]
    for j in range(17):
        t=(j-8)/8;ww=w/2*(1-.16*abs(t)**3+.10*math.sin(t*9+i))*(1 if abs(t)<.96 else .72);G_.append([(x0+w/2+ww*(2*q/8-1),16.1+(-1 if t<0 else 1)*(.05*min(1,abs(t)*8)+.05*abs(t))+.025*math.sin(q*1.4+i+t*3)*abs(t),z+1.915-(1.22 if t<0 else .95)*max(0,abs(t)-.06)*(1+.06*math.sin(q*1.9+i)))for q in range(9)]);tt+=[np.array([1,.96,.9])*(.72+.07*i)*(.9+.1*math.sin(q*1.4+i))for q in range(9)]
    hr.grid(G_,'Hide',tint=np.clip(tt,0,1),flip=True)
put(hr,'HB_HideRack',CP)
for i,(x,n)in enumerate(((-104.9,24.4),(-103.6,24.5),(-102.3,24.4),(-104.9,23.4))):place('HideStack',x,n,None,.1*i,tag='hides')
place('WorkTable',-100.1,24.0,None,h_);place('HideStack',-100.1,24.0,2.95,h_,.8);place('Basket_Empty',-98.7,24.9);place('Bench',-98.55,19.62,None,0,.72);place('Basket_Empty',-98.5,13.2);place('SawHorse',-103,13.5,None,.2)
with_(None)
with_('B1')
# ---- B1 hull bay
z=1.84;place('Boat_NewHull',-80.7,18.9,z+.66,0,c=CBT,tag='new hull');cr=MB('cradle')
for i,n in enumerate((15.6,17.2,18.9,20.6,22.2)):
    for k in range(3):
        if k%2==0:cr.box((-81.25,n-.13,z+.18*k),(-80.15,n+.13,z+.18*k+.175),'TimberAged',tint=.7+.06*(i%3),bev=.012)
        else:
            for s in(-1,1):cr.box((-80.7+s*.38-.13,n-.30,z+.18*k),(-80.7+s*.38+.13,n+.30,z+.18*k+.175),'TimberAged',tint=.75,bev=.012)
    if i in(0,2,4):
        for s in(-1,1):cr.beam((-80.7+s*1.95,n+.2,z),(-80.7+s*1.08,n+.2,z+1.28),.09,.09,tint=.9)
for x in(-81.8,-79.6):
    for a,b in((11.65,16.4),(16.45,21)):cr.beam((x,a,z+.05),(x,b,z+.05),.22,.14,tint=.82,bev=.012)
put(cr,'HB_HullCradle',CP);place('PlankStack',-83.45,20.4,None,h_,tag='new hull');place('SawHorse',-78.05,18.0,None,0,.75);place('SawHorse',-78.05,20.2,None,0,.75);place('PitchPot',-78.0,14.1);place('Grindstone',-83.45,14.6,None,h_);place('ToolRack_Wright',-81.4,25.80,z+1.3);place('Shavings',-79,17.6);place('Shavings',-82.7,17.2);place('Shavings',-80.2,23.4);place('RopeCoil',-83.5,17.1);place('Basket_Empty',-78.0,22.6)
pl=MB('trestleplank');pl.box((-78.17,17.4,z+.512),(-77.93,20.9,z+.56),'TimberFresh',bev=.006);put(pl,'HB_TrestlePlank',CP)
with_(None)
# ---- upper streets. Pockets follow the approved work areas
hrail=MB('hitch');zl=lambda n:float(st.lanez(n));hx=-48.25
for n in(29.4,31.0,32.6):hrail.beam((hx,n,zl(n)-.3),(hx,n,zl(n)+1.02),.11,.11)
hrail.beam((hx,29.2,zl(29.4)+.96),(hx,32.8,zl(32.6)+.96),.09,.09);put(hrail,'HB_CarrierRail',CP);place('PackSaddle',hx,30.2,zl(30.2)+.755,h_+.02,1,tag='carrier');place('PackSaddle',hx,31.8,zl(31.8)+.74,h_,1,tag='carrier');place('RopeHank',hx-.06,32.45,zl(32.45)+.86,h_)
fr('inn','M4',('Bench',1.75,1.34,0),('OilJug',2.2,1.36,.4,1.,4.36+.46),('HerbPot',-3.95,.32,0,1.),('Basket_Onions',4.05,.35))
fr('staves','W3',('StavePile',1.85,1.42,.03,.72),('HoopFlat',2.95,1.4,.4,.60),('HoopFlat',2.93,1.4,1.4,.52,3.60),('Basket_Wool',-3.85,.36))
fr('grain','W3',('Sack_A',.05,.30,.2),('Sack_B',.55,.32,1))
with_('B3');bk_=MB('adze');x,n=front('B3',-3.36,.78);z=4.36
for dx,dn,r_,h in((-.33,.05,.24,.52),(.27,-.08,.27,.46)):bk_.lathe([(r_*1.06,0),(r_,.05),(r_*.97,h-.02),(r_*.93,h),(0,h)],'TimberAged',14,tint=.8,M=T(x+dx,n+dn,z-.012,dx*5))
bk_.beam((x-.33,n+.05,z+.51),(x-.18,n-.02,z+.86),.03,.035,'TimberFresh',tint=.8);bk_.box((x-.42,n+.015,z+.515),(x-.30,n+.085,z+.56),'Iron');put(bk_,'HB_AdzeBlocks',CP);place('Shavings',x+.2,n-.05,None,.4,.7,tag='shipwright');with_(None)
fr('shipwright','B3',('HerbPot',3.9,.34))
fr('carrier','M2',('ReedPannier',-3.05,.34,.1,.8),('Sack_B',2.6,.32,1,.9))
fr('chandler street','W2',('HerbPot',-3.1,.28,0,.8),('RopeCoil_Ash',3.05,.28,0,.55))
fr('twine street','M3',('HerbPot',-3.12,.26,0,.75),('ReedPannier',3.05,.30,0,.75))
with_('W4');place('Bench',-66.7,49.6,None,0,.8,tag='court');place('HerbPot',-65.55,49.62,None,2,.8);place('OilJug',-66.5,49.6,4.36+.46*.8,1);place('HerbPot',-72.25,48.6,None,1,.8);place('Basket_Olives',-71.95,49.62);with_(None)
fr('spar yard','B2',('HerbPot',-4.35,.30,0,.9),('PlankStack',3.9,.36,.0,.45))
# ---- silk court and gallery
cols=[(.62,.10,.075),(.95,.78,.38),(.70,.16,.09),(.93,.60,.20)];z=4.36
for q,(a,b) in enumerate(st.S['racks']['silk']):      # bars follow the supplied vectors, braces stand square to them
    a,b=A(a[0],-a[1]),A(b[0],-b[1]);d=b-a;h2=np.linalg.norm(d)/2;c=(a+b)/2;with_(Matrix.Translation((c[0],c[1],0))@Matrix.Rotation(math.atan2(d[1],d[0]),4,'Z'));rk=MB(f'silkrack{q}')
    for x in(-h2,h2):
        rk.beam((x,0,z-.2),(x,0,z+2.50),.10,.10)
        for s in(-1,1):rk.beam((x,s*.42,z+.02),(x,0,z+.75),.06,.06,tint=.8)
    rk.tube([(-h2-.15,0,z+2.44),(0,0,z+2.415),(h2+.15,0,z+2.44)],.04,'TimberAged',7)
    for i in range(4):x0=-h2+.24+1.30*i;props.cloth_on_pole(rk,x0,x0+(1.05 if i%2 else 1.13),0.,z+2.44,1.62+.12*math.sin(i*2+q),cols[(i+q)%4],f'silk{q}{i}')
    put(rk,f'HB_SilkRack_{q+1}',CP)
with_('S2')
for n,k in((46.9,'SilkBolts_A'),(44.6,'SilkBolts_B'),(42.2,'SilkBolts_A')):place('WorkTable',-18.0,n,None,h_,tag='silk');place(k,-18.0,n+.35,z+.80,h_);place('SilkBolts_B' if k[-1]=='A' else 'SilkBolts_A',-18.0,n-.42,z+.80,h_,.8)
sk=MB('skeins');sk.beam((-23.1,47.9,z+2.35),(-17.3,47.9,z+2.35),.06,.06)
for x in(-23.1,-20.2,-17.35):sk.beam((x,47.9,z),(x,47.9,z+2.42),.09,.09)
for i in range(9):
    x=-22.6+.55*i
    for k in range(4):a=.09+.012*k;sk.tube([(x+.02*k-.03,47.9+a*math.sin(t),z+2.36-.36+(.42+.01*k)*math.cos(t))for t in np.linspace(0,2*pi,15)],.018,'Weave',5,cols[(i*3+1)%4],False)
put(sk,'HB_SilkSkeins',CP);place('Basket_Wool',-21.9,48.6);place('Basket_Wool',-21.2,48.7,None,1);place('Stool',-19.1,45.7);place('Stool',-19.2,43.2);
with_(None);fr('silk','S1',('Bench',3.6,.42,0),('HerbPot',-5.3,.34),('HerbPot',5.35,.36,2,1.1));place('Pannier',-28.6,41.35,None,.2,tag='silk');place('Basket_Wool',-29.6,41.45,None,.7,tag='silk')
# ---- vines and joint weeds
def vine(path,clusters,tag):
    vn.tube(path,np.linspace(.055,.022,len(path)),'TimberAged',7,.7)
    for i,(c,s,n) in enumerate(clusters):props.foliage(vn,c,s,n,.125,f'{tag}{i}',(.78,.92,.56))
vn=MB('vineW1');with_('W1')
vine([(-73.85,16.55,1.75),(-73.7,16.5,2.8),(-73.55,16.45,3.9),(-73.2,16.3,4.72),(-72.4,16.1,4.90),(-71.4,16.0,4.95),(-70.2,16.1,4.98)],[((-73.4,16.2,4.55),(.55,.45,.35),230),((-72.6,15.7,4.68),(.7,.45,.25),260),((-71.5,15.8,4.78),(.7,.4,.18),200),((-70.4,16.0,4.86),(.6,.35,.15),130),((-73.6,16.2,3.7),(.25,.25,.5),90)],'cooper')
put(vn,'HB_Vine_W1',CP);with_(None)
vn=MB('vineW4');with_('W4')
vine([(-72.75,49.75,4.3),(-72.65,49.5,5.6),(-72.55,49.,6.9),(-72.0,48.6,7.35),(-70.6,48.6,7.42),(-69.0,48.8,7.45)],[((-72.4,48.8,7.05),(.5,.6,.3),220),((-71.3,48.6,7.25),(.8,.5,.16),240),((-69.8,48.6,7.3),(.8,.5,.15),220),((-68.6,48.5,7.1),(.35,.4,.35),130)],'court')
put(vn,'HB_Vine_W4',CP);with_(None)
vn=MB('vineM3');with_('M3')
vine([(-58.35,43.9,4.3),(-58.3,43.75,5.2),(-58.2,43.6,6.2),(-57.8,43.0,6.68),(-57.0,42.2,6.78),(-56.4,41.0,6.86)],[((-57.9,43.3,6.55),(.4,.5,.28),170),((-57.2,42.4,6.75),(.6,.7,.16),210),((-56.8,41.0,6.82),(.5,.7,.14),170),((-58.25,43.7,5.6),(.2,.2,.5),80)],'twine')
put(vn,'HB_Vine_M3',CP);with_(None)
print('dressing',round(time.time()-t0,1))
