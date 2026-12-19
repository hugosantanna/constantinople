"""Courts and lanes by the former Basilica, west of Hagia Sophia. The
premises and their particular trades are interpretive. No subsurface walk.
"""
from market import *
def segment(p,q,A,B,**options):
    x,y=A;u,v=B
    support_wall(p,q,(x+u)*.5,(y+v)*.5,hypot(u-x,v-y)+.138,degrees(atan2(v-y,u-x)),**options)
def inset(p,q,x,y,z=0,yaw=0):
    return p.sub(x,y,z,yaw),q.sub(x,y,z,yaw)
def ground(p,q,outline,z,mat='Setts',value=.81):
    p.floorpoly(mat,outline,z,.462,value)
    q.floorpoly('Collision',outline,z+.005,.515)
def stripe(p,q,x,y0,y1,width,z,style=0,seed=29):
    # Broad ribbon of used stone, broken repairs at the edges.
    f=p.sub(x,y0,z)
    length=y1-y0
    rng=random.Random(seed)
    m=['Steps','Flags','PaleFlags','Setts'][style]
    f.slab(m,0,length*.5,0,width,length,.194,c=.71+style*.03)
    q.slab('Collision',x,y0+length*.5,z+.001,width,length,.214)
    n=max(1,round(length/1.21))
    for i in range(n):
        u0=length/n*(i+.5)
        for s in (-1,1):
            edge=rng.uniform(.203,.294)
            f.slab(rng.choice(['Blocks','Bedrock','Limestone','Bedrock']),width*.5*s,u0,rng.uniform(.002,.024),edge,length/n-.018,.121,.017,c=rng.uniform(.52,.81),chip=rng.uniform(.56,1.41),offset=True)
            if rng.random()<.28:
                for k in range(4):
                    u=rng.uniform(.117,.28)
                    t=rng.uniform(-.442,.442)
                    if k==2:
                        f.round('Blocks',s*(width*.5+u),u0+t,-.063,rng.uniform(.04,.091),.066,n=5,c=.696)
                    else:
                        herbs(f,rng,s*(width*.5+u),u0+t,-.054,rng.choice(['Sorrel','Herb']),rng.uniform(.58,1.243))
    f.mesh.flush()
def sitting(p,q,x,y,z=0,yaw=0):
    p.instance('BenchMarble',x,y,z,yaw,limit=82.)
    q.sub(x,y,z,yaw).box('Collision',0,0,-.133,2.089,.586,.644)
def roots(p,x,y,w,d,z=0,number=16):
    rng=p.rng
    for j in range(number):
        px=x+rng.uniform(-.5,.5)*w;py=y+rng.uniform(-.5,.5)*d
        for k in range(1+j%4):
            herbs(p,rng,px+rng.uniform(-.214,.214),py+rng.uniform(-.188,.188),z-.027,rng.choice(['Herb','Fern','Sorrel','Nettle']),rng.uniform(.684,1.593))
def ends():
    # The last two houses of each side-street turn towards the Milion.
    p,q=yardframe('Corners')
    for side in [-1,1]:
        for j in range(2):
            i={(1,0):5,(1,1):0,(-1,0):11,(-1,1):6}[side,j]
            house(p,i,-11.341+j*.331,side*(29.81+8.217*j),-.007,-90.,8.217,7.156,light=j==0)
        support_wall(p,q,-11.908,side*36.623,21.039,-90.,2.873,'Battered',roots=False)
        support_wall(p,q,-15.013,side*26.321,7.756,180 if side==1 else 0,2.512,'OldBrick',roots=False)
        for s in [-1,1]:
            pots(p,-12.38+s*1.23,side*24.057,-.056,s+1,'Fern' if s==1 else 'Bloom',1.132,33*s)
        roots(p,-12.221,side*23.931,2.668,.172,-.051,6)
        # Provide a return across the gap between the first house and
        # the colonnade at the other end of each lane.
        segment(p,q,(-98.67,side*26.991),(-98.67,side*47.82),h=3.056,finish='Rubble',roots=False)
        segment(p,q,(-104.104,side*17.99),(-98.389,side*17.99),h=2.733,finish='Blocks',roots=False)
        support_wall(p,q,-98.432,side*17.416,4.123,-90,2.738,'OldBrick',roots=False)
    # Small fragments between the rear of the courtyard residence and its
    # neighbours should not open onto the provisional walking base.
    support_wall(p,q,-53.41,-48.083,21.54,0,2.951,'Blocks',roots=False)
    ground(p,q,[(-13.721,-25.552),(-9.033,-48.632),(-2.365,-48.551),(-2.94,-6.213),(-12.431,-7.221)],-.075,'Shady',.68)
    ground(p,q,[(-12.488,9.67),(-1.963,7.738),(-3.231,43.48),(-12.18,42.58)],-.072,'Setts',.72)
    paired(p,q)
