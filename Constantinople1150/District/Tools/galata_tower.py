"""The later hilltop landmark, independent of the Byzantine fortress.

Use the present outline for the comparison. The two arched storeys and
roof have their own, much later history. See Docs/Galata.md for dates.
"""
from mason import *
from galata_site import HILL,HILL_LEVEL,SEA,BEARING,RADIUS,TIP

def opening(p,w,h,point=False,door=False):
    # A recessed light set into each deep bay. Keep actual reveals,
    # soffit, sill and leaded transom readable at survey distance.
    r=w/2.
    k=h-r
    glass='OldDoor' if door else 'BlueGrey'
    p.box(glass,0,0,0,w,.079,k,c=.461)
    p.profile(glass,[(r*cos(i*pi/12),k+r*sin(i*pi/12)) for i in range(13)],0,.082,c=.474)
    p.box('Iron',0,.062,k,w+.033,.086,.077,c=.676)
    if w>.61:
        p.box('Wood',0,.047,.013,.061,.094,k+r-.033,c=.456)
        p.box('Wood',0,.052,.42*k,w,.087,.059,c=.612)
        if door:
            for i in (-1,1):
                p.box('Iron',.246*w*i,.077,.83*k,.441*w,.067,.174)
                p.box('Iron',.246*w*i,.077,.18*k,.441*w,.067,.174)
    if point:
        # Brick hoods of the upper shaft, from a later building phase.
        p.voussoirs('RedBrick',0,.006,k,r,.281,.134,n=11,rise=r*1.228)
    for s in (-1,1):
        p.box('Limestone',s*(r+.061),-.017,-.071,.129,.231,k+.088,c=.813)
    p.box('Limestone',0,-.023,-.128,w+.359,.402,.164,.023,c=.693)

def masonry(p):
    # Irregular joints and a low, chipped front on each block. Keep the
    # cut-outs at the slit windows free of the projecting outer skin.
    rng=random.Random(13481967)
    r=RADIUS
    levels=[(-.496,13.078,43),(13.361,16.882,11),(17.47,31.35,44)]
    courses=[(4.93,6,.238,.69,25.),(9.83,7,.238,.707,13.),
             (14.62,9,.249,.775,18.),(20.22,12,.269,.861,9.),
             (24.97,8,1.21,2.344,0.),(28.48,16,.648,1.257,0.)]
    for lo,hi,count in levels:
        for row in range(count):
            z=lo+(hi-lo)*row/count
            h=(hi-lo)/count-.02
            radius=r-float(np.interp(z,[.54,10.28,17.17,26.1,31.88],[0,.017,.046,.077,.154]))
            n=rng.randrange(73,95)
            k=tau/n
            start=rng.random()*k
            marks=[start+k*(i+rng.uniform(-.206,.206)) for i in range(n)]
            marks.append(marks[0]+tau)
            for aa,bb in zip(marks,marks[1:]):
                a=aa+.0012;b=bb-.0012
                theta=(a+b)*.5
                az=(degrees(theta)-90.)%360.
                def near(angle,num,width):
                    d=360/num
                    return abs(radians((az-angle+d/2)%d-d/2))*r<width+(b-a)*r*.5
                if z<3.81 and near(0.,1,1.311):continue
                if any(z+h>l-.141 and z<l+height+.11 and near(shift,m,w*.51+.138)
                       for l,m,w,height,shift in courses):continue
                if rng.random()<.094:continue
                d=rng.uniform(.012,.071)
                c=rng.uniform(.582,.888)
                if z<1.29:c*=.701
                m=rng.choice(('Limestone','Limestone','Limestone','Limestone','Limestone','Bedrock','Rubble'))
                if m=='Bedrock':c*=1.574
                rim=[];front=[]
                for t,s in [(a,z),(b,z),(b,z+h),(a,z+h)]:
                    rim.append(circle(0,0,radius-.018,t,s))
                    front.append(circle(0,0,radius+d,t+(.003 if t==a else -.003),
                                        s+(.03 if s==z else -.03)+rng.uniform(-.017,.017)))
                p.face(m,front,shade(c,.042))
                for i in range(4):
                    p.face(m,[rim[i-1],rim[i],front[i],front[i-1]],shade(c*.819,.024))
            if row%5==0:p.mesh.flush()

def cylinder(p):
    r=RADIUS
    p.lathe('Rubble',0,0,0,[(-1.83,r),(.54,r),(10.28,r-.017),(17.17,r-.046),
            (26.1,r-.077),(31.88,r-.154)],n=96,c=.856)
    for level,half in ((13.2,.114),(17.17,.231)):
        p.drum('RedBrick',0,0,level-half,r+.021,2*half,n=96,c=.829)
        for s in (-1,1):
            p.drum('PaleBrick',0,0,level+half*s-.042,r+.042,.084,n=96,c=.791)
    # Narrow chevron chain circling the higher repair band.
    for j in range(112):
        f=p.sub(a=360.*j/112).sub(y=r+.037,z=17.17)
        for s in (-1,1):
            f.beam('RedBrick',(0,0,.142),(s*.235,0,-.142),.077,d=.065,c=.817)
    for z,n,w,h,shift in [(4.93,6,.238,.69,25.),(9.83,7,.238,.707,13.),
                            (14.62,9,.249,.775,18.),(20.22,12,.269,.861,9.),
                            (24.97,8,1.21,2.344,0.),(28.48,16,.648,1.257,0.)]:
        for i in range(n):
            u=max(0.,z-10.)*.00473
            f=p.sub(a=360*i/n+shift).sub(0,r-u+.018,z)
            if w>.38:opening(f,w,h,True)
            else:
                f.box('Char',0,.027,0,w,.121,h,c=.416)
                f.box('Limestone',0,-.08,h,w+.298,.304,.162,c=.711)
    opening(p.sub(0,r+.052,.198),2.02,3.314,False,True)
    p.arch('Limestone',0,r+.08,2.502,1.017,.417,.294,n=18,c=.79)
    for s in (-1,1):p.box('Limestone',1.157*s,r+.066,.182,.314,.414,2.334,c=.89)
    for i in range(3):
        p.box('Limestone',0,r+.382*i,-.272,3.68+.441*i,1.353,.531-i*.114,.038)
    p.mesh.flush()

