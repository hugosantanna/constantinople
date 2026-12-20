"""A northern extension of the walking district, above the Bosporus.

The route towards the Acropolis follows a proposed alignment. The gates
are internal passages, not city gates. Neither the parcels nor the upper
level purport to be a surveyed street. See Docs/Headland.md for evidence.
"""
from courts import *
from headland_plan import LEVEL, PORTAL, WELL, END, grade


def passage(p,q):
    x,y=PORTAL
    segment(p,q,(x,-30.857),(x,y+3.12),finish='OldBrick',h=3.676,doors=(1,4))
    a,b=inset(p,q,x,y,0,90)
    plain_opening(a,b,0,0,r=2.057,height=2.94,tall=5.936,depth=1.228,finish='Cream')
    segment(p,q,(x,y-3.12),(x,-69.94),finish='OldBrick',h=3.676,doors=(1,))
    # A broken line of threshold flags points to a separate, smaller gate.
    for idx in range(9):
        s=a.sub(0,-3.41+idx*.852)
        s.slab('Flags',0,0,-.002,3.651,.843,.132,.019,c=.76+.018*(idx%4),chip=1.,offset=True)
        for sign in (-1,1):
            s.slab('Blocks',sign*1.873,0,.006,.175,.83,.107,.017,c=.779,chip=1.11,offset=True)
    lamp(a.pt(0,0,2.91),'Vesper',83,625,2270)


def lantern(p,x,y,z,a,length=.837):
    f=p.sub(x,y,z,a)
    f.box('OldDoor',0,0,2.371,.122,.097,.891,.008,c=.753,grain=3)
    f.beam('Wood',(0,-.151,3.198),(0,length+.11,3.198),.116,.091,c=.802)
    f.beam('Cedar',(0,.052,2.602),(0,length*.831,3.154),.096,.083,c=.805)
    for dz in (2.472,2.847,3.081):
        f.drum('Iron',0,.016,dz,.068,.036,n=7)
    hang(f,0,length,3.183,2.421,'Lamp_SilverDish',1.31,.847)
    lamp(f.pt(0,length,2.54),'Vesper',47,411,2160)


