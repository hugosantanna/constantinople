"""Northern courts. Pavement, service dwellings and the Treasury. A long
vaulted hall with green and white marble is one possible interpretation of
the footprint discussed in Dark and Kostenec, BBBS 2011 pp. 65-66.
"""
from courts import *
from narthex import opening,real_window,revet
from vaulting import curved_cap
def decorated_rim(p,w,z,high=1.,n=0):
    a=p.sub(z=z)
    a.box('OldBrick',0,0,0,w+.043,.296,.589*high,.018,c=.861)
    a.box('Bedrock',0,.073,.053*high,w+.143,.432,.141*high,.011,c=.829)
    n=n or round(w/.347)
    for j in range(n):
        x=((j+.5)/n-.5)*w
        a.sub(x,.149,0,45.).box('RedBrick',0,0,.227*high,.211,.211,.209*high,.014,c=p.rng.uniform(.613,.861))
    a.box('Limestone',0,.103,.419*high,w+.381,.543,.141*high,.014,c=.914)
    a.box('Lead',0,.161,.555*high,w+.457,.654,.116*high,.021,c=.812)
def archway(p,q,w,h,tall,thick=.954,open=True,rose=False,portal='College',m='OldBrick',inside=True,fittings=None):
    # One complete wall at a short end, based around a marble door. Positive
    # Y faces the exterior. The two leaves and their pulls share one mesh.
    width=2.846 if open else 2.603
    surface='Pavonazzetto' if rose else 'Verde'
    if fittings is None:
        opening(p,q,width,h,thick,open,portal,surface,False,external=True)
    else:
        fittings.portal(p,q,width,h,thick,open,portal,surface)
    p.box(m,0,0,h,width+.027,thick,tall-h+.017,c=.887)
    for s in [-1,1]:
        dx=(w-width)*.5
        x=s*.25*(w+width)
        p.box(m,x,0,-.608,dx+.061,thick,tall+.618,c=.87)
        q.box('Collision',x,0,-.571,dx+.012,thick+.021,tall+.588)
        if inside:
            revet(p.sub(x,-thick*.5,0,180),dx,4.233,'Proconnesian','Verde',seed=34+s)
            bands(p.sub(x,0,0,180),dx,4.267,thick*.5)
        f=p.sub(x,thick*.5)
        f.box('Blocks',0,.008,-.338,dx+.026,.229,1.337,.021,c=.79,offset=True)
        f.box('Limestone',0,.061,.953,dx+.056,.331,.162,.014,c=.864)
        for i in range(int((tall-2.45)/1.382)+1):
            f.box('Limestone',0,.001,2.19+1.381*i,dx,.16,.202,.009,c=.852)
        if dx>3.299:
            f.box('OldBrick',s*(dx*.5-.476),.152,.181,.936,.418,tall-.083,.024)
            f.box('MarbleCut',s*(dx*.5-.476),.133,1.031,.997,.587,.197,.012,c=.921)
            blind_arch(f,-s*.128,.095,1.651,min(1.836,dx*.572),3.516,'OldBrick','Battered',1,False)
            (fittings.tablet if fittings else rosette)(f,-s*.128,.183,3.715,.511,'Verde','Chalk')
        if tall>8.791 and dx>3.29:blind_arch(f,-s*.097,.13,6.348,1.946,2.686,'RedBrick','Dark',2,True)
    if tall>7.876:
        bands(p,w,tall-.669,thick*.5,.506,1.17)
        if tall>9.231:blind_arch(p,0,.024+thick*.5,6.776,3.374,2.236,'OldBrick','Dark',3,True)
    p.slab('Proconnesian',0,0,.024,3.988,thick+1.263,.186,.034,c=.834,chip=.924)
    q.slab('Collision',0,0,.021,3.688,thick+1.216,.198)
def curved_step(p,q,x,y,z,r,w,h,stone='MarbleCut'):
    a,b=inset(p,q,x,y,z)
    for i in range(17):
        a.lathe(stone,0,0,0,[(-.443,r-.174),(-.435,r),(-.024,r),(.011,r-.031),(.011,r-w),(-.443,r-w),(-.443,r-.174)],5,c=p.rng.uniform(.714,.922),caps=False,a=360/17*i,span=360/17-.091)
    b.drum('Collision',0,0,-h-.043,r,h+.047,n=56)
