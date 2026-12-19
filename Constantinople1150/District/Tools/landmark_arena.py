"""Hippodrome, an exterior reconstruction for the southern skyline.

The obelisk axis is from the city study. The long length proposal and the
treatment of the upper galleries are explained in Docs/Landmarks.md.
"""
from math import cos, pi, sin
import numpy as np

from landmark_sites import geography
from landmark_shapes import aperture, bays, frame, levels, roof, span_frame


START = -202.
BEND = 218.
OUTER = 58.75
WALL = 36.4
MID = (BEND+START)/2
SPAN = BEND-START
LEVEL = -.33
GATE_X = -33.
GATE_R = 2.29
GATE_SPRING = 5.05


def gate():
    """Entrance, centre and exit in district metres, aligned toward track."""
    from mason import Frame
    from landmark_sites import site
    p = Frame(None,*site('hippodrome')['centre'],LEVEL,geography().hip_angle-33.5)
    f = p.sub(START+.08,-GATE_X)
    return dict(entry=f.pt(-7.61,0,0), centre=f.pt(0,0,0), exit=f.pt(7.61,0,0),
                yaw=f.a, width=2*GATE_R, spring=GATE_SPRING)


def _arc(p, mat, profile, colour=1.):
    p.lathe(mat,BEND,0,0,profile,n=50,a=-90,span=180,caps=False,
            smooth=False,c=colour)


def foundation(p):
    # A closed bottom to the support and the half-round retains the
    # racecourse. Backing recedes behind the arches along both sides.
    x,y = np.meshgrid(np.linspace(START-5,BEND,115),np.linspace(-OUTER,OUTER,31))
    level = levels(p,x,y)
    assert level.max()<-.01, 'Hippodrome track clips the slope'
    p.box('Rubble',MID,0,level.min()-.49,SPAN,OUTER*2-2.4,-level.min()+.46,c=.71)
    p.slab('Dust',MID,0,0,SPAN,2*WALL,.26,c=.86)
    t,r = np.meshgrid(np.linspace(-pi/2,pi/2,81),np.linspace(0,OUTER,24))
    bend = levels(p,BEND+r*np.cos(t),r*np.sin(t))
    assert bend.max()<-.01, 'Sphendone extends into higher ground'
    bottom = float(bend.min())-.56
    _arc(p,'Rubble',[(bottom,0),(bottom,OUTER-2.8),(-.07,OUTER-2.8),(-.07,0)],.68)
    _arc(p,'Dust',[(-.11,WALL),(0,WALL),(0,0)],.86)
    # 25 chambers on the curved return. Recessed backing instead of an
    # open corridor through the middle of the terrace. Heights here vary
    # with the reconstructed hill, not the modern street at the foot.
    radius = OUTER-.93
    ring = [(BEND+radius*cos(a),radius*sin(a)) for a in np.linspace(pi/2,-pi/2,26)]
    for a,b in zip(ring,ring[1:]):
        f,w = span_frame(p,a,b)
        bays(f,w,1,bottom,-3.53,.37,depth=2.02,pillar=2.13,hood='ArchBrick')
        f.box('OldBrick',0,-1.34,bottom,w-.11,1.88,.25-bottom,c=.58)
        f.slab('PaleBrick',0,0,-5.14,w,2.31,.36,c=.86)
        f.slab('PaleBrick',0,0,-10.14,w,2.31,.37,c=.78)
    for s in (-1,1):
        p.box('Rubble',MID,s*(OUTER-1.52),level.min()-.46,SPAN,3.01,.96-level.min(),c=.73)
        p.box('RedBrick',MID,s*WALL,-.11,SPAN,1.02,1.75,c=.84)
        p.slab('MarbleCut',MID,s*WALL,1.72,SPAN,1.31,.23,c=.96)
    _arc(p,'RedBrick',[(-.11,WALL+.5),(1.7,WALL+.5),(1.7,WALL-.5),(-.11,WALL-.5)],.84)


