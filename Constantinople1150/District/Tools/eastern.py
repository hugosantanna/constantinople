"""Eastern walk by the relic chapels and stair to the roof terrace.
The broad position of the chapels and processional connection have textual
support. The arrangement, terrace and scenic route are artistic choices.
"""
from college import *
import envelope as shell

# Local centres and north/south dimensions, an interpretation. Keep the
# church grille line and the processional crossing clear. See Sophia.md.
ANNEXES={'Nicholas':(45.155,-34.463,9.278,6.742),
         'Well':(45.186,34.407,9.132,6.628)}
CROSSING=26.384


def threshold_walk(p,q,x,y,depth):
    """A short stone return from each porch to the processional path."""
    side=1 if y>0. else -1
    # The paving stops at the existing transverse course of the diabatika.
    # Both threshold and low band are measured from the same corner.
    pier=53.331-1.998
    length=pier-x
    width=2.614
    reach=abs(y)-.5*depth-CROSSING-1.593
    def run(f,b,L):
        f.slab('Mortar',.5*L,0.,-.012,L,width,.216,c=.713)
        b.slab('Collision',.5*L,0.,.008,L,width,.229)
        n=max(1,round(L/1.366))
        for i in range(n):
            for j in (-1,0,1):
                stone='Proconnesian' if (i+j)%2 else 'MarbleCut'
                f.slab(stone,(i+.5)*L/n,.753*j,.008,L/n-.013,.744,.135,.01,
                       c=f.rng.uniform(.734,.853),chip=.791,offset=True)
        for s in (-1,1):
            f.slab('Verde',.5*L,s*1.189,.007,L,.111,.136,.006,c=.736)
            f.slab('Chalk',.5*L,s*1.274,.004,L,.058,.134,.004,c=.845)
    arm=CROSSING*side
    half=.5*width
    run(*inset(p,q,x+half,arm),length-half)
    run(*inset(p,q,x,arm+half*side,0.,90.*side),reach-half)
    # Turn both stone borders through the square without a transverse
    # line or a double layer of flags where the two runs meet.
    a,b=inset(p,q,x,arm)
    a.slab('Mortar',0,0,-.012,width,width,.216,c=.713)
    b.slab('Collision',0,0,.008,width,width,.229)
    for i,j in product((-1,0,1),repeat=2):
        stone='Proconnesian' if (i+j)%2 else 'MarbleCut'
        # The edge flags extend under the line where the inside border
        # turns. Meet each run with the same narrow mortar joint.
        across=.178 if i==1 else 0.
        along=.178 if j==side else 0.
        if across and along:
            # Notch the inner corner for the mitred green and white rim.
            notch=[(.381,.381),(1.303,.381),(1.303,1.125),
                   (1.125,1.125),(1.125,1.303),(.381,1.303)]
            a.floorpoly(stone,[(u,v*side) for u,v in notch],.008,.135,c=.816)
        else:
            a.slab(stone,.753*i+.5*across,.753*j+side*.5*along,.008,
                   .744+across,.744+along,.135,.01,c=.816)
    for m,lo,hi,z in [('Verde',1.1335,1.2445,.007),('Chalk',1.245,1.303,.004)]:
        for s in (-1,1):
            border=[(s*lo,s*lo),(half,s*lo),(half,s*hi),(s*hi,s*hi)]
            a.floorpoly(m,[(u,v*side) for u,v in border],z,.134,c=.771)
            a.floorpoly(m,[(v,u*side) for u,v in border],z,.134,c=.771)