def treasury():
    p,q=point_pair('Skeuophylakion',30.648,-47.851,-.017)
    w=7.515
    # The lower step and shaft carry bands of pale stone. Later window
    # cutouts are omitted. Tall recesses here are blind.
    for j,r in enumerate([8.398,7.992,7.651]):
        curved_step(p,q,0,0,.109+.15*j,r,.939,.314,'Bedrock' if j==0 else 'Limestone')
    p.drum('RedBrick',0,0,.334,w,10.49,n=112,c=.856)
    q.drum('Collision',0,0,-.47,w+.041,11.612,n=72)
    p.drum('Blocks',0,0,.273,w+.064,1.212,n=106,c=.732)
    for z,d,r,m in [(1.388,.237,.101,'Bedrock'),(1.614,.189,.191,'Limestone'),(3.031,.176,.023,'Cream'),(4.67,.183,.016,'Cream'),(6.007,.179,.021,'Limestone'),(6.192,.173,.022,'Limestone'),(6.348,.137,.038,'OldBrick'),(9.882,.187,.023,'Limestone'),(10.517,.218,.183,'Limestone'),(10.731,.124,.274,'Bedrock')]:
        p.drum(m,0,0,z,w+r,d,n=112,b=.015,c=.863)
    # Cut bands and corbelling at the springing of a low-domed lead roof.
    for j in range(12):
        a=p.sub(a=30*j+60)
        for r in range(5):
            a.sub(a=r*6-12).box('OldBrick',0,7.553,10.118,.318,.393,.447,.01,c=.788)
        if j==0:continue
        if j%3==1:
            arch=a.sub(y=w-.053)
            arch.arch('OldBrick',0,0,6.927,1.228,.112,.327,n=21)
            arch.voussoirs('RedBrick',0,.073,6.916,1.247,.249,.277,23,'Cream',6,gap=.01)
            arch.arch('Limestone',0,.012,6.912,1.538,.263,.073,n=23)
            for s in [-1,1]:
                arch.box('OldBrick',s*1.363,-.071,1.833,.332,.257,5.181,.021,c=.773)
                arch.box('Cream',s*1.362,.041,6.771,.481,.212,.186,.016)
            arch.rod('PaleBrick',(0,-.041,6.132),(0,.151,6.132),.741,n=24)
            arch.box('RedBrick',0,.202,5.512,.129,.191,1.244,.012,c=.736)
            arch.box('RedBrick',0,.211,6.174,1.104,.174,.136,.009,c=.726)
        for k in range(6):
            xx=-1.39+.537*k
            t=a.sub(x=xx,y=7.49-xx*xx/14.96)
            herbs(t,p.rng,0,.297,.378,'Sorrel',.713+p.rng.random()*.423)
    p.drum('PaleBrick',0,0,10.672,7.362,.749,n=106,c=.844)
    curved_cap(p,11.154,7.062,4.426,96,19,'Lead','Ivory',thickness=.543,seams=48)
    # Secured door reached from the side of the cathedral. Bronze sheets
    # stop below the shallow porch vault. The door leaves stay closed.
    f,g=inset(p,q,0,0,.413,60.)
    f,g=inset(f,g,0,7.62)
    archway(f,g,5.644,3.396,6.618,.836,False,True,'Treasury','OldBrick',False)
    decorated_rim(f.sub(y=.41),5.82,6.237)
    for s in [-1,1]:
        a=f.sub(s*2.299,1.186)
        a.instance('OldArcade',0,0,-.003)
        supports(g,2.299*s,1.186,0,.255,3.558)
        a.box('Proconnesian',0,0,3.536,.967,.991,.374,.017,c=.961)
        f.box('OldBrick',s*2.331,-.173,3.869,.883,3.276,2.291,.01,c=.89)
        f.box('Blocks',s*2.373,-.187,-.445,.913,1.234,4.302,.019,c=.851)
        g.box('Collision',s*2.331,-.186,-.661,.946,1.283,4.437)
    f.spandrel('OldBrick',0,1.154,3.889,1.927,.721,6.423,25)
    f.voussoirs('RedBrick',0,1.613,3.891,1.938,.246,.364,23,'Proconnesian',5,gap=.016)
    f.arch('Cream',0,1.603,3.882,2.321,.213,.101,n=26)
    f.box('MarbleCut',0,.374,6.393,5.741,2.718,.221,.023)
    f.box('Lead',0,.411,6.597,6.033,3.04,.144,.018)
    f.slab('MarbleCut',0,.826,0,5.77,1.844,.611,.019,c=.933)
    g.slab('Collision',0,.826,-.014,5.77,1.866,.633)
    for k in range(3):
        f.slab('Proconnesian',0,1.983+k*.426,-.139*(k+1),5.923+.183*k,.444,.336,.024,c=.853,chip=.851)
        g.slab('Collision',0,1.983+k*.426,-.134*(k+1),5.912+.181*k,.453,.433)
    lamp(f.pt(0,2.493,3.32),'SkyFill',6.,455.,4529)
    hang(f,0,1.284,6.394,3.321,'Lamp_SilverDish',.39)
    roots(p,0,-8.638,3.177,.401,-.028,17)
    paired(p,q)
