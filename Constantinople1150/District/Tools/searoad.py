"""Walk from the upper orchard terrace to the inside of the Mangana gate.

The service lane uses angled stone inclines with level yards between.
Only the sloping ground determines the walking surface. Patches, joints
and drain linings are thin art layers. All coordinates are district metres.
"""

from courts import *
from headland import lantern
from eastern import lowwall
from shore_plan import ROAD, SHELVES, RADIUS, shore, INLAND


def edge(p,q,a,b,h=1.106):
    x,y=a
    u,v=b
    length=hypot(u-x,v-y)
    lowwall(p,q,(x+u)*.5,(y+v)*.5,length+.097,degrees(atan2(v-y,u-x)),h=h)


def throat(i):
    """Cross section. The last one rotates to meet the gate courtyard."""
    x,y,z=ROAD[i]
    if i==len(ROAD)-1:
        return tuple((*shore(-s*RADIUS,INLAND),z) for s in (-1,1))
    return (x,y-RADIUS,z),(x,y+RADIUS,z)


def grade_lane(i):
    p,q=point_pair('SeaGrade%02d'%i)
    (a,b),(c,d)=throat(i),throat(i+1)
    length=dist(ROAD[i],ROAD[i+1])

    def pt(t,y,h):
        x,v,z=blend(blend(a,b,.5+y/(2*RADIUS)),blend(c,d,.5+y/(2*RADIUS)),t)
        return x,v,z+h

    def strip(f,m,j,k,l,r,h,tone=1.):
        f.face(m,[pt(j,l,h),pt(k,l,h),pt(k,r,h),pt(j,r,h)],tone)

    strip(q,'Collision',0,1,-RADIUS,RADIUS,-.012)
    strip(p,'Shady',0,1,-RADIUS,RADIUS,-.042,.816)
    strip(p,'Setts',0,1,-2.456,2.456,-.023,.772)
    n=max(3,round(length/1.14))
    # Repaired sections and the paler rim of the drainage channel.
    for j in range(n):
        if (j+2*i)%12 in (5,6,7) or (j==0 and i%2):
            for k in range(4):
                x=-2.398+1.2*k
                strip(p,'Steps' if (j+k)%3 else 'Flags',(j+.01)/n,(j+.992)/n,x,x+1.179,
                      -.011,p.rng.uniform(.602,.834))
        for s in (-1,1):
            v=s*2.585
            strip(p,'Blocks' if (i+j)%5 else 'Bedrock',j/n,(j+.986)/n,v-.135,v+.135,
                  -.008,p.rng.uniform(.613,.827))
            strip(p,'OldBrick',(j+.013)/n,(j+.986)/n,v+.263*s-.114,v+.263*s+.114,
                  -.021,p.rng.uniform(.57,.826))
            if p.rng.random()<.16:
                herbs(p,p.rng,*pt((j+.36)/n,s*2.989,-.06),'Sorrel',p.rng.uniform(.52,1.2))

    from grove_site import BAYS
    for side in (-1,1):
        def line(t,h,offset=0.):
            return pt(t,side*(RADIUS-offset),h)
        # The visible plinth meets the cut terrain on each side.
        outer=[line(0,-7.2),line(1,-7.2),line(1,-.041),line(0,-.041)]
        p.face('Rubble',outer if side<0 else outer[::-1],.702)
        rails=max(1,round(length/3.487))
        for j in range(rails):
            if i==5 and side==1 and j in BAYS:
                continue  # stepped side road into the grove
            t=j/rails
            u=(j+1)/rails
            start=line(t,0)
            end=line(u,0)
            angle=degrees(atan2(end[1]-start[1],end[0]-start[0]))
            w=hypot(end[0]-start[0],end[1]-start[1])
            fall=end[2]-start[2]
            f,g=inset(p,q,*start,angle)
            wood=i in (3,7,11) and side>0
            height=1.019 if wood else (1.09 if side>0 or i in (0,5,9,12) else 1.819)
            g.profile('Collision',[(-.081,-.795),(w+.08,fall-.795),
                      (w+.08,fall+height),(-.081,height)],0,.489)
            top=.267 if wood else height-.114
            f.profile('OldBrick' if i in (1,9) else 'Rubble',
                      [(-.04,-.796),(w+.04,fall-.796),(w+.04,fall+top),(-.04,top)],0,.433,.753)
            for k in range(3):
                l=(k+.006)/3.
                r=(k+.994)/3.
                f.beam('Cream' if k else 'Blocks',(l*w,0,l*fall+top+.029),
                       (r*w,0,r*fall+top+.029),.547,.137,c=p.rng.uniform(.663,.841))
            if wood:
                for h in (.574,.987):
                    f.beam('OldDoor',(-.027,0,h),(w+.026,0,fall+h),.137,.107,c=.763)
                f.box('Cedar',0,0,.238,.179,.181,.91,.015,c=.692,grain=3)
            elif (i+j)%3==0 or not j:
                f.box('PaleBrick',0,0,-.414,.548,.588,height+.604,.021,c=.814,chip=.957)
                f.slab('Limestone',0,0,height+.251,.64,.694,.122,.017,c=.829,chip=.965)
            if j==rails//2 and side<0 and i not in (0,12):
                lantern(f,0,.239,height-2.091,0)
            if (i+j)%4==0 and i>0:
                herbs(f,f.rng,w*.561,-side*.359,fall*.561-.079,'Sorrel',1.394)
    paired(p,q)