def plain_opening(p,q,x,y,r=2.288,height=3.677,tall=7.338,body='OldBrick',accent='Limestone',finish='Proconnesian',depth=1.44,crossed=False):
    # Arched through opening between masonry wings. The outer supports
    # extend 1.131 m beyond the clear dimension on both sides.
    a,b=inset(p,q,x,y)
    w=1.131
    a.spandrel(body,0,0,height,r,depth,tall,31)
    for s in [-1,1]:
        u=s*(r+w*.5)
        a.box(body,u,0,-.572,w+.035,depth,tall+.579,.016,c=.846)
        b.box('Collision',u,0,-.642,w+.053,depth+.073,tall+.681)
        for z,h,dm,stone in [(-.21,.512,.206,'Blocks'),(.292,.171,.273,'Bedrock'),(.442,.42,.138,accent),(.843,.213,.228,accent),(height-.311,.155,.125,accent),(height-.173,.201,.264,finish)]:
            a.box(stone,u,0,z,w+dm,depth+dm,h,.016,c=.841,offset=True,chip=1.163)
        f=a.sub(a=90*(s-1))
        f.arch('Mortar',0,depth*.5,height,r,.236,.559,n=29)
        f.voussoirs('RedBrick',0,depth*.5+.12,height,r-.021,.187,.453,29,accent,5,gap=.017)
        f.arch(accent,0,depth*.5+.039,height,r+.447,.199,.109,n=40)
        for j in [-1,1]:
            f.box('Blocks',j*(r+.454),depth*.5+.056,-.248,.91,.116,height+.122,.017,c=.773,chip=.86,offset=True)
            f.box(accent,j*(r+.103),depth*.5+.11,1.029,.177,.182,height-1.292,.014,c=.806,offset=True)
        if crossed:cross_finial(f,0,depth*.5+.177,tall-1.291,1.024,'Gilt',90)
    length=2*(r+w)
    for z,h,extra,m in [(tall-.34,.177,.22,finish),(tall-.185,.246,.443,accent),(tall+.063,.202,.321,'OldBrick')]:
        a.box(m,0,0,z,length+extra,depth+extra,h,.021,c=.886,chip=.78)
    hipped_roof(a,length+.831,depth+.271,tall+.208,.248,.35,.447,'TileShade',1)
    a.slab('Steps',0,0,.016,r*2+.419,depth+.721,.138,.023,c=.781,chip=.85)
    b.slab('Collision',0,0,.016,r*2+.201,depth+.688,.234)
    hang(a,0,0,height+r+.068,3.256,'Lamp_SilverDish',1.183,1.093)
def foot(p,q,x,y,z,wall=0.,direction=1):
    # A raised bed of reused stone on each side of an entry.
    f,g=inset(p,q,x,y,z,wall)
    for s in [-1,1]:
        a=f.sub(s*2.672,.961)
        a.drum('Rubble',0,0,-.183,.457,.327,n=10,c=.82)
        a.drum('MarbleCut',0,0,.101,.43,.134,n=10,b=.025,c=.871)
        a.drum('Verde',0,0,.206,.323,.858,n=14,top=.279,c=.872)
        a.drum('Pavonazzetto',0,0,1.031,.345,.121,n=14,b=.021)
        a.round('Bedrock',0,0,1.168,.216,.137,n=14,c=.937)
        g.drum('Collision',s*2.672,.961,-.188,.345,1.473,n=10)
