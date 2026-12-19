"""A pair of loops behind the two shop rows at the head of the Mese.
The floor here is slightly below the shop thresholds. Coordinates are in
the frame of the road approaching the Milion.
"""
from neighbours import *
from marble import paired
def yardframe(key):
    a=streetFrame(Piece(key))
    return a,a.sub(mesh=Piece(key+'Collision','Proxy'))
def paving(p,q,x,y,w,d,mat='Shady',z=-.031,shade=.816):
    p.slab(mat,x,y,z,w,d,.344,c=shade)
    q.slab('Collision',x,y,z+.004,w,d,.356)
def carriage(p,x,y,length,width,m='Steps',theta=0.,z=-.017):
    # Distinct foot track and occasional repairs within the roadway.
    f=p.sub(x,y,z,theta)
    rng=f.rng
    n=max(1,round(length/1.862))
    f.slab(m,0,0,-.002,length,width,.051,.011,c=.83)
    k=round(length/.767)
    for s in [-1,1]:
        patina=random.Random(seedfor('limb'+str(round(x*7.+y*13.+s*11.))))
        lengths=[patina.uniform(.617,1.258) for j in range(k)]
        here=-.5*length;total=sum(lengths)
        for j,amount in enumerate(lengths):
            span=length*amount/total
            xx=here+.5*span;here+=span
            pos=(width*.5+patina.uniform(-.038,.039))*s
            size=rng.uniform(.176,.283)
            mat=patina.choices(['Bedrock','SlabGrey','FadedStep'],[10,2,1])[0]
            f.slab(mat,xx,pos,rng.uniform(.011,.024),span-.014,size,.112,.016,c=rng.uniform(.557,.718),chip=1.352,offset=True)
        if abs(theta)<.5:
            for j in range(n):
                if j%7 in [1,2,5]:continue
                px=((j+.5)/n-.5)*length
                cover=rng.choice([.713,.917,1.213,1.522])
                f.slab('Gravel',px,(.5*width+.348)*s,-.002,cover,.773,.072,.017,c=rng.uniform(.374,.613))
                for i in range(9):
                    tx=px+rng.uniform(-.5,.5)*cover
                    ty=(.5*width+rng.uniform(.129,.691))*s
                    stone=rng.uniform(.012,.054)
                    f.round(rng.choice(['Bedrock','Steps','Gravel']),tx,ty,-.014,stone,stone*.895,n=6,c=rng.uniform(.441,.741))
    f.mesh.flush()