def galleries(p):
    # Inner seating is continuous around the bend. A narrow diazoma
    # interrupts the stepped risers. A few stairs divide the straight runs.
    profile = [(1.32,WALL+.14)]
    r = WALL+.14
    z = 1.32
    for i in range(25):
        step = .69 if i!=12 else 1.52
        profile.extend([(z+.431,r),(z+.431,r+step)])
        for s in (-1,1):
            p.box('Limestone',MID,s*(r+step/2),z-.06,SPAN,step,.491,c=.95-.031*(i%4))
        r+=step
        z+=.431
    _arc(p,'Limestone',list(reversed(profile)),.92)
    _arc(p,'OldBrick',[(.21,OUTER-.61),(11.82,OUTER-.61),(11.82,r-.1),(.21,r-.1)],.77)
    _arc(p,'Limestone',[(11.8,OUTER),(z,OUTER),(z,r), (11.8,r)],.94)
    _arc(p,'PaleBrick',[(z-.02,OUTER),(z+1.38,OUTER),(z+1.38,OUTER-.68),(z-.02,OUTER-.68)])
    for s in (-1,1):
        f = p.sub(MID,s*(OUTER-1.),a=0 if s>0 else 180)
        f.slab('Limestone',0,-1.21,z,SPAN,4.62,.27,c=.87)
        f.box('OldBrick',0,-2.46,.39,SPAN,2.34,11.53,c=.61)
        bays(f,SPAN,48,.26,7.26,11.99,pillar=2.04,depth=2.06,hood='PaleBrick')
        f.box('OldBrick',0,0,z,SPAN,1.25,1.19,c=.87)
        # Broken stretches of the upper portico leave the racecourse legible.
        for j in range(6):
            if (s,j) in {(-1,3),(1,0),(1,4)}:
                continue
            length = SPAN/6
            q = f.sub((j-2.5)*length,-1.26,z)
            for k in range(11):
                q.box('MarbleCut',(k-5)*length/10,0,.04,.64,.64,4.33,c=.88)
            q.box('PaleBrick',0,0,4.32,length,3.9,.61,c=.87)
            roof(q,length,4.23,4.95,.93)
        for j in range(13):
            x = START+(j+.5)*SPAN/13
            p.beam('PaleBrick',(x,s*(WALL+.24),1.82),(x,s*(r-.13),z+.17),1.53,.21,c=.79)
        # End cheeks close the seats under the exposed end risers.
        f = p.sub(START,0,a=90)
        f.profile('OldBrick',[(s*(WALL+.14),-.07),(s*OUTER,-.07),
                              (s*OUTER,z),(s*r,z),(s*WALL,1.73)],0,.86,c=.81)
    # Masonry piers flanking the twenty-five curved gallery bays.
    t = np.linspace(pi/2,-pi/2,26)
    ring = [(BEND+(OUTER-.77)*cos(a),(OUTER-.77)*sin(a)) for a in t]
    for a,b in zip(ring,ring[1:]):
        f,w = span_frame(p,a,b)
        bays(f,w,1,.44,7.94,11.88,pillar=2.,depth=1.48,hood='PaleBrick')
        f.box('Limestone',0,0,z+.98,.94,1.07,.69,c=.85)


def passage(f):
    """Dress the walk-up bay without losing the 4.58 m clear width."""
    for j in range(5):
        # Radial masonry courses close against the soffit. Leave enough
        # separation between surfaces for the oblique flight approaches.
        y = -1.43+(j-2)*3.39
        f.arch('PaleBrick',GATE_X,y,GATE_SPRING,GATE_R-.057,.29,.29,n=18,c=.88)
        for s in (-1,1):
            f.box('Limestone',GATE_X+s*(GATE_R+.105),y,0,.2,.31,5.06,c=.88)
    for side in (-1,1):
        # Low ashlar wainscot with alternating exposed bricks higher up.
        wall = f.sub(GATE_X+side*(GATE_R+.061),-1.43,0,side*90)
        for j in range(14):
            width = 1.074
            x = (j-6.5)*width
            wall.box('Limestone',x,.027,.018,width-.014,.068,.69,.012,c=.61+.033*((3*j)%7))
        for z in (.71,3.74):
            wall.box('PaleBrick',0,.013,z,15.01,.073,.21,c=.81)
    for s in (-1,1):
        g = f.sub(GATE_X,-1.43+s*7.58,0,90-90*s)
        g.voussoirs('MarbleCut',0,.077,5.05,GATE_R,.39,.51,n=19,
                    accent='PaleBrick',every=3,c=.9,gap=.024)
        g.arch('ArchBrick',0,.035,5.05,2.82,.27,.19,n=24,c=.85)
        for side in (-1,1):
            for k in range(9):
                w = .54+.074*(k%2)
                g.box('MarbleCut',side*(GATE_R+w/2),.075,.51*k+.123,w,.35,
                      .496,.018,c=.73+.035*((k+2)%6))
            g.box('Limestone',side*(GATE_R+.34),.063,-.34,.68,.46,.49,.027,c=.86)
            g.box('PaleFlags',side*(GATE_R+.343),.124,4.65,.68,.48,.19,.015,c=.93)
        g.box('PaleBrick',0,.061,8.11,5.89,.39,.32,.017,c=.83)
        g.box('Limestone',0,.12,8.37,6.01,.49,.18,.013,c=.91)
    # Three visible thresholds and the worn sill of the closed next bay.
    for y in (-8.94,-5.84,-2.82):
        f.slab('Limestone',GATE_X,y,.005,4.57,.45,.12,c=.75)


