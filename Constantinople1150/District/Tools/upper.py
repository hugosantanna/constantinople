"""The walk beyond the Chalke. Upper palace, in the district coordinate frame.
A guard court and a passage lead to an enclosed garden at the audience level.
Only this part of the complex is represented. Positions are model decisions.
"""
from verger import *
from functools import partial
import civic_fittings as civic
bench=partial(civic.seat,style='Hall')
from courtlight import hang,imperial as standard
from courtcloth import hanging
from civic_stone import hall_path
from palace import COURT,paved
from audience import shell

# y increases away from the church. Continue the existing pavement exactly.
JOIN=154.034
WEST=20.492
EAST=73.17
END=244.34
PASS=186.516
MID=47.8
LEVEL=COURT+.105

def terrace():
    p,q=point_pair('UpperTerrace',0,0,COURT)
    # The retaining wall is visible from below the eastern terrace. Stop
    # below the relief, including down the slope at the audience conch.
    for x0,x1,y0,y1 in [(WEST-.27,74.03,JOIN,188.138),(WEST-.27,66.917,188.138,END+.24)]:
        paved(p,q,x0,x1,y0,y1,inline=False)
        p.mesh.flush()
    for x0,x1,y0,y1 in [(WEST,73.62,151.572,188.044),(WEST,99.883,187.881,END+.18)]:
        p.box('Rubble',(x0+x1)/2,(y0+y1)/2,-13.026,x1-x0,y1-y0,12.611,c=.694)
        f=p.sub(x1,(y0+y1)/2,a=-90)
        length=y1-y0
        for i in range(round(length/4.72)+1):
            y=(i/round(length/4.72)-.5)*length
            f.box('OldBrick',y,0,-12.196,1.171,.932,11.684,c=.631)
        for i in range(5):
            f.box('RedBrick',0,.014,-1.12-2.13*i,length+.117,.187,.427,c=.794)
        f.box('Limestone',0,.031,-.775,length+.113,.458,.404,c=.69)
    p.slab('Pasture',83.41,216.148,-.383,33.09,56.383,.451,c=.667)
    # An inset spine guides the eye through both thresholds. Granite edging
    # stops at the turn to the hall, and resumes on a perpendicular axis.
    for x,y,l,a in [(MID,182.631,61.06,0),(MID,226.101,12.272,0),(46.819,216.6,25.284,90)]:
        u=p.sub(x,y,a=a)
        for s in (-1,1):
            for r,m,w in [(1.738,'Black',.074),(1.919,'Verde',.266),(2.112,'Giallo',.093)]:
                u.slab(m,s*r,0,.012,w,l,.117,.006,c=.878)
    for x,y in [(MID,155.972),(MID,176.038),(MID,195.947),(MID,216.6),(56.113,216.6)]:
        hall_path(p,x,y,.023,3.312,True)
    paired(p,q)