def apron(p,q,i):
    x,y,z=ROAD[2*i]
    w=ROAD[2*i+1][0]-x
    left,right=SHELVES[i]
    f,g=inset(p,q,x,y,z)
    mid=(right-left)*.5
    f.slab('Rubble',w*.5,mid,-.083,w,left+right,7.468,c=.644)
    f.slab('Shady',w*.5,mid,-.036,w,left+right,.362,c=.784)
    g.slab('Collision',w*.5,mid,-.012,w,left+right,.429)
    f.slab('Setts',w*.5,0,-.023,w,4.94,.104,c=.766)
    for s,b in ((-1,left),(1,right)):
        edge(f,g,(0,s*b),(w,s*b),1.194)
        for at in (0,w):
            edge(f,g,(at,s*RADIUS),(at,s*b),1.113 if at else 1.839)
        for j in range(round(w)):
            f.slab('Blocks',j+.5,s*2.596,-.008,.983,.232,.164,.016,
                   c=f.rng.uniform(.647,.791),chip=1.013,offset=True)
        for j in range(3):
            f.slab('Flags',w*.5,s*(2.999+.794*j),-.016,w-.819,.778,.137,.012,
                   c=f.rng.uniform(.72,.827),chip=1.059,offset=True)
    return f,g,w


def neighbours(p,w,side,front,depth,indices,name):
    """Same family and trims as the hill street, with working yards."""
    a=0 if side<0 else 180
    box=w-1.34
    count=len(indices)
    for k,index in enumerate(indices):
        x=.67+(k+.5)*box/count
        party=tuple(s for s in (-1,1) if 0<=k-s*side<count)
        house(p,index,x,front*side,0.,a,box/count,depth,
              light=bool((k+index)%2),party=party,row=name)


def cistern_garden():
    # Leave the mapped Kimyahane site clear of the previous house row.
    # No assumption about the exact outline or its date of use.
    from headland_plan import LEVEL
    p,q=point_pair('CisternGarden',0.,0.,LEVEL)
    p.slab('PaleFlags',91.176,-236.788,-.018,14.67,20.16,.188,.031,c=.698)
    courtyard_well(p,q,88.8,-233.3,cover=False)
    for j,(x,y,w,d) in enumerate(((96.,-235.6,4.86,15.),(89.566,-243.2,5.,3.11),
                                  (85.71,-227.968,3.38,2.244))):
        bed(p,q,x,y,w,d,-.018)
        for k in range(3 if not j else 1):
            tree(p,['Fig','Shade','Pillar','Orchard','Fig'][2*j+k],
                 x,y+(4.59*(k-1) if not j else 0),.224,17+j*79+k*31,1.+.17*k)
    sitting(p,q,92.769,-235.668,.001,90)
    lantern(p,99.749,-245.654,-.463,90)
    paired(p,q)


