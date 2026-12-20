"""Small things that distinguish a brother's cell from a merchant's room."""
from math import pi, sin, cos, exp, copysign, hypot

from fireside import soft_box
from mason import cross, unit, minus
from monastery_site import at, frame, pair, finish, lamp
from monastery_craft import TIMBER, STONE, tube, pendant
from monastery_front_work import bench, bowl, hanging, vessel, loop
from monastery_rooms import cell, SLEEP, site
from scholars import implements

SERGE = 'FG_Serge'
OAK = 'Cedar'
PINE = 'Pine'
CORD = 'Rope'


def mat(p,x,y,w,d,a=0.,z=.002):
    f=p.sub(x,y,z,a)
    f.box('FG_Rush',0.,0.,0.,w,d,.018,.004,.91)
    for s in (-1,1):
        f.rod(CORD,(-w*.5,s*d*.5,.012),(w*.5,s*d*.5,.012),.009,n=6)
        f.rod(CORD,(s*w*.5,-d*.5,.012),(s*w*.5,d*.5,.012),.007,n=6)
        for i in range(int(w/.055)):
            u=(i+.5)*.055-w*.5
            f.rod('Flax',(u,s*d*.5,.011),(u+.009*sin(i),s*(d*.5+.043),.004),
                  .004,n=5,end=.52)


def cover(p, variant):
    """Settle a woollen cover over three sides of the pallet.

    The turned-back head of the cover is higher and thicker. Both faces
    matter since the side hems hang clear of the stone ledge.
    """
    def hang(t, flat):
        a = min(.5*pi,max(0.,(t-flat)/.061))
        return min(t,flat)+.061*sin(a), .061*(1.-cos(a))+max(0.,t-flat-.061*pi*.5)

    nx,ny = 34,41
    dy = (.70,.53,.613)[variant]
    phase = 1.39*variant

    def fold(i,j):
        u,v = i/nx*2.-1., j/ny
        wx,dx = hang(abs(u)*.666,.418)
        y,desc = hang(v*(1.32+dy),.982+dy)
        load = abs(u)**3
        x = copysign(wx+.36*dx,u)+.012*load*sin(26*v+phase)+.004*(1.-load)*cos(u*27.+5.*v)
        r = .059*exp(-35*abs(v-.076))
        z = (.069+r+.014*sin(6.*u+7*v+phase)+.008*cos(23.*u-9.*v)+
             .009*sin(33.*v+phase+6.*u)-hypot(dx,desc))
        return x,y-dy+.34*desc+.012*cos(phase+u*7.)+.009*load*sin(6*v),z

    panel = [[fold(i,j) for j in range(ny+1)] for i in range(nx+1)]
    normals = []
    for i in range(nx+1):
        row = []
        for j in range(ny+1):
            du=minus(panel[min(i+1,nx)][j],panel[max(i-1,0)][j])
            dv=minus(panel[i][min(j+1,ny)],panel[i][max(j-1,0)])
            row.append(unit(cross(du,dv)))
        normals.append(row)
    base = ((140,154,146),(151,125,101),(173,166,151))[variant]
    for i in range(nx):
        for j in range(ny):
            tint = base
            if j in (0,4,34,37) or i in (0,nx-1):
                tint = (235,233,204)
            if j in (2,35,36):
                tint = ((91,104,109),(126,75,61),(85,90,69))[variant]
            uv=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            p.face(SERGE,[panel[a][b] for a,b in uv],tint,
                   [(1.33*a/nx/.58,(1.32+dy)*b/ny/.58) for a,b in uv],
                   [normals[a][b] for a,b in uv])
            if i in (0,1,nx-2,nx-1) or j in (0,ny-1):
                p.face(SERGE,[panel[a][b] for a,b in uv[::-1]],.56)
        x,y,h=panel[i][-1]
        p.rod('Flax',(x,y,h),(x+.011*sin(i),y+.017,h-.052-.009*sin(3*i)),.0032,n=5)


def pallets():
    for i in range(3):
        g = frame('Pallet'+str(i),df=False)
        g.box('TideRubble',0.,0.,-.001,.874,2.054,.227,.023,.87)
        for x in (-.334,.334):
            g.box(TIMBER,x,0.,.222,.114,2.13,.088,.009,.763,grain=2)
        for j in range(11):
            g.box(PINE,0.,(j-5)*.194,.309,.91,.185,.042,.006,.738,grain=1)
        soft_box(g.sub(z=.34),'Flax',.912,2.051,.153,.137,i*1.531,False,.71,.811)
        soft_box(g.sub(-.036,-.827,.474,5.-3.*i),'MilkCloth',.694,.341,.151,
                 .315,.7*i,False,.916,.928)
        cover(g.sub(z=.475),i)
        g.mesh.save(False)


