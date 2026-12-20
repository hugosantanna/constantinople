"""A walk into the civic and palace precinct south-east of Hagia Sophia.

Procopius gives an order for the Senate and the vaulting scheme of the
Chalke. Their 1150 survival, position, dimensions and finishes are hypotheses.
Walk west out of the Senate, then south through the open bronze leaves.
"""
from verger import *
from functools import partial
import civic_fittings as civic
bench=partial(civic.seat,style='Lane')
from civic_stone import council_path,gate_path
from vaulting import strip
import mosaic
import courtlight
from forum import patterned_square
from finishes import cv2,writeimage,noise,norm,maps,scanned
COURT=-.343
SENATE=(48.86,94.18,COURT+.72,90)
GATE=(47.8,138.07,COURT+.045,180)
def paving_cut():
    """Warm limestone street blocks, with minor surface pitting in shallow
    raking light. Two scans from Poly Haven. Reduce the deep cracks in the
    outdoor rock, add worn surface grain, use one repeat larger than the slab.
    """
    name='AbbeyStone'
    if not (TEXTURES/(name+'_M.png')).exists():
        rng=np.random.default_rng(681225)
        def read(asset,slot):
            a=cv2.imread(str(next((ART/'PublicDomain'/asset).glob('*_'+slot+'_2k.jpg'))))
            return cv2.cvtColor(a,cv2.COLOR_BGR2RGB).astype('f')
        a,b='marble_rock_02','clay_floor_001'
        rock=read(a,'Diffuse')
        clay=read(b,'Diffuse')
        g=cv2.cvtColor(rock,cv2.COLOR_RGB2GRAY)
        c=cv2.cvtColor(clay,cv2.COLOR_RGB2GRAY)
        n=len(c)
        broad=noise(n,8,rng)
        crack=np.clip(.034*(g.mean()-g)-2.249,0.,1.)
        dust=.2*noise(n,256,rng)+.61*noise(n,64,rng)+.301*broad
        pores=rng.normal(0.,.816,(n,n)).astype('f')
        col=171.+(c-c.mean())*.884+np.maximum((g-g.mean())*.417,-56.)+dust*5.26+2.47*pores
        tone=np.array([1.034,.995,.928],'f')
        writeimage(TEXTURES/(name+'_C.png'),np.clip(col,92.,211.)[:,:,None]*tone)
        h=read(b,'nor_dx')
        h[:,:,:2]=127.5+(h[:,:,:2]-127.5)*.695+(read(a,'nor_dx')[:,:,:2]-127.5)*.182
        h[:,:,2]=np.sqrt(np.maximum(0.,127.5**2-np.square(h[:,:,:2]-127.5).sum(axis=2)))+127.5
        writeimage(TEXTURES/(name+'_N.png'),h)
        writeimage(TEXTURES/(name+'_M.png'),np.stack((.982-.133*crack,.663+.091*dust+.027*pores+.04*crack,0.*g),2)*255.)
    maps(name,.941,0.,(4.517,4.517))
    clone('FadedStep',name,[1.053,1.021,.983],rough=.823)
    clone('SlabLight','Proconnesian',[.747,.759,.744],rough=1.321)
    clone('SlabGrey','Limestone',[.753,.821,.927],rough=1.179)
    scanned('SmallGrey','cobblestone_floor_03',(2.361,2.361),rough=.873)
def paved(p,q,x0,x1,y0,y1,z=0.,inline=True):
    # A traverse of large flags interspersed with veined repairs. Offsets and
    # stains break up the long joint lines. Marbles are inset, not overlays
    # from other pavements. A narrow runnel follows the outer walk.
    rng=p.rng
    w=x1-x0;d=y1-y0
    p.slab('Mortar',x0+w*.5,y0+d*.5,z-.046,w,d,.546,c=.512)
    q.slab('Collision',x0+w*.5,y0+d*.5,z,w,d,.544)
    n=round(w/1.317)
    for i in range(n):
        width=w/n;x=x0+(i+.5)*width
        left=y0
        while left<y1-.001:
            l=rng.uniform(.942,2.681) if left!=y0 else rng.uniform(.711,1.721)
            if left+l>y1-.72:l=y1-left
            y=left+l*.5
            m=rng.choices(['AbbeyStone','FadedStep','SlabLight','SlabGrey'],[62,24,6,8])[0]
            c=rng.uniform(.752,.887)+.042*sin(x*.268+1.241)*sin(y*.637)
            if i==0 or i==n-1:c*=.721
            a=p.sub(x,y,z,rng.choice([0,0,90,180]))
            ww,dd=(l,width) if abs(a.a-p.a-90.)<.5 else (width,l)
            a.slab(m,0,0,rng.uniform(-.008,.005),ww-.012,dd-.012,.148,.012,c=shade(c,rng.uniform(-.033,.029)),chip=rng.uniform(.614,1.186),offset=True)
            left+=l
        if i%7==0:p.mesh.flush()
    if inline:
        for x in [1.932,2.12]:
            p.slab('Verde' if x<2 else 'SlabLight',x0+x,(y0+y1)*.5,z+.009,.183,d-.017,.092,.005,c=.782)
def platform(p,q,w,d,n=5,rise=.144,run=.392,material='Proconnesian'):
    # Cut individual nosing stones. Joints turn the corners without coincident
    # planes. Use a simple contiguous stair for walking and footstep traces.
    for i in range(n-1,-1,-1):
        W=w+i*run*2;D=d+i*run*2;z=-i*rise
        q.slab('Collision',0,0,z,W,D,rise+.09)
        p.slab('Mortar',0,0,z-.042,W-.063,D-.063,rise+.143,c=.717)
        for j in range(4):
            width,depth=(D,W) if j%2 else (W,D)
            length=width-(2*run if j%2 else 0.)
            u=p.sub(a=j*90)
            count=round(length/1.473)
            for k in range(count):
                x=length*((k+.5)/count-.5)
                u.slab(material,x,(depth-run)*.5,z,length/count-.008,run-.006,rise+.035,.013,c=p.rng.uniform(.705,.964),chip=.981,offset=True)
    p.slab('PaleFlags',0,0,-.006,w-2*run+.012,d-2*run+.017,.166,.008,c=.863)