def courts_below():
    from upper_gardens import vine_walk
    p,q=point_pair('SeaLane')
    # The old Forecourt pair moves to the first shelf. Keep the wall of
    # buildings on one side only at this bend to open the view downhill.
    f,g,w=apron(p,q,1)
    neighbours(f,w,-1,6.158,10.934,[4,13],'UpperTurn')
    vine_walk(f,g,8.159,7.073,0,4,2.826,2.863)
    sitting(f,g,7.74,7.85,0.,180)
    for j in range(3):
        x=3.32+5.47*j
        bed(f,g,x,10.848,4.776,2.716,-.028)
        tree(f,['Pillar','Orchard','Fig'][j],x,10.79,.211,59*j,.926)
    # A dyer and a small common drying yard with cloth overhead.
    f,g,w=apron(p,q,2)
    neighbours(f,w,1,6.486,11.756,[6,11],'Fullers')
    stall(f,g,5.211,-5.832,0,2,'dyer')
    stall(f,g,10.018,-5.811,0,3,'cloth')
    for k in range(3):
        y=-8.04-k*1.727
        for x in (2.221,17.913):
            f.box('OldDoor',x,y,-.103,.181,.166,4.443,.011,c=.819,grain=3)
            g.box('Collision',x,y,-.135,.188,.184,4.495)
        clothesline(f,(2.221,y,4.198),(17.913,y,4.176),f.rng,8)
    bed(f,g,18.137,-6.618,3.566,2.139,-.018)
    tree(f,'Fig',18.112,-6.618,.208,9,1.)
    # A drinking place at the dog-leg. Well away from the suggested
    # Hodegon site. The rise above the seaward side shelters an orchard.
    f,g,w=apron(p,q,3)
    neighbours(f,w,-1,5.481,9.512,[1,8],'WellBend')
    f.slab('Flags',8.861,9.361,-.012,11.913,8.051,.174,.028,c=.819)
    courtyard_well(f,g,8.518,9.331,cover=True)
    sitting(f,g,3.821,10.051,0.,90)
    for j in range(3):
        x=3.435+5.56*j
        bed(f,g,x,17.795,3.641,5.482,-.026)
        tree(f,['Orchard','Shade','Orchard'][j],x,17.418,.192,118*j,1.148)
    for n in (0,1):
        pots(f,15.667,8.83+1.882*n,-.01,1+n,'Bloom',1.387,106+n)
        g.drum('Collision',15.667,8.83+1.882*n,-.06,.398,.931)
    # Opposing tenements on the broadest terrace.
    f,g,w=apron(p,q,4)
    neighbours(f,w,-1,9.175,11.872,[12,3],'Boatwrights')
    neighbours(f,w,1,6.997,9.911,[7,0],'SaltStreet')
    for j in range(3):
        at=3.419+j*7.512
        bed(f,g,at,-5.914,3.227,2.673,-.013)
        tree(f,['Pillar','Fig','Orchard'][j],at,-6.002,.2,71*j,.947)
    # The lowest shelf looks directly across to the sea curtain.
    f,g,w=apron(p,q,5)
    neighbours(f,w,-1,6.146,11.442,[2],'Pilots')
    stall(f,g,4.267,6.745,180,0,'potter')
    sitting(f,g,11.793,5.287,-.013,180)
    bed(f,g,10.469,9.338,6.793,3.377,-.015)
    for i in range(2):
        tree(f,['Pillar','Fig'][i],8.72+3.617*i,9.329,.21,126*i,1.053)
    paired(p,q)


def searoad():
    cistern_garden()
    grade_lane(0)
    for i in (1,3,5,7,9,11,12):
        grade_lane(i)
    courts_below()