def relief_road():
    # The apron round the Milion spans the change of axes from the Mese.
    p,q=point_pair('BasilicaApron')
    ground(p,q,[(-156.94,77.46),(-140.39,58.57),(-98.439,59.441),(-98.461,142.981),(-130.211,151.767),(-136.276,141.893),(-135.621,128.73),(-141.169,120.618),(-144.381,106.197)],-.552,'Setts',.821)
    ground(p,q,[(-155.751,78.22),(-148.71,66.),(-98.411,66.347),(-98.45,106.327),(-119.96,111.494),(-143.,103.547)],-.482,'Setts',.671)
    # Slabs on either side of a shallow runnel bring a slightly higher
    # surface to the doorways of the workshops.
    stripe(p,q,-120.68,81.227,108.96,5.843,-.442,2)
    stripe(p,q,-112.54,70.722,104.431,6.327,-.427,1)
    a,b=inset(p,q,-135.27,100.21,-.451,-106.15)
    stripe(a,b,0,-12.661,13.087,3.548,.022,0,51)
    # Three changes in height, no full block in the centre of the lane.
    for i,(v0,v1,z) in enumerate([(63.977,70.762,-.306),(63.21,63.977,-.151),(62.366,63.21,-.012)]):
        x0=-142.28;x1=-98.978
        dx=x1-x0
        a,b=inset(p,q,(x0+x1)*.5,v0,z)
        paving(a,b,0,(v1-v0)*.5,dx+.039,v1-v0+.012,'Flags' if i else 'PaleFlags',-.021,.7)
        n=round(dx/1.576)
        for j in range(n):
            a.slab('MarbleCut' if j%4 else 'Proconnesian',dx*((j+.5)/n-.5),v1-v0-.341,.0,dx/n-.014,.714,.204,.019,c=a.rng.uniform(.616,.888),offset=True,chip=1.115)
        b.slab('Collision',0,v1-v0-.354,.003,dx,.713,.266)
    # Earth and irregular brick on the south branch. Next project connects
    # this lane directly to the Zeuxippos workshops.
    ground(p,q,[(-136.69,135.669),(-129.512,120.442),(-98.487,124.126),(-97.262,156.193),(-127.99,161.486)],-.467,'Shady',.698)
    # Ancient gate set in a short wall and a newer timber gallery.
    x=-120.68;y=88.361
    a,b=inset(p,q,0,0,-.442)
    plain_opening(a,b,x,y,2.574,3.823,7.984)
    foot(p,q,x,y+.1,-.445)
    for offset in [1,-1]:
        u=x+offset*7.439
        support_wall(a,b,u,y,7.749,0.,3.471,'OldBrick',doors=(0,) if offset<0 else (1,))
        for i in [0,1]:pots(a,u+(i-.5)*3.796,y+1.132,.003,i,'Nettle' if i else 'Fern',1.106,i)
        sitting(a,b,u+.127,y-1.138,0,0)
    a,b=inset(p,q,0,0,-.473)
    house_line(a,0.,86.977,-144.411,-132.019,[9,1],433,.216,True)
    house(a,13,-107.557,85.461,0.,180,7.717,7.41,light=True)
    house(a,0,-105.121,95.291,0.,90,10.526,6.271,light=True)
    # Lower both coping runs where the later domestic eaves cover the corner.
    segment(a,b,(-146.188,82.326),(-143.919,86.725),h=3.455,finish='Blocks')
    segment(a,b,(-144.321,86.31),(-132.021,86.532),h=3.455,finish='OldBrick',roots=False)
    segment(a,b,(-109.557,88.277),(-98.182,88.821),h=4.053,finish='Rubble')
    # Public space for water and a pack animal. The shaded edge holds
    # traders instead of placing stands directly in the gateway.
    courtyard_well(a,b,-132.682,95.223,.017,False)
    for j in (-1,1):
        pots(a,-134.791+j*.771,94.561,.012,1,'Fern',.97,j)
    tree(a,'Shade',-136.887,91.974,-.009,-118.,1.823,proxy=b)
    roots(a,-136.907,91.887,2.314,1.393,0.,12)
    stall(a,b,-141.185,89.767,-16.,6,'potter')
    stall(a,b,-127.644,90.967,1.,3,'cloth')
    park(a,b,-129.642,101.967,.004,17,.957,'grain')
    for x,y,yaw in [(-106.492,104.143,-4.),(-104.911,123.713,-181.)]:
        stall(a,b,x,y,yaw,5,'druggist' if yaw<-10 else 'silversmith')
    # A shaded waiting court alongside the outside wall of the forum.
    bed(a,b,-102.123,79.481,4.037,11.164,-.017)
    for i,y in enumerate([75.83,79.587,83.259]):
        tree(a,['Spire','Orchard','Pillar'][i],-102.211,y,.182,90+i*81,1.341-i*.027)
    sitting(a,b,-105.171,78.796,.002,90.)
    paired(p,q)


