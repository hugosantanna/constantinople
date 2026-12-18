"""Working section of the Regia. Main street axis in street.py.
Colonnades stand one pavement back from the gutter. +Y faces the road in
each run, and +X is the right side as seen from inside a shop. Interpretive.
"""
from arcades import *
from street import market_blocks,streetFrame,view

WALK=6.066
# Faces of the new and old tenements. A shared edge takes the mean of
# two adjacent sites. Breaks at lanes end with a full abutment.
def shop_runs():
    for s in (-1,1):
        for west in [False,True]:
            rows=[]
            for x,y,turn,w,d,i,kind in market_blocks():
                if (x<-54)==west and s*y>0:
                    rows.append((-x*s,w,abs(y),i))
            if not west:rows.append((16.692*s,11.082,9.524,0))
            rows.sort()
            yield s,west,rows
def piers(rows):
    starts=[x-w*.5 for x,w,y,i in rows]
    ends=[x+w*.5 for x,w,y,i in rows]
    joints=[starts[0]+.369]+[.5*(a+b) for a,b in zip(ends[:-1],starts[1:])]+[ends[-1]-.369]
    marks=[]
    for j,(x,w,d,i) in enumerate(rows):
        L=joints[j];R=joints[j+1]
        mid=x+(-.943 if i else .079)
        if i:
            # The left light is for the merchant. The right light admits
            # the walking path and the family door beyond.
            for door,half in [(x+.337,.824),(x+w*.5-1.38,.631)]:
                assert min(abs(t-door) for t in (L,mid,R))>half+.373,(i,L,mid,R,door)
        marks.extend([L,mid])
    return marks+[joints[-1]]
def corbel(f,x,z,tone):
    # Thin fillets under the projecting lip, stone bearing and plank seats.
    f.box('Limestone',x,.373,z,.217,.441,.203,.018,c=tone,chip=.784)
    f.box('MarbleCut',x,.434,z+.13,.247,.461,.112,.011,c=tone,chip=.8)
    f.rod('Bedrock',(x-.104,.578,z+.039),(x+.104,.578,z+.039),.076,c=tone,n=10)
def coping(f,x,w,z,face,light,patch):
    r=f.rng
    for q in (-1,1):
        a=f.sub(x,.391*q,0,0 if q==1 else 180)
        a.box('Limestone',0,.043,z,w-.014,.219,.126,.013,c=light,chip=1.443,offset=True)
        a.box('MarbleCut',0,.067,z+.118,w-.011,.276,.052,.007,c=light)
        a.box('MarbleCut',0,.063,z+.162,w-.016,.241,.118,.006,c=light*.961,offset=True)
        if not face and q<0:continue
        n=round(w/(.549 if q>0 else .807))
        for j in range(n):
            if patch and j==1:continue
            xx=w*((j+.5)/n-.5)
            corbel(a,xx,z+.14,r.uniform(.773,.941))
        a.box('Bedrock' if patch else 'Proconnesian',0,.07,z+.358,w-.011,.583,.143,.017,c=light,chip=1.36,offset=True)
        a.box('MarbleCut',0,.147,z+.482,w-.019,.492,.053,.008,c=light)
        a.box('Lead',0,.349,z+.527,w+.001,.156,.029,.005,c=.687)
def trabeated(f,x,w,h,j,tone):
    # A two-piece epistyle with different beds on the front and the return.
    # Stone on each face, substantial timber behind the repair.
    patched=w>6.145 or j==3
    for s in (-1,1):
        m='Wood' if patched and s<0 else 'Proconnesian' if j%3 else 'Limestone'
        f.box(m,x,s*.22,h-.014,w-.009,.431,.416,.014,c=tone,chip=1.,grain=1 if m=='Wood' else 0,offset=True)
        f.box('Bedrock' if patched else 'MarbleCut',x,s*.433,h+.233,w-.012,.087,.174,.011,c=tone,offset=True)
    f.box('PaleBrick' if patched else 'Bedrock',x,0,h+.373,w-.019,.929,.366,.013,c=tone*.859,offset=True)
    coping(f,x,w,h+.263,False,tone,patched)