def starting_gates(p):
    # Twelve stalls span the short end. The gallery above looks down the
    # course and the low crowns avoid a second palace silhouette.
    f = p.sub(START+1.51,0,a=-90)
    # Retain a genuine arch through the stall nearest South Lane. Entry
    # and exit have a common floor level. Collision belongs to the walk.
    for left,right in [(-36.55,GATE_X-GATE_R),(GATE_X+GATE_R,36.55)]:
        f.box('OldBrick',(left+right)/2,-1.43,-1.21,right-left,10.16,10.57,c=.8)
    f.spandrel('ArchBrick',GATE_X,-1.43,GATE_SPRING,GATE_R,10.16,9.36,n=12,c=.88)
    # The inner half already lies on the track. Butt these surfaces
    # together at START rather than introduce a second coplanar floor.
    f.slab('Setts',GATE_X,-5.275,0,5.08,7.53,.71,c=.89)
    passage(f)
    for sign in (-1,1):
        face = f.sub(y=sign*5.07-1.43,a=90-90*sign)
        bays(face.sub(y=1.26),72,12,-.48,5.05,8.27,pillar=1.42,depth=2.42)
        for j in range(12):
            h = face.sub((j-5.5)*6)
            if (sign>0 and j==0) or (sign<0 and j==11):
                h.arch('MarbleCut',0,2.52,GATE_SPRING,GATE_R,.36,.42,n=12,c=.91)
                for side in (-1,1):
                    h.box('Limestone',side*(GATE_R+.21),2.52,-.35,.42,.36,5.41,c=.88)
                    h.box('MarbleCut',side*(GATE_R+.28),2.55,4.79,.54,.48,.26,c=.94)
                continue
            h.box('Cedar',0,.105,-.08,4.59,.21,5.32,c=.47)
            h.box('Bronze',0,.23,.21,.15,.16,4.91,c=.76)
            h.box('OakRed',0,2.51,7.91,5.74,.34,.43,c=.79)
            if (sign<0 and j>=8) or (sign>0 and j<4):
                for k in range(12):
                    h.box('Wood',(k-5.5)*.379,.246,-.04,.368,.119,5.26,c=.54+.051*(k%4))
                for side in (-1,1):
                    for z in (.49,2.69,4.62):
                        h.box('DullIron',1.16*side,.318,z,2.17,.079,.113,c=.81)
                    h.rod('Bronze',(side*.36,.306,1.38),(side*.36,.39,1.38),.087)
                    h.sub(side*.36,.393,1.29).arch('Bronze',0,0,0,.11,.04,.029,n=11,span=350.)
    f.slab('MarbleCut',0,-1.43,9.73,73.2,15.14,.43)
    bays(f.sub(y=3.76),69.73,16,9.71,13.42,15.83,.87,.77,'Limestone',None)
    f.box('OldBrick',0,-4.51,9.59,70.12,1.21,6.36,c=.86)
    roof(f,73.86,13.2,16.01,2.12)
    for s in (-1,1):
        q = f.sub(s*42.68,-.56)
        q.box('OldBrick',0,0,-1.22,12.71,16.25,19.71,c=.81)
        q.slab('PaleBrick',0,0,17.58,13,16.63,.47)
        for z in (1.16,6.71,10.31):
            q.box('PaleBrick',0,0,z,12.84,16.38,.31,c=.92)
        for j in range(-1,2):
            aperture(q.sub(y=-8.13,a=180),j*3.37,11.81,1.81,4.12)
        for side in (-1,1):
            q.box('Limestone',side*6.09,-7.94,-.37,.61,.68,10.69,c=.83)
        q.slab('Rubble',0,0,.75,13.12,16.53,1.42,c=.8)
        for j in (-1,0,1):
            aperture(q.sub(y=8.13),j*3.32,11.98,1.81,4.15)
        roof(q,13.18,16.72,18.57,2.57)