def threshold(p,q):
    # Passage looking towards the garden. Two masonry reveals, an actual
    # tunnel between and raised roofs on both flanks. Light from both ends.
    width=9.48
    r=3.396
    d=7.724
    h=5.513
    for s in (-1,1):
        x=s*(width/4+r/2)
        w=width/2-r
        p.box('PaleBrick',x,0,-.994,w,d,h+1.061,c=.914)
        q.box('Collision',x,0,-.744,w+.166,d+.079,h+.802)
        a=p.sub(x-s*w/2,0,a=90*s)
        # One continuous marble bed between the brick returns. Use the
        # same three bays for the lozenges and the upper course.
        span=d-2*(.828/2-.126)
        bay=span/3
        a.box('Cipollino',0,.031,0,span+.032,.104,h-.31,offset=True)
        a.box('MarbleCut',0,.064,0,span,.186,.653,.012)
        a.box('Black',0,.074,.643,span,.191,.106,.008)
        a.box('Porphyry',0,.075,.742,span,.208,.144,.009)
        for j,stone in zip((-1,0,1),('Pavonazzetto','RedMarble','Verde')):
            u=j*bay
            panel(a,u,.106,.875,bay+.014,3.257,'Giallo','Verde','MarbleCut')
            civic.tablet(a,u,.205,2.458,.691,'Gilt','Porphyry',10)
            a.box(stone,u,.087,4.157,bay-.012,.089,1.041,.008,offset=True)
        for j in range(4):
            a.box('Giallo',(j-1.5)*bay,.123,.851,.074,.085,4.361,.006)
        a.box('Verde',0,.109,4.031,span+.028,.167,.143,.009)
        bands(a,span,h-.328,.103,.315)
        for t in (-1,1):
            a=p.sub(x,t*d/2,a=0 if t==1 else 180)
            a.box('RedBrick',0,.126,-.771,w+.121,.828,h+.867,c=.873,chip=.648)
            a.box('Blocks',0,.133,-.458,w+.213,1.045,1.117,.048,chip=.921)
            for z in (.637,2.291,4.087,5.212):
                a.box('Chalk',0,.166,z,w+.154,.932,.261,.019)
            b=q.sub(x,t*d/2)
            b.box('Collision',0,.177*t,-.347,w+.239,1.061,h+.511)
    p.spandrel('OldBrick',0,0,h,r+.01,d,9.646,n=36)
    p.arch('BlueSmalt',0,0,h,r-.021,d+.097,.132,n=41)
    for x in (-1,1):
        p.box('OldBrick',x*(width/4+r/2),0,h,width/2-r,d,9.646-h)
    for j in (-2,-1,0,1,2):
        y=j*d/4
        p.arch('Porphyry',0,y,h,r-.163,.364,.248,n=32)
        for t in (-1,1):
            p.arch('Giallo',0,y+.183*t,h,r-.081,.126,.207,n=32)
    for s in (-1,1):
        a=p.sub(y=s*d/2,a=0 if s==1 else 180)
        a.voussoirs('Pavonazzetto',0,.099,h,r-.107,.389,.571,37,'Verde',4)
        a.arch('Chalk',0,.259,h,r+.464,.284,.118,n=36)
        a.rod('Bronze',(-r-.121,.066,h-.111),(r+.121,.066,h-.111),.04,n=9)
        for t in (-1,1):
            a.box('OldBrick',t*4.106,.144,h,1.371,.583,4.219,c=.773)
            civic.tablet(a,t*3.611,.433,8.271,.572,'Giallo','Verde')
        decorated_rim(a.sub(y=.184),width+.573,9.344,1.063)
        hang(a,0,-1.546,8.781,4.039,'Hood',2.698,1.544)
    hipped_roof(p,10.341,8.342,9.881,.427,.391,.449,'Tiles',1)
    banded_floor(p,0,0,.014,6.497,8.21,'Pavonazzetto','Verde','Giallo')
    for j in range(3):
        hall_path(p,0,(j-1)*2.541,.024,2.436,j==1)
    lamp(p.pt(0,0,4.691),'SkyFill',188,652,5565)
    p.mesh.flush()

def boundaries():
    p,q=point_pair('PalaceEnclosure',0,0,COURT)
    # Existing buildings north of this line have closed rear elevations.
    # The gate itself has a clear portal. Its outer walls carry each return.
    for x0,x1 in ((WEST,39.084),(56.55,EAST)):
        segment(p,q,(x0,152.586),(x1,152.586),h=5.862,finish='PaleBrick',doors=(1,))
    for x in (38.947,56.705):
        segment(p,q,(x,149.61),(x,152.589),h=6.043,finish='OldBrick',roots=False)
    segment(p,q,(WEST,151.507),(WEST,END),h=8.841,finish='OldBrick',roots=False)
    segment(p,q,(EAST,188.319),(EAST,151.136),h=8.131,finish='PaleBrick',roots=False)
    # Retain the gap between hall and retaining wall out of walking reach.
    for y0,y1 in [(PASS,204.427),(228.911,END)]:
        segment(p,q,(66.486,y1),(66.486,y0),h=7.613,finish='OldBrick',doors=(1,),roots=False)
    segment(p,q,(WEST,END),(66.671,END),h=7.813,finish='OldBrick',roots=False)
    for x0,x1 in ((WEST,43.21),(52.404,EAST)):
        segment(p,q,(x0,PASS),(x1,PASS),h=7.737,finish='OldBrick',roots=False)
    threshold(*inset(p,q,MID,PASS))
    # Rear spill of tiles, roof walks and lookout turrets seen across the
    # planted court. They enclose the foot of the hall at a lower datum.
    for y in (189.168,243.491):
        yaw=0 if y<200 else 180
        f=p.sub(82.981,y,a=yaw)
        f.box('OldBrick',0,0,-1.264,33.461,1.639,6.649,c=.745)
        tiled_slope(f,'Tiles',0,0,33.873,2.086,5.425,.477)
        for i in range(7):
            blind_arch(f,i*4.312-12.936,.861,.221,2.293,3.131,'MarbleCut','Dark',2,True)
    segment(p,q,(99.36,188.217),(99.36,244.296),h=3.148,finish='Blocks',roots=False)
    for y in (192.618,240.574):
        range_house(p,q,94.72,y,90,8.127,9.485,2,2,'RedBrick',False,bench=bench)
    paired(p,q)

