"""Bread, raw dough, wood peels and flour. Metric study for the corner bakery.
The tools and the food in use are skinned to the same rig as each baker.
"""
from mason import *
from finishes import noise,norm,writeimage,clone

# Bakery axes: +Y faces the Mese. Z=0 is the stone wearing course.
LOT=(-16.533,9.47,.061,180.)
WIDTH=10.883
DEPTH=8.639
# Local poses are (floor X, floor Y, yaw). A standing actor looks up +Y.
PEOPLE={'Kneader':(3.815,-3.649,78.),
        'OvenHand':(-.016,-5.103,201.),
        'BreadSeller':(-2.636,-4.171,0.),
        'BreadBuyer':(-2.636,-2.993,180.)}
PAIR=PEOPLE['BreadBuyer'][1]-PEOPLE['BreadSeller'][1]
BOARD=.828
COUNTER=.872
OVEN=(.699,-6.407,.933)
def grain_finish():
    if 'HotCrust' in surfaces:return
    n=1024
    if not (TEXTURES/'HotCrust_C.png').exists():
        import cv2
        cv2.setNumThreads(1)
        rng=np.random.default_rng(73185)
        grain=rng.normal(size=(n,n)).astype('f')
        spots=noise(n,64,rng)*.29+noise(n,128,rng)*.28+noise(n,256,rng)*.51+grain*.21
        patch=noise(n,8,rng)*.41+noise(n,16,rng)*.38+noise(n,32,rng)*.26+spots*.33
        bran=np.clip(noise(n,8,rng)*.61+spots*.45+grain*.47-.616,0.,1.)
        pits=np.zeros((n,n),'f')
        for x,y in rng.integers(0,n,(11219,2)):
            cv2.circle(pits,(int(x),int(y)),int(rng.uniform(.8,3.93)),float(rng.uniform(.29,1.)), -1,cv2.LINE_AA)
        pits=cv2.GaussianBlur(pits,(5,5),.991)
        baked=np.clip(patch-.019,-1.36,1.39)
        rough=spots*13.+grain*4.+bran*16.-pits*42.
        rgb=np.stack([187.+28.*baked+rough,107.+37.*baked+rough+28.*bran,48.+20.*baked+rough+44.*bran],2)
        writeimage(TEXTURES/'HotCrust_C.png',rgb)
        writeimage(TEXTURES/'HotCrust_N.png',norm(1.1*patch+.53*spots-.86*pits+.22*grain,.361))
    finish('HotCrust',0xffffff,.837,.0,(.416,.416),colorMap='HotCrust_C',normalMap='HotCrust_N',flour=True)
    finish('Wheaten',0xf1cd91,.717,.0,(.392,.392),normalMap='HotCrust_N')
    finish('Milled',0xf9e9c6,.973,.0,(.251,.251),normalMap='HotCrust_N')
    if 'Pine' in surfaces:
        clone('PeelWood','Pine',[1.419,1.166,.924])
    else:finish('PeelWood',0xad7c4b,.729)
    finish('OvenBand',0x674a35,.571,.417)
    # Nanite, instancing and skeletal meshes have distinct parents in the importer.
    for name in ('HotCrust','Wheaten','OvenBand','PeelWood'):
        surfaces['Held'+name]=dict(surfaces[name],person=True)