def kathisma(p):
    # The negative lateral coordinate is the side facing the Great Palace.
    f = p.sub(-11.25,-49.36)
    f.box('OldBrick',0,0,-.49,38.17,24,15.31,c=.81)
    bays(f.sub(y=12.52),38.06,6,1.15,7.32,10.64,pillar=1.61)
    f.slab('MarbleCut',0,.5,14.93,39.31,25.41,.61)
    f.box('RedLime',0,-4.2,14.8,34.3,13.1,7.96,c=.98)
    for j in range(-4,5):
        f.drum('MarbleCut',j*4.3,10.68,14.85,.49,7.77,n=10,top=.39,c=.9)
        f.box('Limestone',j*4.3,10.68,22.06,1.22,1.22,.61)
        if j in (-2,-1,0,1):
            f.box('OakRed',j*4.3+2.15,11.49,13.33,3.71,.19,2.49)
            f.box('Gilt',j*4.3+2.15,11.62,13.51,3.69,.09,.09)
    f.box('PaleBrick',0,0,22.62,38.78,23.4,1.23)
    roof(f,39.2,24.61,23.94,4.47)
    for s in (-1,1):
        q = f.sub(s*16.93,0)
        q.box('OldBrick',0,0,14.9,3.26,21.47,7.81,c=.77)
    f.box('Limestone',0,12.44,14.93,38.94,.87,1.12)


def pyramid(p, mat, z, bottom, top, h, tone):
    a,b = bottom/2,top/2
    for j in range(4):
        f = p.sub(a=j*90)
        pts = [(-a,-a,z),(a,-a,z),(b,-b,z+h)]
        if b>0:
            pts.append((-b,-b,z+h))
        f.face(mat,pts,tone)


def spina(p):
    # Use the obelisk midpoint from the city study but regularise offsets
    # along the shared axis to a published 72.5 m interval.
    geo = geography()
    mid = 12.+np.linalg.norm(np.subtract(geo.ob,geo.ob2))/2
    p.box('OldBrick',MID,0,-.11,277,4.28,.84,c=.87)
    p.slab('MarbleCut',MID,0,.82,277,4.61,.18,c=.89)
    for x in (MID-134,MID+134):
        q = p.sub(x)
        q.drum('PaleBrick',0,0,.8,3.03,1.52)
        for angle in (0,120,240):
            q.sub(a=angle).drum('Bronze',1.57,0,2.22,.78,4.56,n=10,top=.117)
    for i in range(-5,6):
        if -1<i<4:
            continue
        f = p.sub(20.17*i)
        f.box('Limestone',0,0,.76,3.22,3.21,1.52,c=.82)
        f.drum('MarbleCut',0,0,2.2,.74,4.34,n=10,top=.67,c=.87)
        f.box('PaleBrick',0,0,6.47,1.81,1.8,.44)
        f.round('Bronze',0,0,6.88,.68,1.59)
    f = p.sub(mid-36.25)
    f.box('PaleFlags',0,0,.03,7.01,7.01,.94)
    f.box('MarbleCut',0,0,.97,5.96,5.96,1.29,c=.81)
    f.box('MarbleCut',0,0,2.87,4.93,4.93,2.69)
    f.slab('Limestone',0,0,5.85,5.38,5.38,.39,c=.91)
    for a in range(0,360,90):
        q = f.sub(a=a)
        q.box('RedMarble',1.86,1.86,2.21,1.07,1.07,.76)
        q.box('Bronze',1.01,1.01,5.82,.56,.56,.49)
    pyramid(f,'RedMarble',6.27,2.72,1.76,17.96,.92)
    pyramid(f,'RedMarble',24.23,1.76,0,1.58,.86)
    f = p.sub(mid+36.25)
    for i in range(3):
        f.box('MarbleCut',0,0,.13+.36*i,7.7-i*.79,7.7-i*.79,.36,c=.92)
    f.box('PaleBrick',0,0,1.18,5.2,5.2,1.78)
    for i in range(14):
        pyramid(f,'Bronze',2.96+2*i,4.6-.194*i,4.6-.194*(i+1),2.,.93-.06*(i%3))
    pyramid(f,'Bronze',30.96,1.884,0,1.28,.92)
    f = p.sub(mid)
    f.drum('MarbleCut',0,0,.71,1.77,.72)
    for j in range(3):
        snake = f.sub(z=1.42,a=120*j)
        def turn(t):
            return (.27*cos(10*pi*t),.27*sin(10*pi*t),5.34*t)
        coils = [turn(k/40) for k in range(41)]
        coils += [(.38,0,5.92),(.94,0,6.58),(1.36,0,6.61)]
        for a,b in zip(coils,coils[1:]):
            snake.rod('Bronze',a,b,.176,n=5)
        snake.round('Bronze',1.38,0,6.39,.32,.47,n=8)


def hippodrome():
    # Keep the long walls and the light bronze forms in separate meshes.
    angle = geography().hip_angle-33.5
    for name, builders in [
        ('Sphendone',(foundation,)),
        ('Hippodrome',(galleries,)),
        ('Carceres',(starting_gates,kathisma)),
        ('Spina',(spina,)),
    ]:
        p = frame('hippodrome',name,LEVEL,angle)
        for build in builders:
            build(p)
        p.mesh.save()