def carved_stock():
    # A sawn shaft with collars, one roughed-out end and an off-square
    # dowel socket. The grooves cut a shallow stop into the body of the stone.
    for k,stone in enumerate(('Proconnesian','Verde','Pavonazzetto','Bedrock')):
        p=Frame(Piece('Stock'+str(k)))
        length=[2.814,1.893,3.211,2.379][k]
        r=[.287,.239,.341,.305][k]
        for s in [-1,1]:
            x=s*length*.331
            p.box('Pine',x,.0,.0,.213,1.19,.157,.021,c=.716,grain=2,offset=True)
            for j in [-1,1]:p.box('Char',x,(r+.027)*j,.126,.227,.15,.197,.017,c=.724,grain=3)
        f=p.sub(-length*.5,0,r+.145)
        pattern=[(0,.612),(.0,.944),(.017,1.071),(.086,1.072),(.098,1.),(.143,1.),(.156,.945),(.174,.986),(.239,.975),(.25,.935),(.269,.981),(length-.092,.89),(length-.076,.928),(length-.019,.93),(length,.841),(length,.177),(length-.061,.164)]
        for j in range(27):
            a=j*tau/27
            b=a+tau/27
            def profile(i,t):return pattern[i][0],r*pattern[i][1]*cos(t),r*pattern[i][1]*sin(t)
            for i in range(len(pattern)-1):
                corners=[(i,a),(i,b),(i+1,b),(i+1,a)]
                f.face(stone,[profile(*t) for t in corners],.865,uv=[(pattern[l][0]*.82,t*r*.89) for l,t in corners])
            f.face(stone,[(0,0,0),profile(0,b),profile(0,a)],.832)
            f.face('Blocks',[(length-.061,0,0),profile(-1,a),profile(-1,b)],.61)
        p.mesh.save(False)
    p=Frame(Piece('CarvedHead',df=False))
    p.box('Cedar',0,0,0,.927,.873,.115,.018,c=.683,grain=1)
    p.drum('Bedrock',0,0,.088,.391,.189,n=18,b=.019)
    capital(p.sub(z=.223),.322,.559,'Proconnesian',True)
    p.mesh.save(False)
    p=Frame(Piece('HandTools',df=False))
    for i in range(4):
        q=p.sub(.346-.205*i,.063,0.,3-i*12)
        q.rod('Iron',(0,-.118,.014),(0,.121,.014),.016,n=8)
        q.rod('Iron',(0,-.122,.014),(0,-.151,.014),.023,n=8)
        q.rod('Pewter',(0,.121,.014),(0,.144,.014),.013,n=8,end=.006)
    for i in [0,1]:
        q=p.sub(.661 if i else -.637,.009,.057,27. if i else -44.)
        q.rod('Wood',(0,-.19,0),(0,.224,0),.023,n=9)
        q.box('Iron' if i else 'Wood',0,.171,(-.049 if i else -.066),.214,.104,(.103 if i else .129),.013,c=.723,grain=1)
        q.rod('Char',(0,.166,.018),(0,.169,.072),.014,n=7)
    p.mesh.save(False)
def marble_yard(p,q):
    # Local frame origin at the rear seam of an open shed. Entrance +Y.
    w=21.93;d=5.236;peak=4.316
    rng=p.rng
    p.slab('Flags',0,d*.531,.024,w,d*1.22,.221,c=.684)
    q.slab('Collision',0,d*.531,.031,w,d*1.22,.224)
    p.box('OldBrick',0,0,-.47,w+.58,.628,5.939,.018,c=.781)
    q.box('Collision',0,0,-.63,w+.51,.631,6.059)
    feet(p.sub(0,.314),w,54,'Blocks')
    for s in [-1,1]:
        x=s*(w*.5-.21)
        p.box('Rubble',x,d*.5,-.328,.564,d+.326,4.637,.019,c=.857)
        f=p.sub(x,d*.5,0,90)
        f.profile('Rubble',[(-d*.5,4.27),(d*.5,4.27),(d*.5,4.346),(-d*.5,5.727)],0,.537,c=.834)
        q.box('Collision',x,d*.5,-.36,.56,d+.326,4.717)
        for m,z in [('Bedrock',.385),('Limestone',3.152)]:
            p.box(m,x,d*.5,z,.591,d+.436,.212,.015,c=.78)
    for i in range(6):
        x=(i-2.5)*(w-.462)/5
        if i in (1,3):
            from yard import use
            use(p,q,x,d,.014,'Salvage0' if i==1 else 'Drum0',1.006)
        elif i not in (0,5):
            p.box('Wood',x,d,.148,.286,.306,3.468,.019,c=.723,grain=3,offset=True)
            p.box('Bedrock',x,d,.021,.511,.491,.364,.027,c=.818,chip=.92)
            p.box('Wood',x,d,3.366,.683,.411,.219,.011,c=.754,grain=1)
            q.box('Collision',x,d,-.198,.406,.428,3.766)
        for s in [-1,1]:
            if not 0<i+s*.5<5:continue
            p.beam('Char',(x,d,2.921),(x+s*.766,d,3.709),.109,.184,c=.821)
        p.beam('Cedar',(x,d+.399,3.87),(x,-.416,5.39),.252,.256,c=.834)
        if i==5:break
        t=x+(w-.462)*.1
        if i==2:door(p,t,.34,.037,1.322,2.364,False,'OldDoor')
        else:lower_window(p,t,.336,1.871,1.061,1.076,i)
        if i in [1,3]:
            hang(p,t,d*.571,4.714,2.681,'Lamp_SilverDish',2.178)
            p.instance('OilTable',t,1.387,.031,limit=68.)
            p.instance('HandTools',t,1.395,.917,15 if i==1 else -8,limit=42.)
            p.instance('Jug',t+.701,1.153,.918,74.,.697,limit=43.)
            q.box('Collision',t,1.387,-.041,1.673,.662,1.079)
        else:
            for s in [-1,1]:
                p.instance('Storage' if s==1 else 'Cooperage',t+.89*s,1.029,.028,rng.uniform(-99,98),1.12,limit=61.)
                q.drum('Collision',t+.89*s,1.029,-.052,.336,.938,n=9)
        p.mesh.flush()
    p.box('Cedar',0,d,3.562,w,.424,.396,.018,c=.724,grain=1)
    for i in range(4):
        p.box('Wood',0,d*i/3,5.361-i*.441,w+.317,.226,.128,.009,c=.752,grain=1)
    tiled_slope(p,'TileShade',0,d*.5,w+.806,d+1.719,4.063,1.943,.163)
    for i in range(46):
        x=((i+.5)/46-.5)*w
        p.beam('Pine',(x,d+.893,3.934),(x,-.841,5.877),.103,.104,c=rng.uniform(.657,.861))
    # Low work pieces are walk-around objects. Splinters stay out of the
    # character collision, and long shafts have a separate continuous proxy.
    for x,y,yaw,i,k in [(-8.511,3.227,-6.,0,1.),(-4.773,4.718,26.,1,1.),(7.613,3.683,0.,2,1.),(6.247,7.86,-13.,3,1.),(6.231,9.63,-4.,0,.923),(-8.51,8.811,59.,0,1.1)]:
        z=.028 if y<5.9 else .0
        p.instance('Stock'+str(i),x,y,z,yaw,k,limit=81.)
        q.sub(x,y,z,yaw,k).box('Collision',0,0,-.081,[2.81,1.85,3.113,2.337][i],.782,.773)
        for j in range(29):
            a=rng.uniform(-.713,.713)
            b=rng.choice([-1,1])*rng.uniform(.298,1.017)
            w0=rng.uniform(.023,.126)
            p.sub(x+a,y+b,z,rng.uniform(0,360)).box('MarbleCut',0,0,-.029,w0,w0*rng.uniform(.619,1.271),rng.uniform(.047,.087),.011,c=rng.uniform(.437,.833),chip=1.4)
    for x,y,ang in [(-5.982,7.866,9.),(-4.181,8.336,-7.),(2.361,2.661,17.)]:
        p.instance('CarvedHead',x,y,.028 if y<5 else 0.,ang,limit=77.)
        q.box('Collision',x,y,-.081,.91,.863,.865)
    p.mesh.flush()