def chapel(which):
    x,y,w,d=ANNEXES[which]
    # A pair of satellite structures flanking the great apse.
    p,q=point_pair('Relic'+which,x,y,-.017)
    # The earlier envelopes extended through the eastern grilles. Keep
    # both shrines between the aisle and the independent shelter columns.
    h=9.934
    p.box('PaleBrick',0,0,-.669,w,d,h+.68,c=.868)
    q.box('Collision',0,0,-.674,w,d,h+.641)
    for i in range(4):
        a,b=inset(p,q,0,0,0,90*i)
        dx,dy=(w,d) if i%2==0 else (d,w)
        a,b=inset(a,b,0,dy*.5)
        a.box('Blocks',0,.042,-.448,dx+.091,.289,1.387,.03,c=.789)
        b.box('Collision',0,.042,-.402,dx+.042,.265,1.337)
        shell.ashlar(a,dx,.04,.933,2,.446,.187)
        shell.fabric(a,dx,.011,1.828,9.644,i*27+round(y),.424)
        front=0 if y<0 else 2
        for s in [-1,1]:
            u=dx*.5-.321
            a.box('RedBrick',u*s,.124,-.449,.644,.381,h+.57,.018,c=.824)
            a.box('Blocks',u*s,.186,-.313,.822,.471,1.338,.021,c=.79,offset=True)
            a.box('Limestone',u*s,.221,.954,.967,.556,.199,.021,c=.94)
            b.box('Collision',u*s,.124,-.412,.624,.357,h+.502)
            b.box('Collision',u*s,.186,-.315,.805,.45,1.367)
            b.box('Collision',u*s,.221,.954,.938,.532,.18)
            if i==front:
                # Include the mouldings in the fit between the portal cap
                # and each corner pier. The outer faces retain wider lights.
                at=.5*(2.609+dx*.5-.688)
                blind_arch(a,at*s,.178,2.211,.61,3.018,'RedBrick','Dark',1,True)
                blind_arch(a,at*s,.174,6.35,.637,2.049,'RedBrick','WindowLight2',1,True)
            elif i==3:
                # A pair of long narrow openings toward the passage.
                blind_arch(a,1.553*s,.178,2.211,1.109,3.018,'RedBrick','Dark',1,True)
                blind_arch(a,1.535*s,.174,6.35,1.124,2.049,'RedBrick','WindowLight2',1,True)
            elif i==1:
                blind_arch(a,1.44*s,.159,5.172,.967,2.812,'PaleBrick','Battered',1)
            else:
                blind_arch(a,dx*.319*s,.178,2.211,1.042,3.018,'RedBrick','Dark',1,True)
                blind_arch(a,dx*.313*s,.174,6.35,1.216,2.049,'RedBrick','WindowLight2',1,True)
        if i==front:
            a.box('OldBrick',0,.211,.016,4.647,.538,7.557,.016,c=.914)
            # The closed surround projects beyond both jambs. A visitor
            # can sidestep between its outer return and a candle stand.
            b.box('Collision',0,.211,.016,4.623,.514,7.531)
            opening(a.sub(y=.386),b.sub(y=.386),2.36,3.662,.351,False,'HolyWell','Giallo',False,external=True)
            a.box('Cream',0,.396,7.23,4.96,.721,.311,.019,c=.916)
            a.box('Lead',0,.501,7.486,5.217,.831,.171,.027,c=.797)
            a.slab('MarbleCut',0,.767,.048,4.419,1.684,.372,.024,c=.884,chip=.927)
            b.slab('Collision',0,.767,.039,4.439,1.722,.382)
            for s in [-1,1]:standard(a,b,1.832*s,1.173,.046,s*90,.632)
        elif i==3:
            rosette(a,0,.159,5.894,.617,'Giallo','Verde')
        elif i!=1:
            blind_arch(a,0,.173,1.599,3.314,4.345,'OldBrick','Dark',3,True)
            rosette(a,0,.189,7.647,.82,'Giallo','Verde')
        bands(a,dx+.433,8.816,.127,.371,1.127)
        decorated_rim(a,dx+.383,9.264)
    p.box('Lead',0,0,9.891,w+.634,d+.637,.191,.029,c=.821)
    # Twelve-sided drum with narrow windows set in deep arched reveals.
    r=min(.443*d,.408*w)
    p.drum('OldBrick',0,0,h,r,2.637,n=12,a=15.,smooth=False)
    for i in range(12):
        f=p.sub(a=30*i).sub(y=r*cos(pi/12))
        blind_arch(f,0,.014,h+.33,.743,1.761,'PaleBrick','Dark',1,True)
        f.box('MarbleCut',0,0,h+2.381,r*.553,.316,.363,.023,c=.932)
    curved_cap(p,h+2.694,r-.247,r*.738,60,14,'Lead','Ivory',thickness=.436,seams=24)
    cross_finial(p,0,0,h+3.114+r*.738,1.44,'Gilt',90)
    p.mesh.flush()
    paired(p,q)
