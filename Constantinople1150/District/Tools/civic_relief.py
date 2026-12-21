"""Additional visible metalwork on existing First Hill structures.

Every fitting is registered against its own host. Absolute transforms
and all collision (including already-open leaves) are kept in the source.
"""
from math import sin,cos,tau,sqrt

from mason import Frame
import stonework as sw
from metal_stock import PREFIX
from western_doors import band
from justinian_rider import CAST


def medallion(f,x,y,z,r,metal):
    # Relief on a disk, looking toward +Y in the host's local frame.
    f.rod(metal,(x,y+.019,z),(x,y,z),r,n=32,end=.984)
    def point(j):
        a=tau*j/32
        return x+.982*r*cos(a),y-.0008,z+.982*r*sin(a)
    for j in range(32):
        pts=[(x,y-.0008,z),point(j),point(j+1)]
        f.face(PREFIX+'Rosette',pts,uv=[(.5+(i-x)/r*.5,.5-(h-z)/r*.5) for i,_,h in pts])


def waterworks(f):
    """On both sides of the streamed connection, using the same local frame."""
    bronze=PREFIX+'Salt'
    rear=f.sub(a=180)
    def ribbon(z,y,width,length,j,r):
        band(rear,(-length*.5,z),(length*.5,z),width,y,j,
             repeat=r,material=PREFIX+'Water',tone=.938)
    ribbon(1.9285,.087,.102,2.143,0,.722)
    for z in (.298,1.505):
        ribbon(z+.0685,.0185,.112,1.943,1,.526)
    for s in (-1,1):
        # Radiating petals on the backplates. The existing iron rings
        # stand proud of them, preserving the large silhouette at a distance.
        medallion(f,s*.161,-.035,1.186,.132,bronze)
        for edge in (-1,1):
            f.rod(bronze,(s*.161+edge*.101,-.036,1.186),
                  (s*.161+edge*.101,-.049,1.186),.012,n=12,end=.73)
        x=s*.807
        f.box(bronze,x,.011,.421,.057,.037,1.115,.006)
        for z in (.476,1.046,1.449):
            f.rod(bronze,(x,0.,z),(x,-.032,z),.026,n=12,end=.53)


def crypt(p):
    for s in (-1,1):
        f=p.sub(s*2.039,-.504,a=-6*s)
        # Raised cypress register confined to the gap between the original
        # iron straps. The central grave inlay and carved rosette stay clear.
        x=s*.98
        f.box('FH_Cypress',x,-.064,.285,1.521,.038,.491,.009,
              grain=3,offset=(.5-x/1.521,.776/.491))
        for z in (.289,.764):
            f.box(PREFIX+'Salt',x,-.077,z,1.525,.022,.014,.004)
        for z in (.145,.813,1.697,2.008):
            g=f.sub(x,0,0,180)
            band(g,(-.957,z+.052),(.957,z+.052),.084,.106,3,
                 repeat=.54,material=PREFIX+'Water',tone=.69)
        for off in (.345,1.469):
            # Two fields of dark incised lines on the surviving diamonds.
            k=s*off
            f.face(PREFIX+'Rosette',[(k-.111,-.091,1.471),(k,-.091,1.382),
                   (k+.111,-.091,1.471),(k,-.091,1.559)],
                   uv=[(.14,.5),(.5,.86),(.86,.5),(.5,.14)])
        for u in (-1,1):
            medallion(f,x+.716*u,-.107,.529,.046,PREFIX+'Gunmetal')


def palace(p,w,h,key):
    # Original grid of applied lozenges, see civic_fittings.leaf. The
    # projecting boss remains real bronze. Only its field receives the die.
    count=3 if w>2.84 else 2
    dx=(w-.327)/count
    nz=max(4,int(h/dx+.5))
    dz=(h-.183)/nz
    for side in (-1,1):
        b=p.sub(w*.5,side*.069,0.,180 if side<0 else 0.)
        for i in range(count):
            for j in range(nz):
                x=(i+.5-.5*count)*dx
                z=.093+(j+.5)*dz
                a,c=dx*.344,dz*.348
                # The same mould was turned on successive rows. Real rails
                # and central bosses cast over these inset plaques.
                f=b.sub(x,.008,z)
                uv=[(.0,.5),(.5,.0),(1.,.5),(.5,1.)]
                k=(i+j)%4 if key=='Chalke' else 0
                f.face(PREFIX+key,[(-a,.053,0),(0,.053,c),(a,.053,0),(0,.053,-c)],
                       uv=uv[k:]+uv[:k],c=.793+.075*((j+i)%3))
        x=side*(w*.5-.314)
        band(b,(x,1.121),(x,1.655),.176,.1175,2 if key=='Peacock' else 3,
             repeat=.534,material=PREFIX+'Water',tone=.91)
        for z in (1.134,1.607):
            for s in (-1,1):
                b.rod(PREFIX+'Fillet',(x+.111*s,.096,z),(x+.111*s,.131,z),
                      .016,n=10,end=.71)
    return count*nz*2