def bowed(f,x,w,h,j,tone):
    r=w*.5-.238
    spring=h+.093
    rise=min(1.372,.71*r)
    z=h+1.704
    patch=j in (1,4)
    f.spandrel('PaleBrick' if patch else 'OldBrick',x,0,spring,r,.723,z+.43,24,c=.899,rise=rise)
    for s in (-1,1):
        f.box('PaleBrick' if patch else 'OldBrick',x+s*(w*.5-.12),0,h-.014,.241,.725,z+.448-h,c=tone)
        q=f.sub(x,s*.366,0.,180 if s==-1 else 0)
        q.arch('Mortar',0,.012,spring,r-.026,.107,.338,.793,26,rise=rise-.026)
        n=2*round(pi*.5*(rise+r)/.266)+1
        q.voussoirs('ArchBrick' if not patch else 'RedBrick',0,.058,spring,r,.127,.303,n,
                     'Limestone' if j%3==2 else None,8,c=.966,rise=rise,gap=.017)
        q.arch('Bedrock',0,.006,spring,r+.279,.142,.061,c=.846,n=24,rise=rise+.279)
        if (j%3)==1:q.box('Limestone',0,.063,spring+rise+.068,.236,.169,.259,.014,c=.826)
    # Occasional tie across the springing.
    if not patch:
        f.rod('Iron',(x-w*.5+.104,.018,h-.091),(x+w*.5-.104,.018,h-.091),.031,c=.681,n=7)
    coping(f,x,w,z-.013,False,tone,patch)
def drain(f,x,z):
    # Folded lead tray, open at top and at the projecting end.
    u=f.sub(x,.662,z)
    u.box('Lead',0,.263,-.041,.239,.72,.034,.004,c=.663)
    for side in (-1,1):u.box('Lead',side*.11,.263,-.038,.026,.721,.121,.005,c=.734)
    u.box('Lead',0,.587,-.069,.272,.071,.037,.004,c=.727)
    u.box('Lead',0,.627,-.091,.267,.023,.081,.004,c=.713)
def portico(f,g,marks,depth,arched=False):
    # Foot at Z=0, line of column centres at Y=0.
    R=.291 if arched else .331
    H=4.103 if arched else 5.473
    a=marks[0];b=marks[-1];span=b-a
    seed=round((a+191.973)*1000.)
    r=random.Random(seed)
    if arched:
        column('ExchangeVeins',R,H,'Pavonazzetto',k=8)
        column('ExchangePale',R,H,'Proconnesian',k=9)
    start=H+(2.271 if arched else .843)
    for j,x in enumerate(marks):
        stone=r.random()
        if arched:key='ExchangeVeins' if stone<.31 else 'ExchangePale'
        else:key='CivicGreen' if stone<.212 else 'CivicPale'
        f.instance(key,x,0,0,90*r.randrange(4))
        supports(g,x,0.,0.,R,H)
        if arched:
            f.box('Bedrock',x,0.,H-.011,.982,.971,.143,.022,c=.907,chip=.931)
        f.box('Cedar',x,-depth*.5,start-.432,.28,depth+.15,.353,.015,c=.649,grain=2)
        if j==0:continue
        w=x-marks[j-1]
        mid=x-.5*w
        (bowed if arched else trabeated)(f,mid,w,H,j,r.uniform(.793,.934))
        if j%3==1:drain(f,x-.266,start-.047)
        f.mesh.flush()
    # A small fall towards the street, opening on the stone gutter.
    # Each large compartment belongs to one repaired bay.
    eave=.761
    width=span+.96
    D=depth+eave
    fall=.087*D
    x=.5*(a+b)
    y=.5*(eave-depth)
    tiled_slope(f,'Lead',x,y,width,D,start,fall,.163)
    f.box('Cedar',x,-depth+.158,start+fall-.449,width-.061,.297,.321,.023,grain=1,c=.637)
    f.box('Lead',x,eave,start-.136,width,.089,.161,.011,c=.747)
    n=round(width/.728)
    for k in range(n+1):
        t=x+width*(k/n-.5)
        f.rod('Lead',(t,eave,start+.012),(t,-depth,start+fall+.012),.022,c=.743,n=7)
        if k<n:f.beam('Wood',(t,eave-.273,start-.272),(t,-depth+.064,start+fall-.245),.133,.197,c=.742)
    for k in range(2):
        v=.25+.309*k
        f.rod('Lead',(x-.5*width,eave-v*D,start+v*fall+.009),(x+.5*width,eave-v*D,start+v*fall+.009),.017,c=.741,n=7)
    for side in (-1,1):
        t=x+side*(width*.5-.062)
        f.beam('Wood',(t,eave-.041,start-.177),(t,-depth,start+fall-.177),.143,.27,c=.736)
    # Side of a lead trough against the roof. Interrupt the outer fold
    # at each outlet, and attach the lips above to this bed.
    outlets=[x-.266 for j,x in enumerate(marks) if j and j%3==1]
    for l,t in zip([a-.479]+[u+.116 for u in outlets],[u-.116 for u in outlets]+[b+.479]):
        f.box('Lead',.5*(t+l),eave+.037,start-.061,t-l,.047,.154,.005,c=.704)
    f.mesh.flush()