def connecting_path(p,q):
    # The diabatika joins the two annexes. Its precise section is unknown.
    # Keep the horizontal connection clear and mark the thresholds at the
    # chapels. An open sky over the intervening stretch exposes the apse.
    a=p.sub(z=.013)
    q.slab('Collision',0,0,.019,60.062,3.831,.281)
    rng=a.rng
    a.slab('Mortar',0,0,-.021,60.114,3.991,.14,c=.84)
    for x0,x1 in ((-30.04,-23.571),(-23.571,22.836),(22.836,30.04)):
        for row in range(3):
            x=x0
            while x<x1-.01:
                length=min(x1-x,rng.uniform(1.18,2.342))
                if x1-x-length<.51:length=x1-x
                m=rng.choices(['Proconnesian','MarbleCut','Chalk'],[4,4,2])[0]
                a.slab(m,x+length*.5,(row-1)*1.171,rng.uniform(-.005,.005),length-.016,1.158,.119,.014,c=rng.uniform(.663,.839),chip=1.143,offset=True)
                x+=length
        for side in [-1,1]:
            a.slab('Verde',.5*(x0+x1),1.804*side,.003,x1-x0,.107,.14,.006,c=.718)
            a.slab('MarbleCut',.5*(x0+x1),1.924*side,.004,x1-x0,.147,.16,.009,c=.831)
    for side in (-1,1):
        origin=CROSSING*side
        # Short transverse shelters stand at each turn towards the chapels.
        # Open ends flank the three existing inspection paths.
        t,b=inset(p,q,origin,0.,0,0 if side>0 else 180)
        for u,v in product((-1,1),repeat=2):
            x=u*2.284;y=v*2.237
            t.instance('UpperRose' if side==1 else 'VestibuleGreen',x,y,0.)
            supports(b,x,y,0,.304,4.32)
            g=t.sub(x,y)
            g.box('MarbleCut',0,0,4.243,.827,.837,.272,.023,c=.887)
            if v==1 and u==-1:
                for j in (-1,1):
                    t.slab('Bedrock',j*1.601,0,.023,.226,4.006,.097,.013,c=.617)
        for j in range(4):
            w=4.568 if j%2==0 else 4.474
            g=t.sub(a=90*j).sub(y=2.237 if j%2==0 else 2.284)
            g.spandrel('OldBrick',0,0,4.443,w*.5,.595,6.641,23,rise=1.638)
            shell.ringwork(g,0,.303,4.437,w*.5,1.646,.143,.345,'PaleBrick')
            shell.ledge(g,w+.621,.043,6.591,.852,.224)
            g.rod('Iron',(-w*.5,0,4.498),(w*.5,0,4.498),.022,n=8)
        vault(t,4.514,4.479,4.438,1.679,'Ivory','Giallo',15)
        hang(t,0,0,6.015,2.297,'Lamp_SilverDish',.641,.611)
        shell.folded(t,-2.757,2.757,-2.695,2.695,lambda x,y:7.547-.272*max(abs(x),abs(y)),6.483)
        for s in (-1,1):shell.chute(t,2.246*s,2.672,6.865,.661)
        for dx in (-2.21,2.217):
            t.slab('Verde',dx,0,.023,.198,3.968,.126,.008,c=.892)
        # Seats and water pots by the annexes, beyond the sight line.
        seat=-2.438 if side<0 else -2.94
        pot=-2.352 if side<0 else -2.801
        sitting(t,b,4.983,seat,.004,180)
        pots(t,6.787,pot,.005,2,'Bloom',1.176,59+side)
        b.drum('Collision',6.787,pot,-.14,.372,.743,n=8)
    p.mesh.flush()

