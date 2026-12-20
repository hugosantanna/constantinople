"""The church's western doors. See Docs/FirstHillRelief.md for the evidence.
Hinges, swing and thresholds use the measured city transforms. Leaf relief
is visual only. The unchanged authoring proxies define the visitor's path.
"""
from collections import Counter
from math import cos, sin, tau, hypot

import stonework as sw
from mason import Frame
from metal_stock import PREFIX

SHEET=PREFIX+'Plate'
EDGE=PREFIX+'Fillet'
SILVER=PREFIX+'Niello'
ORDERS=PREFIX+'Orders'
LETTERS=PREFIX+'Inlay'


def band(f,start,end,width,y,course,*,repeat=.614,material=ORDERS,tone=1.):
    """A separate UV strip on the front of a raised casting, local +Y."""
    x,z=start
    u,v=end
    dx,dz=u-x,v-z
    length=hypot(dx,dz)
    px,pz=-dz*width/(2*length),dx*width/(2*length)
    count=max(1,round(length/repeat))
    uv=[(0.,(course+.98)/4),(0.,(course+.02)/4),
        (count,(course+.02)/4),(count,(course+.98)/4)]
    f.face(material,[(x-px,y,z-pz),(x+px,y,z+pz),
                   (u+px,y,v+pz),(u-px,y,v-pz)],c=tone,uv=uv)


def case(f,half,bottom,top,*,order=None,width=.052,projection=.042):
    """Moulded surround. Butt the cast edges under square corner covers."""
    for side in (-1,1):
        f.box(EDGE,side*half,projection-.018,bottom-width/2,
              width,.036,top-bottom+width,.004)
        f.box(EDGE,0,projection-.018,(bottom if side<0 else top)-width/2,
              2*half-width,.036,width,.004)
    if order is None:return
    w=width-.008
    for side in (-1,1):
        x=side*half
        band(f,(x,bottom+width*.46),(x,top-width*.46),w,projection+.001,order)
        z=bottom if side==-1 else top
        band(f,(-half+width*.46,z),(half-width*.46,z),w,projection+.001,order)
        for high in (bottom,top):
            f.box(EDGE,x,projection-.003,high-width*.52,width*1.04,.015,width*1.04,.003)
            f.rod(EDGE,(x,projection+.003,high),(x,projection+.018,high),
                  width*.356,n=12,end=.62)


def escutcheon(f,x,z,outer,y=.041,metal=EDGE,*,beads=0):
    q=f.sub(x,y,z)
    # Turned, stepped and hollowed rings. Each section casts its own shadow.
    for m,r,t,h in ((SHEET,1.,0.,.018),(metal,.958,.014,.032),
                    (SHEET,.836,.029,.037),(metal,.681,.032,.049),
                    (SHEET,.615,.046,.051),(metal,.47,.048,.067)):
        q.rod(m,(0,t,0),(0,h,0),outer*r,n=32,end=.975)
    q.rod(metal,(0,.062,0),(0,.099,0),outer*.35,n=32,end=.52)
    if beads:
        for j in range(beads):
            a=tau*j/beads
            x,z=.899*outer*cos(a),.899*outer*sin(a)
            q.rod(SHEET,(x,.026,z),(x,.037,z),.043*outer,n=8,end=.74)


def pull(f,x,z,metal):
    f.rod(EDGE,(x,.029,z),(x,.114,z),.076,n=24,end=.79)
    f.rod(metal,(x,.109,z),(x,.161,z),.039,n=18)
    f.rod(EDGE,(x,.148,z),(x,.17,z),.05,n=18,end=.55)
    # A substantial circular pull with a slightly thicker hand grip.
    for j in range(32):
        def at(k):
            a=tau*k/32
            return x+.093*cos(a),.149-.011*cos(2*a),z-.108+.109*sin(a)
        f.rod(metal,at(j),at(j+1),.0158-.002*sin(tau*j/32),n=9)


