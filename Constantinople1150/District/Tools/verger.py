"""The south marble walk. Church court, porch, servants' gardens, and an
interpretive range of clergy houses between two documented groups of buildings.
"""
from scholars import *
def porch_bays():
    p,q=point_pair('EastPorchOfOctagon',-16.703,45.615,-.011)
    # Two groined bays continue east from the north-east corner. Surviving
    # masonry supports a longer porch. The extent and exit remain uncertain.
    pitch=4.816
    for side in [-1,1]:
        a,b=inset(p,q,0,2.126*side,0,0 if side==1 else 180)
        for j in [-1,0,1]:
            x=j*pitch
            if j!=0:
                a.box('OldBrick',x,0,-.517,1.033,1.039,7.271,.021,c=.876)
                b.box('Collision',x,.0,-.431,1.083,1.096,6.891)
                a.box('Blocks',x,.0,-.216,1.263,1.266,1.478,.014,c=.848,chip=.768)
                a.box('Chalk',x,.0,1.192,1.277,1.289,.218,.014,c=.957)
                for k in range(4):a.box('Limestone',x,.0,1.499+k*1.312,1.108,1.109,.168,.014,c=.854)
            else:
                a.instance('VestibuleGreen',x,.026,0)
                supports(b,0,0,-.051,.306,4.376)
            if j==1:continue
            c=a.sub(x+pitch*.5)
            c.spandrel('PaleBrick',0,0,4.328,pitch*.5,.842,7.221,n=33,rise=2.038)
            c.voussoirs('OldBrick',0,.437,4.312,pitch*.5-.187,.194,.433,23,'Proconnesian',6,rise=1.883)
            c.arch('MarbleCut',0,-.426,4.316,pitch*.5-.189,.185,.342,n=41,rise=1.884)
            c.rod('Iron',(-2.271,0.,4.169),(2.271,0.,4.169),.033,n=8)
            c.rod('Gilt',(0,-.052,4.117),(0,.047,4.117),.086,n=12)
            if j==0 and side==1:
                c.box('Rubble',.182,-.076,-.217,4.375,.547,4.593,c=.82)
                b.box('Collision',pitch*.5+.182,-.078,-.244,4.361,.554,4.644)
                c.profile('PaleBrick',[(2.451,4.201)]+[(2.451*cos(i*pi/26),4.297+2.38*sin(i*pi/26)) for i in range(27)]+[(-2.451,4.201)],-.062,.519,c=.91)
                blind_arch(c,0,.214,1.566,2.746,3.04,'RedBrick','Dark',3,True)
                revet(c.sub(y=-.374,a=180),4.149,4.23,'Proconnesian','Cipollino',seed=5)
                c.box('Blocks',.247,.196,-.277,4.235,.334,1.526,.026,c=.814)
                sitting(p,q,pitch*.5,1.251,.021,180)
        decorated_rim(a.sub(y=.378),10.441,6.797,1.176)
    f=p.sub(pitch,0,0,-90)
    f.spandrel('OldBrick',0,0,4.316,1.978,1.066,7.442,n=33,rise=2.058)
    f.voussoirs('Cream',0,.498,4.317,1.832,.281,.361,25,'Giallo',4,rise=1.891)
    festoon(f.sub(y=.494),5.016,6.691,'GreenSmalt',.837)
    decorated_rim(f.sub(y=.513),5.146,6.995,.845)
    for j in [-1,1]:
        f=p.sub(j*pitch*.5,0)
        vault(f,pitch+.097,4.623,4.211,2.037,'GoldVault','MarbleCut',23)
        hang(f,0.,0.,6.182,3.165,'Lamp_GlassSingle',1.265,1.211)
        banded_floor(f,0.,0.,.007,pitch-.019,4.784,'MarbleCut','Black','RedMarble' if j==1 else 'Cipollino')
        wreath(f.sub(z=6.318),.609)
    p.box('Limestone',0,0,6.868,10.326,4.889,.551,.021,c=.792)
    hipped_roof(p,10.354,5.123,7.414,.291,.321,.457,'TileShade',2)
    q.slab('Collision',0,0,.013,2*pitch,4.791,.277)
    pots(p,-4.352,1.111,.018,2,'Fern',1.069,13)
    pots(p,-4.226,-1.093,.018,0,'Bloom',1.046,14)
    paired(p,q)