def garland(p,rise,radius,wide):
    """A curved bronze casting following the shaft, with a raised lip.

    A span of thirty degrees between adjacent ribs. Subsequent sections
    use the historic model's alternating half-pitch. Each has a real swept
    lower edge as well as the relief of the two rows of leaves.
    """
    def at(u,v,depth):
        angle=(u-.5)*tau/12.
        r=radius+depth
        h=rise-.309*(1.-(2*u-1.)**2)+(v-.5)*wide
        return r*cos(angle),r*sin(angle),h
    # Looking toward -X, +Y is to the left. A forward strip winds
    # counterclockwise around the axis and has its front outward.
    for i in range(16):
        a,b=i/16.,(i+1)/16.
        p.face(PREFIX+'Laurel',[at(a,0,.034),at(b,0,.034),at(b,1,.034),at(a,1,.034)],
               uv=[(a,.249),(b,.249),(b,.001),(a,.001)])
        for k in (0,1):
            pts=[at(a,k,-.025),at(b,k,-.025),at(b,k,.034),at(a,k,.034)]
            p.face(PREFIX+'Fillet',pts if k==0 else pts[::-1])
    z=rise-.294
    p.rod(PREFIX+'Fillet',(radius+.02,0,z),(radius+.068,0,z),.047,n=12,end=.66)


def monument(p):
    # Seven stone steps, horse and rider, marble plinth and the original
    # bronze bands stay intact. The locations of these garlands are proposals.
    for k in range(4):
        f=p.sub(a=k*90)
        # The wreath lies over the wide, plain rim around the central cross.
        for j in range(80):
            def wreath(a,r):
                phi=a*tau/80
                return r*cos(phi),3.682,3.943+r*sin(phi)
            a,b=j/8.,(j+1)/8.
            f.face(PREFIX+'Laurel',[wreath(j,.813),wreath(j+1,.813),
                   wreath(j+1,.906),wreath(j,.906)],
                   uv=[(a,.249),(b,.249),(b,0.),(a,0.)])
        for s in (-1,1):
            for j in range(3):
                x=s*(1.24+.377*j)
                band(f,(x,3.184),(x,4.662),.152,3.599,0,repeat=.74,material=PREFIX+'Laurel')
    for i in range(12):
        # Interpolate on the existing taper. A span covers two of the
        # shaft facets. Even at the joins the surface clears the shaft.
        h=8.03+i*2.061+1.752
        r=1.679-.182*(h-8.01)/25.4
        for j in range(12):
            garland(p.sub(a=30*j+15+(i%2)*15),h,r,.222)
    return 12*12


def fittings(world):
    placements=[]
    count={}
    for host,label in [('GroveCryptEntryCarving','Crypt'),('CourtLeafChalke','Chalke'),
                       ('CourtLeafGardenHall','Peacock'),(CAST,'Augustaion')]:
        key='FH_Fitting'+label
        source=world['meshes'][host]
        target=[a for a in world['actors'] if a[0]==host]
        assert len(target)==(2 if host.startswith('CourtLeaf') else 1)
        p=Frame(sw.Piece(key,df=False))
        if label=='Crypt':
            assert target[0][1:4]==[224.,-123.,-12.42]
            crypt(p)
            count['cryptLeaves']=2
        elif label=='Augustaion':
            count['garlands']=monument(p.sub(-56.75,104.72,-.304))
        else:
            w,_,h=source['bbox'][1]
            count[label]=len(target)*palace(p,round(w,5),round(h,5),label)
        p.mesh.save(False)
        for _,*transform in target:
            sw.place(key,transform[:3],transform[3],transform[4:7],transform[7])
            placements.append([host,key])
    sw.emit(sw.DATA.parent/'CivicFittings.json',placements)
    return count


def finishes(world):
    # Model-specific assignments keep the palace's older fabric and bronze
    # study available everywhere else. No whole-project material mutation.
    changes={
        'Augustaion':{'Proconnesian':'FH_Tread'},
        CAST:{'Proconnesian':'FH_Tread','Bronze':PREFIX+'Plate','Gilt':PREFIX+'Vermeil'},
        'GroveCryptEntryCarving':{'GroveWrack':'FH_GraveWood','GroveTarnish':PREFIX+'Gunmetal',
                                  'GroveVerdigris':PREFIX+'Salt'},
        'CourtLeafChalke':{'BronzeEdge':PREFIX+'Fillet','Gilt':PREFIX+'Vermeil'},
        'CourtLeafGardenHall':{'BronzeEdge':PREFIX+'Niello','Gilt':PREFIX+'Vermeil'},
    }
    overrides=world['surfaceOverrides']
    for name,slots in changes.items():
        for src,target in slots.items():
            assert src in world['meshes'][name]['materials'] and target in world['materials']
            assert src not in overrides.setdefault(name,{})
            overrides[name][src]=target
    return sum(map(len,changes.values()))