def market_backs():
    p,q=yardframe('Backs')
    rng=p.rng
    for x,y,yaw,w,d,i,kind in market_blocks():
        f=p.sub(x,y,0,yaw).sub(0,-d,.0,180)
        b=q.sub(x,y,0,yaw).sub(0,-d,0,180)
        feet(f,w-.082,i,'Blocks' if i%3 else 'Rubble')
        f.box('Wood',0,.026,3.401,w,.229,.173,.014,c=.693,grain=1,offset=True)
        f.box('Pine',0,.003,3.596,w,.169,.101,.011,c=.841,grain=1,offset=True)
        if i%4!=1:
            door(f,w*.213,.056,-.006,1.058,2.079,False,'OldDoor' if i%3 else 'Shutter',i%2==1)
            b.slab('Collision',w*.213,.239,.086,1.461,.684,.239)
        if i%3!=2:
            at,z,width,high=back_window(i,w)
            lower_window(f,at,.033,z,width,high,i,True)
        else:
            canopy_roof(f.sub(x=-w*.217),w*.476,1.437,2.448,.611)
            for u in [-.418*w,-.017*w]:
                f.box('Cedar',u,1.037,-.067,.144,.169,2.684,.012,c=.813,grain=3,offset=True)
                f.beam('Wood',(u,1.036,2.014),(u,.331,2.76),.116,.134,c=.741)
            for j in range(3):f.instance('Storage',(-.316+j*.11)*w,.523,-.026,j*37,rng.uniform(.93,1.097),limit=52)
            b.box('Collision',-w*.219,.518,-.124,w*.439,1.163,1.213)
        stories=1+int(i%5 in (0,3))
        for k in range(stories):
            a=f.sub(z=3.736+2.96*k)
            for at,z,width,high,j in upper_bays(i,w,k):
                shutter_light(f,at,0,z,width,high,i+j,True)
            if k:a.box('Cedar',0,.0,-.087,w,.206,.15,.01,c=.831,grain=1)
            if (i+k)%4==1:
                # Fit the cloth to the tie beam, away from the shutters.
                for s in (-1,1):
                    a.beam('Cedar',(.635*s,.02,.242),(.635*s,.454,.693),.061,.067,.674)
                    a.box('Wood',.635*s,.209,.665,.068,.526,.071,.006,c=.766,grain=2)
                drape(a,0,.435,.693,1.11,1.283 if i==5 else 1.68,'Flax' if k else 'Lapis')
        u=-.5*w+.648
        if i%2:
            f.instance('Tub',u,.543,-.024,41.,.914,limit=54)
            f.instance('ReedBasket',u+.569,.434,-.013,-52,.926,limit=36)
            b.drum('Collision',u,.551,-.126,.224,.446,9)
        else:pots(f,u,.524,-.022,i%3,'Nettle',.834,i)
        for j in range(18):
            xx=rng.uniform(-.472,.467)*w
            if abs(xx-.213*w)<1.186:continue
            herbs(f,rng,xx,rng.uniform(.193,.439),-.042,rng.choice(['Herb','Sorrel','Nettle','Sorrel']),rng.uniform(.631,1.264))
        if i in [1,3,4,6,7,9,10,12]:
            s=-1 if i in [1,4,7,10] else 1
            sign=1 if y>0 else -1
            a=f.sub(-s*sign*w*.5,-d*.5,0,90*sign*s)
            feet(a,d,i)
            lower_window(a,.172*d,.036,1.421,.894,.782,i+1)
            for j in range(2):
                if i%2==0:shutter_light(a,(j-.5)*.543*d,0,4.386,1.013,1.227,i)
            for j in [-1,1]:
                a.box('Wood',d*.378*j,.055,3.652,.16,.236,2.78,.009,c=.571,grain=3)
            a.box('Wood',0,.039,3.425,d+.041,.158,.194,.01,c=.754,grain=1)
        # Fill the seams of adjacent houses with timber and stone, not
        # narrow passages too small to enter.
        if i in (1,2,4,5,7,8,10,11):
            t=p.sub(x-w*.5,y+(1 if y>0 else -1)*.467)
            t.box('Blocks',0,0,-.37,.419,.459,4.033,.021,c=.767,chip=.84)
            t.box('Cedar',0,0,3.522,.172,.234,2.975,.009,grain=3,c=.708)
        f.mesh.flush()
    for x,side,offset in [(-35,-1,.623),(-72.8,-1,-.439),(-29,1,-.81),(-67,1,1.61),(-82,1,1.17)]:
        clothesline(p,(x,17.172*side,5.222),(x+offset,25.676*side,5.448),rng,4)
    paired(p,q)
