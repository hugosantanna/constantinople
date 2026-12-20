"""Original exterior furnishings in metres. The street lies along local +Y."""
from math import cos, pi, sin

from mason import Frame, Piece, shade, unit


def jar(p, finish='Amphora', loop=True):
    p.lathe(finish,0,0,0,[(-.126,.163),(.138,.213),(.418,.262),(.583,.211),
                          (.68,.102),(.773,.112),(.794,.088),(.728,.073)],8,c=.861,caps=False)
    p.drum('Char',0,0,.715,.081,.024,n=7,c=.357)
    if loop:
        for s in (-1,1):
            p.rod(finish,(s*.076,0,.726),(s*.243,0,.677),.029,n=4)
            p.rod(finish,(s*.243,0,.677),(s*.22,0,.522),.029,n=4)


def pannier(p,full):
    p.lathe('Basket',0,0,0,[(-.081,.201),(.279,.293),(.305,.308),(.333,.292),(.317,.271),
                            (.034,.18)],9,c=.946,caps=False)
    p.drum('Rush',0,0,.047,.201,.032,n=7)
    if full:
        for i in range(6):
            a = pi*i/3.
            x,y = .146*cos(a),.146*sin(a)
            p.lathe('Apples' if i%3 else 'Grape',x,y,.236+.031*(i%2),
                    [(0.,0.),(.087,.093),(.164,.0)],5,c=.813+.092*(i%3),caps=False)


def grouping(p, harvest):
    if harvest:
        pannier(p.sub(-.382,.033),True)
        pannier(p.sub(.268,-.036,k=.824),False)
        p.box('Wood',.641,-.144,-.181,.293,.231,.731,c=.694)
        p.rod('Rope',(.629,-.154,.508),(.356,.061,.177),.023,n=4)
    else:
        jar(p.sub(-.184,-.038,a=24.))
        jar(p.sub(.358,.083,a=-63.,k=.728),'Pottery',False)
        p.box('Wood',-.529,.119,-.249,.248,.33,.356,c=.74)
        p.box('Wood',-.586,.122,.121,.361,.32,.082,c=.801)


def leaf(p,x,y,z,r,h,a,material='Garden_tree_small_02_leaves'):
    c,s = cos(a),sin(a)
    pairs = ((-1,0),(1,0),(1,1),(-1,1))
    # Restrict the UVs to one complete twig in the existing foliage atlas.
    if material=='GreenSpray':
        uv = [(.132+.101*u,.447-.416*v) for u,v in pairs]
        points = [(x-r*s*u*(1.-.32*v)+.16*c*v,y+r*c*u*(1.-.32*v)+.16*s*v,z+h*v)
                  for u,v in pairs]
    else:
        uv = [(.248+.232*u,.551-.515*v) for u,v in pairs]
        points = [(x-r*s*u+.14*c*v,y+r*c*u+.14*s*v,z+h*v) for u,v in pairs]
    normals = [unit((c-.4*s*u,s+.4*c*u,.29+.63*v)) for u,v in pairs]
    p.face(material,points,[shade(.656+.287*v) for u,v in pairs],uv,normal=normals)


def crown(p, height, radius, narrow):
    rng = p.rng
    stem = (.052,.037,height*(.784 if narrow else .655))
    p.rod('Bark',(0.,0.,-.87),stem,.132,n=5,end=.417)
    if not narrow:
        for i in range(5):
            a = i*2.39996
            p.rod('Bark',(.047,.026,height*.354),
                  (.713*cos(a),.713*sin(a),height*(.687+.055*(i%2))),.062,n=4,end=.37)
    count = 62 if narrow else 67
    for i in range(count):
        t,a = (i+.5)/count,i*2.39996
        roll = (1.-t**2.17)**.714 if narrow else sin(pi*t)**.4
        r = radius*roll*rng.uniform(.224,.959)
        z = height*(.192+.743*t if narrow else .419+.392*t)
        w = rng.uniform(.178,.364)*(.45+.55*roll) if narrow else rng.uniform(.44,.699)
        leaf(p,r*cos(a),r*sin(a),z,w,rng.uniform(.55,1.074),a,
             'GreenSpray' if narrow else 'Garden_tree_small_02_leaves')


def trees(p,narrow):
    if narrow:
        crown(p.sub(-.671,-.115),6.653,.627,True)
        crown(p.sub(.738,.129),4.117,.499,True)
        p.box('Rubble',0,0,-.816,2.114,1.147,1.063,c=.898,omit=(4,))
        p.box('ClayLoam',0,0,.249,2.01,.974,.024,c=.51)
        for s in (-1,1):
            p.box('Bedrock',0,s*.526,.232,2.176,.144,.107,c=.741)
        for j in range(15):
            leaf(p,p.rng.uniform(-.863,.869),p.rng.uniform(-.323,.334),.219,.182,
                 p.rng.uniform(.216,.538),j*2.39996,'Garden_shrub_sorrel_01')
    else:
        crown(p,4.064,1.123,False)
        p.box('Rubble',-.188,.883,-.74,2.736,.357,1.257,c=.822)
        p.box('Bedrock',-.216,.881,.521,2.789,.417,.11,c=.734)