def avenue():
    portico_views()
    for s,west,rows in shop_runs():
        name='Exchange'+('S' if s>0 else 'N')+('West' if west else 'East')
        art=streetFrame(Piece(name))
        proxy=streetFrame(Piece(name+'_Body','Proxy'))
        angle=0 if s<0 else 180
        marks=piers(rows)
        print('portico',name,[round(-s*v,2) for v in marks])
        g=proxy.sub(0,s*WALK,.012,angle)
        f=art.sub(0,s*WALK,.012,angle)
        portico(f,g,marks,3.581,arched=west)
        art.mesh.save();proxy.mesh.save()


def pier(q,c,x,z,h,w,i,scale,spolia='Proconnesian'):
    # The pier projects from the return. Alternating recycled drums or
    # ashlar courses, a worn plinth and a wide stone impost.
    a=q.sub(x,-.197,z)
    mat=('Bedrock','Limestone','MarbleCut')[i%3]
    a.box('Bedrock',0,0,-.161,w+.088,.724,.428,.021,c=.761,chip=1.27,offset=True)
    a.box(mat,0,0,.232,w+.149,.743,.11,.013,c=.832)
    c.box('Collision',x,-.184,-.031,w+.026,.645,h+.184)
    if scale:
        n=max(3,round((h-.493)/.342))
        for j in range(n):
            a.box('Limestone' if j==1 and i%3==1 else mat,0,0,.331+j*(h-.49)/n,w,.636,(h-.49)/n-.006,.013,c=q.rng.uniform(.704,.887),chip=1.194,offset=True)
    else:
        a.box(spolia if i%3 else 'Bedrock',0,0,.33,w,.629,h-.481,.026,c=.868,chip=.98,offset=True)
    a.box(mat,0,0,h-.185,w+.073,.738,.124,.013,c=.819,chip=.736)
    a.box('MarbleCut',0,0,h-.086,w+.183,.813,.113,.016,c=.826,chip=.899)