def loggia(p,top=False):
    # Arcades turn a complete circle. Each niche has a curved backing
    # well behind its stone arch and a separate inset sash.
    r,z,h,n,w,head=(7.332,40.018,4.413,14,1.092,2.311) if top else (8.032,33.261,6.172,14,1.299,3.238)
    bay=2*r*tan(pi/n)
    m='Limestone'
    p.drum(m,0,0,z-.082,r-.704,h+.099,n=84,c=.677)
    for j in range(n):
        f=p.sub(a=360*j/n)
        g=f.sub(y=r-.378,z=z)
        a=w if not top else w*.833
        t=1.776 if top else 2.765
        y=-.338
        opening(g.sub(0,y,head-t),a,t+.5*a)
        g.spandrel(m,0,0,head,w,.794,h,14,.841)
        for s in (-1,1):
            u=(.5*bay+w)*.5*s
            g.box(m,u,0,0,bay*.5-w+.018,.783,h,c=.846)
            if not top:
                g.box(m,u,.37,0,.242,.259,head,.024,c=.948)
                g.box(m,u,.382,head-.178,.41,.391,.21,.035,c=.804)
                g.box(m,u,.371,0,.397,.415,.197,.024,c=.749)
        g.arch(m,0,.402,head,w,.182,.156,n=16,c=.947)
        g.box(m,0,.172,0,2*w,.503,.52 if not top else .121,c=.718)
    p.mesh.flush()

def ledges(p):
    courses=[(31.294,8.108),(31.547,8.244),(31.778,8.398),(31.829,8.317),
             (32.243,8.446),(32.531,8.729),(32.775,8.973),(33.084,8.982),
             (33.178,8.873),(33.256,8.604),(33.333,8.393)]
    p.lathe('Limestone',0,0,0,courses,96,c=.881,smooth=False)
    p.lathe('Limestone',0,0,0,[(39.041,8.17),(39.188,8.275),(39.559,8.785),
            (39.783,9.037),(39.961,9.067),(40.027,9.014)],96,c=.794,smooth=False)
    for i in range(56):
        f=p.sub(a=360*i/56)
        f.box('Bedrock',0,8.211,31.836,.339,.723,.543,.039,c=.851)
        f.box('Limestone',0,8.267,39.286,.258,.539,.381,.022,c=.761)
    for z,r in ((40.141,.047),(40.681,.043),(41.379,.069)):
        p.ring('Iron',0,0,z,8.883,r,112,6,c=.82)
    for i in range(112):
        f=p.sub(a=360*i/112).sub(y=8.88,z=39.967)
        f.drum('Iron',0,0,0,.043 if i%4 else .087,1.433,n=7)
        if i%4==0:f.round('Bronze',0,0,1.369,.117,.249,8)
        for s in (-1,1):
            f.rod('Iron',(0,0,.736),(.253*s,0,1.286),.024,n=5)
    p.mesh.flush()

def cone(p):
    # The silhouette is the restored conical cap. Finish at the published
    # roof-tip height before adding the distinct gilded finial.
    z=44.569
    r=6.011
    p.lathe('Lead',0,0,0,[(44.031,7.429),(44.217,7.845),(44.439,7.901),
            (44.528,7.832),(z,5.821)],84,smooth=False)
    p.lathe('Lead',0,0,z,[(0,r),(.216,r-.103),(TIP-z,.074)],64,c=.782,smooth=False)
    for i in range(1,13):
        h=z+(TIP-z)*i/13.
        p.ring('Iron',0,0,h,mix(r,.074,i/13.)+.013,.034,64,5,c=.641)
    for j in range(48):
        f=p.sub(a=360*j/48)
        f.rod('BlueGrey',(0,r,z),(0,.079,TIP),.033,n=5,end=.448)
        if j%6==0:
            f.box('Lead',0,3.629,50.141,.716,1.179,1.689,c=.685)
            f.arch('Lead',0,3.659,51.821,.294,1.103,.136,n=8)
            f.box('Char',0,4.224,50.31,.487,.062,1.467,c=.603)
    p.lathe('DullGold',0,0,TIP-.24,[(0,.334),(.338,.21),(.594,.088),
            (.917,.291),(1.324,.136),(1.499,.138),(1.587,.37),
            (2.439,.281),(3.154,.143),(3.292,.068),(4.55,.023)],24)
    p.round('Gilt',0,0,TIP+.315,.487,.934,22)
    for i in range(4):p.round('Gilt',0,0,TIP+3.07+.291*i,.168-.019*i,n=10)

def tower():
    p=Frame(Piece('GalataTower',df=False))
    cylinder(p)
    masonry(p)
    loggia(p)
    loggia(p,True)
    ledges(p)
    cone(p)
    p.mesh.save(False)
    place('GalataTower',(*HILL,SEA+HILL_LEVEL),BEARING,style='LaterGalata')