def footwear(p):
    """Turned soles, projecting toe, heel cup and two worn instep straps."""
    for s in (-1,1):
        g=p.sub(.087*s,-.027*s,0.,7*s+3.)
        edge=[(-.049,.134),(-.066,.044),(-.055,-.078),(-.047,-.119),
              (-.031,-.14),(.026,-.14),(.062,-.097),(.056,.057),(.048,.13)]
        g.floorpoly('LeatherUmber',edge,.026,.022,c=.69)
        for y in (-.077,-.033):
            tube(g,'LeatherRed',[(-.055,y,.018),(-.049,y,.052),(-.02,y,.075),
                                  (.024,y,.072),(.055,y,.048),(.056,y,.017)],.011,7)
        tube(g,'LeatherUmber',[(-.054,.006,.02),(-.046,.101,.072),(-.025,.126,.064),
                              (.033,.129,.064),(.052,.097,.066),(.058,.001,.015)],.009,6)


def pegs(p, variant):
    # A working wall has a hanging mantle, a knotted belt and a spare hook.
    p.box(TIMBER,0.,.036,1.844,1.071,.087,.164,.012,.761,grain=1)
    for x in (-.384,-.122,.172,.39):
        p.rod(PINE,(x,.046,1.938),(x,.239,1.983),.022,n=8)
        p.round('Iron',x,.245,1.981,.027,n=8)
    colour=('Ivy','LeatherUmber','WardManganaCloth')[variant]
    # Draped over two pins. Gather the upper third behind the shoulder.
    def pt(u,t):
        return (-.238+u*(.134+.201*t)+.024*sin(7*t+variant),
                .184+(.061+.03*t)*sin(12*u+1.87*t)+.024*cos(22*u),
                1.975-1.42*t+.033*t*cos(9*u+.87*variant)-.07*(1.-u*u)*(1.-t))
    from monastery_front_work import sheet
    for i in range(20):
        for j in range(12):
            ij=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            sheet(p,colour,[pt(a*.1-1,b/12)for a,b in ij],
                  .373 if j!=10 else .454,[(a*.053,b*.199)for a,b in ij])
    tube(p,CORD,[(.309,.151,1.02),(.343,.156,1.911),(.366,.166,2.0),
                (.412,.178,2.),(.431,.148,1.947),(.382,.162,1.137)],.012,6)
    loop(p,'Bronze',(.304,.151,1.002),.032,.031,.006)


def coffer(p,q):
    p.box(TIMBER,0.,0.,.039,.933,.468,.412,.013,.731,grain=1)
    for i in range(3):
        p.box(PINE,0.,(i-1)*.166,.451,.957,.165,.047,.006,.739,grain=1)
    for s in (-1,1):
        x=.338*s
        p.box('Iron',x,0.,.492,.042,.497,.013,.002,.748)
        for y in (-.236,.236):
            p.box('Iron',x,y,.061,.042,.017,.437,.003,.756)
            p.box(TIMBER,x,y*.732,.0,.116,.129,.089,.004,.865)
    p.box('UmberBronze',0.,.244,.289,.107,.022,.202,.004)
    loop(p,'Bronze',(0.,.266,.368),.037,.044,.008)
    q.box('Collision',0.,0.,0.,.956,.497,.5)


def devotion(p, book, seed):
    # The shelf looks towards a real open space for standing in prayer.
    p.box(OAK,0.,.144,1.287,.874,.291,.064,.008,.852,grain=1)
    for x in (-.281,.281):
        p.beam(TIMBER,(x,.014,1.058),(x,.212,1.3),.058,.054,c=.76)
    p.box('Cedar',0.,.045,1.522,.069,.078,.501,.007,.74,grain=3)
    p.box('Cedar',0.,.061,1.827,.35,.079,.066,.007,.76,grain=1)
    p.round('Bronze',0.,.103,1.861,.022,n=9)
    at(p,'Ware_OilLamp',-.239,.172,1.352,176.,1.021,limit=31.)
    if book:
        at(p,'Binding2',.169,.152,1.354,-4.,.868,limit=34.)
    else:
        at(p,'Flask',.204,.173,1.351,scale=.712,limit=28.)
    if seed%2:
        # A wick under the cross. Keep the flame away from cloth and wood.
        p.lathe('Flame',-.314,.177,1.399,[(0.,.006),(.028,.016),(.063,0.)],10)
        lamp(p,-.314,.28,1.531,'Oil',87,316,2260)