def front_body(q,c,m,L,R,idx):
    # Smaller openings in the dyestuff store and exchange. Some merchants
    # can open their entire frontage, with paired doors to the sill.
    left=L-.126;right=R+.129
    l=left+{4:1.34,6:1.582,7:.567,8:1.324,11:1.293}.get(idx,0.)
    t=right-{3:.73,5:.015,6:.353,7:.426,10:.817,12:.313}.get(idx,0.)
    for a,b in [(left,l),(t,right)]:
        if b-a>.03:
            q.box(m,(a+b)*.5,-.24,-.064,b-a+.014,.492,3.19,.011,c=.791,chip=.713)
            c.box('Collision',(a+b)*.5,-.241,-.063,b-a,.461,3.187)
            if b-a>1.2:
                q.box('Limestone',(a+b)*.5,-.164,-.093,b-a+.048,.487,.704,.011,c=.664,chip=.797)
                q.box('Bedrock',(a+b)*.5,-.131,.557,b-a+.097,.501,.112,.013,c=.733)
    pair=idx in (1,2,3,5,9,10,12)
    arch=idx in (1,3,4,5,6,7,9,10)
    h=({1:2.219,3:2.254,4:2.244,5:2.08,6:2.132,7:2.297,9:2.174,10:2.248}[idx] if arch else 2.731)
    points=[l]+([-.764 if idx not in (1,5,9) else -.836] if pair else [])+[t]
    for j,x in enumerate(points):
        edge=j==0 or j==len(points)-1
        b=.54 if edge else (.384 if idx%2 else .417)
        pier(q,c,x,0.,h,b,idx,edge and idx in (3,7,10,12))
        if not j:continue
        gap=x-points[j-1]
        mid=x-.5*gap
        rad=.5*gap-.16
        if arch:
            rise=min(.866 if pair else .797,rad*.775,3.028-h)
            q.spandrel('OldBrick' if idx%2 else 'PaleBrick',mid,-.219,h,rad,.572,3.19,21,.817,rise=rise)
            n=1+2*round((rise+rad)*pi*.25/.149)
            q.arch('Mortar',mid,.067,h,rad-.017,.142,.292,.788,23,rise=rise-.017)
            q.voussoirs('ArchBrick' if idx not in (1,6) else 'Limestone',mid,.142,h,rad,.127,.252,n,'Bedrock' if idx%3 else None,6,.939,rise,.016)
            q.arch('Bedrock' if idx in (1,6) else 'ArchBrick',mid,.092,h,rad+.263,.137,.059,.811,23,rise=rise+.263)
            for side in (-1,1):
                q.box(m,mid+side*(rad+.081),-.249,h,.174,.507,3.121-h,c=.814)
                q.box('Bedrock',mid+side*(rad+.074),-.176,h-.072,.289,.65,.152,.011,c=.779)
        else:
            mat='Proconnesian' if idx==11 else 'Cedar'
            q.box(mat,mid,-.203,h-.011,gap-.006,.702,.371,.022,c=.791,grain=1,offset=True)
            q.box('Bedrock' if idx==11 else 'Wood',mid,-.163,h+.289,gap-.01,.776,.137,.015,grain=1,c=.772)
            for s in (-1,1):
                u=mid+gap*.5*s
                if idx!=11:q.beam('Cedar',(u,-.08,h-.674),(u-s*.735,-.08,h+.039),.163,.194,c=.811)
    if idx in (1,4,5,6,9):
        # Low masonry parapet in front of the display bay.
        a=l+.131
        end=points[1] if pair else -.893
        w=end-a
        mid=.5*(a+end)
        q.box('PaleBrick',mid,-.173,.01,w,.391,.733,.014,c=.744)
        q.box('Bedrock',mid,-.13,.131,w+.026,.485,.127,.014,c=.711,chip=1.027)
        q.box('Proconnesian',mid,-.12,.719,w+.342,.57,.131,.016,c=.781,chip=.994)
        c.box('Collision',mid,-.144,.008,w,.478,.834)
    return points
def roof_level(i,k):
    # First room behind the portico and sometimes a second open to the sky.
    return [3.72,6.886,10.011][k]+(0 if k==0 else [.048,.147,-.037,.118,.053,.221][i%6])