def cross(f,low,high,half,*,chalice=False,rivers=False):
    c=low+.651*(high-low)
    arm=min(half*.78,.254*(high-low))
    base=low+.05*(high-low)
    cap=high-.044*(high-low)
    # Applied bronze arms. In 1150 the lateral arms have not been stripped.
    for s in (-1,1):
        end=cap if s==1 else base
        for mat,scale,y in ((EDGE,1.,.042),(SHEET,.54,.056)):
            a,b=.082*arm*scale,.21*arm*scale
            f.profile(mat,[(-a,c),(a,c),(b,end),(-b,end)],y,.022)
            f.profile(mat,[(0,c-a),(s*arm,c-b),(s*arm,c+b),(0,c+a)],y,.022)
        for t in (-1,1):
            f.rod(EDGE,(t*arm*.156,.05,end),(t*arm*.156,.071,end),.033*arm,n=10)
    f.rod(EDGE,(0,.054,c),(0,.092,c),.157*arm,n=18,end=.74)
    if chalice:
        z=base
        f.profile(EDGE,[(-.16,z+.116),(-.147,z+.07),(-.087,z+.012),
                        (-.029,z-.015),(-.024,z-.073),(-.124,z-.109),
                        (.124,z-.109),(.024,z-.073),(.029,z-.015),
                        (.087,z+.012),(.147,z+.07),(.16,z+.116)],.062,.029)
        for s in (-1,1):
            for i in range(5):
                e=s*half*(.354+.119*i)
                f.profile(EDGE,[(s*.04,z+.092),(e*.85,z+.251),
                                (e,z+.529-.067*i),(e*.63,z+.267)],.046,.019)
    if rivers:
        # The four streams below the cross on the central narthex entrance.
        f.profile(EDGE,[(-.184,base-.033),(-.072,base+.059),(.054,base+.049),
                        (.187,base-.036)],.069,.032)
        for j in (-2,-1,1,2):
            def at(v):
                return (j*.031+j*v*.143,.056,base-.027-.14*v+.016*sin(12*v))
            for k in range(12):f.rod(SILVER,at(k/12),at((k+1)/12),.009,n=7)


def panelled(f,w,h,style):
    # Fig. 68 has two distinct leaves in a single drawing. The proportions
    # of its three fields differ on either side of the centre line.
    tall=style=='Imperial'
    central=style=='Screen'
    vine=style=='Chalice'
    if tall:
        fields=(.051,.244,.756,.949)
    elif style=='End':
        fields=(.048,.381,.599,.952)
    else:
        fields=(.054,.514,.946)
    rim=w*.4
    for j,(lo,hi) in enumerate(zip(fields,fields[1:])):
        low=lo*h+.021
        high=hi*h-.021
        f.box(SHEET,0,.014,low,2*rim,.031,high-low,.01,c=.92,offset=True)
        case(f,rim,low,high,order=2 if central else 3 if vine else None,
             width=w*(.073 if central or vine else .037),projection=.064)
        inset=min(w*.072,.102)
        case(f,rim-inset,low+inset,high-inset,width=.021,projection=.046)
        if (tall and j!=1) or (style=='End' and j==1):
            escutcheon(f,0,(low+high)*.5,min((high-low)*.346,rim*.627),.033,beads=24)
            continue
        start=low+inset+.032
        end=high-inset-.031
        span=rim-inset
        if central:
            a=span*.84
            z=end-a-.046
            for s in (-1,1):
                f.box(EDGE,a*s,.046,start,.042,.042,z-start,.006)
                for base in (start,z-.046):
                    f.box(EDGE,a*s,.049,base,.101,.058,.048,.008)
            if j:
                f.arch(EDGE,0,.044,z,a-.019,.044,.038,n=28)
            else:
                for s in (-1,1):f.beam(EDGE,(s*a,.045,z),(0,.045,z+a),.039,.045)
            end-=.184
            if not j:start+=.183
        cross(f,start+(.094 if vine and j else 0.),end,span,
              chalice=vine and j==1,rivers=central and j==0)


def beautiful(f,w,h,leaf,outer):
    """The outer south threshold only. The inscription faces arrivals."""
    half=w*.398
    case(f,half+.038,.127,h-.127,order=0,width=.084,projection=.073)
    # Separate upper and lower panels, separated by transverse cast orders.
    # UV v increases down the drawing. The silver must never read in reverse.
    for j,(a,b) in enumerate(((.098,.454),(.531,.887))):
        low,high=a*h,b*h
        f.box(SHEET,0,.016,low,2*half,.032,high-low,.007,c=.89,offset=True)
        case(f,half-.066,low,high,order=1,width=.118,projection=.079)
        r=half-.15
        case(f,r,low+.087,high-.087,width=.031,projection=.063)
        if outer:
            top=high-.098
            bottom=low+.098
            # A single cast plate takes two signs at the same metric scale.
            u=.25+.5*leaf
            du=.25*(r-.009)/(top-bottom)*2.
            v=(1-j)*.5
            x=r-.009
            f.face(LETTERS,[(-x,.034,bottom),(-x,.034,top),(x,.034,top),(x,.034,bottom)],
                   uv=[(u-du,v+.5),(u-du,v),(u+du,v),(u+du,v+.5)])
        else:
            # Avoid duplicating the text on the unrecorded reverse.
            escutcheon(f,0,(low+high)/2,r*.59,.036,beads=22)
    for z,d in ((.493*h,.168),(.931*h,.178)):
        f.box(EDGE,0,.033,z-d/2,half*2-.066,.048,d,.009)
        band(f,(-half+.043,z),(half-.043,z),d-.012,.059,1)
    # A low impact strip, below reach of the large panel.
    f.box(SHEET,0,.033,.181,2*half-.073,.036,.196,.012,offset=True)
    band(f,(-half+.051,.266),(half-.051,.266),.135,.053,2)


