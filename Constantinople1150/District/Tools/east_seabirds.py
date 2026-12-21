"""Original yellow-legged gulls for the two First Hill calls at Boukoleon.

+X faces the bill. Both wrists and both shoulders have their own pivots.
The single shared material takes its colours from vertices. All mesh detail
is made here, with no photo, texture file, rig or sound bank to import.
"""
from math import cos, radians, sin, tau

import stonework as sw
from marmara_site import ANGLE, world
from mason import Frame, cross, minus, times, unit

PLUME = 'FH_MarmaraPlume'
PARTS = ('Body', 'LeftArm', 'LeftHand', 'RightArm', 'RightHand', 'Feet')


def paint(rgb):
    return (*sw.tone(sw.linear(rgb)), 255)


WHITE = paint(0xf2f1ea)
PALE = paint(0xd9e0e5)
SLATE = paint(0x8996a3)
INK = paint(0x242933)
BILL = paint(0xf0b13f)
OCHRE = paint(0xb87928)


def body(f):
    # One continuous surface from rump to forehead. Each transverse ring
    # has a different spine height, width, depth and mantle.
    sections = ((-.216,.007,.029,.013,WHITE),(-.169,.008,.052,.029,SLATE),
                (-.095,.005,.068,.051,SLATE),(-.014,.001,.074,.064,SLATE),
                (.063,.006,.067,.061,SLATE),(.12,.022,.05,.046,WHITE),
                (.163,.047,.043,.043,WHITE),(.194,.056,.041,.041,WHITE),
                (.216,.056,.031,.031,WHITE),(.228,.052,.015,.016,WHITE))
    count = 12
    rows = [[(x,w*cos(i*tau/count),z+h*sin(i*tau/count)) for i in range(count)]
            for x,z,w,h,_ in sections]
    normals = []
    for i, row in enumerate(rows):
        front,back = rows[min(i+1,len(rows)-1)],rows[max(i-1,0)]
        normals.append([unit(cross(minus(row[(j+1)%count],row[j-1]),minus(front[j],back[j])))
                        for j in range(count)])
    f.face(PLUME,rows[0][::-1],WHITE)
    f.face(PLUME,rows[-1],WHITE)
    for i in range(1,len(rows)):
        for j in range(count):
            indices = ((i-1,j-1),(i-1,j),(i,j),(i,j-1))
            color = [sections[k][4] if 1<=u<=5 else WHITE for k,u in indices]
            f.face(PLUME,[rows[k][u] for k,u in indices],color,
                   normal=[normals[k][u] for k,u in indices])

    # The nostril end of the bill fits inside the forehead. The short
    # downward hook and red gonys identify the adult in side view.
    snout = ((.218,.014,.04,.061),(.26,.009,.044,.058),
             (.273,.01,.037,.057),(.286,.007,.039,.055),(.296,.002,.036,.043))
    for i,(a,b) in enumerate(zip(snout,snout[1:])):
        for side in (-1,1):
            def at(row, level):
                return row[0],side*row[1],row[level]
            pts = [at(a,2),at(a,3),at(b,3),at(b,2)]
            f.face(PLUME,pts[::side],BILL)
            if i==2:
                f.face(PLUME,[(x,y*1.05,z) for x,y,z in
                       (at(a,2),(.279,side*.01,.048),at(b,2))][::side],paint(0xbe4423))
        for level in (2,3):
            pts = [(r[0],s*r[1],r[level]) for r,s in ((a,-1),(b,-1),(b,1),(a,1))]
            f.face(PLUME,pts if level==3 else pts[::-1],BILL if level==3 else OCHRE)
    for side in (-1,1):
        eye = (.197,.038*side,.066)
        pupil = (.198,.042*side,.067)
        f.rod(PLUME,eye,pupil,.0066,OCHRE,n=8,end=.86)
        f.rod(PLUME,pupil,(.198,.043*side,.067),.0042,INK,n=8)
    # Thin fan of overlapping pale rectrices with a shallow scalloped edge.
    for i in range(-3,4):
        end = -.311+.0017*i*i
        y = i*.021
        pts = [(-.148,i*.009-.012,.009),(-.148,i*.009+.012,.009),
               (end+.005,y+.012,.017),(end,y,.019),(end+.005,y-.012,.017)]
        f.face(PLUME,pts,WHITE)
        f.face(PLUME,pts[::-1],PALE)