def climb():
    from eastern import lowwall
    p,q=point_pair('OrchardClimb')
    paving(p,q,76.29,-61.156,6.743,16.177,'Shady',-.028,.728)
    paving(p,q,82.132,-67.879,5.81,2.691,'Shady',-.031,.744)
    segment(p,q,(79.32,-53.42),(73.17,-53.42),finish='Rubble',h=2.412)
    lowwall(p,q,79.21,-60.053,13.318,90,h=1.137)
    lowwall(p,q,81.986,-66.558,5.725,0,h=1.154)
    lowwall(p,q,84.739,-67.811,2.623,90,h=1.147)
    segment(p,q,(73.17,-69.728),(77.287,-69.728),finish='Blocks',h=3.082)
    for i in range(6):
        x=78.597 if i<4 else 79.986+(i-4)*3.631
        y=-54.873-i*3.379 if i<4 else -67.116
        pots(p,x,y,-.022,i%3,'Fern' if i%2 else 'Bloom',1.081,i+11)
        q.drum('Collision',x,y,-.048,.281,.597,n=10)
    lantern(p,75.331,-53.746,-.544,180)
    # A single continuous collision plane from the orchard to the hill.
    # The cross section lies in the local XZ plane, X uphill.
    f,g=inset(p,q,81.,-69.,0,-90)
    g.profile('Collision',[(0.,-.47),(42.025,-.47),(42.025,LEVEL-.012),(0.,-.012)],0.,7.81)
    f.profile('Rubble',[(0.,-1.572),(42.02,-1.572),(42.02,LEVEL-.079),(0.,-.079)],0.,7.773,.649)
    def flag(mat,start,end,l,r,shift=0.,tone=.77):
        f.face(mat,[(u,v,LEVEL*u/42.-.024+shift) for u,v in
                    ((start,l),(end,l),(end,r),(start,r))],tone)
    flag('Shady',-.083,42.1,-3.86,3.86)
    flag('Setts',-.09,42.08,-2.17,2.17,.011,.816)
    for side in (-1,1):
        x=81.+side*3.74
        for n in range(14):
            y=-70.5-3.*n
            z=float(grade(y))
            # Low east side over the gardens. The other side retains the
            # backs of older plots. Piers hide the joints of the stepped cap.
            if side<0:
                t,b=inset(p,q,x,y,z,-90)
                support_wall(t,b,0,0,3.014,h=2.91+(n//4%2)*.319,finish='OldBrick' if n<8 else 'Battered',roots=False)
                if n in (1,5,9,13):lantern(t,0,.271,0,0)
            else:
                lowwall(p,q,x,y,3.039,90,z,1.169)
                p.box('PaleBrick',x,y-1.473,z-.721,.61,.493,2.001,.017,c=.867,chip=.977)
                p.slab('Cream',x,y-1.473,z+1.363,.713,.621,.142,.016,c=.822,chip=.936)
                # Small trees sit below the parapet, clear of the road.
                if not n%2:
                    tree(p,['Fig','Shade','Orchard'][n%3],88.214,y,-.686,n*51,1.08+n*.008)
            for j in range(4):
                u=3*n+.375+.75*j
                dz=u*LEVEL/42.
                f.slab('Bedrock' if (j+n)%5 else 'Blocks',u,side*2.176,dz+.008,.738,.265,.151,.014,
                       c=f.rng.uniform(.616,.873),chip=1.04,offset=True)
                if (n+j)%3==0:
                    herbs(f,f.rng,u,side*2.361,dz-.044,'Sorrel',.814)
    # Patches of larger re-used flags on the grade.
    for u in (2.,13.,24.,36.):
        for i in range(4):
            for j in range(3):
                start=u+.624*i
                flag(['Flags','Steps','PaleFlags'][(i+j)%3],start,start+.607,-1.959+j*1.321,
                     -.659+j*1.321,.018,f.rng.uniform(.621,.771))
    paired(p,q)


def ribbon(p,path,width,mat,z,tone):
    """A swept carriageway. Centreline and kerb blocks follow the same bend."""
    arc=np.asarray(path,float)
    length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(arc,axis=0),axis=1))]
    v=np.linspace(0.,length[-1],1+round(length[-1]/.896))
    xy=np.column_stack([np.interp(v,length,k) for k in arc.T])
    tangent=np.gradient(xy,axis=0)
    normal=np.column_stack((-tangent[:,1],tangent[:,0]))/np.linalg.norm(tangent,axis=1)[:,None]
    side=normal*(width*.5+.09*np.sin(v*.49))[:,None]
    a,b=xy-side,xy+side
    for i in range(len(v)-1):
        p.face(mat,[(*q,z) for q in (a[i],a[i+1],b[i+1],b[i])],tone)
        for j,e in enumerate((a,b)):
            dx,dy=e[i+1]-e[i]
            mid=(e[i+1]+e[i])*.5
            f=p.sub(*mid,z,degrees(atan2(dy,dx)))
            m=p.rng.choice(['Limestone','Bedrock','Blocks','Bedrock','Rubble'])
            f.slab(m,0,0,p.rng.uniform(.011,.04),max(.16,hypot(dx,dy)-.013),p.rng.uniform(.177,.287),
                   .122,.013,c=p.rng.uniform(.567,.809),chip=1.45,offset=True)
            if p.rng.random()<.17:
                for k in range(1+i%3):
                    herbs(f,f.rng,f.rng.uniform(-.29,.29),(.164+.065*k)*(2*j-1),-.048,
                          'Herb' if i%2 else 'Sorrel',f.rng.uniform(.61,1.16))
    p.mesh.flush()