def covered(p,q,x,y,yaw,n,span,depth,seed=0,returns=False):
    a,b=inset(p,q,x,y,.011,yaw)
    long_arcade(a,b,n,span/n,5.473,.331,depth,civic.shaft('CourtIvory'),civic.shaft('CourtVeined'),
                cover='Tiles',back=None,m=seed,lamps=False,
                posts=['Shared']+[None]*(n-1)+['Shared'] if returns else None)
    banded_floor(a,0,-depth/2,.006,span+.131,depth+.287,'MarbleCut','Verde','Giallo')
    for j in range(n):
        f=a.sub(((j+.5)/n-.5)*span)
        f.box('Cedar',0,-depth/2,7.473,span/n+.019,depth+.146,.198,c=.74,grain=1)
        if (j+seed)%3==1:
            hang(f,0,-depth*.56,7.47,3.584,'Hood',2.634,1.17)
    p.mesh.flush()

def ranges():
    p,q=point_pair('CourtRanges',0,0,COURT)
    from watchroom import hall
    hall()
    covered(p,q,36.804,169.371,-90.,7,29.122,4.902,1)
    for s in (-1,1):
        for j in range(3):
            y=169.371+s*(4.098+4.165*j)
            if j==1:bench(p,q,33.331,y,.018,-90.)
            else:pots(p,33.411,y,.02,j,'Nettle' if j else 'Fern',1.271,29+s)
        standard(p,q,34.262,169.371+2.198*s,.019,18*s,2.163)
    # A row of palace offices and a waiting place opposite the guardroom.
    range_house(p,q,68.65,167.943,90.,28.114,9.247,7,2,'RedBrick',False,z=.011,bench=bench)
    covered(p,q,58.971,167.943,90.,7,29.136,5.238,2)
    for i in range(7):
        y=167.943+(i-3)*4.162
        if i in (0,6):
            pots(p,62.838,y,0,i%3,'Fern',1.582,8+i)
        elif i==2:
            from scholars import chest
            chest(p,q,62.831,y,90)
        elif i!=3:bench(p,q,62.987,y,.02,90)
    # Garden north and south. Side walks join at the projecting end bays.
    for s in (-1,1):
        a=0 if s<0 else 180
        y=191.282 if s<0 else 239.75
        for x,l,n in [(36.657,12.71,3),(57.634,10.142,2)]:
            covered(p,q,x,y,a,n,l,4.784,3+s)
            for j in range(n):
                u=x+(j+.5-n/2)*l/n
                if j==1:pots(p,u,y+s*3.455,.027,1,'Fern',1.264,24+s)
                else:bench(p,q,u,y+s*3.557,.025,a)
        f=p.sub(MID,END-.259,a=180)
        if s>0:
            # Opposite end of the garden, a closed door towards the lower palace.
            f.box('RedBrick',0,-.122,-.773,9.618,.845,9.632,c=.833)
            door(f,0,.321,.027,2.647,3.947,False,'Shutter',True)
            f.voussoirs('MarbleCut',0,.36,4.287,1.687,.369,.474,25,'RedBrick',3)
            civic.tablet(f,0,.601,5.051,.482,'Giallo','Porphyry')
            q.box('Collision',MID,END-.427,-.244,9.615,.777,8.827)
            for t in (-1,1):
                f.box('Chalk',t*4.252,.365,-.371,1.162,1.18,9.034,.02,c=.916)
                q.box('Collision',MID+t*4.252,END-.547,-.267,1.199,1.411,9.134)
            hipped_roof(f,9.612,2.132,8.831,.424,.539,.488,'Tiles',1)
    # A long tiled west gallery with a real change of direction opposite the dais.
    # Both end shafts and their footings belong to the transverse runs.
    covered(p,q,36.657-12.71/2,(191.282+239.75)/2,-90.,11,
            239.75-191.282,5.662,1,returns=True)
    for i in range(3):
        y=199.615+i*15.847
        range_house(p,q,22.641,y,-90.,15.582,3.954,4,2 if i==1 else 1,'OldBrick',False,z=.042,bench=bench)
        for s in (-1,1):
            bench(p,q,25.726,y+s*4.156,.022,-90)
    paired(p,q)