def chapel_road():
    p,q=point_pair('EastPaving')
    paving(p,q,57.648,5.258,38.099,73.331,'PaleFlags',-.036,.787)
    # End on the upper landing. Extending under the later floor hid both
    # risers and left a 29.8 cm step going back up from the southern court.
    paving(p,q,48.214,49.478,57.709,18.411,'PaleFlags',-.033,.788)
    paving(p,q,28.937,38.539,19.424,5.912,'PaleFlags',-.031,.788)
    paving(p,q,47.881,64.684,57.067,7.967,'Setts',-.356,.842)
    for y0,y1,z in [(59.282,59.927,-.172),(59.927,62.334,-.327),(58.487,59.282,-.019)]:
        x0=19.349;x1=75.139
        p.slab('Flags',.5*(x0+x1),.5*(y0+y1),z-.012,x1-x0,y1-y0+.007,.514,c=.798)
        q.slab('Collision',.5*(x0+x1),.5*(y0+y1),z,x1-x0,y1-y0+.017,.541)
        n=round((x1-x0)/1.853)
        for j in range(n):
            p.slab('MarbleCut',x0+(x1-x0)/n*(j+.5),y1-.309,z+.004,(x1-x0)/n-.013,.634,.252,.012,c=p.rng.uniform(.748,.881),chip=.855,offset=True)
    a,b=inset(p,q,0,0,-.003,-90)
    for t in (-1,1):
        stripe(a,b,-39.875*t,38.88 if t==-1 else 21.444,73.061,3.692,.003,1,34+t)
    stripe(p,q,61.818,-59.132,56.972,4.213,.004,0,41)
    # A pair of planting beds frames the open approach to each chapel.
    for j in [-1,1]:
        bed(p,q,43.981,15.78*j,4.784,9.461,-.035)
        for k in [-1,1]:
            tree(p,'Spire' if k==1 else 'Pillar',44.184,15.942*j+2.678*k,.158,157*j*k,1.024+.17*k)
            sitting(p,q,47.443,15.991*j+1.782*k,-.019,90)
        bed(p,q,57.796,16.412*j,1.762,11.221,-.037)
        for k in [-1,1]:tree(p,'Pillar',57.884,16.791*j+3.626*k,.154,57*j*k,.848)
    bed(p,q,50.374,49.833,8.019,10.363,-.036)
    tree(p,'Orchard',48.677,48.673,.171,273,1.945)
    tree(p,'Fig',52.381,52.047,.178,89,1.281)
    for s in [-1,1]:
        tree(p,'Pillar',52.531,46.932+s*1.398,.166,184+83*s,1.044)
        sitting(p,q,55.361,49.833+s*1.846,-.019,90.)
    # Close against the masonry beyond the last light. Put a low herb
    # bed in the narrow strip between buildings instead of a blind alley.
    for sy in [-1,1]:
        segment(p,q,(39.069,31.87*sy),(40.794,31.87*sy),h=6.656,finish='OldBrick',roots=False)
        bed(p,q,39.838,34.621*sy,1.037,4.183,-.035,plants=False)
        roots(p,39.847,34.622*sy,.268,3.897,.187,12)
        # Keep the path along the wall clear between the chapels.
        roots(p,39.582,17.712*sy,.284,10.629,-.041,16)
    for x,y,_,d in ANNEXES.values():
        threshold_walk(p,q,x,y,d)
    paired(p,q)
    for which in ANNEXES:chapel(which)
    p,q=point_pair('Diabatika',53.331,0.,-.012,90.)
    connecting_path(p,q);paired(p,q)