def terrace():
    from eastern import lowwall
    p,q=point_pair('HeadlandTerrace',0.,0.,LEVEL)
    # The south-east corner steps around the northernmost orchard house.
    # One continuous proxy at grade, with shallow art-only patch repairs.
    outline=[(29.52,-269.62),(100.6,-269.62),(100.6,-126.14),
             (89.72,-126.14),(89.72,-111.),(29.52,-111.)]
    p.floorpoly('Rubble',outline,-.099,4.517,.673)
    p.floorpoly('Shady',outline,-.037,.221,.803)
    q.floorpoly('Collision',outline,-.005,.462)
    # The approach leans right at the tavern, left at the orchard gate.
    # A thinner lane bends back past the lodgings and the burial court.
    ribbon(p,[(81,-110.99),(81.33,-116.8),(79.48,-126.2),(78.74,-141.),
              (79.56,-153.),(78.51,-162.),(77.16,-179.),(77.66,-197.),
              (79.33,-207.8),(79.92,-218.),(78.7,-235.5),(79.39,-244.3),
              (81.6,-250.),(86.6,-254.64),(93.28,-260.57)],4.37,'Setts',-.012,.811)
    ribbon(p,[(48.24,-115.26),(48.633,-129.8),(47.2,-149.),
              (48.08,-163.4),(49.65,-180.42),(49.82,-193.),
              (48.3,-209.57),(48.9,-221.),(47.51,-242.11),(46.57,-253.22)],
           3.48,'Steps',-.021,.759)
    for n,(path,width) in enumerate([
        ([(32.,-117.6),(53.,-119.74),(66.,-119.58),(86.,-117.97)],3.282),
        ([(34.,-162.7),(47.23,-160.),(56.,-160.),(64.,-161.),(76.,-161.),(87.,-160.31)],4.74),
        ([(32.,-203.),(52.,-204.9),(64.,-204.96),(78.3,-202.5),(98.,-203.43)],3.129),
        ([(32.,-253.),(48.,-252.47),(68.,-253.22),(84.72,-253.24)],3.834)]):
        ribbon(p,path,width,'PaleFlags' if n==1 else 'Flags',-.016,.77)
    # Patio paving, including a view over the lower gardens at the end.
    for x,y,w,d,m in [(63.86,-161.31,12.3,7.21,'PaleFlags'),
                      (91.43,-259.25,13.01,13.49,'Flags'),
                      (82.27,-140.192,6.29,15.37,'Steps'),
                      (67.56,-253.78,14.28,12.28,'Setts')]:
        p.slab(m,x,y,-.022,w,d,.215,.022,c=.741,chip=.82)
    courtyard_well(p,q,*WELL,cover=True)
    lamp(p.pt(64.,-161.,2.137),'Vesper',76,598,2270)
    # Mostly screened enclosure. The east parapet opens at each cross lane.
    segment(p,q,(30.,-111.36),(77.277,-111.36),finish='OldBrick',h=3.61,doors=(3,6,8))
    segment(p,q,(84.69,-111.36),(89.22,-111.36),finish='Blocks',h=2.77)
    segment(p,q,(89.22,-111.36),(89.22,-126.61),finish='OldBrick',h=2.931,doors=(1,))
    segment(p,q,(89.22,-126.61),(100.,-126.61),finish='Blocks',h=2.466)
    for a,b,h in [(-111.34,-162.81,3.36),(-162.81,-208.,3.83),(-208.,-269.,2.795)]:
        segment(p,q,(30.,a),(30.,b),h=h,finish='OldBrick' if h>3.6 else 'Battered',doors=(1,9))
    from grove_site import UPPER
    for a,b,h in [(-126.61,-154.,2.36),(-154.,-169.,1.128),(-169.,-196.,2.43),
                  (-196.,UPPER+2.48,1.128),(UPPER-2.48,-211.,1.128),(-211.,-242.,2.481),(-242.,-254.65,1.118),(-264.65,-269.,1.118)]:
        if h<2:lowwall(p,q,100.,(a+b)*.5,a-b,90,h=h)
        else:segment(p,q,(100.,b),(100.,a),h=h,finish='OldBrick',doors=(3,))
    segment(p,q,(30.,-269.),(81.744,-269.),finish='Battered',h=3.518,doors=(2,6,10))
    lowwall(p,q,90.867,-269.,18.582,0,h=1.116)
    paired(p,q)


def street_row(p,label,x,y,yaw,homes,widths,backs,stage=False):
    """Common party walls but varied plot depths, roof heights and fronts.
    Y starts at the first party wall and decreases along the street."""
    step=1 if yaw<0 else -1
    for n,(i,w,front) in enumerate(zip(homes,widths,x)):
        party=tuple(s for s in (-1,1) if 0<=n+s*step<len(homes))
        house(p,i,front,y-w*.5,0,yaw,width=w,depth=abs(backs-front),
              light=(n+len(label))%3!=0,stage=stage,party=party,row=label)
        y-=w