def cistern_road():
    p,q=point_pair('WesternSteps')
    # The crest rises in three low steps to the level of the atrium.
    x0=-144.71;x1=-100.88
    for y0,y1,z,mat in [(-43.124,-15.,-.038,'Shady'),(-15.071,16.491,-.017,'Flags'),(16.442,37.27,-.039,'Setts'),(37.211,63.255,-.023,'Steps')]:
        paving(p,q,(x0+x1)*.5,(y0+y1)*.5,x1-x0,y1-y0,mat,z,.651 if mat=='Flags' else .736)
    stripe(p,q,-124.231,-36.76,61.982,4.398,.003,0,124)
    stripe(p,q,-108.817,-39.71,57.981,3.567,.004,2,38)
    a,b=inset(p,q,-99.,0,0,90)
    stripe(a,b,0,1.977,37.213,5.61,.013,2,1)
    # Reach the doors of the atrium. At the centre reuse old white marble
    # along the threshold, with a pair of little lights near either jamb.
    for j in range(2):
        for k in range(4):
            x=-102.513-j*1.676;y=(k-1.5)*1.393
            p.slab('MarbleCut' if (k+j)%5 else 'Verde',x,y,.031,1.662,1.381,.163,.018,c=.81,chip=.897,offset=True)
    for j in [-1,1]:
        standard(p,q,-102.661,3.834*j,.0,180.)
        bed(p,q,-103.641,17.936*j,1.821,20.77,-.025,True)
        for k in range(3):tree(p,'Spire' if k%2==0 else 'Pillar',-103.714,(10.481+7.392*k)*j,.186,137*j+k*41,.847+k*.122)
        for v in [13.528,21.576]:sitting(p,q,-105.331,j*v,-.012,90.)
    # Three separate courts, open to lanes on two sides. The northern lane
    # reaches the north portico. Dwellings break up the great wall to the west.
    a,b=inset(p,q,-135.134,28.544,-.017,-90)
    house_line(a,0.,0.,-31.933,2.112,[6,7,4,0],713,.318,True)
    house_line(a,0.,-.447,3.912,66.671,[5,2,8,4,13,7,11],174,.551,True)
    support_wall(a,b,15.177,-6.469,105.615,0.,3.819,'OldBrick',roots=False)
    support_wall(a,b,3.016,-1.496,5.681,0.,3.114,'Blocks',doors=(0,))
    a,b=inset(p,q,-135.271,64.361,-.33,-90)
    house_line(a,0.,-.151,-16.677,3.783,[0,12],608,.28,True)
    support_wall(a,b,-6.273,-5.844,21.77,0.,3.486,'Battered')
    # End at the actual street wall of Plot_042. The earlier screen crossed
    # the upper loggia and continued another 2.7 m inside the house.
    segment(p,q,(-144.301,79.463),(-148.103,87.567),h=2.348,finish='Blocks',roots=False)
    segment(p,q,(-138.621,76.217),(-145.427,82.836),h=4.663,finish='Rubble',roots=False)
    # Background density beyond the workshops.
    for j in range(2):
        a=p.sub(-149.91-13.697*j,12.127,0,-89.753+.617*j)
        house_line(a,-.218,-1.344,-49.82,74.69,[12,10,1,5,2,4,0,8,3,10,1,9,13,6],76+j,1.536,outline=True)
        for k in range(6):
            tree(a,'Spire' if k%3 else 'Shade',-46+k*21.746,.117,-.452,k*77,1.323+(k%3)*.209)
    paired(p,q)