def hall_wall(p,q,n,bay,width,spring,top,stone='Verde'):
    # Long wall of a three-vaulted room. Positive Y faces the court.
    length=n*bay
    for i in range(n):
        x=(i+.5-n*.5)*bay
        f=p.sub(x,0)
        a=f.sub(y=.533)
        b=f.sub(y=-.52,a=180.)
        f.box('PaleBrick',0,0,-.51,bay+.017,1.076,4.331,c=.894)
        f.box('Blocks',0,.546,-.375,bay+.011,.317,1.479,.024,c=.864)
        revet(b,bay,3.847,'Proconnesian',stone,seed=i+6)
        bands(b,bay,3.736,0,.37,.893)
        for i0 in range(3):
            a.box('Limestone',0,.023,1.017+i0*1.142,bay+.023,.211,.158,.013,c=.851)
        for s in [-1,1]:
            side=(bay-width)*.5
            t=f.sub(s*(bay+width)*.25,0)
            t.box('PaleBrick',0,0,3.782,side+.029,1.086,top-3.764)
            for j in range(4):t.box('Limestone',0,.478,4.358+1.191*j,side+.029,.273,.193,.011,c=.906)
            t.box('Ivory',0,-.534,3.823,side+.007,.093,top-3.854,.01,c=.874)
        real_window(f,width,1.078,4.,2.578,width/6,3,'PaleBrick','Proconnesian',top,dense=False)
        f.box('MarbleCut',0,-.019,3.741,width+.052,1.273,.286,.023,c=.843)
        b.voussoirs(stone,0,.093,6.482,width*.5+.103,.244,.227,25,'Proconnesian',4,rise=1.634,gap=.016)
        a.voussoirs('RedBrick',0,.078,6.452,width*.5+.171,.26,.429,25,'Cream',4,rise=1.708,gap=.013)
        a.arch('Limestone',0,.136,6.451,width*.5+.614,.213,.116,n=29,rise=2.147)
        a.box('OldBrick',0,.112,9.39,bay+.022,.381,.471,.017,c=.91)
        decorated_rim(a,bay,top-.649,.98)
        f.mesh.flush()
    q.box('Collision',0,0,-.539,length,1.186,top+.617)
    for j in range(n+1):
        u=(j-n*.5)*bay
        if j in [0,n]:u+=.323 if not j else -.323
        f=p.sub(u,.481)
        f.box('OldBrick',0,0,.031,.724,.716,top-.046,.022,c=.917)
        f.box('Blocks',0,.048,-.441,.938,.876,1.539,.021,c=.842)
        for z in [1.041,4.17,spring-.074,9.186]:
            f.box('Limestone',0,.116,z,.886,.791,.177,.015,c=.89)
        q.box('Collision',u,.458,-.34,.814,.862,top+.354)
        if j in [0,n]:continue
        # Original green and white piers carry the cross arches below.
        b=f.sub(y=-1.313,a=180)
        b.box('Proconnesian',0,0,-.032,1.158,.927,spring+.061,.034,c=.86)
        b.box(stone,0,.427,.713,.862,.189,spring-.833,.01,c=.842)
        b.box('MarbleCut',0,.083,-.094,1.526,1.119,.651,.027,c=.832)
        b.box('Giallo',0,.106,.526,1.433,1.107,.197,.017,c=.939)
        bands(b,1.493,spring-.421,.117,1.07,1.163)
        q.box('Collision',u,-.889,-.041,1.346,1.089,spring+.121)
def hall(p,q,length=24.573,w=13.56,n=3,doors='Baptistery',wood=False):
    # Real long-axis passages below cross vaults. The outer roof is a
    # separately framed tiled canopy. Each pier has a walkable footprint.
    l=length-.837
    h=10.296
    z=6.633
    bay=l/n
    d=w-1.078
    for side in [-1,1]:
        a,b=inset(p,q,side*l*.5,0,0,-side*90.)
        archway(a,b,w,3.883,h,.883,True,False,doors,'PaleBrick')
        decorated_rim(a.sub(y=.419),w,h-.583)
        a,b=inset(p,q,0,side*d*.5,0,0 if side==1 else 180)
        hall_wall(a,b,n,bay,4.394 if bay>7.131 else 3.892,z,h)
    for j in range(n):
        u=(j+.5-n*.5)*bay
        a=p.sub(u,0.)
        vault(a,bay+.069,d-.671,z,3.121,'Ivory' if wood else 'GoldVault','Proconnesian',21,True)
        if j:
            r=(d-1.904)*.5
            f=a.sub(-bay*.5,0,0,-90.)
            f.spandrel('Chalk',0,0,z,r,.721,h+.011,n=29,rise=2.963)
            f.arch('Verde',0,0,z,r,.805,.302,n=31,rise=2.955)
            f.arch('MarbleCut',0,0,z,r-.183,.894,.221,n=31,rise=2.804)
            for s in [-1,1]:f.arch('Giallo',0,.412*s,z,r-.126,.103,.086,n=31,rise=2.872)
        a.box('PaleBrick',0,0,h-.299,bay+.143,w-.475,.317)
        if j==1:
            hang(a,0.,0.,9.748,4.152,'Polykandelon_Disc',1.676,1.274)
        else:hang(a,0,0.,9.743,3.891,'Lamp_SilverDish',2.387,1.232)
        lamp(a.pt(0,0,6.427),'SkyFill',124.,901,4982)
    hipped_roof(p,l+.907,w,h,.271,.291,.447,'TileShade' if wood else 'Tiles',detail=1)
    p.slab('Black',0,0,-.064,length-.814,w-1.019,.341)
    q.slab('Collision',0,0,.007,length-.848,w-.879,.389)
    # Pair the large white slabs with long green strips and diagonal joints.
    for j in range(5):
        v=(j-2)*(w-1.782)/5
        for i in range(n*4):
            u=((i+.5)/(n*4)-.5)*(length-1.48)
            p.slab('MarbleCut' if (j+i)%6==1 else 'Proconnesian',u,v,.0,(length-1.48)/(n*4)-.014,(w-1.782)/5-.016,.167,.009,c=p.rng.uniform(.737,.963),offset=True,chip=.661)
        if j==2:continue
        p.slab('Verde',0,v,.01,l-.544,.314,.097,.007,c=.876,offset=True)
        for s in [-1,1]:p.slab('Black',0,v+.211*s,.012,l-.541,.056,.065,.003,c=.798)
    for k in range(n):
        x=bay*(k+.5-n*.5)
        p.drum('Black',x,0,.002,1.119,.013,n=48,b=.003,c=.831)
        p.drum('Verde',x,0,.013,1.052,.011,n=48,b=.003,c=.89)
        p.drum('Proconnesian',x,0,.021,.883,.016,n=48,b=.002,c=.92)
        p.drum('RedMarble',x,0,.031,.636,.012,n=48,b=.002,c=.818)
        for i in range(12):
            r=p.sub(x,0,0,i*30.)
            r.floorpoly('Giallo',[(-.093,.231),(0,.131),(.094,.231),(0,.561)],.047,.008,c=.93)
        p.drum('Gilt',x,0,.043,.131,.009,n=16)
    for s in (-1,1):
        for i in range(n):
            x=(i+.5-n*.5)*bay
            sitting(p,q,x,s*(d*.5-1.244),0,180 if s>0 else 0.)
        for j in [-1,1]:
            standard(p,q,.5*l*j-.99*j,2.653*s,.0,-90*j,.932)
    p.mesh.flush()