def make_leaf(key,width,height,style,wing=-1):
    if key in sw.mesh_records:return
    p=Frame(sw.Piece(key))
    ornate=style=='Beautiful'
    core='Cedar' if ornate else 'OldDoor'
    p.box(core,width/2,0,0,width,.153,height,.021,c=.83,grain=3)
    for s in (-1,1):
        f=p.sub(width/2,.078*s,0,180 if s<0 else 0)
        f.box(SHEET,0,-.006,.008,width-.021,.044,height-.016,.009,offset=True)
        for t in (-1,1):
            # Long stiles and hammered rosette nails, not baked highlights.
            x=t*(width*.5-.074)
            f.box(EDGE,x,.018,.033,.117,.041,height-.067,.01,c=.839)
            f.box(SHEET,x,.032,.049,.093,.025,height-.099,.008,c=.879)
            count=max(9,round(height/(.202 if ornate else .292)))
            for i in range(count):
                z=(i+.5)*height/count
                f.rod(EDGE,(x,.038,z),(x,.071,z),.042,n=17,end=.932)
                if ornate:
                    for k in range(6):
                        a=tau*k/6
                        b=x+.025*cos(a)
                        c=z+.025*sin(a)
                        f.rod(EDGE,(b,.068,c),(b,.078,c),.011,n=7,end=.49)
                f.rod(SHEET,(x,.066,z),(x,.085,z),.023,n=12,end=.56)
        if ornate:
            beautiful(f,width,height,wing,s==2*wing-1)
        else:
            panelled(f,width,height,style)
        # Keep the pull on the free edge. The two right/left views of
        # a swung door have opposite hands even on one and the same leaf.
        pull(f,s*(width/2-(.161 if ornate else .19)),1.335,EDGE)
    p.mesh.save(False)


def pattern(row):
    name,x,y=row[:3]
    if name in ('MetalworkCentral','MetalworkCentral_Join1','MetalworkSouthSanctuary',
                'MetalworkRoyalSide','MetalworkWestB'):
        return 'Imperial',-1
    if name=='MetalworkCentreScreen':return 'Screen',-1
    if name=='MetalworkWestC':return 'End',-1
    if name=='MetalworkPanelledScreen':return ('End' if abs(y)>21. else 'Chalice'),-1
    # Check the actual hinge, not the old shared model label. The outer
    # pair gives access to the vestibule. The inner pair under the donors
    # opens into the narthex, about four metres further north.
    if name=='MetalworkBeautifulDoor':return 'End',-1
    if name=='MetalworkImperialPassage' and y>35.:
        return 'Beautiful',int(x>-43.27)
    return None


def doors(world):
    table=world['meshes']
    changes=[]
    counts=Counter()
    for i,row in enumerate(world['actors']):
        recipe=pattern(row)
        if recipe is None:continue
        style,wing=recipe
        old=row[0]
        r=table[old]
        assert not r['collision'] and not r['proxy']
        (x,_,z),(w,_,h)=r['bbox']
        assert x==z==0. and row[5:8]==[1.,1.,1.]
        w,h=round(w,5),round(h,5)
        key='FH_West'+style+str(round(w*10000))+('LR'[wing] if wing>=0 else '')
        make_leaf(key,w,h,style,wing)
        assert abs(sw.mesh_records[key]['bbox'][1][2]-h)<.0001
        changes.append([i,old,key])
        counts[style]+=1
        row[0]=key
        table[key]=sw.mesh_records[key]
    unused={old for _,old,_ in changes}-{r[0] for r in world['actors']}
    for old in unused:del table[old]
    assert counts=={'Beautiful':2,'Screen':2,'Chalice':4,'Imperial':14,'End':12},counts
    return changes,dict(counts)