def court_path():
    p,q=point_pair('SouthClergy')
    a,b=inset(p,q,0.,39.866,.003,-90)
    stripe(a,b,0.,-20.898,21.437,3.697,.002,1,167)
    # The fountain has an integrated backing wall and drains to a shallow
    # channel downstream of the two plinths. Seats are in tree shade.
    drinking_water(p,q,-14.048,48.592,-.016)
    bed(p,q,-4.981,50.637,5.971,11.684,-.031)
    for label,u,v,scale,yaw in [('Pillar',-6.121,46.706,1.11,27),('Fig',-3.792,51.022,1.435,66),('Spire',-6.463,54.093,1.219,123),('Orchard',-3.774,54.42,.932,142)]:
        tree(p,label,u,v,.189,yaw,scale)
    bed(p,q,6.733,50.291,5.902,10.019,-.028)
    for label,u,v,scale,yaw in [('Orchard',6.213,48.045,1.514,132),('Pillar',8.372,53.733,1.146,49),('Shade',5.632,52.481,1.323,156)]:
        tree(p,label,u,v,.186,yaw,scale)
    for x,y,yaw in [(-8.861,51.949,-90),(-1.104,48.617,90),(-1.108,53.214,90),(2.856,48.572,-90),(2.854,53.193,-90),(6.619,56.386,180)]:
        sitting(p,q,x,y,-.014,yaw)
    for s in [-1,1]:
        pots(p,.869+1.987*s,50.902,-.023,2,'Nettle',1.286,32+s)
        pots(p,-14.129+2.526*s,49.222,-.029,0,'Bloom',1.123,17+s)
    # A quiet walk between the two beds, with oversized slabs and a
    # porphyry border like those of the western entrance courts.
    for i in range(9):
        y=42.727+i*1.863
        p.slab('Proconnesian',.871,y,.008,2.852,1.848,.126,.012,c=p.rng.uniform(.724,.868),offset=True,chip=.876)
        for t in [-1,1]:
            p.slab('Porphyry',.871+1.449*t,y,.009,.079,1.848,.113,.009,c=.834)
            p.slab('Giallo',.871+1.595*t,y,.006,.195,1.845,.106,.011,c=.851)
    q.slab('Collision',.871,50.148,.01,3.289,16.672,.341)
    # The southern lower walk meets both forum gates and the eastern steps.
    a,b=inset(p,q,-.124,63.396,-.318,-90.)
    stripe(a,b,0.,-38.946,62.178,3.076,.019,2,91)
    a,b=inset(p,q,0.,0.,-.317)
    for i,x in enumerate([-84.41,-73.14,-32.73,-22.04,-11.604,-1.201,9.327]):
        if i==2:continue
        if i==3:drinking_water(a,b,x,66.512,0,180)
        else:
            sitting(a,b,x,66.512,.001)
            pots(a,x+1.916,66.442,-.022,1 if i%3 else 2,'Fern',1.197,i+57)
            roots(a,x,66.851,3.912,.229,-.029,11)
    paired(p,q)