def anthemion(p,w,z,k=1.,palette=0):
    # A moulded entablature with dentils and a braided border. The centre
    # of the bearing is at Y=0. The viewer faces it from +Y.
    a=p.sub(z=z,k=k)
    w/=k
    for m,d,b,h in [('Limestone',1.693,-.085,.311),('Chalk',1.801,.211,.216),('Black',1.871,.419,.067),('MarbleCut',1.924,.474,.133),('Pavonazzetto' if not palette else 'Verde',1.662,.589,.537),('Giallo',1.886,1.115,.087),('Proconnesian',1.936,1.182,.158),('Limestone',1.767,1.312,.251),('Chalk',2.148,1.547,.176),('MarbleCut',2.274,1.707,.147)]:
        a.box(m,0,0,b,w+.099*d,d,h,.017,c=.893,chip=.551,offset=True)
    n=round(w/.361)
    for side in [-1,1]:
        for j in range(n):
            x=w*((j+.5)/n-.5)
            a.box('Chalk',x,side*.948,1.314,.217,.196,.253,.022,c=.91,offset=True)
            if j%2:
                a.rod('Giallo',(x,side*.786,.868),(x,side*.883,.868),.063,n=10)
        civic.laurel(a.sub(y=side*.822,a=0 if side==1 else 180),w-.05,.612,'BlueSmalt' if not palette else 'RedSmalt',.923)
def senate_house():
    import council
    p,q=point_pair('GreatSenate',*SENATE)
    width,d,height=council.WIDTH,council.LENGTH,council.HEIGHT
    council.facade(p,q)
    for i in (-1,1):
        a,b=inset(p,q,i*width*.5,-d*.5,0,-i*90)
        council.returns(a,b,d)
    council.returns(*inset(p,q,0,-d,0,180),width,back=True)
    p.box('Limestone',0,-d*.5,height-.119,width+.691,d+.779,.598,.054,c=.826)
    hipped_roof(p.sub(y=-d*.5),width,d,height+.406,.531,.372,.314,'Tiles',1)
    p.arch('Lead',0,.18,13.222,11.51,.641,.352,n=91,rise=4.903)
    platform(p.sub(y=5.783),q.sub(y=5.783),26.086,13.762,material='Chalk')
    # A stone key and green tablets continue from the portico into the chamber.
    for i in range(3):council_path(p,0,2.596+3.718*i,.025,3.575,'Pavonazzetto' if i%2 else 'Chalk')
    for s in [-1,1]:
        for j in range(5):
            banded_floor(p,s*6.412,1.421+j*2.392,.008,7.176,2.379,'Chalk','Verde','Pavonazzetto')
        for x,m,w in [(1.967,'Black',.071),(2.296,'Giallo',.601),(2.627,'Verde',.122)]:
            p.slab(m,x*s,6.472,.02,w,11.85,.082,.012)
        bench(p,q,s*6.27,1.476,.021,0)
        courtlight.standard(p,q,s*3.893,1.141,.018,power=1.692)
        for t in [-1,1]:pots(p,s*6.27+t*1.538,1.357,.013,0 if t<0 else 2,'Fern',1.297,int(s*41+t*6))
    paired(p,q)
    council.chamber()