def north_lane():
    p,q=yardframe('NorthLane')
    # Cinder and cobbles cover all seams under the narrow side streets.
    paving(p,q,-59.1,-30.769,99.73,43.492,'Shady',-.056,.741)
    paving(p,q,-54.261,-17.107,4.645,15.93,'Setts',-.035,.747)
    carriage(p,-54.836,-16.319,14.194,3.321,theta=90)
    carriage(p,-84.995,-21.708,48.249,3.521)
    carriage(p,-28.815,-21.133,32.521,3.386)
    # A rectangular courtyard with a short gallery house at its head.
    a=p.sub(-53.362,-41.943)
    b=q.sub(-53.362,-41.943)
    paving(a,b,0,9.787,18.51,20.349,'Gravel',-.022,.63)
    paving(a,b,0,2.69,18.041,5.46,'Flags',-.007,.684)
    carriage(a,-1.39,14.349,10.611,3.934,'Steps',90,.003)
    workshop_house(a,b)
    courtyard_well(a,b,2.96,8.343,-.012)
    bed(a,b,-5.38,10.173,4.239,6.986,-.027)
    tree(a,'Shade',-5.322,9.337,.187,241,1.685)
    bed(a,b,7.849,10.293,1.84,8.28,-.037)
    tree(a,'Pillar',7.944,7.737,.127,86,.813)
    for j in [-1,1]:
        pots(a,4.941+j*.361,3.533,-.012,1 if j==1 else 0,'Bloom' if j==1 else 'Fern',.991,j)
        a.instance('Storage',-6.387+j*.496,4.416,-.009,j*77,1.073,limit=69.)
    b.box('Collision',-6.37,4.462,-.08,1.478,.678,1.01)
    # Richer homes face the smaller lane. Narrow servants' gates turn into
    # the central yard, and walls enclose three private plots.
    house_line(p,0.,-25.612,-101.4,-64.181,[3,2,4,6],512,.415,True)
    house_line(p,0.,-25.432,-43.22,-17.63,[1,5,7],794,.518,True)
    house_line(p,0.,-41.684,-98.1,-61.96,[11,5,8,10],332,.331,ends=(1,))
    house_line(p,0.,-41.614,-44.56,-13.476,[2,10,0],927,.431,ends=(-1,))
    house(p,4,-64.137,-36.125,0.,-90,8.17,8.12,light=True)
    house(p,1,-42.588,-36.211,0.,90,8.723,8.216,light=True)
    support_wall(p,q,-63.633,-32.101,18.761,-90,2.824,'OldBrick',doors=(1,3))
    support_wall(p,q,-43.303,-32.927,15.261,90,2.643,'Rubble',doors=(2,))
    support_wall(p,q,-81.66,-34.081,33.946,180,2.4,'OldBrick',doors=(1,5))
    support_wall(p,q,-28.764,-34.132,29.951,180,2.267,'Battered',doors=(4,))
    support_wall(p,q,-99.097,-38.093,15.643,-90,3.28,'Rubble')
    # Dense small back gardens show high over the party walls.
    for j,x in enumerate([-93,-86,-81,-76,-69,-37,-33,-26,-20]):
        tree(p,['Spire','Fig','Orchard','Shade'][j%4],x,-37.672,-.127,j*37+13,[.941,1.314,1.679,1.534][j%4])
    clothesline(a,(-11.433,7.814,6.473),(11.29,4.478,6.391),p.rng,7)
    paired(p,q)
def south_lane():
    p,q=yardframe('SouthLane')
    paving(p,q,-58.214,28.17,98.975,38.179,'Setts',-.053,.737)
    paving(p,q,-54.191,15.978,5.494,14.272,'Shady',-.038,.719)
    carriage(p,-54.224,15.74,12.181,3.078,theta=90)
    carriage(p,-80.217,21.082,41.422,3.118,'Shady')
    carriage(p,-29.949,21.492,32.657,3.241,'Shady')
    back=p.sub(a=180);coll=q.sub(a=180)
    house_line(back,0.,-25.56,17.22,46.21,[10,11,3],756,.727,True)
    house_line(back,0.,-25.074,62.914,97.45,[5,6,0,11],661,.328,True)
    house_line(back,0.,-36.654,14.571,96.146,[8,0,2,12,1,6,4,11,3],1144,.556,False,omit=(4,))
    f=back.sub(54.371,-29.274)
    b=coll.sub(54.371,-29.274)
    paving(f,b,0,1.512,16.76,14.066,'Flags',-.026,.633)
    courtyard_well(f,b,3.573,.381,-.021,False)
    bed(f,b,-4.94,-1.03,3.982,8.728,-.028)
    tree(f,'Orchard',-4.813,-1.46,.185,157.,1.476)
    # The inhabited first rank encloses the lane. A second masonry wall
    # here would pinch the thresholds of the opposite houses. Keep short
    # returns at the orchard, leaving the full width behind both rows.
    support_wall(back,coll,46.671,-27.803,9.998,-90,2.841,'Blocks',doors=(1,))
    support_wall(back,coll,62.432,-28.292,10.516,90,2.834,'Battered',doors=(2,))
    for k,x in enumerate([-36.4,-65.4,-73.92,-83.41,-90.48]):
        tree(p,['Shade','Spire','Pillar'][k%3],x,[33.62,34.36,33.98,33.59,33.46][k],-.068,17+k*36,1.054+k*.092)
    clothesline(f,(-10.281,4.42,5.767),(10.415,4.173,5.618),p.rng,7)
    for s in [-1,1]:
        a=f.sub(6.901,s*3.49,0,86)
        shelf(a,0,0,.0,2.977,1.913,'potter',3)
        b.box('Collision',6.901,s*3.49,-.168,.511,2.964,2.083)
    paired(p,q)