def dwellings():
    p,q=point_pair('UpperWard',0.,0.,LEVEL)
    # Short rows meet at their rear walls. The forecourts stay attached
    # to their own plots, so no later dressing can close a working doorway.
    for n,(y,widths,left,right) in enumerate([
            (-125.6,[9.519,10.744,9.381],[54.153,53.61,54.142],[70.124,70.493,70.06]),
            (-210.08,[8.48,10.01,8.372,9.127],[54.493,54.69,54.271,53.618],[70.91,70.28,70.863,70.542])]):
        back=62.172+.42*n
        street_row(p,'WaterWest'+str(n),left,y,90,([8,5,3],[4,6,0,11])[n],widths,back)
        street_row(p,'WaterEast'+str(n),right,y,-90,([2,7,12],[1,5,3,4])[n],widths[::-1],back)
        for side in (-1,1):
            at=y+.848 if side>0 else y-sum(widths)-.921
            bed(p,q,back,at,5.19,1.15,-.019)
            for j in (-1,1):
                tree(p,['Pillar','Orchard','Fig','Spire'][(j+side+n)%4],back+j*1.387,at,.194,93+28*j,
                     .855 if j==1 else 1.06)
    paired(p,q)
    p,q=point_pair('UpperShops',0.,0.,LEVEL)
    street_row(p,'Weavers',[41.7,41.1,41.882,42.063],-124.89,-90,[5,4,1,7],
               [7.67,8.8,6.9,8.11],31.11)
    street_row(p,'Wines',[87.066,86.2,86.591],-166.89,90,[7,12,0],
               [9.47,11.813,9.135],98.977)
    street_row(p,'Forecourt',[87.274,87.41],-209.19,90,[9,11],
               [7.58,8.349],98.612)
    # A private back wall with a gated thoroughfare visible from the well.
    street_row(p,'NorthEnd',[42.5,42.344],-244.374,-90,[4,5],[9.54,11.475],31.46)
    for i,x in enumerate((49.495,59.976,70.31)):
        house(p,[6,9,2][i],x,-258.212+.42*i,0,0,10.34,9.732,light=i==2,party=((-1,) if i else ())+((1,) if i!=2 else ()),row='Ridge')
    for x,y,a in ((41.806,-156.32,-90),(86.03,-176.78,90),(86.5,-196.07,90),(42.46,-245.11,-90)):
        p.drum('Bedrock',x,y,-.136,.386,.197,n=11,b=.023,c=.761)
        pots(p,x,y,.062,2,'Bloom',1.33,int(x*3))
        q.drum('Collision',x,y,-.11,.334,.71,n=10)
    paired(p,q)


def hill_edge():
    # The next courts recede beyond the guarded parapet. No scenery over
    # the church and hospice sites west of the playable road.
    p=Frame(Piece('UpperDistant'),0.,0.,LEVEL)
    p.slab('Shady',60.52,-279.,-.287,57.22,18.83,4.691,c=.628)
    house_line(p,-.268,-272.82,33.96,79.733,[7,0,4,11,3,9],1966,.562,outline=True)
    for i in range(13):
        x=33.2+4.182*i
        p.instance('DistantTree'+str(i%5),x,-283.-(i%4),-.827,49*i,1.277+(i%3)*.132)
    for i in range(15):
        y=-132.67-8.4*i
        x=103.781+p.rng.uniform(0.,6.254)
        k=p.rng.uniform(.917,1.414)
        from grove_site import UPPER
        if abs(y-UPPER)>5.5:
            p.instance('DistantTree'+str(i%5),x,y,-2.91,83*i,k)
    p.mesh.save()


def market_corner():
    p,q=point_pair('UpperMarket',0.,0.,LEVEL)
    for j,(y,kind) in enumerate([(-157.32,'grocer'),(-162.46,'potter')]):
        stall(p,q,83.883,y,90,2+j,kind)
    for i,(x,y) in enumerate(((91.,-158.),(96.,-163.22),(87.,-199.87),(96.5,-207.6))):
        bed(p,q,x,y,3.927,3.201,-.016)
        tree(p,['Shade','Orchard','Fig','Pillar'][i],x,y,.202,19+i*26,1.057)
    sitting(p,q,95.41,-157.867,0.,-90)
    paired(p,q)


def headland():
    climb()
    terrace()
    dwellings()
    hill_edge()
    market_corner()
    from upper_trade import tavern,inn
    from headwalk import routes
    tavern()
    inn()
    from upper_gardens import garden,chapel_yard
    garden()
    chapel_yard()
    routes()


def passers(c):
    from streetscape import INDEX
    c.pathway('From the orchards',INDEX['Pilgrim'],[(76.168,-59.18,2.),(77.67,-67.248),(79.477,-68.326),(80.17,-70.96),
              (80.6,-102.),(81.738,-115.66,3.),(82.126,-105.14),(81.983,-71.09),(80.017,-68.601),(77.584,-67.238)],
              day=True,pace=.958)