def lowwall(p,q,x,y,length,angle,z=0.,h=1.098,front=False):
    a,b=inset(p,q,x,y,z,angle)
    a.box('Blocks',0,0,-.291,length,.472,h+.168,.024,c=.841)
    a.box('Limestone',0,.008,.052,length+.037,.546,.205,.014,c=.824)
    n=max(1,round(length/1.347))
    for j in range(n):
        f=a.sub(length*((j+.5)/n-.5))
        f.slab('MarbleCut',0,0,h,length/n-.013,.578,.148,.023,c=p.rng.uniform(.693,.867),chip=.976,offset=True)
        if front:
            for s in [-1,1]:
                f.box('Proconnesian',0,.226*s,.267,length/n-.027,.106,h-.388,.015,c=.911,offset=True)
                f.box('Verde',0,.286*s,.347,length/n-.181,.041,h-.554,.006,c=.869,offset=True)
                f.box('Pavonazzetto',0,.303*s,.398,length/n-.269,.041,h-.656,.007,c=.911,offset=True)
    b.box('Collision',0,0,-.287,length+.031,.556,h+.334)
def stair(p,q,length,w,h,n):
    # Local X ascends from 0 to length. Full masonry beneath the treads.
    d=length/n;dh=h/n
    p.profile('Rubble',[(0,-.613),(length,-.613),(length,h-.019),(0,-.059)],0,w-.15,.827)
    q.profile('Collision',[(-d*.211,-.323),(length+.096,-.323),(length+.096,h),(length-d*.427,h),(-d*.211,.021)],0,w+.034)
    for j in range(n):
        z=(j+1)*dh
        a=p.sub((j+.5)*d)
        a.box('PaleBrick',0,0,z-dh-.272,d+.011,w,dh+.17,.009,c=.851,offset=True)
        for k in range(2):
            dd=w*.5+.017
            a.slab('MarbleCut' if (j+3*k)%7 else 'Limestone',-.018,(k-.5)*dd,z,d+.021,dd-.009,.125,.017,c=p.rng.uniform(.643,.897),chip=1.128,offset=True)
        if j%3==0:
            for s in [-1,1]:
                a.box('Blocks',0,w*.5*s,z-dh-.229,.33,.437,.671,.018,c=.733)
                a.box('MarbleCut',0,w*.5*s,z-dh+.382,.403,.514,.168,.017,c=.871)
    for s in [-1,1]:
        f=p.sub(0,s*w*.5)
        m=q.sub(0,s*w*.5)
        # Diagonal stone coping along the solid rail.
        f.profile('OldBrick',[(0,-.384),(length,-.398),(length,h+.882),(0,.884)],0,.341,.873)
        m.profile('Collision',[(-.141,-.305),(length+.066,-.309),(length+.066,h+1.08),(-.141,1.056)],0,.412)
        f.beam('Limestone',(-.037,0,.872),(length+.017,0,h+.892),.431,.156,c=.902)
        f.beam('Bedrock',(-.039,0,.651),(length+.025,0,h+.651),.386,.069,c=.791)
        for i in range(7):
            v=length*i/6;z=h*i/6
            f.box('Blocks',v,0,-.509,.419,.481,1.215+z,.027,c=.816)
            f.box('MarbleCut',v,0,z+.664,.493,.511,.373,.032,c=.892,chip=.561)
            f.round('Limestone',v,0,z+1.056,.158,.199,n=12,c=.867)
        for i in range(3):
            x=i*length/3+length/6;u=(x-.121)*h/length
            if u<1.191:continue
            a=f.sub(x,.173*s,0,0 if s==1 else 180)
            blind_arch(a,0,.006,.083,1.753,min(3.462,u-.213),'RedBrick','Battered',1)
            if s==1:roots(a,0,.286,2.366,.241,-.034,8)
    p.mesh.flush()