def courts():
    p,q=point_pair('Carvers')
    # A workshop to the south. Entrance from the route by the well.
    a,b=inset(p,q,-112.985,31.412)
    marble_yard(a,b)
    # The eastern return meets the small garden wall.
    segment(p,q,(-102.468,31.554),(-103.09,38.304),h=3.431,finish='OldBrick',roots=False)
    segment(p,q,(-102.931,38.216),(-101.251,37.784),h=3.287,finish='Rubble',roots=False)
    for s in [1,-1]:
        pots(p,-124.521+s*1.193,39.663,-.018,2,'Nettle',1.083,1 if s==1 else 14)
    park(p,q,-118.334,46.915,-.018,129.,.934,'crates')
    bed(p,q,-111.472,50.717,6.677,7.809,-.027,True)
    tree(p,'Orchard',-111.913,50.006,.18,274.,1.866)
    tree(p,'Pillar',-113.081,52.686,.18,167.,.947)
    sitting(p,q,-115.679,51.454,-.018,-90.)
    sitting(p,q,-111.482,55.324,-.014)
    # A low broken colonnade. Freestanding open arches set a short shady
    # walk opposite the stone shed and a single surviving spandrel.
    a,b=inset(p,q,-125.367,51.676,.0,-90.)
    long_arcade(a,b,4,bay=4.217,height=3.556,r=.248,depth=3.529,body='OldArcade',other='Lodge',cover='TileShade',back=None,arches=True,m=1,
                posts=('Brick0','Salvage1','Drum0','Drum1','Brick1'))
    support_wall(a,b,0,-3.527,17.25,0.,3.579,'Rubble',doors=(0,2))
    for u in [-6.179,2.017]:
        counter(a,u,-2.372,'potter' if u<0 else 'druggist')
        b.box('Collision',u,-2.372,-.084,1.728,.747,1.236)
    for t in [-1,1]:
        pots(a,6.063*t,-.68,-.017,2,'Bloom',1.316,34*t)
        roots(a,6.063*t,-.718,.818,.729,-.011,5)
    # Walk past the surviving part of the much older court.
    a,b=inset(p,q,-125.512,71.791,-.44)
    for j in range(3):
        v=3.274*j
        if j==0:
            a.box('Rubble',-4.,v,-.251,2.83,1.446,1.212,.024,c=.842,chip=.873)
            a.box('MarbleCut',-4.,v,.842,2.937,1.541,.182,.019,c=.719,chip=1.661)
            b.box('Collision',-4.,v,-.338,2.832,1.441,1.342)
        else:
            a.instance('Stock'+str(j),-4.891,v,0.,147+21*j,limit=86.)
            b.sub(-4.891,v,0.,147+21*j).box('Collision',0,0,-.076,2.931,.751,.749)
        roots(a,-3.035,v+.37,1.412,.918,-.017,8)
    a.instance('CarvedHead',-2.021,-.033,0.,17.,limit=92.)
    b.box('Collision',-2.021,-.033,-.1,.922,.857,.946)
    # The small lane west of the yard.
    for y,i,a0 in [(28.735,2,17),(37.314,0,126),(41.312,1,170)]:
        pots(p,-133.571,y,-.037,i,'Fern' if i else 'Bloom',1.173,a0)
        roots(p,-133.673,y,.86,.852,-.029,3)
    clothesline(p,(-135.261,34.97,4.518),(-123.6,34.471,4.135),p.rng,4)
    for x,y,yaw,i in [(-133.211,51.971,-83,2),(-133.072,69.227,277,4),(-133.247,15.677,-94,3)]:
        stall(p.sub(z=-.027 if y<61 else -.308),q.sub(z=-.027 if y<61 else -.308),x,y,yaw,i,['cloth','druggist','dyer'][i-2],i!=3)
    paired(p,q)