def vergers():
    p,q=point_pair('CourtyardOfClerks')
    # A loggia opening towards the church and lodging on its right.
    range_house(p,q,22.948,52.352,180.,17.143,9.411,4,2,'OldBrick',True)
    house(p,3,36.129,56.978,-.018,0.,width=8.971,depth=7.922,light=True)
    house(p,9,36.06,42.606,-.018,180.,width=8.426,depth=6.464)
    # A surface between church and lodgings, small wells and lightly used
    # ground at the thresholds, no figures or labels in this geometry.
    courtyard_well(p,q,12.142,52.139,-.017,True)
    bed(p,q,42.201,48.081,2.433,9.125,-.032)
    for i in range(3):
        tree(p,'Spire' if i==1 else 'Pillar',42.118,45.156+i*2.999,.132,21-i*54,1.032-i*.015)
    roots(p,25.631,57.446,10.82,.183,-.034,37)
    for i in range(3):
        a=p.sub(18.063+i*4.87,57.122)
        b=q.sub(18.063+i*4.87,57.122)
        if i==1:
            a.instance('Storage',0,.554,-.014,29.,1.141,61.)
            b.drum('Collision',0,.564,-.147,.39,1.316,10)
            a.instance('Jar',.723,.484,-.017,48.,1.15,46.)
        else:
            sitting(a,b,0,.811,-.027,180.)
            pots(a,1.42,.831,-.027,i,'Fern' if not i else 'Nettle',1.147,i*127)
    # At the east end the tower and cypress frame the long walk.
    for i in range(2):
        pots(p,34.001+i*3.874,57.882,-.017,1,'Nettle',.952,i*1279)
    paired(p,q)
def paths():
    inspection('Clerks',[
        stop('Hagia',-43.229,37.834,.001,13,-8,2.188),
        stop('_Screen',-29.147,37.792,.0,4,3,.137,False),
        stop('Corner',-23.522,37.954,-.01,11,41,1.511,False),
        stop('Porch',-18.781,39.878,-.009,14,80,1.409,False),
        stop('_Shelter',-18.783,45.576,.003,13,4,.053,False),
        stop('Tiles',-16.659,45.513,.002,13,4,1.379,False),
        stop('Cypress',-9.782,45.414,.009,8,53,1.32,False),
        stop('Water',-10.586,51.724,-.01,4,219,1.414,False),
        stop('Apse',-17.597,54.761,-.009,12,133,1.477,False),
        stop('Courts',-16.971,57.883,-.018,6,-21,1.338,False),
        stop('Steps',.843,57.786,-.008,13,-84,1.343,False),
        stop('Garden',.866,46.238,.004,11,78,1.317,False),
        stop('School',.865,39.889,.007,11,5,1.347,False),
        stop('Well',12.189,39.927,.006,8,54,1.347,False),
        stop('Clerks',24.224,39.883,.003,11,101,1.412,False),
        stop('Cloth',37.814,39.896,.007,15,125,1.349,False),
        stop('Ledge',53.267,39.831,-.008,8,-92,1.386,False),
        stop('_Turn',61.467,40.003,-.012,11,2,.084,False),
        stop('East',61.724,56.431,.003,7,170,1.363,False),
        stop('Down',61.573,64.819,-.352,-3,-93,1.311,False),
        stop('Dome',36.656,63.328,-.291,25,-132,1.442,False),
        stop('Return',-3.919,63.371,-.298,12,-169,1.417,False),
        stop('SouthGate',-42.367,63.321,-.312,14,88,1.53,False)])
    inspection('StepUp',[
        stop('Low',61.868,65.217,-.346,4,-91,1.887),
        stop('Foot',61.856,60.793,-.327,1,-88,1.317,False),
        stop('Rise',61.818,56.676,-.014,5,-96,1.384,False),
        stop('Houses',57.794,56.716,-.017,9,-141,1.283,False),
        stop('Shade',44.761,56.604,-.022,11,-131,1.382,False),
        stop('_Cross',44.636,52.191,-.016,6,-137,.074,False),
        stop('Alley',44.336,45.914,-.016,11,31,1.465,False),
        stop('End',44.251,39.936,-.007,5,-157,1.414,False)])
def southern():
    porch_bays();court_path();vergers();paths()