def sea_steps():
    p,q=point_pair('Rooftops')
    H=6.612
    # The two long flights are a continuous loop and a separate scenic stop.
    for side in [-1,1]:
        a,b=inset(p,q,69.876,side*22.943,-.011,-side*90)
        stair(a,b,15.65,4.27,H+.011,39)
        a.box('Bedrock',-.342,0,-.268,.711,4.23,.316,.029,c=.854)
        b.slab('Collision',-.314,0,.046,.678,4.233,.276)
        # Back wall links the lower parapet with each return.
        a.box('Rubble',7.751,side*4.855,-3.451,15.787,4.712,4.383,.029,c=.836)
        a.box('OldBrick',9.756,side*3.757,.123,10.103,2.896,.611,.021,c=.89)
        b.box('Collision',7.851,side*4.817,-.634,15.843,4.898,1.633)
        f=a.sub(7.875,side*4.73,.896)
        f.slab('Dust',0,0,.11,15.883,4.716,.221,c=.388)
        for j in range(3):
            x=-5.197+j*4.881
            tree(f,['Fig','Shade','Pillar'][j],x,.238,.047,42*j+21*side,[.94,.921,.718][j])
        naturalised(f,f.rng,15.66,4.262,.11,.972)
        lowwall(a,b,7.673,side*2.627,16.159,0,.134,1.062)
        lowwall(a,b,-.083,side*4.716,4.447,90.,.0,1.189)
    # Platform projects past the spine of the wall. Western face has three
    # weathered blind arcades and a fountain under the central bay.
    x0=66.491;x1=77.394;d=14.611
    x=(x0+x1)*.5
    p.box('PaleBrick',x,0,-4.61,x1-x0,d,H+4.437,.03,c=.879)
    q.box('Collision',x,0,-.811,x1-x0,d,H+.812)
    for i in range(12):
        u=(i-5.5)*d/12
        for j in range(5):
            p.slab('Proconnesian' if j in (0,4) else 'MarbleCut',x+(j-2)*(x1-x0)/5,u,H,(x1-x0)/5-.013,d/12-.013,.293,.012,c=p.rng.uniform(.696,.894),chip=1.324,offset=True)
    a,b=inset(p,q,x0,0,0,90)
    for s in [-1,1]:
        blind_arch(a,4.805*s,.097,.942,3.481,4.338,'RedBrick','OldBrick')
        sitting(a,b,4.809*s,.916,-.024)
        for z in (1.121,4.041,5.693):a.box('Limestone',5.868*s,.021,z,2.841,.162,.211,.016,c=.842)
    drinking_water(a,b,0,.816,-.021)
    decorated_rim(a,d,H-.827)
    for z in [.201,.477]:
        a.box('Blocks' if z<.35 else 'MarbleCut',0,.111,z,d+.267,.366,.254,.023,c=.795,chip=.938)
    lowwall(p,q,x0+.169,0,d,90,H,1.093,True)
    lowwall(p,q,x1-.216,0,d,90,H,1.008,True)
    for s in [-1,1]:
        lowwall(p,q,74.651,s*7.157,5.361,0,H,1.031,True)
        lowwall(p,q,67.16,s*7.154,1.332,0,H,1.103,True)
        for u in [66.758,67.762,72.017,77.106]:
            p.box('PaleBrick',u,s*7.127,H-.31,.554,.558,1.323,.021,c=.87)
            p.box('MarbleCut',u,s*7.128,H+.947,.667,.686,.228,.025,c=.882)
            p.drum('Bronze',u,s*7.121,H+1.154,.16,.234,n=12,top=.061)
            p.round('Gilt',u,s*7.121,H+1.366,.118,.158,n=12,c=.991)
            q.box('Collision',u,s*7.13,H-.124,.592,.592,1.31)
        for xx in [73.531,76.173]:
            pots(p,xx,s*6.453,H,0 if xx<74 else 2,'Nettle' if s==1 else 'Bloom',1.353,int(xx*s))
            q.drum('Collision',xx,s*6.453,H-.052,.361,.693,n=10)
        sitting(p,q,74.836,5.733*s,H,180 if s>0 else 0)
        p.slab('Verde',x,s*4.911,H+.011,9.815,.271,.073,.008,c=.884)
        p.slab('Giallo',x,s*5.119,H+.011,9.877,.117,.073,.007,c=.834)
    for side in [-1,1]:
        # North and south stretches of the wall, continuous at each ramp.
        r=side
        lowwall(p,q,73.011,side*26.836,9.058,90,-.011,1.072,True)
        if side < 0:
            from headland import passage
            passage(p,q)
        else:
            segment(p,q,(73.17,side*30.857),(73.17,side*69.94),finish='OldBrick',h=3.676,doors=(1,5))
        # Meet the north housing plot and the civic compound to the south.
        if r<0:segment(p,q,(72.881,-69.7),(62.942,-69.74),finish='Blocks',h=3.66)
        for j in range(3):
            y=side*(31.212+j*8.783)
            bed(p,q,70.438,y,3.657,5.873,-.038)
            tree(p,['Shade','Spire','Pillar'][j],70.49,y,.152,156*j+21*r,1.461-j*.121)
            sitting(p,q,67.654,y,-.019,-90)
    paired(p,q)