def drinking_water(p,q,x,y,z,angle=0):
    a,b=inset(p,q,x,y,z,angle)
    w=4.19
    a.box('Blocks',0,-.337,-.367,w,.92,4.113,.025,c=.855,chip=.972)
    a.box('OldBrick',0,-.311,3.723,w+.128,1.014,.333,.017,c=.846)
    hipped_roof(a.sub(0,-.31),w+.04,1.411,4.027,.303,.457,.491,'TileShade',1)
    b.box('Collision',0,-.337,-.41,w,.927,4.641)
    for j in [0,1]:
        u=(j-.5)*1.917
        f=a.sub(u,.182)
        f.profile('Verde',[(-.781,.613),(.781,.613)]+[(.781*cos(t*pi/24),2.233+.781*sin(t*pi/24)) for t in range(25)],.0,.14,.759)
        f.voussoirs('Proconnesian',0,.147,2.231,.789,.221,.191,17,'Giallo',4,gap=.01)
        for s in [-1,1]:
            f.drum('Giallo',s*.878,.186,.471,.11,1.701,n=12,b=.013)
            f.box('MarbleCut',s*.878,.201,2.083,.267,.33,.146,.011)
        rosette(f,0,.08,2.262,.387,'Giallo','Proconnesian')
        f.rod('Proconnesian',(0,.042,1.382),(0,.155,1.382),.288,n=18)
        f.rod('Bronze',(0,.158,1.382),(0,.308,1.382),.147,n=12,c=.73)
        f.rod('Gilt',(0,.302,1.382),(0,.539,1.381),.063,n=12,c=.688)
        f.rod('Bronze',(0,.501,1.409),(0,.532,1.322),.071,n=12)
        for k in range(12):
            def drop(i):
                t=i/12
                return .006*sin(3.5*i),.526+t*.062+.027*sin(t*pi),1.336-t*(.213+t*.811)
            f.rod('Water',drop(k),drop(k+1),.027-k*.0009,n=7)
        for k in range(21):
            dx,dy,h=circle(0,.561,.071+.094*f.rng.random(),k*2.4,.412+.083*f.rng.random())
            f.round('Water',dx,dy,h,.009+.016*f.rng.random(),n=5)
        f.ring('Water',0,.574,.376,.147,.011,18,5)
    a.box('Bedrock',0,.746,-.197,3.973,1.246,.428,.028,c=.692,chip=1.045)
    a.box('GreenSmalt',0,.746,.152,3.754,1.222,.149,.012,c=.526)
    a.slab('Water',0,.701,.382,3.611,1.118,.042,.008,c=.821)
    a.box('Proconnesian',0,1.272,.153,3.933,.165,.361,.029,c=.821,chip=1.066)
    for s in [-1,1]:
        a.box('MarbleCut',s*1.872,.718,.129,.178,1.164,.372,.023,c=.772,chip=1.076)
        pots(a,s*2.371,.147,-.017,1 if s<0 else 0,'Fern',1.141,16*s)
    b.box('Collision',0,.73,-.13,3.917,1.261,.643)
    roots(a,0,1.516,3.721,.144,-.008,8)
def houses_of_court():
    p,q=point_pair('CourtsWest')
    # Homes facing both sides of a common yard near the west gate.
    for sign in [-1,1]:
        ang=180 if sign==1 else 0
        a,b=inset(p,q,-117.023,sign*7.447,0,ang)
        house(a,12 if sign>0 else 5,0,0,.012,0,10.418,7.426,light=True)
        for j in [-1,1]:
            support_wall(a,b,j*4.974,-9.314,15.623,-j*90,2.918,'OldBrick',doors=(1,3))
            for m in [0,1]:
                t=a.sub(j*4.941,-10.237-m*4.976)
                pots(t,j*.891,0,-.019,1,'Bloom' if m else 'Fern',1.233,17*j+m)
                roots(t,j*.887,0,.181,1.824,-.026,4)
        support_wall(a,b,0,-16.988,10.552,180,3.063,'Rubble',doors=(1,))
        for k in [-1,1]:
            tree(a,'Fig' if k==sign else 'Spire',3.019*k,-11.473-1.823*k,-.064,217*k,1.347 if k==sign else 1.172)
        if sign>0:
            drinking_water(a,b,-.791,-17.697,-.028,180)
        else:
            house(a,9,.0,-24.413,.005,180.,9.91,6.873,light=True)
            house(a,7,-10.686,-26.427,-.021,180.,10.591,7.481,light=True)
            support_wall(a,b,-9.296,-21.941,8.376,0,2.967,'Battered',doors=(1,))
            tree(a,'Orchard',-9.186,-17.57,-.124,-57,1.521,proxy=b)
        clothesline(p,(-134.591,sign*8.957,6.001),(-121.612,sign*9.921,5.633),p.rng,6)
        roots(a,-3.014,.431,2.716,.459,-.019,8)
        roots(a,3.116,.431,2.316,.392,-.013,7)
    # Modest planting beyond a small, sheltered court at the lane junction.
    bed(p,q,-130.592,-7.972,4.326,5.119,-.016)
    tree(p,'Shade',-130.017,-7.994,.166,71,2.034)
    sitting(p,q,-130.591,-4.476,.011)
    bed(p,q,-130.471,9.111,3.776,4.362,-.015)
    tree(p,'Pillar',-130.73,9.061,.116,-56,1.431)
    park(p,q,-130.771,3.861,.006,1.6,.864,'pottery')
    courtyard_well(p,q,-129.719,24.187,-.018,True)
    for j in [-1,1]:
        p.instance('Hydria',-130.371+j*.241,22.936,-.026,-47*j,1.17,limit=56.)
    roots(p,-130.17,23.678,1.609,1.042,-.039,12)
    paired(p,q)