def wing(f,side,outer):
    # Span, trailing edge, leading edge and camber datum measured from
    # the keel. The narrow overlap keeps the wrist closed when flexing.
    arm = ((.024,-.131,.11,.014),(.082,-.147,.104,.024),(.153,-.159,.077,.033),
           (.219,-.143,.078,.041),(.27,-.119,.102,.048),(.314,-.084,.116,.047))
    hand = ((.282,-.107,.104,.045),(.325,-.078,.117,.047),(.402,-.075,.099,.042),
            (.471,-.096,.067,.032),(.516,-.112,.029,.026),(.552,-.128,-.003,.021),
            (.577,-.122,-.026,.018),(.593,-.141,-.042,.017),(.613,-.134,-.061,.015),
            (.641,-.159,-.092,.015),(.663,-.15,-.112,.016),(.683,-.176,-.135,.018),
            (.708,-.181,-.169,.022))
    shape = hand if outer else arm
    for top in (True,False):
        rows = []
        for y,a,b,z in shape:
            # Camber and thickness diminish towards the outboard primaries.
            h = b-a
            arch = (.097 if top else -.019)*h
            row = [(a,side*y,z),(a+.144*h,side*y,z+arch*.26),
                   (a+.695*h,side*y,z+arch),(b,side*y,z)]
            rows.append(row)
        order = side if top else -side
        normals = []
        for i,row in enumerate(rows):
            outer_row,inner_row = rows[min(i+1,len(rows)-1)],rows[max(i-1,0)]
            normals.append([times(unit(cross(minus(row[min(j+1,3)],row[max(j-1,0)]),
                               minus(outer_row[j],inner_row[j]))),order) for j in range(4)])
        for i in range(1,len(rows)):
            y = shape[i][0]
            for j in range(3):
                shade = SLATE if top and j else WHITE
                if y>.516:
                    shade = INK
                    if (.66<y<.67 and j==1) or (y>.677 and j==0):
                        shade = WHITE
                    elif y<.576 and j==2:
                        shade = SLATE if top else PALE
                corners = ((i-1,j),(i-1,j+1),(i,j+1),(i,j))[::order]
                f.face(PLUME,[rows[k][u] for k,u in corners],shade,
                       normal=[normals[k][u] for k,u in corners])


def feet(f):
    # Pre-tuck the ankle for the neutral editor pose. In flight the feet
    # are swept under the tail. On the western pile their soles are level.
    c,s = cos(radians(93)),sin(radians(93))
    def tuck(x,y,z):
        return x*c+z*s,y,-x*s+z*c
    for side in (-1,1):
        hip = tuck(0,side*.024,.005)
        knee = tuck(-.019,side*.026,-.082)
        heel = tuck(0,side*.029,-.148)
        f.rod(PLUME,hip,knee,.0071,OCHRE,n=6,end=.85)
        f.rod(PLUME,knee,heel,.0058,BILL,n=6,end=.87)
        outline = ((-.009,-.004),(.039,-.019),(.048,0.),(.04,.019),(-.009,.004))
        sole = [tuck(x,side*.029+y,-.153) for x,y in outline]
        f.face(PLUME,sole[::-1],OCHRE)
        for i in range(len(sole)):
            f.face(PLUME,[sole[i-1],sole[i],heel],BILL)


def build(city):
    sw.finish(PLUME,0xffffff,.79,groveMask=True)
    city['materials'][PLUME] = sw.surfaces[PLUME]
    meshes = []
    pivots = [(0.,0.,0.)]
    for side in (-1,1):
        pivots.extend(((.01,side*.043,.017),(.056,side*.30,.048)))
    pivots.append((-.023,0.,-.022))
    for i,label in enumerate(PARTS):
        mesh = sw.Piece('FH_MarmaraGull'+label,df=False,nanite=False,cast=False)
        if i==0:
            body(Frame(mesh))
        elif i==5:
            feet(Frame(mesh))
        else:
            x,y,z = pivots[i]
            wing(Frame(mesh,-x,-y,-z),-1 if i<=2 else 1,i%2==0)
        meshes.append(mesh.save(False))
    # Readable neutral poses for the editor. EastSeabirds drives the same
    # pieces from the fleet clock at play time.
    poses = ((-1.65,19.96,9.69,2.,1.032),(-63.16,23.45,8.,164.,1.),
             (13.,23.,14.,28.,.952),(-43.,30.,19.,-148.,1.057))
    for i,(x,y,z,yaw,scale) in enumerate(poses):
        frame = Frame(None,*world(x,y,z),ANGLE+yaw,scale)
        for j,(name,pivot) in enumerate(zip(meshes,pivots)):
            frame.instance(name,*pivot,limit=134.,static=False,style=f'MarmaraGull{i}X{j}')
    return dict(gulls=len(poses),pieces=len(meshes),
                triangles=sum(sw.mesh_records[k]['triangles'] for k in meshes))