def chapel_routes():
    from sophia_views import inspections
    inspections()
    inspection('Ambulatory',[
        stop('Garden',42.269,-40.673,-.007,12,51,1.92),
        stop('Way',53.367,-39.231,.004,8,89,1.428),
        stop('Outside',61.829,-27.412,.007,13,138,1.441),
        stop('Chapel',49.298,-22.533,-.023,9,-121,1.478),
        stop('Under',52.813,-16.137,-.004,17,89,1.513),
        stop('Arch',54.33,2.196,-.007,24,189,1.366),
        stop('Apse',62.046,-.311,.003,28,181,1.469),
        stop('Window',48.311,-13.094,-.005,19,213,1.467),
        stop('Well',46.551,21.549,-.029,11,98,1.452),
        stop('Turn',57.583,39.847,.011,11,-137,1.389),
        stop('Ledge',64.171,16.043,-.021,8,-53,1.371),
        stop('Stair',69.884,26.187,-.016,17,-93,1.41),
        stop('Level',69.874,-.722,6.612,1,-7,1.433),
        stop('Dome',68.004,.116,6.614,22,179,1.457),
        stop('Evening',53.389,24.764,-.017,8,-94,3.716,True,True)])
    inspection('WalkEast',[
        stop('North',14.26,-39.651,-.028,8,14,2.351),
        stop('Steps',23.459,-38.822,-.016,14,-18,1.217,False),
        stop('Treasury',39.424,-39.476,.016,17,-128,1.381,False),
        stop('Chapel',53.461,-39.28,.004,11,81,1.331,False),
        stop('_Enter',53.428,-31.234,-.017,4,81,.058,False),
        stop('Garden',53.339,-19.869,-.013,11,158,1.411,False),
        stop('Porch',53.351,-2.218,-.013,17,161,1.318,False),
        stop('Apse',48.276,-1.231,-.021,28,186,1.391,False),
        stop('_Side',48.761,-10.181,-.012,1,-86,.049,False),
        stop('Returns',49.004,-22.186,-.011,18,174,1.249,False),
        stop('_Back',53.436,-23.227,-.02,5,2,.087,False),
        stop('Well',53.357,20.826,-.008,8,151,1.263,False),
        stop('Covered',53.294,32.078,-.02,8,92,1.292,False),
        stop('South',53.268,39.844,-.011,11,-157,1.416,False),
        stop('Gate',39.181,39.897,-.01,7,-132,1.317,False)])
    inspection('Terrace',[
        stop('Foot',61.716,-37.613,-.003,11,68,2.36),
        stop('_Near',65.054,-26.747,-.023,1,91,.08,False),
        stop('_AtWall',69.87,-25.754,-.023,1,91,.08,False),
        stop('Up',69.834,-23.782,.048,14,92,1.332,False),
        stop('Upper',69.876,-6.227,6.612,6,73,1.362,False),
        stop('View',75.986,.281,6.615,-6,-19,1.511,False),
        stop('Sea',76.368,-1.252,6.614,-5,-4,1.591,False),
        stop('Roof',73.213,.011,6.612,8,88,1.411,False),
        stop('Dome',68.367,.073,6.619,23,182,1.417,False),
        stop('_Steps',69.741,6.631,6.611,1,94,.053,False),
        stop('Down',69.851,24.638,-.026,7,106,1.412,False),
        stop('West',61.715,27.443,.008,9,176,1.362,False),
        stop('Water',61.878,.137,-.017,3,-5,1.276,False)])
def eastern():
    chapel_road();sea_steps();chapel_routes()