def visits():
    # Registered camera positions make a changed silhouette, a floating
    # building or a bare ground edge easy to compare between releases.
    inspection('PalaceFlight',[
        stop('Courts',17.9267,114.8197,35.2142,-23.6075,50.4569,2.5)+[82.],
        stop('Margin',-108.6897,139.5678,62.6491,-35.8424,42.9394,2.4)+[82.],
        stop('Entry',-11.3525,157.5903,-.4525,-5.8961,35.1825,1.8)+[82.],
        stop('Yard',10.9217,156.5499,4.1964,-18.3105,-37.8494,1.8)+[82.],
        stop('Gallery',43.9,203.3,10.7,1.3,20.,1.7)+[69.],
        stop('NorthFace',61.5,176.13,17.1,-13.,23.4,1.7)+[68.],
        stop('Ranges',-47.1,318.,54.,-14.,-50.1,1.9)+[78.],
        stop('Dusk',17.9267,114.8197,35.2142,-23.6075,50.4569,2.5,True,True)+[82.]])
    # Inherit the actual recorded approach so changes to the church stair
    # and the icon viewpoint are tested on the trip into the palace too.
    def route(name):
        return json.loads((TESTS/(name+'.json')).read_text('utf8'))['stops']
    church=route('Chalke')
    entry=church[:next(i for i,row in enumerate(church) if row[0]=='Doors')+1]
    def at(name,x,y,pitch,yaw,z=COURT,wait=1.58):
        return stop(name,x,y,z,pitch,yaw,.137 if name.startswith('_') else wait,False)
    walk=[
        at('Threshold',47.805,150.162,11,90,-.258),
        at('Watch',47.833,157.622,7,132),
        at('Office',47.813,168.051,9,1),
        at('Archway',47.793,174.179,16,90),
        at('Veining',47.812,184.217,21,57),
        at('GardenDoor',47.814,189.422,6,90),
        at('Canopy',47.814,198.151,13,55),
        at('AudienceHall',47.779,216.593,18,0)]
    back=[
        at('Away',47.784,216.609,5,-93),
        at('Passage',47.792,201.843,14,-90),
        at('Covered',47.788,185.735,8,-90),
        at('GateReverse',47.791,170.895,15,-90),
        at('BronzeReverse',47.794,154.837,14,-90),
        at('InnerReverse',47.804,149.929,16,-90,-.249),
        at('GateDome',47.804,138.066,48,-90,-.295),
        at('OuterReverse',47.809,125.997,4,-90,-.254),
        at('SquareReturn',47.827,112.488,9,-131),
        at('_West',30.363,109.477,6,-99),
        at('Senate',29.363,94.416,17,-2),
        at('_North',32.117,79.562,6,-63),
        at('_Bend',39.958,79.316,6,-45),
        at('_Stair',43.177,75.414,8,-88),
        at('Church',43.518,64.094,18,-89,-.355)]
    inspection('Enclosure',entry+walk+route('Audience')[1:]+back)
    inspection('Embassy',route('Council')+entry[-4:]+walk+[
        at('PorchEast',61.924,216.601,22,3,.08),
        at('Deputation',71.872,216.612,9,0,.08),
        at('Dais',85.956,216.564,7,1,.08),
        at('Westward',70.688,216.591,8,178,.08)]+back[:9])
    inspection('Garden',[
        stop('Entry',47.794,185.532,COURT,6,90,1.72),
        at('First',47.8,194.551,8,172),
        at('Pergola',33.087,194.611,9,121),
        at('_Arcade',27.974,194.548,7,90),
        at('WestSide',27.763,203.191,8,89),
        at('Across',27.848,216.649,12,0),
        at('Walk',27.882,228.771,9,46),
        at('_Corner',27.823,236.715,5,10),
        at('South',39.082,236.712,9,17),
        at('Door',47.809,236.717,17,90),
        at('LookBack',56.734,236.701,5,-118),
        at('EastSide',63.847,236.696,11,-96),
        at('_Bend',64.082,233.093,3,-90),
        at('Order',63.668,224.631,11,-78,.08),
        at('Hanging',63.669,216.547,11,4,.08),
        at('Trees',63.665,208.779,5,149,.08),
        at('_Stairs',63.849,199.348,4,-90),
        at('Quarters',63.854,194.678,9,-144),
        at('_Rejoin',47.808,194.584,6,-90),
        at('Gate',47.787,182.021,13,-90)])
    inspection('Porters',[
        stop('South',47.794,142.861,-.295,5,90,1.61),
        at('Exit',47.807,156.741,8,127),
        at('InCourt',47.808,169.359,11,180),
        at('Porch',38.906,169.368,12,179),
        at('Open',33.414,169.375,7,180),
        at('Room',29.219,169.366,5,154,LEVEL),
        at('Ranks',25.416,169.357,-2,139,LEVEL),
        at('Shields',24.211,172.851,-13,180,LEVEL),
        at('_Cross',25.938,172.877,-2,92,LEVEL),
        at('End',26.379,179.758,1,84,LEVEL),
        at('Desk',26.292,178.543,-8,-161,LEVEL),
        at('Runners',26.289,169.358,11,-86,LEVEL),
        at('Out',31.748,169.377,6,0,LEVEL),
        at('Along',38.882,169.355,11,72),
        at('_Way',47.786,169.364,8,88),
        at('Arch',47.814,178.184,17,90),
        at('Reverse',47.787,192.311,9,-90)])

def upper():
    from pleasance import pleasance
    terrace()
    boundaries()
    ranges()
    pleasance()
    shell()
    visits()
