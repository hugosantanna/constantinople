"""Connect the banquet service lane, garden, Octagon and side court.

All are additive, on the First Hill cut. Keep the two real stairwells clear
both above and below the masonry. Unbuilt plots south of the walk remain
available for the lower precinct.
"""
from palace_mason import pair, floor, tiles, flight, wall, shaft, garden, rail, foliage, lantern
from palace_stoa import band
from palatine_dress import dress, frieze


def shelter(p,q,x,y,yaw=0,depth=3.55,level=0):
    """Vine-trained summer shade. Light, and open to the sea."""
    t,b=p.sub(x,y,level,yaw),q.sub(x,y,level,yaw)
    for side in (-1,1):
        for u in (-3.79,3.79):
            shaft(t,b,u,side*depth*.5,0.,3.178,.261,'Proconnesian')
        t.box('PalaceOak',0,side*depth*.5,3.146,8.454,.267,.351,.019,grain=1)
        band(t,-4.05,4.05,side*(depth*.5+.14),3.165,.288,facing=side)
    for j in range(23):
        u=-4.11+j*.3733
        t.box('Cedar',u,0,3.48,.16,depth+.991,.15,.01,c=t.rng.uniform(.61,.92),grain=2)
        if j%4==0:
            t.instance('VineSprig'+str(j//4%4),u,.6*t.rng.uniform(-depth,depth),3.598,
                       t.rng.uniform(0,360),k=1.136,limit=49)
    b.box('Collision',0,0,3.17,8.51,depth+.844,.48)
    lantern(t,0,depth*.5,3.18,.314,.885,'Flask',119)


def end_screen(p,q,x,y,yaw=0):
    """Resting bay, winding the serving lane behind the closed antechamber."""
    t,b=p.sub(x,y,0,yaw),q.sub(x,y,0,yaw)
    for k in (-1,1):
        t.box('MarbleCut',k*1.223,0,-.026,.287,.829,.501,.028,c=.824)
    t.slab('PaleBrick',0,0,.572,3.297,.837,.12,.028)
    t.box('Proconnesian',0,-.38,.469,3.21,.132,.463,.015,c=.739)
    b.box('Collision',0,0,-.033,3.312,.861,.905)


def orchard(p,q,x,y,width,length,num=0,h=.24,level=0):
    a,b=p.sub(x,y,level),q.sub(x,y,level)
    a.box('ClayLoam',0,0,-.032,width,length,h+.029,c=.728,offset=True)
    b.box('Collision',0,0,-.026,width+.214,length+.214,h+.16)
    for s in (-1,1):
        a.box('Blocks',width*.5*s,0,-.013,.22,length-.18,h+.123,.022,c=.84)
        a.box('Blocks',0,length*.5*s,-.013,width+.18,.22,h+.125,.022,c=.92)
    n=max(1,round(length/5.97))
    for i in range(n):
        u=a.rng.uniform(-.25,.25)*width
        v=length*((i+.5)/n-.5)
        k=a.rng.uniform(.716,.976)
        idx=(i+num)%5
        names=['GroveCypressHigh','GroveCypressFork','GroveCypressLean','GroveCypressHigh','GroveOakCrook']
        # Avoid a wide canopy in narrow beds.
        name=names[0 if width<5 and idx==4 else idx]
        a.instance(name,u,v,h-.061,i*137.51,k=k,limit=160)
        b.drum('Collision',u,v,h-.017,.32*k,4.66*k,n=8)
        foliage(a,u,v,h,8,1.397,min(2.19,width*.32))
        foliage(a,-u,v+1.207,h,4,.931,.611)


def west():
    with pair('TribunalLane',.20) as (p,q):
        floor(p,q,-94,-6,264,265,z=-.026,material='RegiaPaving',base=-1.3)
        floor(p,q,-94,-88,265,350,material='PaleFlags',base=-1.71)
        floor(p,q,-58,-54,265,292,material='PaleFlags',base=-1.58)
        # A shallow underlay runs below the curve of the horseshoe court.
        floor(p,q,-58,6,292,315,z=-.052,material='RegiaPaving',base=-1.763)
        floor(p,q,-58,-53.6,315,342,material='PaleFlags',base=-2.827)
        floor(p,q,-53.6,-43,315,325.6,material='PaleFlags',base=-2.41)
        floor(p,q,-50.4,-43,325.6,342,material='PaleFlags',base=-2.41)
        floor(p,q,-58,-43,342,350,material='RegiaPaving',base=-2.826)
        floor(p,q,-94,-43,350,372,material='PaleFlags',base=-3.71)
        tiles(p,-92.536,-89.946,265,350,1.29,2.14,m='Limestone')
        tiles(p,-92.536,-57.,355.5,358.5,2.142,1.5)
        tiles(p,-51.44,-48.56,342.012,350.217,1.41,1.354)
        tiles(p,-51.44,-48.56,363.719,369.73,1.41,1.21)
        rail(p,q,-93.759,264.,-93.759,371.685,h=1.15,base=-1.48)
        rail(p,q,-94.,371.685,-43,371.685,h=1.06,base=-3.76)
        # Alternate a solid parapet and high garden windows facing the race track.
        for i in range(9):
            y=270.75+9*i
            f=p.sub(-93.682,y,.0,90)
            b=q.sub(-93.682,y,.0,90)
            wall(f,b,0,0,2.931,.586,3.341)
            f.box('Cedar',0,0,3.271,3.42,.838,.085,.011)
            f.box('UmberTiles',0,0,3.349,3.48,.828,.097,.011)
            f.box('RegiaPatch',0,-.306,.526,2.516,.067,2.477,.013,c=.82)
            for sign in (-1,1):
                f.box('Limestone',1.25*sign,0,.0,.263,.735,3.21,.02)
            if i%2:
                f.rod('Bronze',(0,-.25,2.988),(0,-1,2.988),.034)
                lantern(f,0,-.85,2.986,.321,.74,'Flask',106)
            elif i!=6:
                foliage(f,0,-.57,.0,4,.85,.33)
        orchard(p,q,-84,352.77,5.88,3.465,2)
        orchard(p,q,-69.77,352.77,11.19,3.465,1)
        for i,x in enumerate((-89,-79,-69,-59)):
            orchard(p,q,x,364.58,7.31,7.53,i*3)
            end_screen(p,q,x,360.16,180)
        shelter(p,q,-74.,357.,depth=3.994)
        # Green pockets behind the closed outer arc.
        orchard(p,q,-53.35,308.21,5.25,8.44,2,level=-.052)
        orchard(p,q,-47.29,320.35,4.29,5.677,3)
        orchard(p,q,-47.61,333.92,2.97,11.88,1)
        rail(p,q,-43.256,324.8,-43.256,366.45,h=.964,base=-3.219)
        # Low box-shaped pots around the real, open stair, never across it.
        for y in [344.57,348.12]:
            garden(p,q,-55.693,y,.992,None,scale=.664,num=0)
        # Room on one side for a direct lane to the upper threshold.
        for y in [277,287]:
            end_screen(p,q,-57.5,y,90)


def east():
    with pair('TribunalGardens',.2) as (p,q):
        floor(p,q,-8,6,265,292,z=-.03,material='PaleFlags',base=-1.236)
        floor(p,q,-6,6,250,265,z=-.017,material='RegiaPaving',base=-1.241)
        floor(p,q,6,16,250,315,z=-.024,material='RegiaPaving',base=-1.676)
        floor(p,q,-43,16,315,322.5,material='RegiaPaving',base=-2.135)
        floor(p,q,-43,4,322.5,325,z=-.018,base=-2.314)
        floor(p,q,13,16,322.5,325,z=-.018,base=-2.421)
        rail(p,q,-6,250.3,15.7,250.3,h=1.24,base=-1.5)
        for y0,y1 in ((250.3,271.88),(277.92,324.87)):
            rail(p,q,15.7,y0,15.7,y1,h=1.137,base=-2.78)
        rail(p,q,-42.94,324.739,3.9,324.739,h=1.122,base=-2.431)
        rail(p,q,13.08,324.739,15.985,324.739,h=1.122,base=-2.46)
        for i,y in enumerate([257.54,266.95,282.43,294.36,307.74]):
            orchard(p,q,9.202,y,6.35,7.451,i,level=-.024)
        orchard(p,q,-.73,259.6,5.659,11.879,1,level=-.017)
        orchard(p,q,-.73,284.254,5.976,10.622,0,level=-.03)
        orchard(p,q,-4.42,302.942,6.71,12.647,4,level=-.052)
        orchard(p,q,-12.813,310.643,6.17,4.23,1,level=-.052)
        for y in (277.224,307.75):
            shelter(p,q,3.71,y,90,depth=3.144,level=-.021)
        tiles(p,-34.05,-28,315,317.54,1.51,1.26)
        tiles(p,-34.05,12.986,317.552,320.676,1.79,1.565)
        tiles(p,4.006,12.98,320.689,322.487,1.485,1.91)
        # The wide descent announces the change from tended garden to fragments.
        flight(p,q,8.5,325,-.96,180,9.,2.50,.96,6,base=-2.001)
        for x in (3.78,13.22):
            t=p.sub(x,322.5)
            shaft(p,q,x,322.5,0,4.612,.451,'RedMarble')
            t.box('MarbleCut',0,0,4.604,1.571,1.39,.244,.03)
            t.box('Blocks',0,0,4.841,1.439,1.2,.171,.022,c=.748)
            t.box('Giallo',0,0,5.014,1.493,1.282,.064,.013)
            t.rod('Bronze',(0,.12,3.271),(0,1.167,3.271),.032)
            lantern(t,0,.998,3.263,.381,1.15,'Flask',119)
        for x,y in ((10.63,314.61),(14.18,319.31)):
            garden(p,q,x,y,1.089,None,z=-.023 if y<315 else 0.)


def revetment(p,q):
    """Blind arches and brick repairs under the southern viewpoint."""
    for x in range(-40,16,5):
        t=p.sub(x,371.981)
        t.box('PalatineBlock',0,0,-5.29,.736,.661,5.518,.026,c=.74)
        dress(t,0,.3305,-5.23,.705,3.18,9,depth=.073,key='southern abutment')
        dress(t,0,.3305,-1.72,.705,1.59,4,depth=.056,key='southern crown')
        t.box('PaleBrick',0,0,-2.01,1.009,.811,.267,.017)
        if x>=15:break
        t.box('OldBrick',2.5,.017,-4.967,4.393,.17,4.74)
        t.box('PalatineBond',2.5,.079,-4.929,4.13,.166,2.589,c=.68)
        t.spandrel('ArchBrick',2.5,.16,-2.211,2.146,.126,-.361,rise=1.368)
        t.voussoirs('PaleBrick',2.5,.21,-2.211,2.146,.197,.246,15,'RedBrick',3,rise=1.368)
        t.box('Blocks',2.5,.1,-.418,4.969,.316,.265,.016)
        t.box('PalatineVein',2.5,.13,-.169,4.985,.366,.116,.016)
        frieze(t,2.5,.258,-.399,4.13,.207)
    q.box('Collision',-12.5,372.161,-5.384,56.,.338,5.434)


def lower():
    with pair('DaphneWalk',-.76) as (p,q):
        floor(p,q,-8,16,325,331,material='PaleFlags',base=-2.641)
        floor(p,q,0,16,331,339,material='PaleFlags',base=-2.637)
        floor(p,q,6,16,339,345,material='DaphnePaving',base=-3.342)
        floor(p,q,0,16,345,355,material='RegiaPaving',base=-3.945)
        floor(p,q,-43,16,355,372,material='RegiaPaving',base=-4.064)
        floor(p,q,-43,-24,349,355,material='PaleFlags',base=-2.846)
        floor(p,q,-43,-24,325,333,material='PaleFlags',base=-2.04)
        floor(p,q,-43,-42,333,349,material='PaleFlags',base=-2.74)
        for y0,y1 in ((325.,356.9),(363.9,371.71)):
            rail(p,q,15.72,y0,15.72,y1,h=1.161,base=-5.32)
        # The grove stair lands between two of the existing piers.
        rail(p,q,-43,371.69,-14.6,371.69,h=1.,base=-3.248)
        rail(p,q,-10.4,371.69,15.95,371.69,h=1.,base=-3.248)
        revetment(p,q)
        tiles(p,8.85,12.043,325,339,1.53,1.92,m='Limestone')
        tiles(p,8.85,12.043,345,369.94,1.53,1.91,m='Limestone')
        tiles(p,-40.43,8.845,366.61,369.94,1.96,1.69,m='Limestone')
        # All southern points return to the Octagon on a six-riser flight.
        flight(p,q,-40.42,368.29,.0,90,4.07,2.58,.96,6,base=-3.414)
        rail(p,q,-42.94,370.33,-42.94,371.74,h=1.975,base=-3.31)
        orchard(p,q,-37.,328.946,6.87,4.15)
        orchard(p,q,3.438,333.844,3.47,6.829,1)
        for j,x in enumerate([-37.818,-29.123,-18.82,-9.127,1.13]):
            orchard(p,q,x,361.142,7.24,6.581,3+j)
            if j%2==0:end_screen(p,q,x,365.371)
        shelter(p,q,10.46,349.488,90,depth=4.986)
        for y in (332.1,355.643,366.671):
            garden(p,q,13.963,y,1.327,'GroveCypressFork',scale=.742,num=int(y))
        # Wet patch, roots and fallen plaster along the neglected northern edge.
        for i in range(13):
            foliage(p,-41.275+1.313*i,331.965,.001,5,.85,.519)
        for i in range(6):
            foliage(p,-41.339+2.932*i,350.627,.001,5,.98,.64)


def build(world):
    west()
    east()
    lower()
    return dict(serviceLane=[-91.29,329.5,.20],descent=[8.5,325,-.76],
                westReturn=[-40.42,368.29,-.76],gate=[8.49,342,-.76])