def room(p,r,q,i):
    k=(abs(i)+int(i<0))%3
    side = -1 if i in (-2,1,3) else 1
    # Keep the centre clear from door to rear window. The sleeping shelf
    # alternates sides. Nothing can reach into the swing of the door.
    x = 1.027*side
    at(p,'FH_GeorgePallet'+str(k),x,-3.416)
    q.box('Collision',x,-3.416,0.,.923,2.108,.558)
    mat(r,0.,-3.132,.827,2.248,-2.*i)
    footwear(r.sub(x,-2.011,.001,8*i))
    # Each person has a task. The table stays beside the light.
    desk = p.sub(-x,-4.337)
    trim = r.sub(-x,-4.337)
    body = q.sub(-x,-4.337)
    bench(desk,trim,body,0.,1.101,.788,.597,.0)
    top = trim.sub(z=.789)
    if i in (-1,3):
        at(top,'Manuscript',-.158,-.04,0.,-7.,.926,limit=26.)
        at(top,'WritingKit',.311,-.124,0.,8.,.84,limit=27.)
        implements(top,.314,.109,0.,-13.)
    elif i in (-3,2):
        vessel(top.sub(-.323,-.048),'Earthenware',1)
        bowl(top.sub(.024,.053))
        hanging(trim.sub(.374,.323,.795),.251,.427,'MilkCloth',SERGE,i,pattern='linen')
        top.box('MilkCloth',.374,.056,-.002,.25,.299,.016,.007)
    else:
        at(top,'Binding1',.188,-.039,.001,11.,1.,limit=38.)
        at(top,'Binding0',.188,-.032,.067,-6.,.91,limit=38.)
        at(top,'Jug',-.311,-.039,0.,24.,.912,limit=27.)
    stool = desk.sub(.049,.681,0.,8*i)
    bench(stool,trim.sub(.049,.681,0.,8*i),body.sub(.049,.681,0.,8*i),0.,.454,.443,.426,.0)
    # Store clothing on the wall opposite the foot of the bed.
    left_edge = 1.591 if i == -3 else 1.797
    right_edge = 1.591 if i == 3 else 1.797
    pegs(r.sub(-left_edge,-1.582,0.,-90),k)
    devotion(r.sub(right_edge,-1.481,0.,90),i<0,i)
    coffer(p.sub(1.008,-.838,0.,180),q.sub(1.008,-.838,0.,180))
    if i in (-2,2):
        at(r,'WritingBag',1.187,-.861,.505,24.,.811,limit=28.)
    elif i not in (-1,1):
        soft_box(r.sub(.867,-.84,.502,-5),SERGE,.551,.311,.092,.195,k,False,.783,.772)
    pendant(p,-x*.45,-2.859,2.261,3.227,.817,96,347)


def books(p,r,q):
    # One work bay, open to the portico. The book faces the entrance.
    for x,y,a in ((0.,-4.369,0.),(1.222,-2.18,90.)):
        f,g,t=(h.sub(x,y,0.,a) for h in (p,r,q))
        at(f,'ReadingTable')
        t.box('Collision',0.,0.,.0,1.176,.728,.871)
        at(g,'Manuscript',-.176,-.073,.873,3.,1.07,limit=37.)
        at(g,'WritingKit',.328,-.163,.873,-8.,1.,limit=31.)
        implements(g,.327,.141,.873,13.)
        at(g,'Binding1',-.427,.227,.873,-3.,.806,limit=28.)
    mat(r,-.119,-2.488,1.249,2.43)
    at(p,'ClerksSeat',-.755,-3.583,0.,156.)
    q.sub(-.755,-3.583,0.,156).box('Collision',0.,0.,0.,.55,.5,1.1)
    f=p.sub(-1.797,-2.067,0.,-90.)
    g=r.sub(-1.797,-2.067,0.,-90.)
    for x in (-1.11,0.,1.11):
        f.box(TIMBER,x,.213,0.,.071,.423,2.161,.007,.823,grain=3)
    q.box('Collision',-1.578,-2.067,.0,.431,2.309,2.166)
    for i in range(5):
        h=.25+.464*i
        f.box(OAK,0.,.237,h-.062,2.299,.477,.062,.007,.779,grain=1)
        for j,x in enumerate((-.731,-.347,.314,.741)):
            if (i+2*j)%5==1:
                at(g,'WritingBag',x,.219,h,37.,.863,limit=39.)
                continue
            z=h
            for k in range(1+(j*5+i)%3):
                m=(i+j+2*k)%3
                at(g,'Binding'+str(m),x,.241,z,9.*sin(k+i*4+j),limit=29.)
                z+=(.098,.066,.101)[m]
    pendant(p,0.,-2.887,2.359,3.228,1.,161,443)