def shop_roof(p,width,depth,front,h,colour,idx):
    from dwellings import roof
    party=[-1,1]
    if idx%3==1:party.remove(-1 if (idx-1)//3%2 else 1)
    if idx%3==0:party.remove(1 if (idx-1)//3%2 else -1)
    # Rear fitted to its own quarter-round cover in rooflines.
    row=dict(width=width,depth=depth+front,stage=False,kind='offset' if idx in (2,3,7,11) else 'gable',
             eaves=[.029 if side in party else .251 for side in [-1,1]]+[.486,.368],party=party)
    roof(row,p.sub(0,front,h),colour,random.Random(435912+idx*41))


def cook_lamps():
    if 'ShopLamp' in mesh_records:return
    for idx in range(2):
        f=Frame(Piece('ShopLamp' if idx==0 else 'LampDish',df=False))
        r=.117 if idx else .15
        f.lathe('Bronze',0,0,0.,[(0,.029),(.024,.053),(.068,r*.77),(.084,r),(.102,r+.012),(.119,r),(.106,r-.024),(.071,r-.061)],22)
        f.drum('Char',0.,0.,.082,r*.704,.019,18)
        f.ring('Gilt' if idx==0 else 'Iron',0,0,.101,r+.011,.0081,24)
        for j in range(3):
            a=tau*(j+.188)/3.
            f.rod('Bronze',(r*cos(a),r*sin(a),.096),(0.,0.,.419),.005,c=.867,n=6)
        f.drum('Char',0,0,.096,.011,.046,n=8)
        f.ring('Bronze',0,0,.409,.028,.006,16,5)
        f.mesh.save(False)
    f=Frame(Piece('EveningWick',df=False,cast=False))
    f.lathe('Flame',0,0,.133,[(0,.009),(.022,.021),(.043,.016),(.094,.002)],11)
    f.mesh.save(False)
def lamp_point(i,w,d):
    return [(-.639,-2.44,2.23),(.273,-2.914,2.302),(-w*.33,-d*.58,2.438),(1.303,-2.211,2.102),
            (-w*.351,-d*.461,2.123),(-2.848,-d*.381,2.235),(.701,-2.423,2.155),(1.397,-d*.474,2.241),
            (-.451,-2.124,2.274),(-1.678,-d*.358,2.217),(-w*.326,-d*.379,2.376),(.313,-d*.621,2.204)][i-1]
def lantern(floor,sub,i,w,d):
    cook_lamps()
    x,y,z=lamp_point(i,w,d)
    floor.instance('ShopLamp' if i%3 else 'LampDish',x,y,z,i*65,limit=52)
    floor.rod('Iron',(x,y,z+.416),(x,y,3.493),.008,n=6)
    floor.instance('EveningWick',x,y,z,limit=47,style='Wick')
    lamp(sub.pt(x,y,z+.377),'Vesper',67+7*(i%4),481,2395)


def portico_views():
    poses=[]
    for label,x,y,tilt,yaw,lens,night in [
        ('Milion',-19.728,-.567,8,177,79,False),
        ('Approach',-48.787,1.137,5,-11,84,False),
        ('Bays',-54.681,1.261,9,-147,77,False),
        ('Door',-35.831,-4.154,9,-105,79,False),
        ('Money',-45.779,7.314,2,61,79,False),
        ('Needle',-34.491,-7.251,7,-165,85,False),
        ('Inlay',-31.401,-5.161,54,-135,56,False),
        ('Tracery',-55.063,-2.29,41,-125,62,False),
        ('Along',-69.94,7.209,12,-14,86,False),
        ('Loom',-84.31,6.721,4,54,73,False),
        ('Bay',-76.741,-7.536,14,18,84,False),
        ('Street',-88.341,-3.589,6,-4,79,False),
        ('Shadow',-55.392,-.776,11,9,86,False),
        ('Late',-35.42,-7.081,2,-103,77,True),
        ('Last',-69.478,.512,4,3,86,True)]:
        poses.append(view(label,x,y,0.,tilt,yaw,4.741 if not poses or label=='Late' else 2.062,True,night)+[lens])
    inspection('Stoa',poses)