def administrative(p,q,w=16.471,d=9.357,n=4,rise=1,mat='OldBrick',front=True,posts=None,bench=None):
    # A closed dwelling or school range. Long arcaded fronts and a tiled
    # gallery above. The elevation is meant to be seen from all four sides.
    H=4.681+3.481*rise
    p.box(mat,0,0,-.867,w,d,H+.874,c=.854)
    q.box('Collision',0,0,-1.041,w+.024,d+.031,H+1.038)
    for i in range(4):
        width=w if i%2==0 else d
        count=n if i%2==0 else max(2,round(d/4.873))
        a=p.sub(a=i*90.).sub(y=.5*(w if i%2 else d))
        b=q.sub(a=i*90.).sub(y=.5*(w if i%2 else d))
        feet(a,width,7+i,'Rubble' if i%2==0 else 'Blocks')
        a.box('Bedrock',0,.021,4.042,width+.211,.333,.318,.016,c=.834)
        a.box('Cream',0,.086,4.314,width+.284,.416,.124,.021,c=.896)
        for l in range(rise):
            z=4.423+l*3.481
            a.box('PaleBrick' if mat=='OldBrick' else 'Ivory',0,.021,z,width+.081,.226,3.471,.012,c=.897)
            a.box('OldBrick',0,.017,z+2.988,width+.27,.427,.317,.017,c=.867)
            a.box('Cream',0,.106,z+3.267,width+.33,.452,.217,.024,c=.869)
            for j in range(count):
                x=((j+.5)/count-.5)*width
                if (j+i+l)%3==2:
                    shutter_light(a,x,.16,z+.673,1.312,1.504,j+i+l)
                else:blind_arch(a,x,.158,z+.574,min(1.713,width/count*.548),2.042,'RedBrick','WindowLight0' if i==0 else 'Dark',2,True)
        for k in range(count):
            x=((k+.5)/count-.5)*width
            if i==0 and k==(count-1)//2:
                door(a,x,.103,0,1.516,2.513,False,'Shutter',True)
                b.slab('Collision',x,.21,.062,1.771,.66,.224)
                if front:
                    for s in [-1,1]:
                        a.instance('Storage',x+1.346*s,.61,-.023,17*s,.986,limit=68)
                        herbs(a,a.rng,x+1.347*s,.609,.825,'Fern',1.267)
                        b.drum('Collision',x+1.35*s,.61,-.11,.291,1.061,n=9)
            elif (i+2*k)%4==0:blind_arch(a,x,.048,1.041,1.366,2.108,'OldBrick','Dark',1,True)
            else:
                lower_window(a,x,.142,1.386,1.072,1.438,i+k)
                a.arch('Mortar',x,.093,2.969,.707,.164,.162,n=17,rise=.436)
                a.voussoirs('RedBrick',x,.113,2.969,.69,.167,.207,15,'Cream',4,gap=.01,rise=.416)
        for j in range(count+1):
            x=(j/count-.5)*width
            if j==0:x+=.127
            if j==count:x-=.127
            a.box('RedBrick',x,.114,.018,.426,.425,H-.029,.017,c=.794,offset=True)
            a.box('Blocks',x,.172,-.286,.551,.512,1.274,.019,c=.751,offset=True)
            for k in (1.014,3.974,H-.481):a.box('MarbleCut',x,.184,k-.05,.573,.589,.124,.021,c=.837)
        p.mesh.flush()
    hipped_roof(p,w,d,H,.464,.328,.448,'Tiles',1)
    if not front:return
    # Simple joinery, isolated brick piers, drums, and salvaged shafts.
    a,b=inset(p,q,0,d*.5+3.112)
    if posts is None:posts=('Post2','Post1','Drum0','Post3','Brick1')[:n+1]
    assert len(posts)==n+1,(w,d,n,posts)
    long_arcade(a,b,n,(w-.634)/n,3.556,.248,3.188,cover='TileShade',back=None,arches=False,m=12,posts=posts,lamps=bench is None)
    for j in range(n):
        if j==(n-1)//2:continue
        x=(w-.634)*((j+.5)/n-.5)
        if j%3:(bench or sitting)(a,b,x,-2.331,-.026)
        else:pots(a,x,-2.461,-.012,j%3,'Bloom',1.311,29+j)
    a.mesh.flush()