def colonnade():
    p,q=point_pair('SixColumns',*SENATE)
    # Procopius Buildings I.10. Two giant pale columns beside the facade,
    # four more in a row in front. Shallow curved roof on marble beams.
    shaft=11.448;spring=13.222;rise=4.24
    surfaces['SenateWhite']=dict(surfaces['Chalk'],metres=[4.861,8.172],fine=True)
    key=civic.senate_column('MarbleOfSenate',.692,shaft,'SenateWhite','MarbleCut',porch=True)
    for y,seq in [(10.927,(-3,-1,1,3)),(1.553,(-3,3))]:
        for i in seq:
            x=i*3.637
            p.instance(key,x,y,0,90*((i+3)//2+int(y<5)))
            supports(q,x,y,-.041,.703,shaft)
            q.box('Collision',x,y,-.018,2.232,2.232,.475)
            q.drum('Collision',x,y,.447,1.001,.55,n=20)
            if y>5.:
                for k in range(4):
                    a=p.sub(x,y,0,90*k)
                    a.box('MarbleCut',0,1.098,.194,2.171,.158,.093,.014,c=.776,chip=.917)
    # Two lead-lined gutters. Keep the middle free of unused pedestals.
    anthemion(p.sub(0,10.916),23.734,shaft)
    p.slab('Lead',0,10.919,spring+.162,23.821,2.147,.092,.024,c=.822)
    for s in (-1,1):
        a=p.sub(s*11.528,0,spring+.102)
        a.box('Lead',0,5.459,0,.631,11.211,.089,.017,c=.73)
        a.box('Lead',s*.301,5.469,.065,.094,11.259,.244,.017,c=.78)
        a.box('MarbleCut',0,11.446,-.055,.815,1.61,.327,.025)
        a.box('Lead',0,12.327,.243,.477,1.144,.063,.014)
        for t in (-1,1):a.box('Lead',t*.219,12.327,.271,.054,1.144,.198,.014)
        a.box('Pavonazzetto',0,11.498,.266,.552,.661,.226,.014)
    for s in [-1,1]:
        a=p.sub(10.907*s,5.023,0,s*90)
        anthemion(a,10.196,shaft,1.,1)
        for y in [3.166,6.727,9.911]:
            p.rod('Bronze',(10.919*s,y,shaft-.233),(10.919*s,y,shaft+.084),.077,n=8)
            courtlight.hang(p,s*10.917,y,shaft-.219,4.641,'Flask',1.76,1.463)
    # Shallow transverse vault. Piers and upper mouldings remain visibly
    # separate behind its curved reveal. Lead sheets overlap in the gutters.
    roof=p.sub(y=5.531)
    barrel(roof,21.83,11.467,spring,rise,'Chalk',90)
    coffers(roof,spring,rise)
    roof.arch('OldBrick',0,0,spring,10.993,11.485,.691,.82,n=90,rise=rise+.093)
    for y in [-4.786,-1.532,1.532,4.553,5.781]:
        hair=abs(y-5.781)<.07
        roof.arch('Verde' if not hair else 'Proconnesian',0,y,spring-.022,10.696,.512 if not hair else .64,.586,n=90,rise=rise-.201)
        roof.arch('Giallo',0,y,spring,10.64,.206,.261,n=90,rise=rise-.256)
        for s in [-1,1]:roof.arch('Black',0,y+s*.189,spring,10.65,.071,.136,n=90,rise=rise-.237)
    roof.arch('Lead',0,0,spring,11.626,11.739,.191,n=84,rise=rise+.706)
    for j in range(15):roof.arch('Lead',0,-5.416+j*.78,spring,11.793,.023,.057,n=81,rise=rise+.871)
    roof.voussoirs('Chalk',0,5.945,spring,10.773,.576,.863,45,'Pavonazzetto',3,.91,rise-.203)
    roof.arch('Giallo',0,6.21,spring,10.778,.25,.118,n=88,rise=rise-.203)
    roof.arch('MarbleCut',0,6.117,spring,11.624,.381,.26,n=87,rise=rise+.642)
    for s in [-1,1]:
        courtlight.hang(p,s*4.408,5.551,17.291,5.743,'Rails',1.562,1.266)
    paired(p,q)
def chalkites(p,width,thick,bottom,top):
    inject('Panel_Chalkites_C',ART/'Original'/'Chalkites.png')
    mosaic.register('Chalkites')
    mosaic.gate(p,width,thick,bottom,top)
def gate_portal(p,q,front=True):
    # Faces +Y. Both ends of the longer axis have gates. The inner leaves
    # swing toward the domed hall, leaving the centreline open.
    width=19.91
    clear=7.513 if front else 5.608
    rise=5.706 if front else 7.48
    high=16.578
    thick=1.547
    if front:
        impost=10.247
        p.spandrel('PaleBrick',0,0,rise,clear*.5,thick,impost,42,c=.814)
        p.arch('GoldVault',0,0,rise,clear*.5-.103,thick+.027,.137,n=57)
        for s in [-1,1]:
            a=p.sub(y=.771*s,a=0 if s==1 else 180)
            a.arch('Black',0,.042,rise,clear*.5-.111,.165,.723,n=44)
            a.voussoirs('Pavonazzetto',0,.139,rise,clear*.5-.139,.339,.621,37,'Verde',3,.876,gap=.014)
            a.arch('Giallo',0,.311,rise,clear*.5-.144,.078,.087,n=47)
            a.arch('Proconnesian',0,.134,rise,clear*.5+.463,.267,.156,n=43)
        p.slab('Porphyry',0,0,.023,clear+.525,thick+1.164,.181,.021,c=.854,chip=.816)
        q.slab('Collision',0,0,.026,clear+.535,thick+1.169,.214)
        chalkites(p,clear,thick,impost,high)
        for s in [-1,1]:
            a=p.sub((clear*.5+.627)*s,.167)
            a.box('Proconnesian',0,0,-.268,1.371,2.474,5.837,.043,c=.91,chip=.418)
            a.box('Pavonazzetto',0,0,-.131,1.602,2.541,1.147,.027,c=.8)
            for h,w,m in [(.263,1.638,'Verde'),(.947,1.644,'Giallo'),(1.09,1.527,'Chalk'),(5.142,1.557,'Pavonazzetto'),(5.367,1.61,'Giallo'),(5.503,1.873,'MarbleCut')]:
                a.box(m,0,0,h,w,1.132+w,.208,.026,c=.952)
            q.box('Collision',(clear*.5+.627)*s,.154,-.356,1.51,2.554,5.947)
            panel(a,0,1.239,1.41,1.215,3.63,'Chalk','Giallo','Verde')
            civic.tablet(a,0,1.331,3.477,.323,'Proconnesian','Porphyry')
    else:
        civic.portal(p,q,clear,rise,thick,True,'Chalke','BronzeDoor',True)
        p.box('GoldVault',0,0,rise-.079,clear+.028,thick,high-rise+.084)
        blind_arch(p,0,.801,8.612,4.697,5.456,'Proconnesian','Porphyry',1)
        civic.tablet(p,0,.973,11.188,1.655,'Gilt','Verde',12)
        for s in [-1,1]:courtlight.standard(p,q,(clear*.5+1.372)*s,1.797,.026,24*s,1.694)
    for s in [-1,1]:
        dx=(width-clear)/2
        x=s*(width+clear)*.25
        a=p.sub(x)
        a.box('RedBrick' if front else 'PaleBrick',0,0,-.747,dx+.004,thick,high+.747,c=.848)
        q.box('Collision',x,.076,-.511,dx,thick+.331,high+.519)
        for f in [1,-1]:
            b=a.sub(y=f*thick*.5,a=0 if f>0 else 180)
            if f==-1 or not front:
                revet(b,dx-.01,8.361,'Cipollino','Porphyry',seed=73+s*4+int(front))
                civic.laurel(b,dx,8.337,'BlueSmalt')
                blind_arch(b,0,.038,9.318,2.819,4.203,'Giallo','GoldVault')
                civic.tablet(b,0,.142,11.603,.877,'Verde','RedSmalt')
            else:
                a1=b.sub(.509*s,.098)
                a1.box('Blocks',0,0,-.512,dx-1.,.442,1.91,.023,c=.789)
                blind_arch(a1,0,.069,1.579,2.937,5.752,'Limestone','Pavonazzetto')
                civic.tablet(a1,0,.222,4.483,1.062,'Gilt','Porphyry',10)
                blind_arch(a1,0,.083,9.541,3.018,4.892,'Proconnesian','Dark',2,True)
                for h in [1.199,7.604,8.236,14.873]:bands(a1,dx-1.,h,.119,.248,1.)
                a1.box('OldBrick',2.397*s,.116,-.441,1.218,.942,high+.451,.026,c=.854)
                a1.box('Blocks',2.397*s,.153,-.398,1.539,1.031,1.884,.029,c=.757)
                for h in [1.246,3.688,7.599,10.266,13.023,15.204]:
                    a1.box('Limestone',2.397*s,.26,h,1.33,1.125,.232,.022,c=.853)
                a1.instance(civic.shaft('CourtVeined'),-1.75*s,1.102,0,k=1.036)
                supports(q,x+(.509-1.75)*s,1.977,0,.352,5.677)
                a1.box('Proconnesian',-1.75*s,.441,5.588,1.343,2.411,.375,.032)
                a1.box('Lead',-1.75*s,.493,5.955,1.453,2.581,.097,.015)
                drape(a1,-1.757*s,1.039,8.737,1.104,2.391,'Cinnabar',1)
                for e in [-1,1]:
                    a1.rod('Iron',(-1.757*s+e*.619,0.,8.777),(-1.757*s+e*.619,1.099,8.777),.039,n=7)
                    a1.rod('BronzeEdge',(-1.757*s+e*.619,0.,8.186),(-1.757*s+e*.619,.986,8.783),.024,n=7)
    if front:
        for s in [-1,1]:
            p.rod('BronzeDoor',(s*2.689,.631,12.419),(s*2.689,1.891,12.419),.061,n=9)
            p.rod('Bronze',(s*2.689,.774,11.572),(s*2.689,1.826,12.426),.032,n=7)
            courtlight.hang(p,s*2.689,1.739,12.499,11.434,'Flask',2.446,1.571)
    if front:
        a=p.sub(y=.789)
        decorated_rim(a.sub(y=.547),width,16.038,1.149)
        hipped_roof(a.sub(y=-1.258),width+.416,3.723,16.517,.43,.479,.162,'TileShade',1)
def gate_wing(p,q,s):
    # Two windows to each short back passage, above the marble dado. Local
    # Y is the outward normal. Colour stops short of the sills.
    a,b=inset(p,q,9.023*s,0.,0.,-s*90)
    w=24.191;thick=1.774;high=16.573
    a.box('PaleBrick',0,0,-.693,w,thick,9.286,c=.861)
    b.box('Collision',0,0,-.732,w,thick+.132,high+.772)
    for i in range(5):
        f=a.sub((i-2)*w/5)
        wid=2.651 if i in [0,4] else 3.337
        real_window(f,wid,thick,8.535,2.277,1.055,2,'OldBrick','MarbleCut',high,'CloudGlass','RedBrick',True,True)
        for s0 in [-1,1]:
            f.box('OldBrick',s0*(w/5+wid)*.25,0.,8.321,(w/5-wid)*.5+.016,thick,high-8.321,c=.842)
        outside=f.sub(y=.88)
        feet(outside,w/5,791+i)
        blind_arch(outside,0,.038,1.515,2.621,4.993,'Proconnesian','Verde',1)
        civic.tablet(outside,0,.143,3.825,.759,'Giallo','Porphyry')
        for z in [.83,6.751,7.982,12.632,14.635]:
            bands(outside,w/5,z,.044,.317,1.129)
        f.box('PaleBrick',w/10-.279,.879,-.341,.627,.79,high+.452,.023,c=.806)
        f.box('Rubble',w/10-.279,.978,-.324,.728,.847,1.459,.026,c=.822)
        for z in range(1,16,2):
            f.box('Limestone',w/10-.279,.977,z,.771,.879,.203,.018,c=.816)
        inside=f.sub(y=-.896,a=180)
        revet(inside,w/5,7.86,'Pavonazzetto','Verde',seed=i*9+s)
        civic.laurel(inside,w/5,7.748,'RedSmalt',1.139)
        if 1<=i<=3:
            for k in [-1,1]:panel(inside,k*1.112,.096,1.013,2.143,2.773,'Proconnesian','Giallo','Cipollino')
            bench(f,b.sub((i-2)*w/5),0,-1.682,.021,180)
        f.box('GoldVault',0,-.888,12.274,w/5,.113,4.134)
    decorated_rim(a.sub(y=1.036),w,16.028,1.247)
    hipped_roof(a.sub(y=.033),w,2.11,16.609,.561,.451,.19,'Tiles',1)
    a.mesh.flush()
CAP_BASE=2.246
CAP_RISE=2.731
CAP_SKIN=.924

def mosaic_drum(p,r,spring):
    # Four spherical triangles connect the springing of the high arches
    # to the circular drum. Two cut lines of blue glass mark each seam.
    n=22;l=30
    for axis in range(4):
        a=p.sub(a=axis*90)
        def course(f,j):
            h=r*f;rr=sqrt(2*r*r-h*h)
            lo=acos(min(1.,r/rr))
            return circle(0,0,rr,lo+(pi*.5-2*lo)*j/l,spring+h)
        for i in range(n):
            lo=sin(i/n*pi*.5);hi=sin((i+1)/n*pi*.5)
            for j in range(l):
                args=[(lo,j),(hi,j),(hi,j+1),(lo,j+1)]
                if not i:args.pop(-1)
                pts=[course(u,v) for u,v in args]
                m='BlueSmalt' if j in (0,l-1) else 'RedSmalt' if j in (2,l-3) else 'GoldVault'
                if 7<=j<=22:
                    d=(abs(j-14.5)+abs(i-10.5)*1.367)
                    if 6<d<8:m='GreenSmalt'
                    if d<5.7:m='BlueSmalt'
                    if d<4.9 and (abs(j-14.5)<1.8 or abs(i-10.5)<1.1):m='GoldVault'
                a.face(m,pts,.962,[((v[1]-v[0])*.81,-v[2]) for v in pts],[unit(minus((0,0,spring),v)) for v in pts])
    z=spring+r
    for j,(h,m,rad) in enumerate([(0,'Chalk',.211),(.148,'Black',.217),(.222,'Proconnesian',.298),(.404,'Giallo',.281),(.553,'Verde',.315)]):
        p.ring(m,0,0,z+h,r+.183,rad,96,9)
    # A low ventilated curb above the vaults. The gold setting and the
    # rectangular windows sit inside the square parapet. For the evidence
    # for the curve and the uncertainties of the roof, see EasternWalk.md.
    from finishes import clone
    clone('GateCopper','Bronze',(.431,.639,.821))
    n=24
    face=2*(r+.561)*tan(pi/n)+.189
    for j in range(n):
        a=p.sub(a=360*j/n).sub(y=r+.554,z=z)
        a.box('OldBrick',0,0,.047,face,1.134,1.157,c=.846)
        a.box('Chalk',0,.041,.997,face+.063,1.319,.183,.028,c=.921)
        a.box('GoldVault',0,-.493,.575,face-.079,.213,.607)
        a.box('PaleBrick',0,.038,1.939,face+.009,1.12,.316,c=.839)
        a.box('Giallo',0,-.477,1.94,face,.214,.156,.028)
        a.box('GateCopper',0,.081,2.148,face+.087,1.331,.136,.01)
        a.box('Bronze',0,.723,2.115,face+.094,.084,.113,.009)
        for s in (-1,1):
            a.box('MarbleCut',s*(face*.25+.282),0,1.151,face*.5-.564,1.144,.82,.016,c=.882)
            a.box('GoldVault',s*(face*.25+.282),-.525,1.151,face*.5-.575,.114,.827)
        for m in range(4):
            x=(m-1.5)*.274
            a.box('HighGlass',x,0,1.177,.257,.021,.749,c=.911)
            a.box('Bronze',x-.136,0,1.172,.031,.091,.787,.004)
            for s in (-1,1):
                a.rod('Bronze',(x-.134,s*.045,1.481),(x+.134,s*.045,1.759),.016,n=5)
                a.rod('Bronze',(x-.134,s*.045,1.759),(x+.134,s*.045,1.481),.016,n=5)
    for j in range(4):
        a=p.sub(a=j*90.)
        a.box('OldBrick',0,7.992,17.17,16.401,.354,.594,c=.827)
        a.box('Limestone',0,7.992,17.679,16.477,.464,.171,.019,c=.862)
        a.box('GateCopper',0,7.992,17.831,16.573,.508,.076,.011)
        for k in range(19):
            u=a.sub((k-9)*.848,8.19,17.428)
            u.profile('MarbleCut',[(-.21,0.),(0.,-.167),(.21,0.),(0.,.167)],0.,.076,c=.881)
    # Fill the four exposed haunches between the ledge and circular
    # curb. A ring alone leaves the square corners open to the sky.
    for j in range(4):
        a=p.sub(a=90*j)
        rr=r+.408
        edge=[(rr*sin(k*pi/48.),rr*cos(k*pi/48.)) for k in range(-12,13)]
        # One continuous surface per quadrant avoids overlapping lead
        # strips and the dark rectangular artefacts at their mitres.
        a.floorpoly('Lead',edge+[(8.228,8.228),(-8.228,8.228)],17.218,.176,c=.877)
        for k in range(-5,6):
            x=1.295*k
            first=max(abs(x)+.066,sqrt(max(0.,(r+.938)**2-x*x)))
            a.rod('Lead',(x,first,17.22),(x,7.891,17.22),.027,n=7)
        a.rod('Lead',(4.494,4.494,17.224),(7.882,7.882,17.224),.036,n=8)
    p.ring('Giallo',0,0,z+CAP_BASE,r,.173,n=96)
    # Procopius supports a vaulted gate and triumphal decoration beneath
    # it. The roof treatment, lattice and 1150 survival are conjectural.
    curved_cap(p,z+CAP_BASE,r,CAP_RISE,128,44,'GateCopper','GoldVault',thickness=CAP_SKIN,seams=24,art='Triumph')
    p.ring('BlueSmalt',0,0,z+CAP_BASE+.175,r-.039,.091,128,9)
    p.ring('RedSmalt',0,0,z+CAP_BASE+.298,r-.067,.047,128,8)
    top=z+CAP_BASE+CAP_RISE+CAP_SKIN
    p.lathe('GateCopper',0,0,top-.077,[(0,.765),(.098,.72),(.168,.528),(.184,.097)],n=32)
    p.drum('Bronze',0,0,top+.077,.154,.052,n=18)

def gates():
    p,q=point_pair('Chalke',*GATE)
    p.slab('Black',0,0,-.046,18.669,25.791,.251,c=.83)
    q.slab('Collision',0,0,.003,18.667,25.784,.343)
    for i in range(7):
        for j in range(5):
            x=(j-2)*3.334;y=(i-3)*3.44
            if j==2 or i==3:
                gate_path(p,x,y,.006,3.324,(i+j)%2==1)
            else:
                banded_floor(p,x,y,.003,3.322,3.423,'Cipollino' if j in [1,3] else 'Pavonazzetto','Verde','Giallo')
    for s in [-1,1]:
        gate_portal(*inset(p,q,0,s*12.071,0,0),front=s>0)
        gate_wing(p,q,s)
    paired(p,q)
    p,q=point_pair('ChalkePiers',*GATE)
    spring=10.677;r=5.431;side=2.778
    pos=r+side*.5
    for i in range(4):
        a,b=inset(p,q,0,0,0,90*i)
        f=a.sub(pos,pos)
        f.box('Limestone',0,0,-.586,side,side,spring+.716,.024,c=.938)
        b.box('Collision',pos,pos,-.388,side+.317,side+.319,spring+.493)
        for k in range(4):
            h=f.sub(a=k*90).sub(y=side*.5)
            revet(h,side+.091,8.476,'Pavonazzetto','Verde',seed=k-3*i)
            for l in range(2):
                w=1.196
                panel(h,(l-.5)*1.235,.076,1.018,w,2.617,'Chalk','RedMarble','Cipollino')
            panel(h,0,.071,4.31,2.491,2.357,'Giallo','Proconnesian','Porphyry')
            civic.tablet(h,0,.14,5.463,.683,'Chalk','Verde',12)
            civic.laurel(h,side+.224,8.482,'RedSmalt',1.17)
            h.box('Verde',0,.019,9.076,side+.184,.314,1.015,.027,c=.876,offset=True)
            bands(h,side+.434,9.946,.093,.517,1.922)
        # Four main arches. The barrel at each end continues to the doors.
        a.arch('PaleBrick',0,pos,spring,r,side+.018,.643,n=52)
        a.arch('GoldVault',0,pos,spring,r-.106,side+.031,.237,n=54)
        for step,m in [(-.801,'BlueSmalt'),(-.684,'Giallo'),(0.,'RedSmalt'),(.684,'Giallo'),(.801,'BlueSmalt')]:
            a.arch(m,0,pos+step,spring,r-.139,.076 if step else .31,.192,n=57)
        a.spandrel('OldBrick',0,pos,spring,r+.591,side,spring+r+1.049,n=56,c=.863)
        a.box('OldBrick',pos,pos,spring,side,side,spring+r+1.049-spring,c=.846)
        a.voussoirs('Pavonazzetto',0,r,spring,r-.291,.331,.436,39,'Giallo',5,.978)
        a.arch('BlueSmalt',0,r-.037,spring,r+.147,.221,.152,n=52)
        a.arch('GreenSmalt',0,r-.027,spring,r+.274,.161,.13,n=49)
        if i%2==0:
            a.arch('RedBrick',0,9.69,spring,r,3.161,.681,n=54)
            a.arch('GoldVault',0,9.688,spring,r-.086,3.164,.228,n=57)
            a.arch('BlueSmalt',0,9.727,spring,r-.113,.367,.253,n=57)
            roof=a.sub(y=9.662)
            roof.arch('Lead',0,0,spring,r+.634,3.216,.14,n=55)
            for l in range(7):roof.arch('Lead',0,-1.46+.49*l,spring,r+.764,.029,.058,n=52)
            for s in [-1,1]:
                x=pos*s
                a.box('PaleBrick',x,9.713,spring,side,3.238,spring+r+.382-spring,c=.821)
                a.arch('Proconnesian',0,11.202,spring,r-.187,.254,.325,n=51)
                a.sub(x,9.717,0,90).arch('Pavonazzetto',0,0,spring,1.517,side,.593,n=24,rise=2.399)
                a.sub(x,9.717,0,90).arch('GoldVault',0,0,spring,1.433,side+.055,.186,n=25,rise=2.326)
                courtlight.hang(a,x,9.736,spring+.013,3.584,'Flask',2.213,1.273)
        courtlight.hang(a,0,6.613,15.943,5.217,'Hexagon',1.291,1.258)
        p.mesh.flush()
    # Inner surface of the dome and facade of the drum.
    mosaic_drum(p,r,spring)
    # Keep the central subject clear from below. Both chains terminate
    # on the curved soffit at the same radius.
    x=3.834
    apex=spring+r+CAP_BASE+CAP_RISE*sqrt(1.-(x/r)**2)
    for sign in (-1,1):
        courtlight.hang(p,x*sign,0,apex+.032,7.433,'Hexagon',1.67,1.486)
    lamp(p.pt(.34,.091,18.741),'SkyFill',1284,777,5350)
    paired(p,q)
def stoa_back(p,q,n,openings,step=4.75,style=0,omit=()):
    # Treat the blank side of each of the long walks. Edge relief, small
    # sherds of stripped plaster and a stepped drip band tie it to the street.
    for j in range(n):
        if j in omit:continue
        x=(j+.5-n*.5)*step
        a,b=inset(p,q,x,0)
        if j in openings:
            for s in [-1,1]:
                a.box('Blocks',s*(step*.5-.081),.138,-.16,.583,.582,.848,.021,c=.797)
                a.box('Pavonazzetto',s*(step*.5-.081),.098,.598,.523,.458,3.311,.014,c=.936)
                a.box('MarbleCut',s*(step*.5-.081),.154,3.752,.771,.645,.29,.031,c=.966)
                b.box('Collision',s*(step*.5-.079),.081,-.167,.543,.432,4.156)
            a.voussoirs('Proconnesian',0,.095,3.983,step*.5-.187,.363,.497,27,'Verde',3,gap=.014)
            a.arch('Giallo',0,.132,3.983,step*.5+.336,.22,.118,n=37)
            a.box('RedBrick',0,-.271,6.817,step+.228,.869,2.344,c=.797)
            bands(a,step+.422,6.883,.168)
            for s in [-1,1]:civic.tablet(a,1.716*s,.126,6.301,.282)
            for s in (-1,1):
                a.rod('BronzeEdge',(s*1.942,0,3.169),(s*1.942,.791,3.578),.039,n=8)
                a.rod('BronzeDoor',(s*1.942,0,3.611),(s*1.942,.841,3.611),.069,n=9)
                courtlight.hang(a,s*1.942,.714,3.66,2.422,'Hood',2.356,1.163)
        else:
            a.box('Bedrock',0,.042,-.331,step+.015,.233,1.232,.027,c=.818,chip=.789,offset=True)
            a.box('Chalk',0,.081,.877,step+.033,.313,.151,.023,c=.872)
            a.box('Limestone',0,.043,5.595,step+.015,.181,.164,.011,c=.813)
            if (j+style)%5 in (0,1,3):
                blind_arch(a,0,.033,1.051,3.126,4.113,'PaleBrick','Battered' if (j+style)%3 else 'Ochre')
                a.box('OldBrick',0,.136,1.981,3.253,.156,.128,.013,c=.744)
                if (j+style)%3:
                    civic.tablet(a,0,.142,3.279,.803,'Giallo','Verde' if j%2 else 'Porphyry',8+j%4)
                else:
                    a.arch('OldBrick',0,.143,3.664,.846,.081,.134,n=21,rise=.646)
                    lower_window(a,0,.177,2.317,1.292,1.246,j)
            else:
                for z in [1.914,3.791]:a.box('Limestone',0,.031,z,step+.017,.094,.169,.013,c=.871)
                if (j+style)%5==2:
                    a.box('Blocks',0,.132,.026,step-.344,.461,1.437,.019,c=.814,chip=.835)
                    drinking_water(a,b,0,.491,.033)
                else:
                    for s in [-1,1]:
                        a.box('OldBrick',s*1.389,.071,1.058,.686,.401,4.536,.013,c=.819)
                        a.box('Chalk',s*1.389,.216,4.137,.821,.239,.194,.016,c=.911)
                    bench(a,b,0,.89,.007)
                    pots(a,1.728,.953,.012,j%3,'Bloom' if j%3 else 'Nettle',1.17,934+j)
            for k in [-1,1]:
                a.box('PaleBrick',k*(step*.5-.136),.098,-.261,.272,.458,7.492,.017,c=.833)
                for h in [.829,3.692,5.537,6.877]:a.box('Limestone',k*(step*.5-.137),.136,h,.289,.564,.161,.015,c=.849)
            roots(a,0,.32,step-.244,.251,.014,8+j%5)
        a.box('Limestone',0,.014,7.26,step+.058,.582,.276,.014,c=.845)
        a.box('OldBrick',0,.043,7.521,step+.037,.411,.735,.012,c=.864)
        decorated_rim(a,step-.17,8.237,1.051)
        if j%4==0:p.mesh.flush()
def concourse():
    p,q=point_pair('PalaceAvenue',0,0,COURT)
    # Fill the pavement south of the southern church stair. Do not extend a
    # visible floor out over the slopes. Edge clearance is checked by flood.
    paving_cut()
    paved(p,q,19.322,74.03,68.6,154.034)
    paired(p,q)
    p,q=point_pair('CourtsOfPalace',0,0,COURT)
    # Back of the eastern stoa. World +X points away from the square. Here the
    # wall is seen from the gate, so the order of the ports is reversed.
    stoa_back(*inset(p,q,19.145,108.,.003,-90),14,[5],style=3)
    for y in [72.147,144.176]:
        segment(p,q,(18.689,y-3.703),(18.689,y+3.711),finish='OldBrick',h=6.122)
    segment(p,q,(73.17,69.631),(73.17,80.091),finish='OldBrick',h=4.957,doors=(1,))
    segment(p,q,(73.17,108.621),(73.17,152.734),finish='OldBrick',h=5.127,doors=(1,6))
    # Office facing church stair and a water court tucked behind it.
    range_house(p,q,31.064,73.427,180.,15.731,6.363,4,1,'PaleBrick',False,z=0.,bench=bench)
    range_house(p,q,67.576,73.451,90.,10.244,11.621,3,2,'OldBrick',True,z=-.01,posts=('Brick1','Post1','Post0','Drum1'),bench=bench)
    drinking_water(p,q,32.641,77.381,.003)
    bench(p,q,26.721,77.462)
    bed(p,q,36.308,77.868,3.428,1.736,0.)
    tree(p,'Shade',36.521,77.791,.223,134,1.032)
    for i in range(2):
        x=52.847+i*3.859
        bed(p,q,x,70.344,2.561,2.734,-.016)
        tree(p,['Pillar','Spire'][i],x,70.273,.146,31+i*51,1.295-i*.17)
        bench(p,q,x,72.691,.003)
    bed(p,q,23.296,97.978,3.817,19.813,.014)
    for i in range(4):
        tree(p,'Spire' if i in [0,3] else 'Pillar',23.416,89.891+i*5.378,.221,93*i,1.291-i*.089)
        if i%3:
            bench(p,q,26.171,89.861+i*5.432,.012,-90)
    bed(p,q,29.876,132.051,5.132,8.198,-.021)
    tree(p,'Fig',29.519,132.361,.204,7,1.461)
    for s in [-1,1]:
        bench(p,q,33.381,132.823+s*1.637,.009,90.)
        pots(p,33.35,132.744+s*3.248,.024,1 if s<0 else 2,'Nettle',1.312,16+s)
    # East wing of the gate with a porter's court, a planted divider, and
    # the two closed ranges against the back wall of the palace.
    range_house(p,q,68.412,127.129,90.,18.892,9.411,4,2,'RedBrick',True,z=.007,posts=('Drum1','Post3','Post1','Brick0','Post0'),bench=bench)
    range_house(p,q,64.72,145.189,180,14.190,12.648,3,1,'OldBrick',False,z=.001,bench=bench)
    segment(p,q,(56.317,147.94),(73.161,147.94),finish='RedBrick',h=7.844)
    segment(p,q,(23.,147.91),(38.93,147.91),finish='RedBrick',h=6.732)
    range_house(p,q,30.691,147.417,180,15.418,8.482,3,1,'OldBrick',True,z=-.013,posts=('Wall','Post1','Post0','Drum0'),bench=bench)
    # The service range connects to the silk quarter via a narrow side lane.
    # Close the wall against the return instead of embedding half a
    # doorway in the dyers' cross wall. The service passage stays open.
    segment(p,q,(18.708,151.574),(26.021,151.574),finish='Rubble',h=4.057,roots=False)
    f,g=inset(p,q,18.724,149.724,0.,90.)
    for side in (-1,1):
        f.box('OldBrick',side*1.743,0,-.487,.61,.799,6.36,.016,c=.83)
        f.box('Blocks',side*1.731,0,-.011,.693,.882,.57,.017,c=.844)
        f.box('Chalk',side*1.711,0,3.179,.713,.919,.212,.018,c=.885)
        g.box('Collision',side*1.723,0,-.39,.659,.848,5.96)
    f.spandrel('OldBrick',0,0,3.381,1.478,.719,5.927,28,rise=1.507)
    for sign in (-1,1):
        f.voussoirs('MarbleCut',0,sign*.399,3.379,1.416,.215,.311,23,'RedBrick',3,rise=1.459)
        f.arch('RedBrick',0,sign*.425,3.379,1.724,.175,.107,n=31,rise=1.77)
    g.box('Collision',0,0,4.684,3.399,.793,1.172)
    f.box('Limestone',0,.0,5.747,4.123,1.03,.221,.019,c=.896)
    hipped_roof(f,4.16,1.08,5.957,.141,.346,.389,'TileShade',2)
    bed(p,q,69.476,112.57,4.639,4.721,.013)
    tree(p,'Orchard',69.213,112.633,.233,212,1.607)
    pots(p,68.926,116.294,.012,1,'Fern',1.732,324)
    bench(p,q,69.021,116.381,.041,0)
    for s in [-1,1]:
        bed(p,q,47.831+s*8.122,121.653,2.531,3.249,.008)
        tree(p,'Pillar',47.742+s*8.161,121.517,.234,42+s*81,1.174)
    paired(p,q)
def palace_visits():
    inspection('Senate',[
        stop('Gate',5.761,114.988,-.31,8,1,1.769),
        stop('Courtyard',20.967,115.113,-.341,11,-25,1.47,False),
        stop('Shafts',29.084,107.156,-.34,31,-39,1.28,False),
        stop('Steps',29.472,94.566,-.34,9,-2,1.472,False),
        stop('Capitals',34.384,94.289,-.28,64,-17,1.51,False),
        stop('Marbles',38.451,94.212,.377,-22,-2,1.472,False),
        stop('Parchment',44.141,94.268,.377,22,-2,1.241,False),
        stop('Ceiling',42.271,95.117,.377,81,-25,1.223,False),
        stop('West',43.213,100.515,.377,8,177,1.412,False),
        stop('Verde',40.141,103.136,.377,4,90,1.247,False),
        stop('_End',40.259,111.676,-.337,5,93,.1,False),
        stop('Palace',47.841,112.616,-.338,29,90,1.558,False)])
    inspection('Council',[
        stop('Square',5.761,114.988,-.31,8,1,1.769),
        stop('_Stoa',20.967,115.113,-.341,11,-25,.14,False),
        stop('_Bend',29.084,107.156,-.34,31,-39,.15,False),
        stop('Porch',29.472,94.566,-.34,9,-2,1.472,False),
        stop('Doorway',44.141,94.268,.377,5,0,1.604,False),
        stop('Aisle',52.942,94.186,.377,12,0,1.62,False),
        stop('Documents',57.977,94.189,.377,0,-42,1.394,False),
        stop('Bench',65.109,94.213,.377,2,0,1.526,False),
        stop('Rostrum',71.412,94.237,.809,9,180,1.456,False),
        stop('Lights',61.501,94.23,.377,46,-96,1.937,False),
        stop('Out',44.616,94.227,.377,7,180,1.346,False),
        stop('_Stairs',29.159,94.184,-.343,5,180,.159,False),
        stop('Turn',30.362,109.473,-.34,7,61,1.637,False),
        stop('Gate',47.841,112.616,-.338,29,90,1.558,False)])
    inspection('Chalke',[
        stop('FromChurch',43.521,64.091,-.355,11,91,1.886),
        stop('_Way',43.167,75.412,-.343,0,99,.13,False),
        stop('_Turn',39.961,79.309,-.343,0,99,.13,False),
        stop('Side',32.125,79.561,-.343,9,78,1.361,False),
        stop('Forum',29.221,90.133,-.343,4,152,1.394,False),
        stop('_South',30.362,109.473,-.34,5,78,.133,False),
        stop('Chalke',33.183,111.617,-.34,18,46,1.547,False),
        stop('Icon',47.866,119.784,-.343,65,90,1.637,False)+[26.],
        stop('Inner',47.813,127.848,-.271,16,90,1.766,False),
        stop('Chandelier',47.799,138.162,-.283,72,88,1.529,False),
        stop('Doors',47.811,145.723,-.295,22,90,1.291,False),
        stop('_West',43.418,145.472,-.29,5,134,.11,False),
        stop('Stone',43.823,147.532,-.29,5,191,1.261,False),
        stop('_Rejoin',43.418,145.472,-.29,3,-61,.11,False),
        stop('Back',46.998,142.575,-.294,12,-85,1.377,False),
        stop('_Main',47.819,128.194,-.294,0,-87,.138,False),
        stop('Outer',47.746,116.543,-.337,16,192,1.349,False),
        stop('Vault',21.476,115.118,-.34,13,178,1.388,False),
        stop('Augustaion',8.623,115.091,-.31,12,-171,1.481,False)])
    inspection('Guards',[
        stop('Eaves',22.784,85.561,-.34,7,180,1.583),
        stop('Behind',44.133,74.132,-.34,11,-27,1.381),
        stop('Lantern',42.511,87.104,.38,57,141,1.521),
        stop('Balcony',64.491,113.41,-.34,16,125,1.586),
        stop('Night',47.669,113.641,-.34,24,90,2.176,True,True),
        stop('ByNight',47.819,131.147,-.294,14,89,2.173,True,True),
        stop('Triumph',47.798,137.856,-.295,88.9,90,1.842)+[68.],
        stop('Dome',47.890,138.413,-.293,79,170,1.263,True,True),
        stop('Mosaic',47.781,120.988,-.337,70,90,1.89,True,True)+[22.],
        stop('Glare',27.442,98.067,-.34,4,46,1.867),
        stop('Range',59.532,125.688,-.34,8,87,1.597),
        stop('Porters',34.391,137.067,-.34,9,118,1.622)])
def coffers(p,z,h):
    # Build a proper field of recessed stone coffers on the shallow soffit.
    # Stations are equidistant on the ellipse so panels don't pinch at the ends.
    r=10.915
    t=np.linspace(.02,pi-.02,1001)
    xy=np.stack((np.cos(t)*r,np.sin(t)*h),1)
    curve=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    def at(u,v,depth):
        phi=float(np.interp(u,curve,t))
        nx,_,nz=unit((-h*cos(phi),0,-r*sin(phi)))
        return (r*cos(phi)+depth*nx,v,z+h*sin(phi)+depth*nz)
    for i in range(18):
        step=curve[-1]/18;u=(i+.5)*step
        for j in range(6):
            v=(j-2.5)*1.554
            w=step*.5;d=.777
            def ring(t,h):
                return [at(u+a*(w-t),v+b*(d-t),h) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
            prev=ring(.002,-.016)
            for inset,depth,stone in [(.006,.147,'MarbleCut'),(.087,.159,'Chalk'),(.12,.12,'Giallo'),(.169,.114,'Proconnesian'),(.204,.064,'Verde'),(.247,.036,'MarbleCut')]:
                cur=ring(inset,depth)
                for k in range(4):
                    p.face(stone,[prev[k-1],prev[k],cur[k],cur[k-1]],.899)
                prev=cur
            p.face('Pavonazzetto',prev,.84)
            a=at(u,v,.046);b=at(u,v,.129)
            p.rod('Black',a,b,.237,n=14)
            p.rod('Giallo',b,at(u,v,.153),.212,n=14)
            p.rod('Chalk',b,at(u,v,.208),.117,n=14)
def palace():
    courtlight.materials()
    concourse();senate_house();colonnade();gates();palace_visits()
    from upper import upper
    upper()
