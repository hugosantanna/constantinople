"""Audience furnishings. Imagined stationary version of objects described
by Liudprand in the tenth century. No assertion of survival into 1150.
The assembly can be lifted out of the model independently of the hall.
"""
from precinct import rosette
from mason import *
from courtcloth import hanging

def body(p,m,sections,n=16,c=1.):
    """Elliptical sections (x, y, z, horizontal radius, vertical radius).
    Profiles run from the rear toward the viewer. Allow the centreline
    to rise, and average adjacent surface tangents at each join.
    """
    rings=[[(x+a*cos(tau*j/n),y,z+b*sin(tau*j/n)) for j in range(n)]
           for x,y,z,a,b in sections]
    normals=[]
    for i,r in enumerate(rings):
        lo=rings[max(0,i-1)]
        hi=rings[min(len(rings)-1,i+1)]
        normals.append([unit(cross(minus(hi[j],lo[j]),minus(r[(j+1)%n],r[j-1]))) for j in range(n)])
    for i in range(1,len(rings)):
        for j in range(n):
            f=[(i-1,j-1),(i,j-1),(i,j),(i-1,j)]
            p.face(m,[rings[u][v] for u,v in f],c,normal=[normals[u][v] for u,v in f])
    p.face(m,rings[0],c)
    p.face(m,rings[-1][::-1],c)