def range_house(p,q,x,y,yaw,w,d,n,rise=1,mat='OldBrick',front=True,z=-.018,posts=None,bench=None):
    a,b=inset(p,q,x,y,z,yaw)
    administrative(a,b,w,d,n,rise,mat,front,posts,bench)
    p.mesh.flush()
def northern_paving():
    p,q=point_pair('NorthYards')
    # Court extends west to the corner houses and east past the safe-keeping
    # room. Connect four walls, without a gap at the north-west vestibule.
    for x0,x1,y0,y1,h,m in [(-147.,-98.844,-80.277,-39.43,-.063,'Shady'),(-105.317,-55.08,-75.15,-31.231,-.041,'PaleFlags'),(-55.161,40.09,-76.284,-35.241,-.024,'PaleFlags'),(38.739,79.534,-78.257,-26.369,-.047,'Steps')]:
        paving(p,q,(x0+x1)*.5,(y0+y1)*.5,x1-x0,y1-y0,m,h,.792)
    for x in [-86.655,-61.375,-43.27]:
        stripe(p,q,x,-60.227,-31.629 if x<-55 else -35.733,4.145 if x<-55 else 4.872,-.009,1 if x<-55 else 2,seed=int(x))
    a,b=inset(p,q,0,-40.443,-.007,-90.)
    stripe(a,b,0,-127.482,47.714,4.319,.008,2,82)
    a,b=inset(p,q,0,-65.713,-.016,-90.)
    stripe(a,b,0,-124.413,54.67,3.697,.009,0,88)
    for k in [-1,1]:
        a,b=inset(p,q,-2.297+k*13.779,-52.611,-.004,0)
        for dx in [-1,1]:
            a.slab('Proconnesian',dx*1.158,0,-.004,2.316,6.441,.281,.012,c=.891,chip=.81)
            a.slab('Verde',dx*2.335,0,.012,.171,6.422,.244,.008,c=.874)
        b.slab('Collision',0,0,-.002,4.802,6.448,.219)
    # Under the outer gate of the western hall the former portico material
    # continues visibly through the shallow steps into the narthex.
    for i in range(12):
        for j in range(3):
            p.slab('MarbleCut',-46.236+j*2.961,-36.873-i*1.816,-.014,2.944,1.798,.261,.013,c=p.rng.uniform(.688,.818),offset=True,chip=1.018)
    paired(p,q)
    p,q=point_pair('BaptismalHall',-2.297,-52.611,-.006)
    hall(p,q)
    paired(p,q)