def work_routes():
    inspection('Stones',[
        stop('Turn',-128.611,109.30,-.381,8,-65,2.6),
        stop('Lanes',-134.818,99.741,-.478,6,161,1.437),
        stop('Well',-127.755,96.383,-.478,1,-162,1.581),
        stop('Arch',-120.453,97.922,-.44,9,-91,1.575),
        stop('Behind',-120.388,79.394,-.439,9,98,1.571),
        stop('Steps',-119.019,67.428,-.306,8,-67,1.73),
        stop('Corner',-123.277,59.282,.004,7,-117,1.491),
        stop('Works',-117.672,44.822,-.014,7,-57,1.691),
        stop('Under',-114.188,38.831,-.014,-7,-35,1.363),
        stop('Tools',-108.223,34.004,.032,-36,-108,1.423),
        stop('Street',-126.447,31.444,.001,9,-91,1.616),
        stop('Fountain',-116.719,29.417,-.028,2,-92,1.454),
        stop('Atrium',-127.642,-.897,.016,12,-1,1.658),
        stop('Facing',-105.637,-.521,.019,8,179,1.437),
        stop('Evening',-115.752,-2.218,.023,8,34,3.829,True,True)])
    inspection('Artisans',[
        view('Alley',-42.684,-21.317,-.021,5,0,2.134),
        view('_Alley',-14.112,-21.326,-.023,2,-1,.092,False),
        stop('Well',-136.571,99.117,-.471,5,-48,1.379,False),
        stop('_Turn',-121.032,98.911,-.442,4,-91,.076,False),
        stop('Gate',-120.679,91.226,-.442,7,-81,1.226,False),
        stop('_Under',-120.607,81.716,-.442,3,-90,.052,False),
        stop('Rise',-120.682,66.416,-.313,8,-69,1.416,False),
        stop('Yard',-120.132,52.471,-.021,6,-61,1.418,False),
        stop('_Shade',-121.747,43.65,-.013,7,-102,.071,False),
        stop('Blocks',-116.81,42.675,-.009,3,-82,1.318,False),
        stop('Cut',-113.418,37.063,.031,2,-153,1.243,False),
        stop('_Shed',-113.268,34.164,.031,4,8,.061,False),
        stop('_Aisle',-110.958,35.489,.031,-16,-49,.021,False),
        stop('Carving',-108.656,34.519,.031,-21,-92,1.383,False),
        stop('_AisleBack',-111.167,35.329,.031,0,179,.04,False),
        stop('_Back',-113.244,34.356,.032,0,165,.05,False),
        stop('Work',-113.11,38.124,-.03,-2,164,1.15,False),
        stop('_Via',-116.816,42.582,-.018,2,168,.046,False),
        stop('_South',-121.914,44.521,-.018,2,168,.046,False),
        stop('Lane',-126.691,40.397,-.031,12,-80,1.222,False),
        stop('_Path',-125.512,32.614,.006,0,-85,.041,False),
        stop('Court',-125.417,27.729,.003,5,-9,1.317,False),
        stop('Side',-125.281,16.237,.008,7,-82,1.216,False),
        stop('West',-125.271,-.063,.014,10,-2,1.42,False),
        stop('Door',-108.701,-.011,.013,11,0,1.318,False),
        stop('Phiale',-89.917,.077,.007,14,2,1.411,False)])
def craftsmen():
    ends();relief_road()
    carved_stock();cistern_road();courts();houses_of_court();work_routes()