def loaf(p,kind=0,raw=False,tone=1.):
    # Broad indented centre, raised break where the bread opens, contact
    # foot and a dark underside. Profile and surface tones vary per batch.
    r=p.rng
    is_ring=kind==2
    rx,ry=[(.147,.141),(.151,.15),(.146,.153),(.151,.157)][kind%4]
    n=96 if kind==1 and not raw else 72
    profile=[(.13,.001),(.64,.001),(.849,.008),(.971,.028),(1.,.046),
             (.962,.068),(.903,.082),(.794,.096),(.641,.105),(.511,.111),(.36,.113),(.239,.108),(.061,.105),(.001,.106)]
    if is_ring:profile=[(.327,.003),(.887,.004),(.993,.024),(1.,.044),(.951,.069),(.82,.084),(.537,.087),(.351,.066),(.267,.041),(.237,.025),(.327,.003)]
    # A flour-dusted break on a naturally blistered crust. Keep the outer
    # radii near the hand contacts, including a quarter-turn on the palm.
    from scipy.interpolate import PchipInterpolator
    count=27 if kind==1 and not raw else 19
    profile=PchipInterpolator(np.arange(len(profile)),profile,axis=0)(np.linspace(0.,len(profile)-1,count))
    for j in range(len(profile)-1):
        def section(k,i):
            radius,z=profile[k]
            s=tau*i/n
            a=s+.37*kind
            phase=(.031*sin(3*a+.311)+.017*cos(4*a)+.009*sin(9*a-.39)+.006*cos(17*a+z*11.))
            furrow=s+.073*sin(7.*s+.4*kind+.37*radius)+.127*cos(2.*s+.43*kind)+.105*radius+.037*cos(25.*radius-3*s)
            groove=(min(abs(cos(furrow)),abs(sin(furrow))) if kind!=1 else abs(sin(3*furrow+.22))*.53)
            strength=max(0.,min(1.,(z-.047)*21.))*min(1.,radius*6)
            cut=0 if is_ring or raw else exp(-(.84*groove/.069)**2)*strength
            torn=0 if is_ring or raw else exp(-((groove-.077)/.073)**2)*strength
            fleck=.5*(1.+sin(131*s+57*radius+.63*sin(s*7)))
            phase+=.0027*sin(39*s-13*radius)+.0013*cos(77*s+9*z)
            # A small loaf turned on the floured board is roundest at
            # the grip. Leave the uneven bloom of the upper crust intact.
            shoulder=min(1.,max(0.,(z-.048)/.052))
            if kind==1:phase*=.106+.893*shoulder**2
            x=rx*cos(s)*radius*(1.+phase-.045*cut)
            y=ry*sin(s)*radius*(1.+phase-.044*cut)
            change=.044*sin(3*s)*radius+.028*cos(5*s+.34)*radius+.021*sin(9*s+.11)*(radius**.76)
            if kind==1:change*=.209+.791*shoulder
            h=z*(1.+change)-.0167*cut
            h+=.0057*torn*(.7+.84*fleck)-.0028*cut*fleck
            dust=(.41+.176*cos(31.*s+43.*radius)+.17*sin(23*radius+6.*s)+.217*sin(3.521*s+kind))**2
            colour=(.543 if z<.026 else .739 if z<.066 else .939)+.232*cut+.053*sin(11*s)+.065*cos(7*s+.38*kind)
            c=shade(min(.987,tone*colour),-.139*cut)
            if not raw:
                c=shade(min(.986,tone*(colour-.357*torn+.093*dust+.112*fleck)),-.118*cut-.096*dust,
                        min(.916,.553*dust+.76*cut*(.387+.613*fleck)))
            return (x,y,h),c,(.5+x/.353,.5+y/.353-z*.67)
        for i in range(n):
            v,c,t=zip(*[section(*pair) for pair in [(j,i),(j,i+1),(j+1,i+1),(j+1,i)]])
            p.face('Wheaten' if raw else 'HotCrust',v,c,uv=t)
    if raw:return
    if kind==0:
        u=p.sub(0,0,.103,11 if kind==3 else 0.)
        u.drum('HotCrust',0,0,-.019,.036,.024,24,c=.53,b=.002)
        u.ring('Wheaten',0,0,.005,.033,.00184,24,5,c=.828)
        for a in (0,90):u.sub(a=a).box('Wheaten',0.,0.,.004,.048,.007,.003,.001,c=.849)
    if kind in (1,2):
        for j in range(89):
            a=r.uniform(0,tau)
            d=r.uniform(.51,.798)
            z=np.interp(d,[.51,.642,.794],[.111,.105,.096]) if not is_ring else np.interp(d,[.51,.798],[.087,.084])
            z*=1.+.044*sin(3*a)*d+.028*cos(5*a+.34*kind)*d+.021*sin(9*a+.11)*(d**.76)
            if kind==1 and abs(sin(3*a+.22))<.32:continue
            q=p.sub(d*rx*cos(a),d*ry*sin(a),z-.0006,r.uniform(0,180))
            q.rod('Wheaten',(-.0027,0,0),(.0026,0,.001),.00151,c=.741,n=5,end=.467)
def peel(f):
    # Blade centre at origin. A long flat taper folds into the handle.
    f.rod('PeelWood',(0.,-1.873,.049),(0.,-.152,.031),.018,n=17,end=1.34)
    f.rod('PeelWood',(0.,-1.912,.049),(0.,-1.811,.049),.022,n=16,end=.879)
    for j in range(4):f.rod('OvenBand',(0.,-.357-.011*j,.033),(0.,-.364-.011*j,.033),.025,n=13)
    outline=[(0.,.24),(-.104,.225),(-.168,.174),(-.185,.128),(-.185,-.117),(-.146,-.185),
             (-.086,-.196),(-.042,-.261),(-.032,-.337),(.032,-.337),(.042,-.261),(.086,-.196),
             (.146,-.185),(.185,-.117),(.185,.128),(.168,.174),(.104,.225)]
    f.floorpoly('PeelWood',outline,.024,.022,.814)
    for j in (-1,1):
        f.box('PeelWood',j*.082,-.003,.022,.004,.368,.003,.001,c=.512,grain=2)
        f.drum('OvenBand',j*.026,-.249,.023,.006,.003,9)
def stock():
    grain_finish()
    for k in range(4):
        p=Frame(Piece('BreadBatch'+str(k),df=False))
        loaf(p,k,tone=[1.,.981,.913,.733][k])
        p.mesh.save(False)
    p=Frame(Piece('Unbaked',df=False));loaf(p,0,True)
    p.mesh.save(False)