def lane_routes():
    def upstairs(label,x,y,z=0.,pitch=3,yaw=0,pause=.571,warp=False):
        return view(label,x-53.362,y-41.943,z,pitch,yaw,pause,warp)
    inspection('Weavers',[
        view('Heading',-51.882,.28,0.,5,-23,1.814),
        view('_Colonnade',-54.734,-6.39,0.,4,-90,.031,False),
        view('Passage',-54.791,-9.638,-.031,8,-90,.963,False),
        view('Beyond',-54.749,-20.948,-.035,7,-84,1.258,False),
        upstairs('Yard',-1.472,12.773,-.011,5,-91,1.341),
        upstairs('Well',-1.216,6.031,-.027,0,32,1.713),
        upstairs('Balcony',.158,3.33,-.008,22,-59,1.374),
        upstairs('_West',-9.472,3.637,-.022,0,166,.1),
        upstairs('First',-9.582,1.184,-.022,23,0,1.227),
        upstairs('_Half',-6.273,1.154,1.403,19,0,.1),
        upstairs('Above',-2.278,1.129,3.06,-12,52,1.732),
        upstairs('Turn',2.212,1.124,3.06,2,-79,1.232),
        upstairs('Loom',2.291,-2.728,3.06,-6,176,1.494),
        upstairs('Cloth',.713,-3.868,3.06,-3,-120,1.417),
        upstairs('_Pass',2.279,-2.214,3.06,0,66,.12),
        upstairs('View',2.286,1.295,3.06,-14,86,1.517),
        upstairs('_WestEnd',-2.592,1.151,3.06,-16,183,.091),
        upstairs('Below',-9.493,1.133,-.021,3,2,1.218),
        upstairs('_Stairs',-9.31,3.286,-.024,1,91,.08),
        upstairs('_Gallery',2.391,3.745,-.009,7,2,.144),
        upstairs('Stores',2.359,-2.977,.059,-5,-132,1.417),
        upstairs('_Out',2.382,4.023,-.006,1,88,.081),
        upstairs('_WestPath',-.291,6.197,-.021,0,118,.071),
        upstairs('Street',-1.337,17.571,-.021,2,92,1.439)])
    inspection('Courts',[
        view('Look',-54.552,-21.672,-.033,7,2,1.634),
        view('Narrow',-36.116,-21.365,-.011,9,-9,1.617),
        view('Facing',-79.414,-21.386,-.011,3,-137,1.319),
        view('End',-49.711,-22.478,-.011,11,-47,1.516),
        view('Gate',-54.388,-16.192,-.034,7,93,1.556),
        view('Cross',-54.063,12.659,-.026,11,88,1.386),
        view('Silks',-29.544,21.83,-.011,8,138,1.461),
        view('Stoa',-82.315,21.427,-.013,6,2,1.59),
        view('Wells',-51.469,23.417,-.011,9,122,1.417),
        view('Back',-53.452,31.412,-.016,7,-91,1.376),
        view('EndDay',-34.386,22.269,-.013,4,155,3.742,True,True)])
    inspection('SideWalk',[
        view('BackStreet',-84.173,21.011,-.018,4,4,1.744),
        view('Overhang',-67.235,21.171,-.021,13,61,1.264,False),
        view('_Join',-55.229,21.254,-.037,0,11,.12,False),
        view('Place',-54.421,28.874,-.028,7,157,1.459,False),
        view('_Through',-54.253,19.251,-.034,0,-94,.08,False),
        view('Shops',-54.314,10.947,-.036,5,-83,1.651,False),
        view('_Main',-54.349,1.184,-.014,0,-83,.08,False),
        view('West',-54.884,-7.256,0.,3,-163,1.693,False),
        view('Narrow',-54.756,-21.353,-.029,8,-7,1.464,False),
        view('Linen',-34.112,-21.566,-.013,12,-149,1.576,False)])
def residential():
    homes();market_backs();north_lane();south_lane();lane_routes()