def edge(p,paling):
    rng = p.rng
    if paling:
        for height in (.242,.698):
            p.box('Cedar',0,.0,height,3.526,.112,.129,c=.758,grain=1,omit=(4,))
        for j in range(12):
            x = (j-5.5)*.302
            p.beam('Wood',(x,-.057,-.592),(x+rng.uniform(-.061,.061),-.094,rng.uniform(.82,1.114)),
                   .134,.101,c=rng.uniform(.51,.832))
    else:
        p.box('Rubble',0,0,-.816,4.363,.472,1.448,c=.815,omit=(4,))
        for j in range(6):
            p.box('Bedrock' if j%3 else 'PaleBrick',(j-2.5)*.726,.0,.631,.713,.516,
                  rng.uniform(.11,.179),c=rng.uniform(.733,.922),omit=(4,))
    for j in range(27):
        x = rng.uniform(-1.57,1.66)
        leaf(p,x,rng.uniform(-.221,.153),rng.uniform(.362,.635),.221,
             rng.uniform(.233,.693),j*2.39996,'Garden_shrub_sorrel_01')


def vines(p,arbour):
    rng = p.rng
    depth = .587 if arbour else .0
    h = 2.411 if arbour else 1.764
    for y in ((-depth,depth) if arbour else (0.,)):
        for s in (-1,1):
            p.rod('Wood',(1.529*s,y,-.788),(1.543*s,y,h+.155),.074,n=5,end=.783)
        for z in ((h,) if arbour else (.74,h-.521,h)):
            p.beam('Cedar',(-1.711,y+.03,z),(1.726,y+.03,z+.038),.082,.092,c=.738)
    if arbour:
        for i in range(5):
            x = (i-2)*.741
            p.box('Wood',x,0,h+.061,.082,1.633,.094,c=.819,grain=2)
    else:
        p.box('Rubble',0.,0.,-.744,3.317,.351,1.262,c=.762)
    for i in range(59 if arbour else 41):
        x = rng.uniform(-1.582,1.58)
        y = rng.uniform(-depth-.118,depth+.136)
        z = h-rng.uniform(.018,.312 if arbour else 1.045)
        leaf(p,x,y,z,rng.uniform(.198,.317),rng.uniform(.32,.584),i*2.39996)
    for i in range(7):
        x = (i-3)*.42+rng.uniform(-.053,.054)
        y,z = rng.uniform(-depth,depth)+.116,h-.218-rng.uniform(.013,.359)
        p.rod('VineGreen',(x,y,z),(x+.057,y,h+.013),.019,n=4)
        p.lathe('Grape',x,y,z-.161,[(0.,0.),(.11,.079),(.156,.064),(.185,0.)],5,caps=False)


def linen(p,dark):
    def point(t):
        return (3.642*(t-.5),.093*sin(pi*t),2.247-.244*sin(pi*t))
    for t in (0.,1.):
        x,y,z = point(t)
        p.box('Wood',x,y,-.633,.102,.106,z+.784,c=.731)
    for i in range(7):
        p.rod('Rope',point(i/7.),point((i+1)/7.),.014,n=4)
    colours = [(217,202,158,255),(85,112,141,255),(166,81,54,255),(192,187,177,255)]
    for j,(start,end,h) in enumerate(((.065,.33,1.137),(.36,.532,.714),(.583,.938,1.471))):
        def pin(i,v):
            t = i/9.
            x,y,z = point(start+t*(end-start))
            return x+.073*v,y+.067*sin(5*pi*t+.7*v)+.176*v,z+.008-(h+.034*cos(3*pi*t))*v
        for i in range(9):
            for a,b in ((0.,.917),(.917,1.)):
                tint = colours[(j+2*dark)%4] if a==0 else colours[(1+j)%4]
                p.face('Linen',[pin(i,a),pin(i+1,a),pin(i+1,b),pin(i,b)],tint)
    if dark:
        pannier(p.sub(1.391,.074),False)


def counter(p,blue):
    for s in (-1,1):
        p.box('Wood',s*1.117,-.312,-.754,.104,.103,3.411,c=.71)
        p.beam('Wood',(s*1.117,-.347,2.548),(s*1.117,.433,2.157),.083,.111)
        p.box('Cedar',s*.959,.151,-.751,.108,.463,1.658,c=.713)
    p.box('Cedar',0.,.049,.899,2.366,.684,.094,c=.877)
    for i in range(9):
        def cloth(j):
            x = 2.712*(j/9.-.5)
            z = 2.217-.119*sin(j*pi/9.)
            return (x,-.398,2.632),(x,.477,z),(x,.499,z-.184)
        a,b,c = cloth(i)
        r,s,t = cloth(i+1)
        tint = (212,199,165,255) if i%4==0 else (59,112,145,255) if blue else (159,74,55,255)
        p.face('Linen',[a,r,s,b],tint)
        p.face('Linen',[b,s,t,c],tint)
    if blue:
        jar(p.sub(.712,.043,1.048,50.,.51),'Pottery',False)
        p.box('Basket',-.426,.028,.994,.846,.453,.238,c=.817)
    else:
        pannier(p.sub(-.643,.106,1.046,k=.786),True)
        jar(p.sub(.416,.047,1.044,k=.411),'Amphora',False)


# Distances are per model. The Unreal instancing rows remain bounded even
# when many separate districts request the same thing.
LIBRARY = {
    'Jars': (grouping,False,96.,.154),
    'Produce': (grouping,True,96.,.112),
    'Fig': (trees,False,430.,.618),
    'Cypress': (trees,True,540.,.763),
    'Herbs': (edge,False,220.,.47),
    'Paling': (edge,True,174.,.377),
    'Trellis': (vines,False,220.,.433),
    'Arbour': (vines,True,260.,.533),
    'Sheets': (linen,False,174.,.331),
    'Drying': (linen,True,174.,.108),
    'Stall': (counter,False,172.,.432),
    'Shade': (counter,True,172.,.393),
}


def prototypes():
    for kind,(maker,option,_,_) in LIBRARY.items():
        p = Frame(Piece('YardSet'+kind,df=False))
        maker(p,option)
        p.mesh.save(False)