def porch_work(p, r, q, i):
    """Keep the passage open. Use the sheltered space below each sill."""
    from monastery_front_work import herb
    if i in (-2, 2):
        # Fold the cleaned linen here. At the far end a brother is mending
        # a sandal. The benches themselves are low enough for sitting.
        bench(p, r, q, 1.031, 1.201, .485, .529, .406)
        top = r.sub(1.031, .406, .486)
        if i < 0:
            hanging(top.sub(-.249,.278,.008),.36,.432,'MilkCloth',SERGE,
                    3.28,pattern='linen')
            for j in range(3):
                cloth = top.sub(.25,-.023,j*.068,3.-j*5)
                soft_box(cloth, ('Flax', SERGE, 'MilkCloth')[j],.464,.34,.079,
                         .14,j*1.617,False,.539,.814)
        else:
            footwear(top.sub(-.285,.021,0.,-34.))
            # Awl, a cut length of hide and a coil of waxed thread.
            top.box('LeatherRed',.174,-.044,0.,.302,.27,.009,.003,.697)
            for j in range(5):
                top.ring(CORD,.351,-.091,.021+.012*j,.065,.007,n=18,sides=5)
            tube(top,CORD,[(.369,-.025,.039),(.389,.064,.012),
                          (.459,.092,.01),(.502,.182,.009)],.005,5)
            top.rod(PINE,(.063,.119,.021),(.193,.167,.022),.019,n=9,end=.72)
            top.rod('Iron',(.049,.113,.021),(-.06,.066,.02),.006,n=6,end=.11)
            top.rod('Bronze',(.049,.113,.021),(.072,.122,.021),.016,n=8)
            top.rod('LeatherUmber',(-.038,-.083,.017),(.228,-.032,.017),.008,n=6)
    elif i == -3:
        # Short open water pail. Its bail is on the lugs, clear of the rim.
        a = p.sub(.722,.322,.001,-24.)
        b = r.sub(.722,.322,.001,-24.)
        a.lathe(OAK,0.,0.,0.,[(0.,.156),(.344,.194),(.352,.178),
                (.051,.139),(.042,.001)],16,c=.678)
        for z in (.052,.301):
            a.ring('Iron',0.,0.,z,.155+.116*z,.012,n=16,sides=6)
        for s in (-1,1):
            b.rod('Iron',(.178*s,0.,.293),(.216*s,0.,.293),.021,n=9)
        arc=[(.206*cos(j*pi/16),0.,.293+.266*sin(j*pi/16)) for j in range(17)]
        tube(b,'Iron',arc,.009,6,guide=(.0,1.,.0))
        b.rod(PINE,(-.063,0.,.556),(.063,0.,.556),.018,n=9)
        b.drum('GroveLinenLight',0.,0.,.213,.159,.009,n=16,c=(76,103,105))
        q.drum('Collision',.722,.322,.0,.192,.354,n=14)
        at(r,'Ware_Broom',1.277,.258,.001,11.,.865,limit=36.)
    elif i == 1:
        # Newly gathered herbs in a plain pot. A second bunch is left
        # to dry from the projecting end of the gallery tie.
        pot=r.sub(.813,.397,.002)
        pot.lathe('Earthenware',0.,0.,0.,[(0.,.117),(.038,.12),(.259,.187),
                  (.27,.209),(.322,.203),(.337,.18),(.252,.157)],18,c=.78)
        pot.drum('Char',0.,0.,.267,.171,.011,n=18)
        for j in range(3):
            herb(pot.sub(.102*cos(2.1*j),.102*sin(2.1*j),.274,j*104.,.877+.16*j))
        q.drum('Collision',.813,.397,0.,.19,.334,n=16)
        for j in range(3):
            a=p.sub(.454+.39*j,.326)
            a.rod('Iron',(0.,-.328,2.933),(0.,.029,2.933),.019,n=7)
            length=2.695+.071*sin(j*4.6)
            a.rod(CORD,(0.,0.,2.945),(0.,0.,length),.007,n=6)
            herb(r.sub(.454+.39*j,.326,length,64*j,1.173),True)


def build():
    pallets()
    main,body=pair('CellFurniture')
    trim=frame('CellEffects',df=False)
    for i in (*SLEEP,0):
        p,r,q=site(cell(i).sub(z=.019),main,trim,body)
        if i:
            room(p,r,q,i)
            porch_work(*site(cell(i),main,trim,body),i)
        else:
            books(p,r,q)
    finish(main,body)
    finish(trim,limit=45.)