def oval(p,m,x,y,z,rx,ry,rz,n=12,tilt=0.,c=1.):
    rings=[]
    for i in range(n//2+1):
        a=pi*i/(n//2)
        s=max(.009,sin(a))
        rings.append((x,y-ry*cos(a),z-tilt*cos(a),rx*s,rz*s))
    body(p,m,rings,n,c)

def curve(p,m,a,b,d,r,end=.24,count=7,n=7):
    """Pierced foliate and animal ornament in diminishing curved relief."""
    v=a
    size=r
    for j in range(1,count+1):
        t=j/count
        u=blend(blend(a,b,t),blend(b,d,t),t)
        w=r*mix(1.,end,t*t)
        p.rod(m,v,u,size,n=n,end=w/size)
        v=u
        size=w

def guardian(p,side):
    # Couchant lion looking out over extended paws. A fan of individually
    # recurved locks follows the paired swirls at the cheek and breast.
    gold='Gilt'
    soft='DullGold'
    dark='UmberBronze'
    p.box('Porphyry',0,.023,0,1.052,2.373,.097,.035)
    p.box('Giallo',0,.023,.072,1.034,2.349,.049,.016)
    p=p.sub(z=.115)
    body(p,gold,[(0,-.997,.414,.037,.058),(0,-.935,.42,.203,.234),
          (0,-.703,.417,.369,.357),(0,-.357,.39,.301,.293),(0,.081,.432,.335,.341),
          (0,.381,.515,.39,.446),(0,.608,.604,.297,.461),(0,.752,.557,.133,.238),
          (0,.774,.545,.018,.036)],24)
    oval(p,soft,0,.34,.898,.443,.359,.533,22,.083)
    for s in (-1,1):
        oval(p,gold,.256*s,-.642,.354,.207,.306,.337,16,.107)
        oval(p,gold,.312*s,-.408,.151,.104,.357,.136,14)
        oval(p,gold,.319*s,-.139,.082,.114,.188,.076)
        # Curve the upper forelegs forward into the wrist.
        body(p,gold,[(s*.31,.104,.388,.011,.051),(s*.307,.216,.342,.145,.283),
             (s*.303,.314,.271,.169,.243),(s*.29,.457,.158,.137,.147),
             (s*.286,.844,.126,.107,.098),(s*.288,.966,.108,.128,.087),
             (s*.288,1.036,.096,.078,.047)],16)
        for j in (-1,0,1):
            x=s*(.289+.093*j)
            oval(p,gold,x,1.024-.027*abs(j),.079,.062,.119,.074,10,-.017)
            p.rod('Bone',(x,1.082,.067),(x,1.168-.027*abs(j),.027),.027,n=7,end=.12)
        for j in range(3):
            curve(p,soft,(s*(.331+j*.038),-.79,.661-.061*j),
                  (s*(.509-j*.018),-.624,.551),(s*(.421-j*.031),-.43,.408-j*.056),.019)
    curve(p,gold,(0,-.88,.42),(.18*side,-1.254,.307),(.39*side,-1.086,.167),.05,.8)
    curve(p,gold,(.39*side,-1.087,.167),(.562*side,-.844,.014),(.46*side,-.417,.068),.042,.765)
    oval(p,soft,.451*side,-.315,.071,.064,.146,.057,10,-.024)
    # Strands begin under the jaw. Rotate the two outer ranks backwards.
    for j in range(21):
        t=j*tau/21
        a,b=sin(t),cos(t)
        for row in (0,1):
            v=(.264*a,.593-.164*row,1.089+.221*b)
            mid=(a*(.625+.052*row),.679-.244*row,1.066+.637*b)
            tip=(.427*a+.083*b,.35-.312*row,.95+.541*b)
            curve(p,gold if not row else soft,v,mid,tip,.071+.022*row,.23,6,8)
            curve(p,dark,(v[0],v[1]+.053,v[2]),(mid[0],mid[1]+.074,mid[2]),
                  (tip[0],tip[1]+.009,tip[2]),.011,.13)
    oval(p,gold,0,.628,1.095,.311,.288,.309,20,.021)
    # The black mouth is visible behind the projecting ivory fangs.
    oval(p,dark,0,.873,.952,.171,.136,.117,16)
    oval(p,gold,0,.847,.873,.18,.157,.067,16,-.032)
    oval(p,'RedSmalt',0,.954,.913,.082,.081,.019,12,-.012)
    for s in (-1,1):
        oval(p,soft,s*.246,.521,1.368,.091,.068,.113,14,-.016)
        oval(p,dark,s*.242,.574,1.374,.053,.024,.069)
        # Embed narrow stone eyes in the cast sockets and lower the
        # brow over them. No projecting white eyeballs.
        oval(p,dark,s*.137,.863,1.176,.072,.032,.04,16,-.012)
        oval(p,'Giallo',s*.134,.888,1.176,.043,.013,.024,14,-.006)
        oval(p,'Black',s*.131,.9,1.177,.019,.008,.022,12)
        curve(p,gold,(s*.026,.899,1.159),(s*.111,.939,1.243),(s*.269,.755,1.25),.039,.56)
        curve(p,soft,(s*.091,.889,1.152),(s*.155,.901,1.136),(s*.241,.802,1.198),.015,.41)
        curve(p,soft,(s*.038,.899,1.203),(s*.073,.874,1.323),(s*.134,.74,1.351),.019,.22)
        oval(p,gold,s*.091,.928,1.05,.112,.124,.086,16,-.033)
        for j in range(3):
            curve(p,soft,(s*.103,.997,1.054+.022*j),(s*.174,.989,1.061-.031*j),
                  (s*.251,.86,.986-.031*j),.012,.323,4,6)
        p.rod('Bone',(s*.119,1.003,1.009),(s*.104,1.014,.919),.023,n=9,end=.12)
    oval(p,soft,0,.915,1.128,.073,.15,.093,16,-.043)
    oval(p,dark,0,1.047,1.095,.073,.044,.043)
    p.mesh.flush()

def chair(p):
    # Upholstery, turned gold-clad posts and ivory and glass insets.
    p.box('Cedar',0,0,.424,1.254,.992,.212,.028)
    p.box('RedSilk',0,.036,.614,1.146,.921,.162,.069,c=.747)
    p.box('GoldBand',0,.037,.657,1.152,.927,.039,.017)
    p.box('Cedar',0,-.43,.517,1.313,.148,1.742,.036)
    for s in (-1,1):
        for j in (0,1):
            a=p.sub(.583*s,.429*(1-2*j))
            z=1.068 if not j else 2.363
            a.lathe('Gilt',0,0,0,[(0,.109),(.064,.126),(.101,.091),(.172,.058),
                (.321,.061),(.416,.103),(.662,.085),(.748,.057),(1.029,.075),(z,.081)],16)
            for h in (.095,.348,.963,z-.014):
                a.ring('DullGold',0,0,h,.085,.021,16)
            a.round('Gilt',0,0,z,.123,.191,16)
            a.round('RedSmalt',0,0,z+.178,.051,.093)
            if j:
                for k in range(8):
                    a.round('Pearl',0,.073,1.124+k*.147,.032,n=9)
        a=p.sub(s*.584,0)
        a.box('Ivory',0,0,.947,.14,.979,.138,.036)
        a.box('Gilt',0,0,1.041,.155,.979,.043,.016)
        for j in range(5):
            a.round('BlueSmalt',.071*s,.184*j-.368,.977,.032,n=8)
        a.box('DullGold',0,0,.459,.194,.927,.117,.013)
    p.box('Gilt',0,.491,.438,1.172,.076,.156,.016)
    for i in range(9):
        p.round('Pearl' if i%2 else 'BlueSmalt',.113*(i-4),.531,.481,.032,n=10)
    for s in (-1,1):
        f=p.sub(y=-.43,a=180 if s==1 else 0)
        f.box('DragonSilk',0,.074,.722,1.044,.026,1.441,.008,c=.738)
        f.arch('Gilt',0,.031,1.896,.474,.15,.1,n=30,rise=.392)
        for i in range(19):
            t=i*pi/18
            f.round('BlueSmalt' if i%3 else 'RedSmalt',.52*cos(t),.116,1.87+.451*sin(t),.032,n=10)
        f.box('Gilt',0,.128,1.066,.064,.071,.913,.013)
        f.box('Gilt',0,.126,1.623,.609,.072,.079,.013)
        for x,z in [(0,1.083),(0,1.969),(-.29,1.663),(.29,1.663)]:
            f.round('Ivory',x,.147,z-.044,.044,n=12)
        rosette(f,0,.16,1.662,.132,'GoldBand','BlueSmalt')
    # A separate footstool leaves a shadow below the seat.
    p.box('Porphyry',0,.782,.023,1.071,.503,.182,.031)
    p.box('Gilt',0,.778,.131,1.099,.531,.062,.015)
    p.box('RedSilk',0,.78,.185,1.062,.52,.073,.034)
    for s in (-1,1):
        p.box('Ivory',s*.465,.78,.011,.071,.537,.131,.024)
    p.mesh.flush()

def bird(p):
    oval(p,'Gilt',0,0,0,.066,.136,.074,12,.043)
    p.round('Gilt',0,.096,.039,.054,n=12)
    p.rod('Bronze',(0,.141,.098),(0,.229,.077),.029,n=7,end=.071)
    for s in (-1,1):
        p.round('Black',s*.038,.127,.098,.009,n=6)
        p.rod('Bronze',(s*.023,.01,-.054),(s*.028,.039,-.115),.009,n=6)
        oval(p,'GreenSmalt',s*.049,-.035,.008,.022,.12,.044,10,.039)
        for i in range(3):
            p.rod('Gilt',(s*.061,.02,.037-i*.018),(s*.062,-.154,-.039-i*.008),.012,n=6,end=.214)
    for j in (-1,0,1):
        p.rod('DullGold',(j*.021,-.098,-.027),(j*.043,-.346+.051*abs(j),-.128),.016,n=7,end=1.292)

def aviary(p):
    # Trunk and twigs are cast metal. The foliage is beaten sheet.
    p.lathe('Verde',0,0,0,[(0,.467),(.127,.438),(.154,.319),(.449,.244),
            (.531,.409),(.604,.432),(.662,.32)],32)
    p.ring('Gilt',0,0,.535,.407,.041,32)
    p.lathe('Gilt',0,0,.634,[(0,.19),(.173,.132),(.296,.11),(.34,.141),
            (.391,.142),(.491,.083),(1.458,.074),(2.331,.062),(3.267,.021)],18)
    for j in range(16):
        h=1.59+j*.126
        f=p.sub(z=h,a=j*137.51)
        r=1.348-(j/15)**3*.742
        b=(r*.59,0,.322)
        d=(r,.064,.753)
        curve(f,'Gilt',(0,0,0),(.202,0,.339),b,.038,.673)
        curve(f,'Gilt',b,(r,-.089,.326),d,.026,.245)
        for k in range(5):
            t=k/5.
            tip=(.57*r+t*.597*r,.24*(-1)**k,.621+t*.168)
            curve(f,'DullGold',blend(b,d,t),(.724*r,.121*(-1)**k,.516),tip,.014,.361,4,6)
            g=f.sub(*tip,a=k*66)
            # Fold the leaves along a pronounced central vein.
            for side in (-1,1):
                v=[(0,0,-.03),(.047,.025*side,.026),(.083,.05*side,.109),(.025,0,.186),(.019,-.005,.071)]
                g.face('Gilt',v)
                g.face('DullGold',v[::-1])
        if j%3!=1:bird(f.sub(r*.59,-.029,.434,24*j,k=.846+.131*(j%4)))
    bird(p.sub(0.,-.046,4.006,28.,1.36))
    p.mesh.flush()

def reception(p,q):
    chair(p)
    q.box('Collision',0.,-.027,-.038,1.38,1.116,2.489)
    q.box('Collision',0.,.758,-.031,1.117,.587,.321)
    for s in (-1,1):
        guardian(p.sub(s*2.091,.329,a=6*s),s)
        q.sub(s*2.091,.329,a=6*s).box('Collision',0,.034,-.034,1.089,2.383,1.608)
        # Drapery behind the seat keeps the line of the conch visible.
        f=p.sub(s*1.712,-2.303,a=20*s)
        hanging(f,0,0,6.787,3.462,6.423,2,side=s,folds=8,seed=13+s)
        f.rod('Bronze',(-1.813,0,6.81),(1.813,0,6.81),.047,n=11)
        for k in (-1,1):
            f.rod('Gilt',(k*1.678,0,6.81),(k*1.678,-1.513,7.42),.034,n=8)
    aviary(p.sub(-2.529,2.426,a=24.))
    q.drum('Collision',-2.529,2.426,-.034,.449,3.446,n=12)