def northern_loggias():
    # Ranges at different heights with an open yard towards the cathedral.
    p,q=point_pair('NorthService')
    for j,(x,y,yaw,w,d,n,rise,mat,front) in enumerate([
        (-90.145,-56.037,0,17.672,9.651,4,1,'Rubble',True),
        (-72.842,-52.843,90,19.818,10.672,4,2,'OldBrick',True),
        (-30.85,-56.831,0,16.08,9.817,4,1,'OldBrick',False),
        (31.627,-66.296,0,17.813,8.657,4,1,'PaleBrick',False)]):
        # One post at the shared return. At the next two bays the stone
        # side wall takes the load, leaving space below the bracket.
        bays=[('Brick1','Post1','Post2','Post0',('Post1',.158,.027)),
              ('Drum0','Wall','Wall','Shared','Post2'),None,None]
        range_house(p,q,x,y,yaw,w,d,n,rise,mat,front,posts=bays[j])
        if j%2==1:
            paired(p,q)
            if j<3:p,q=point_pair('ReadingHouses')
    p,q=point_pair('NorthPerimeter')
    # Court boundaries on the high side are houses and cloister walls.
    # Independent collision is supplied even behind a visible gate.
    a,b=inset(p,q,0,0,-.041)
    house_line(a,-.007,-68.866,-139.654,-81.715,[0,5,10,13,1,2,9],648,.724,True)
    house_line(a,-.003,-69.174,-81.779,-42.977,[11,4,6,3],644,.451,True)
    house_line(a,.0,-69.232,-42.984,-8.119,[9,7,3,1],516,.291,True)
    support_wall(a,b,-56.14,-72.053,112.832,0.,4.418,'PaleBrick',roots=False)
    house_line(a,0.,-69.168,-8.363,20.861,[10,5,7],314,.35,True)
    house_line(a,0.,-68.971,41.228,73.612,[3,7,1,4],531,.445,True)
    support_wall(a,b,24.663,-71.457,51.108,0.,4.416,'PaleBrick',roots=False)
    segment(a,b,(-113.7,-74.517),(-96.421,-72.287),h=3.231,finish='OldBrick',roots=False)
    a,b=inset(p,q,-134.667,-53.858,-.029,-90)
    house_line(a,-.008,-.628,-15.495,14.07,[7,0,13,9],399,.183,True)
    support_wall(a,b,1.663,-5.664,34.821,0,4.649,'OldBrick',roots=False)
    segment(p,q,(-142.69,-71.37),(-119.572,-71.458),h=3.617,finish='Battered',roots=False)
    segment(p,q,(-137.621,-7.44),(-138.159,6.822),h=4.164,finish='Rubble',roots=False)
    support_wall(p,q,-34.413,-61.111,14.341,180,3.471,'Battered',doors=(1,))
    support_wall(p,q,-81.949,-60.233,33.715,180,3.573,'Rubble',doors=(2,6))
    # Small rooms along the back of the court.
    a,b=inset(p,q,-117.861,-51.624,-.051,0.)
    house_line(a,0,-.876,-10.543,12.446,[13,7,1],44,.584,True)
    support_wall(a,b,.0,-7.516,22.177,180.,3.819,'RedBrick',doors=(2,))
    for j in [-1,1]:
        pots(a,11.47*j,.361,-.011,1,'Fern',1.361,j+11)
        tree(a,'Pillar' if j>0 else 'Spire',j*12.957,1.61,-.176,32*j,1.223,proxy=b)
    stall(a,b,-.537,2.016,7,1,'grocer',False)
    roots(a,-6.416,.052,4.817,.186,0.,13)
    roots(a,7.64,-.474,4.837,.184,0.,12)
    # Retain a slim alley between the tall range and porch.
    a,b=inset(p,q,-51.31,-58.794,-.027,0)
    plain_opening(a,b,0,0,r=2.184,height=3.619,tall=7.336,crossed=True)
    support_wall(a,b,-6.853,0.,7.33,0.,3.677,'Battered',doors=(1,))
    support_wall(a,b,6.746,0.,7.139,0.,3.793,'OldBrick',doors=(1,))
    courtyard_well(a,b,1.021,9.314,-.007,True)
    for j in range(4):
        a.instance('Hydria' if j%2==1 else 'Jug',-.511,.581*j+8.298,.0,91*j,1.34,limit=55.)
    bed(a,b,-5.837,8.773,3.974,7.463,-.018)
    tree(a,'Orchard',-5.762,8.773,.175,98,1.817)
    sitting(a,b,-2.881,9.573,0.,-90.)
    # Housetops in the next lane. The skyline of Hagia Eirene is separate.
    for k in range(2):
        for i in range(4):
            x=-139+53.823*i+k*3.457
            f=a.sub(x+51.31,-23.619-k*13.271,0.181,1.546*(-1)**(i+k))
            ids=[(6*j+2*i+3*k)%14 for j in range(6)]
            house_line(f,.0,0.,-3.361,50.234,ids,742+i+7*k,1.3,outline=True)
    for i in range(15):
        x=-133+13.23*i
        tree(p,'Spire' if i%4 else 'Fig',x,-76.773-p.rng.random()*3.619,-.239,31*i,1.154+p.rng.random()*.618)
    paired(p,q)


def northern_gardens():
    p,q=point_pair('ClerksGarden')
    for i,(x,y,w,d,style,scale) in enumerate([
        (-117.746,-45.911,8.942,2.674,'Spire',1.26),
        (-96.293,-35.192,6.037,4.483,'Fig',1.417),
        (-72.956,-35.123,11.17,4.181,'Orchard',1.538),
        (-95.418,-44.633,6.219,2.418,'Pillar',1.077),
        (-32.212,-47.172,7.514,4.661,'Shade',1.666),
        (-21.324,-57.774,1.544,6.932,'Pillar',1.216),
        (17.897,-51.227,5.138,7.886,'Fig',1.523),
        (30.927,-57.88,9.348,2.581,'Pillar',1.329),
        (50.846,-52.843,8.329,14.214,'Orchard',2.04)]):
        bed(p,q,x,y,w,d,-.044)
        tree(p,style,x,y,.164,63*i+57,scale)
        if w>8.721:
            for s in [-1,1]:tree(p,'Pillar' if i!=7 else 'Spire',x+s*(w*.5-.876),y,.165,132*s+i,.883+i*.027)
        if d>6 and w>2.:
            for s in [-1,1]:tree(p,'Pillar',x,y+(d*.5-.937)*s,.14,147*i-19*s,.845+i*.029)
        if w>=6. and i not in [0,1,2,3,7,8]:sitting(p,q,x,y+d*.5+.785,-.016,180.)
    for j in range(2):
        y=-57.814+j*11.5
        sitting(p,q,46.068,y,-.026,90.)
        sitting(p,q,55.94,y,-.021,-90.)
    for k in range(3):
        x=-104.61+31.4*k
        pots(p,x,-67.511,-.01,k%3,'Bloom',1.331,42*k+3)
        roots(p,x,-67.559,1.358,.442,-.014,7)
    # College steps and ledges.
    for i,x in enumerate([-98.356,-83.33,-64.253,-42.772,-22.068,16.848,42.317]):
        v=[-59.91,-62.263,-46.77,-54.969,-50.91,-58.133,-59.261][i]
        for j in [-1,1]:
            pots(p,x+j*.386,v+.244,-.033,1 if j<0 else 0,'Fern' if j==1 else 'Bloom',1.114,17*i)
        roots(p,x,v,.57,.673,-.029,5)
    a,b=inset(p,q,-101.098,-54.631,-.025,90)
    drinking_water(a,b,0.,0.,0.)
    support_wall(a,b,0,-1.04,10.315,0,4.316,'PaleBrick',doors=(0,))
    for x,y,ang in [(-103.466,-62.224,94.),(-40.182,-54.643,102.),(43.517,-65.827,15.)]:
        park(p,q,x,y,-.027,ang,.896,'crates')
    paired(p,q)
