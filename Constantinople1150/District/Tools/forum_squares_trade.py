"""Civic trades, produce, shade and repaired stone garden surrounds."""
from math import cos, pi, sin, tau

from quarters_yards import crown, jar, leaf, pannier


DYES = [(163,73,50,255),(42,99,123,255),(185,131,52,255),
        (78,123,94,255),(130,56,67,255),(219,202,168,255)]


def canopy(p,variant):
    # End trestles, pegs, knee braces and a centre line carry a
    # loose linen cover. Both edges hang slightly below the eave.
    for s in (-1,1):
        x = s*2.038
        for back in (-1,1):
            y = back*1.013
            p.box('Limestone',x,y,-.029,.362,.384,.266,.039,.828,omit=(4,))
            p.box('Wood',x,y,.211,.137,.14,2.369,c=.802,grain=3)
            p.beam('Cedar',(x,y,1.875),(x-.576*s,y,2.453),.088,.108,c=.752)
            p.beam('Wood',(x,back*.043,3.038),(x,y*1.248,2.337),.097,.113,c=.811)
            p.rod('Rope',(x+.124*s,y,2.41),(x+.124*s,y,2.549),.049,n=6)
        p.box('Cedar',x,0,2.43,.124,2.561,.136,c=.823,grain=2)
        p.box('Wood',x,0,2.478,.146,.159,.752,c=.886)
        p.box('Wood',0,1.013*s,2.447,4.533,.128,.145,c=.744,grain=1)
    p.rod('Cedar',(-2.397,0.,3.074),(2.397,0.,3.074),.071,c=.843,n=7)
    def cover(i,t):
        u = i/20.
        x = (u-.5)*4.682
        down = max(abs(t)-1.,0.)*1.261
        r = min(1.,abs(t))*1.328
        z = 3.182-r*.545-.145*sin(u*pi)-.017*sin(10*pi*u+.2*t)
        return (x,t*1.328 if abs(t)<1. else (r+.12*down)*(-1 if t<0 else 1),
                z-down*(1.+.14*sin(20*pi*u))-.102*sin(r*2.367))
    for j in range(20):
        for a,b in [(-1.157,-1.),(-1.,-.48),(-.48,0.),(0.,.48),(.48,1.),(1.,1.157)]:
            colour = DYES[5] if (j+variant)%5 in (0,1) else DYES[variant%5]
            if max(abs(a),abs(b))>1.:
                colour = DYES[variant%5] if (j+variant)%5 in (0,1) else DYES[5]
            p.face('Linen',[cover(j,a),cover(j+1,a),cover(j+1,b),cover(j,b)],colour)


def counter(p,variant):
    f = p.sub(y=.635)
    for x in (-1.381,1.381):
        p.box('Cedar',x,.622,-.034,.167,.786,.869,c=.798)
        p.box('Wood',x,.631,.704,.267,1.036,.154,c=.78,grain=2)
    for j in range(4):
        f.box('Cedar',0,(j-1.5)*.246,.839,3.443,.231,.113,c=.933-.046*(j%3),grain=1)
    f.box('Wood',0,.361,.409,2.893,.122,.25,c=.728)
    f.box('Linen',.049,.519,.375,2.632,.026,.548,c=DYES[5])
    f.box('Linen',.026,.521,.435,2.597,.044,.056,c=DYES[variant%5])
    if variant%3==0:
        for i in range(5):
            pannier(f.sub((i-2)*.622,.039,1.019,k=.801+.037*(i%3)),i!=2)
        jar(p.sub(-1.59,-.433,.063,21.,1.117))
        pannier(p.sub(1.491,-.587,.042,k=1.241),True)
    elif variant%3==1:
        for i in range(5):
            jar(f.sub((i-2)*.593,.019,.993,17.+i*32.,.583+.133*(i%3)),
                ['Amphora','Pottery','Blackware'][i%3],i%2==0)
        for i in range(3):
            jar(p.sub(-1.412+i*.671,-.479,.096,38.-14.*i,1.18-i*.147),'Pottery',i!=0)
    else:
        for i in range(4):
            for j in range(3-(i%2)):
                a = (i-1.5)*.769
                f.rod('Linen',(a,-.378,1.049+.194*j),(a,.356,1.049+.194*j),
                      .097,n=9,c=DYES[(i+j)%6])
        for i in range(5):
            a = (i-2)*.642
            f.face('Linen',[(a-.274,-1.669,2.457),(a+.283,-1.669,2.457),
                        (a+.288,-1.581,1.131+.082*i),(a-.251,-1.512,1.214+.084*i)],DYES[i])
        p.box('Wood',0,-1.046,2.422,4.084,.139,.079,c=.839)


def market(q,x,y,a,name,kind,z=0.):
    p = q.trade.sub(x,y,z,a)
    with q.group(p,name):
        canopy(p,kind)
        counter(p,kind)
    q.stall(name,p)


def planting(q,x,y,a,name,slim=False):
    p = q.trade.sub(x,y,a=a)
    with q.group(p,name):
        p.box('Rubble',0,0,-.05,5.461,2.871,.423,c=.852,omit=(4,))
        p.box('ClayLoam',0,0,.353,4.969,2.356,.116,c=.76,omit=(4,))
        for s in (-1,1):
            p.box('Limestone',0,s*1.36,.351,5.788,.477,.198,.037,c=.744,chip=.37)
            p.box('MarbleCut',s*2.639,0,.36,.472,2.216,.195,.031,c=.794,chip=.32)
        if slim:
            for m,h in [(-1.218,6.226),(.211,7.793),(1.448,4.857)]:
                crown(p.sub(m,.046,.406),h,.72,True)
        else:
            crown(p.sub(-.739,.159,.417,a=24.,k=1.27),5.004,1.627,False)
            crown(p.sub(.987,-.197,.405,a=-81.),4.211,1.306,False)
        for j in range(57):
            leaf(p,p.rng.uniform(-2.184,2.184),p.rng.uniform(-.992,.992),.433,
                 p.rng.uniform(.197,.417),p.rng.uniform(.339,.709),
                 j*2.39996,'Garden_shrub_sorrel_01')


def trough(q,p,name):
    with q.group(p,name):
        p.box('Steps',0,0,-.031,5.831,2.378,.219,.033,.842,omit=(4,))
        p.box('Limestone',0,0,.153,4.927,1.512,.294,.061,.849,chip=.591)
        for s in (-1,1):
            p.box('MarbleCut',0,s*.673,.403,4.946,.251,.556,.026,.849,chip=.511)
            p.box('MarbleCut',s*2.374,0,.401,.209,1.139,.542,.035,.747,chip=.718)
        p.box('Bedrock',0,0,.417,4.472,1.141,.059,c=.608)
        for s in (-1,1):
            p.box('Limestone',s*2.261,-.831,.184,.396,.485,1.161,.037,c=.818)
            p.ring('Bronze',s*2.241,-.824,1.282,.143,.025,n=9,sides=5,c=.744)
        q.edge(name,p,-2.048,2.048,.672,.959,.104)


def rail(q,p,name):
    with q.group(p,name):
        for i in range(5):
            x = (i-2)*2.496
            p.box('Limestone',x,.011,-.033,.394,.433,.354,.03,c=.794,omit=(4,))
            p.box('Cedar',x,0,.255,.199,.207,1.069,c=.737)
            p.ring('Iron',x,0,.957,.147,.022,n=8,sides=5)
        for z in (.522,1.083):
            p.box('Wood',0,.095,z,10.451,.149,.164,c=.806,grain=1)