def college_visits():
    # Match the review photographs without moving the walking start.
    # Stops are floor-relative even when the architectural camera is airborne.
    # Reported clipping can be reviewed in both engines. Coordinates are
    # in the district frame with the default standing eye subtracted.
    inspection('RenewalFlight',[
        stop('WhitePier',32.505,-22.968,6.714-1.699,8.,57.68,3.)+[49.],
        stop('Crimson',30.0905,23.6689,7.1292-1.699,42.8988,-122.3165,3.8)+[82.],
        stop('Clasp',25.95,24.57,9.89-1.699,22.,-90.,3.)+[83.],
        stop('Reverse',24.04,16.32,7.96-1.699,41.,91.,3.)+[80.],
        stop('Skew',30.05,19.86,9.03-1.699,25.25,177.,3.)+[74.],
        stop('Niche',16.26,7.74,7.34-1.699,23.,53.,3.)+[68.],
        stop('Relic',33.15,.28,1.92-1.699,-.644,-10.33,3.5)+[68.],
        stop('Feast',31.744,-.884,1.907-1.699,-.17,22.29,3.2)+[56.],
        stop('Edge',33.383,.338,1.997-1.699,-8.7,-32.,3.4)+[74.],
        stop('Wine',31.3201,-26.1157,5.3127-1.699,28.2776,95.3402,5.2),
        stop('Wings',5.5402,-7.4977,33.1253-1.699,1.6446,-36.1216,3.5),
        stop('Chancel',24.3613,4.1074,21.5306-1.699,11.3552,41.2402,3.3),
        stop('Shelf',30.3676,-3.3231,21.5306-1.699,16.5347,56.5816,3.),
        stop('Royal',-26.1952,-1.8139,7.4142-1.699,2.5382,172.2627,3.),
        stop('Walkway',-8.0335,11.8699,13.5781-1.699,2.6014,129.6044,3.),
        stop('BaySouth',-23.568,5.3139,10.135-1.699,-12.8818,95.3744,3.),
        stop('BayNorth',-21.955,-4.5578,11.99-1.699,-19.8326,-105.3565,3.),
        stop('Sweep',1.47,-4.23,30.52-1.699,18.64,-42.31,3.)+[62.],
        stop('Dais',18.128,.332,17.618-1.699,12.176,-1.32,4.)+[62.],
        stop('Awning',-143.41,122.78,2.301-1.699,22.,103.64,3.)+[55.],
        stop('ShortStay',-188.407,131.308,2.234-1.699,9.,-119.06,3.)+[58.],
        stop('Fountain',-84.2549,23.056,7.5227-1.699,-10.0271,-115.1106,3.),
        stop('Walk',-136.4039,118.5247,4.0985-1.699,-7.9711,147.8558,3.),
        stop('Wash',-16.7292,162.8617,3.4152-1.699,-1.985,25.7437,3.),
        stop('Hitch',-8.118,167.948,2.387-1.699,-3.6,24.,3.)+[57.],
        stop('Peg',-6.346,162.412,1.89-1.699,19.,-44.1,3.)+[58.],
        stop('Hands',-53.82,105.35,42.966-1.699,-14.,-154.,3.)+[38.],
        stop('Palm',-53.916,104.468,42.563-1.699,1.53,168.,3.)+[39.],
        stop('Globe',-55.716,101.197,42.356-1.699,-12.,112.,3.)+[38.]])
    inspection('PorchFlight',[
        stop('Corner',-85.5349,-38.8783,3.4147-1.699,-4.0329,-65.2765,3.22)+[82.],
        stop('Beam',-83.359,-44.133,1.029,12.,-62.,2.8)+[57.],
        stop('Foot',-82.614,-46.593,-.665,-24.,-45.,2.7)+[64.]])
    inspection('LimeFlight',[
        stop('West',-61.0957,36.5944,21.6922-1.699,-16.1474,-18.9072,3.6)+[82.],
        stop('Slip',-57.5,34.592,17.642,-7.66,-16.88,2.84)+[56.],
        stop('Jamb',-58.75,29.07,18.75,-18.,29.8,2.54)+[65.]])
    inspection('CrownFlight',[
        stop('Monument',-49.7304,107.4223,43.0138-1.699,-18.8914,-153.9676,3.7)+[82.],
        stop('Rein',-52.416,105.92,39.64,3.7,-149.85,3.)+[55.],
        stop('Crest',-54.24,99.288,40.916,-4.1,115.95,3.)+[52.]])
    inspection('PorchChecks',[
        stop('North',-85.5349,-38.8783,-.011,3.6,-65.2765,3.),
        stop('Joint',-84.096,-45.091,-.024,8.,-44.2,2.6),
        stop('Pad',-85.461,-46.382,-.024,-19.6,-101.,2.6),
        stop('House',-94.34,-40.581,-.028,4.,-86.,2.3),
        stop('Builder',-116.,40.153,0.,3.,-83.,2.4),
        stop('Craft',-121.522,48.07,-.019,6.,155.,2.5),
        stop('Font',-43.244,48.657,0.,10.,21.,2.5),
        stop('Court',-30.591,37.313,-.009,18.,57.,2.5),
        stop('Letters',-52.37,42.399,-.012,9.2,-90.,2.5),
        stop('OuterGate',-106.913,115.1,-.407,12.6,.1,2.5)])
    inspection('College',[
        stop('FromDoor',-86.418,-33.213,-.013,11,-82,1.78),
        stop('Upper',-104.257,-39.87,.0,7,-13,1.379),
        stop('Cell',-81.833,-40.453,.0,11,-27,1.443),
        stop('Arcade',-61.803,-44.664,.00,12,218,1.447),
        stop('Well',-47.953,-43.44,-.021,9,-127,1.41),
        stop('Narthex',-39.823,-45.924,-.026,14,112,1.406),
        stop('Wall',-34.722,-62.874,-.011,7,-31,1.431),
        stop('Street',-37.753,-40.455,.0,16,29,1.713),
        stop('Long',-31.268,-43.126,-.023,9,-25,1.313),
        stop('Enter',-20.068,-52.642,-.026,17,-1,1.449),
        stop('Inside',-11.228,-53.224,.003,13,-1,1.671),
        stop('Marble',-7.452,-53.742,.0,-11,11,1.498),
        stop('Roof',-.312,-51.681,.0,47,-144,1.461),
        stop('Back',10.814,-52.39,-.005,7,182,1.342),
        stop('Treasury',15.829,-42.962,-.025,13,-12,1.434),
        stop('Base',20.773,-44.136,-.015,19,-7,1.367),
        stop('Garden',44.324,-37.738,.004,11,-142,1.473),
        stop('Doorway',-6.337,-53.221,.0,11,18,3.723,True,True)])
    inspection('NorthWalk',[
        stop('Begin',-88.987,.82,-.014,11,179,1.624),
        stop('West',-111.63,.012,.013,9,198,1.244,False),
        stop('_Turn',-108.765,.012,.011,6,-86,.016,False),
        stop('North',-108.71,-10.138,.012,7,-89,1.314,False),
        stop('_Near',-108.778,-40.422,-.016,7,1,.025,False),
        stop('Houses',-104.686,-40.391,-.014,7,-5,1.291,False),
        stop('Courts',-86.661,-40.419,.0,9,89,1.271,False),
        stop('Gallery',-61.617,-40.485,-.013,7,-79,1.214,False),
        stop('Exit',-43.484,-40.371,.0,8,83,1.368,False),
        stop('_Garden',-20.085,-40.368,-.011,8,-47,.061,False),
        stop('Hall',-17.774,-52.53,-.018,7,7,1.217,False),
        stop('Above',-9.006,-52.609,.008,15,1,1.381,False),
        stop('Marble',-2.312,-52.611,.0,2,11,1.436,False),
        stop('_End',12.177,-52.671,-.013,7,-6,.048,False),
        stop('Steps',13.991,-42.457,-.02,14,1,1.379,False),
        # Leave a full capsule plus stopping distance at the bottom of the
        # short flight when retracing the route from the door.
        stop('Treasury',20.986,-42.694,-.016,17,-19,1.466,False),
        stop('Locked',23.058,-43.445,.389,3,-31,1.328,False)])
    inspection('Archivists',[
        stop('House',-115.174,-40.712,-.013,9,-74,1.684),
        stop('Service',-103.214,-40.32,.0,8,2,1.216,False),
        stop('_Yard',-86.636,-40.341,.003,9,88,.023,False),
        stop('Gate',-86.661,-28.739,.0,8,54,1.321,False),
        stop('Atrium',-86.639,-17.477,-.011,13,-1,1.316,False),
        stop('_End',-61.456,-17.416,-.01,13,-87,.013,False),
        stop('Over',-61.393,-35.847,-.012,12,-141,1.226,False),
        stop('_Yard2',-61.393,-40.334,-.011,9,-1,.011,False),
        stop('WestDoor',-43.236,-40.378,-.011,8,96,1.325,False),
        stop('Bronze',-43.222,-31.739,-.011,7,92,1.371,False),
        stop('Inside',-43.163,-13.077,-.015,16,86,1.326,False)])
def college():
    northern_paving();treasury();northern_loggias();northern_gardens();college_visits()
