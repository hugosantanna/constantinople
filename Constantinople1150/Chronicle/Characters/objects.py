"""Small portable objects for the gallery exchange and the table game.

Drafts are on a bench in XY, with relief in +Z, in metres. Display pieces face
the audience. A dish of figs stays on the bench, with +Y up in the GLB.
"""
from __future__ import annotations

from functools import lru_cache
from math import pi, tau

import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation

from gltf import jpeg
from kit import colour, stonework, unit
from props import Stock, grain


def transform(item, first, matrix, offset):
    """Move an assembly as one piece and keep the correct winding after mirroring."""
    reflected = np.linalg.det(matrix) < 0.
    for i in range(first,len(item.buffers)):
        m,v,w,uv,f,c,n = item.buffers[i]
        item.buffers[i] = m, v@matrix.T+offset, w, uv, f[:,::-1] if reflected else f, c, n@matrix.T


def rotate(letter, degrees):
    return Rotation.from_euler(letter,degrees,degrees=True).as_matrix()


def planar(item, points, material, tint, upward=True, uv_scale=.192):
    """Convex polygon with a flat normal. Outline is counterclockwise."""
    center = points.mean(0)
    p = np.vstack([center,points])
    n = len(points)
    faces = np.column_stack((np.zeros(n,'i'),np.arange(n)+1,np.arange(1,n+1)%n+1))
    # Orient the long grain along the piece. Each broad face takes one
    # continuous section of the timber so the knots never tile into a grid.
    x,y = p[:,:2].T
    if material in ('Ash','Walnut'):
        if np.ptp(x)>np.ptp(y):
            x,y = y,x
        uv_scale = max(uv_scale,np.ptp(y)*1.07)
    texture = .5+np.column_stack([x,y])/uv_scale
    normals = np.broadcast_to([0.,0.,1.],p.shape)
    item.emit(material,p,'stock',texture,faces,tint,normals,flip=not upward)


def plank(item, pos, size, material, tint, bevel=.001, radius=.002, turns=4):
    """Hand-sized roundovers and a continuous planed edge."""
    w,h,d = np.array(size)*.5
    r = min(w*.94,h*.94,max(bevel*1.1,radius))
    b = min(r*.88,d*.86,bevel)
    theta = np.concatenate([np.linspace(i*pi*.5,(i+1)*pi*.5,turns) for i in range(4)])
    unit_ring = np.column_stack([np.cos(theta),np.sin(theta)])
    corner = np.repeat([[1.,1.],[-1.,1.],[-1.,-1.],[1.,-1.]],turns,axis=0)
    centre = corner * [w-r,h-r]
    base = np.array(pos)
    def ring(edge, high):
        xy = centre + (r-edge)*unit_ring
        return base + np.column_stack((xy,np.full(len(xy),high)))
    profile = [(b,-d),(.33*b,-d+.13*b),(0.,-d+b),(0.,d-b),(.33*b,d-.13*b),(b,d)]
    rings = np.stack([ring(a,z) for a,z in profile])
    shade = colour(tint) * np.array([.69,.76,.81,.86,1.13,1.04])[:,None,None]
    item.sheet(material,rings,'stock',shade,scale=.163)
    planar(item,rings[0],material,colour(tint)*.8,False)
    planar(item,rings[-1],material,tint)


def thread(item, points, radius, tint, material='Thread', n=6):
    item.tube(material,np.asarray(points),'stock',radius,tint,n=n)


def ring(item, center, r, wire, tint, material='Brass', n=32):
    u = np.linspace(0.,tau,n+1)
    path = np.array(center)+r*np.column_stack((np.cos(u),np.sin(u),np.zeros_like(u)))
    thread(item,path,wire,tint,material,n=5)


def cord(item, controls, r=.0018, tones=(0xb98754,0x866135,0xcaa364)):
    """Lay three strands around a curved centre line."""
    pts = np.array(controls)
    distance = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    u = np.linspace(0.,distance[-1],max(14,round(2050*distance[-1])))
    path = PchipInterpolator(distance,pts,axis=0)(u)
    d = unit(np.gradient(path,axis=0))
    across = unit(np.cross(d,[.05,.08,1.]))
    around = unit(np.cross(d,across))
    for j,tint in enumerate(tones):
        phase = tau*(u/(r*7.5)+j/len(tones))
        offset = across*np.cos(phase[:,None])+around*np.sin(phase[:,None])
        thread(item,path+.49*r*offset,.561*r,tint,n=4)


def relief(height, strength):
    """Normal with positive green toward decreasing V, as glTF expects."""
    dy,dx = np.gradient(height.astype('f'))
    normals = unit(np.stack((-dx*strength,dy*strength,np.ones_like(dx)),axis=2))
    return jpeg((normals+1.)*127.5,94)


def fibres(rng,n,frequency):
    values = rng.standard_normal((frequency,frequency),dtype='f')
    return cv2.resize(values,(n,n),interpolation=cv2.INTER_CUBIC)


def cut(mask, points, width, value=1.):
    coords = np.rint(np.array(points)*np.array(mask.shape[::-1])).astype('i')
    cv2.polylines(mask,[coords],False,float(value),width,lineType=cv2.LINE_8)


def oval(mask, x, y, a, b, width, value=1.):
    h,w = mask.shape
    cv2.ellipse(mask,(round(x*w),round(y*h)),(round(a*w),round(b*h)),0.,0.,360.,float(value),width)


@lru_cache(None)
def die(side):
    """Original, imperfect strike inspired by the clipped coin HCR53211.

    The two sides use independently cut line work. No photograph or museum
    drawing is projected onto the mesh.
    """
    n = 512
    rng = np.random.default_rng(114365+side)
    lines = np.zeros((n,n),'f')
    if side==1:
        # A compact shared-stem monogram and a little cross above the crown.
        for path,width in (
            ([(.235,.694),(.24,.32),(.495,.544),(.73,.303),(.73,.687)],21),
            ([(.168,.711),(.36,.689)],17), ([(.646,.697),(.818,.682)],17),
            ([(.506,.244),(.495,.794)],18), ([(.395,.782),(.622,.782)],15),
            ([(.33,.574),(.692,.553)],12), ([(.443,.265),(.579,.257)],10),
            ([(.511,.174),(.505,.33)],11)):
            cut(lines,path,width)
        oval(lines,.233,.298,.043,.029,11)
        oval(lines,.737,.284,.045,.03,11)
        for x in (.355,.65):
            oval(lines,x,.402,.017,.021,-1)
    else:
        # Abstract regalia on the reverse, with a worn, anonymous face.
        oval(lines,.498,.413,.149,.162,14)
        for path,width in (
            ([(.174,.798),(.241,.644),(.406,.567),(.53,.619),(.649,.56),(.787,.65),(.817,.78)],22),
            ([(.344,.357),(.358,.243),(.416,.269),(.502,.185),(.57,.27),(.638,.234),(.647,.356),(.344,.357)],14),
            ([(.364,.565),(.564,.816),(.643,.802),(.435,.553)],16),
            ([(.295,.682),(.354,.854)],13), ([(.61,.568),(.458,.741),(.428,.858)],11),
            ([(.244,.372),(.231,.737)],15), ([(.241,.379),(.132,.391),(.134,.508),(.242,.488)],13),
            ([(.761,.376),(.763,.511)],12), ([(.709,.414),(.825,.408)],10),
            ([(.445,.421),(.476,.414)],9), ([(.541,.416),(.573,.425)],10),
            ([(.509,.412),(.481,.482),(.522,.477)],9), ([(.454,.518),(.553,.521)],8)):
            cut(lines,path,width)
        oval(lines,.761,.568,.073,.074,15)
        for i in range(5):
            oval(lines,.376+i*.061,.313,.012,.013,-1)
    oval(lines,.502,.5,.406,.409,7,.66)
    for j in range(41):
        a = 2*pi*(j+rng.uniform(-.12,.12))/41
        oval(lines,.502+.445*np.cos(a),.5+.449*np.sin(a),.016,.015,-1,.86)
    wrinkles = fibres(rng,n,8)
    crust = .46*fibres(rng,n,16) + .27*fibres(rng,n,37) + .15*fibres(rng,n,128)
    grit = fibres(rng,n,n)
    polished = cv2.GaussianBlur(lines,(0,0),3.45)
    shoulder = cv2.GaussianBlur(lines,(0,0),9.)
    height = (.77*polished+.24*shoulder)*np.clip(.76+.26*wrinkles,.23,1.)
    height += .047*crust+.013*grit
    oxidised = np.clip(.17-crust*.49 + .136*wrinkles-.29*polished,0.,1.)
    light = np.clip(.77 + .32*polished + .081*wrinkles+.17*crust+.036*grit,.42,1.38)
    rgb = light[:,:,None]*[181.,115.,67.]
    rgb += (oxidised**2)[:,:,None]*[-124.,1.,15.]
    return jpeg(rgb),relief(height,5.4),height


def add_coin(item, model, origin=(0.,0.,0.), tilt=0., miniature=False):
    start = len(item.buffers)
    n,m = (42,5) if miniature else (152,38)
    theta = np.arange(n)[None,:]*tau/n
    # Clipped, slightly out of round and struck a little off centre.
    radius = .008*(1.+.019*np.sin(7.*theta)+.011*np.cos(15.*theta)+.027*np.sin(3.*theta))
    radius -= .00049*np.exp(-((theta-4.87)/.27)**2)
    skirt = []
    for side in (-1,1):
        tag = 'CoinObverse' if side>0 else 'CoinReverse'
        colour_map,normal_map,height = die(side)
        model.resource[tag+'_C'] = colour_map
        model.resource[tag+'_N'] = normal_map
        stonework.finish(tag,0xffffff,.56,.53,colorMap=tag+'_C',normalMap=tag+'_N')
        u = np.linspace(.0001,1.,m)[:,None]
        x,y = radius*u*np.cos(theta), radius*u*np.sin(theta)
        rx,ry = (x-.00015), (y-.00029)
        if side<0:
            # A five-o'clock die axis.
            a = 5*pi/6
            rx,ry = (-rx*np.cos(a)+ry*np.sin(a)),(rx*np.sin(a)+ry*np.cos(a))
        s,t = .5+rx/.0175,.5-ry/.0175
        strike = cv2.remap(height,(511*s).astype('f'),(511*t).astype('f'),cv2.INTER_LINEAR)
        z = side*(.00073 + .000173*strike + .000061*np.sin(5*theta)*u**2-.000093*u**24)
        uv = np.stack((s,t),axis=2)
        points = np.stack((x,y,z),axis=2)
        skirt.append(points[-1])
        item.sheet(tag,points,'stock',0xffffff,flip=side>0,uv=np.concatenate((uv,uv[:,:1]),axis=1))
    rim = np.mean(skirt,axis=0)*[1.008,1.008,1.]
    item.sheet('CopperEdge',np.stack([skirt[0],rim,skirt[1]]),'stock',0x946442)
    transform(item,start,rotate('z',tilt),np.array(origin))


# Individual hand cuts in a loose majuscule. Curves are open polygon strokes.
LETTERS = {
    'Α': [[(.02,.94),(.50,.06),(.96,.91)],[(.28,.57),(.74,.56)]],
    'Β': [[(.14,.94),(.14,.11),(.56,.07),(.82,.15),(.84,.31),(.62,.45),(.17,.48),
           (.66,.45),(.93,.61),(.91,.80),(.76,.91),(.13,.93)]],
    'Ε': [[(.88,.09),(.16,.1),(.12,.94),(.89,.93)],[(.19,.48),(.73,.44)]],
    'Ι': [[(.45,.07),(.49,.95)],[(.22,.1),(.72,.08)],[(.22,.93),(.77,.94)]],
    'Λ': [[(.03,.94),(.48,.06),(.94,.91)]],
    'Ν': [[(.12,.94),(.13,.08),(.86,.90),(.87,.04)]],
    'Ο': [[(.48,.05),(.21,.12),(.09,.33),(.1,.67),(.26,.87),(.53,.96),(.79,.82),
           (.91,.62),(.86,.29),(.75,.11),(.48,.05)]],
    'Σ': [[(.88,.11),(.11,.09),(.59,.47),(.08,.92),(.94,.91)]],
    'Τ': [[(.03,.09),(.94,.07)],[(.46,.09),(.5,.94)]],
    'Υ': [[(.06,.08),(.48,.48),(.91,.05)],[(.48,.48),(.47,.95)]],
}


@lru_cache(None)
def wax(page):
    n = 768
    rng = np.random.default_rng(1150382+page)
    strokes = np.zeros((n,n),'f')
    words = ('ΤΙ','ΕΒΑΛΕΝ') if page==0 else ('Ο','ΒΑΣΙΛΕΥΣ')
    for row,word in enumerate(words):
        width = min(.137,.91/len(word))
        x = .5-width*len(word)*.5
        y = (.255,.489)[row]
        for char in word:
            slant = rng.uniform(.036,.104)
            base = y + rng.uniform(-.008,.008)
            for segment in LETTERS[char]:
                xy = np.array(segment)
                xy[:,0] += slant*(.5-xy[:,1])
                xy += rng.uniform(-.016,.016,size=xy.shape)
                cut(strokes,xy*[width*.87,.127]+[x,base],int(rng.integers(5,9)))
            x += width
    if page:
        # Question mark in the wax. Its tail catches a little loose material.
        oval(strokes,.876,.697,.008,.006,-1)
        cut(strokes,[(.871,.734),(.883,.744),(.858,.771)],6)
    scrape = np.zeros((n,n),'f')
    for _ in range(96):
        x,y = rng.uniform(-.11,.99,2)
        length = rng.uniform(.02,.48)
        cut(scrape,[(x,y),(x+length,y+rng.uniform(-.045,.029))],int(rng.integers(1,6)),rng.uniform(.08,.34))
    indent = cv2.GaussianBlur(strokes,(0,0),1.76)
    burr = cv2.GaussianBlur(strokes,(0,0),4.92)
    tool = cv2.GaussianBlur(scrape,(0,0),2.26)
    rough = .46*fibres(rng,n,7)+.19*fibres(rng,n,29)+.14*fibres(rng,n,114)
    chips = .013*fibres(rng,n,n)
    height = -.93*indent+.47*burr+.27*tool+.17*rough+chips
    y,x = np.mgrid[:n,:n]/(n-1)
    edge = np.minimum(np.minimum(x,1.-x),np.minimum(y,1.-y))
    depth = .8+.23*np.tanh(33*edge)+.12*rough+.25*tool+chips
    pigment = depth[:,:,None]*[112.,74.,39.]
    pigment += burr[:,:,None]*[137.,135.,101.] - indent[:,:,None]*[145.,102.,65.]
    return jpeg(pigment),relief(height,6.1)


def writing_tablet(item, model):
    model.resource.update(grain())
    # Two recessed leaves. Each tilts about its own side of the leather hinge.
    for page,sign in enumerate((-1,1)):
        start = len(item.buffers)
        name = 'Wax'+str(page)
        model.resource[name+'_C'],model.resource[name+'_N'] = wax(page)
        stonework.finish(name,0xffffff,.68,colorMap=name+'_C',normalMap=name+'_N')
        x = sign*.061
        plank(item,[x,0.,-.0048],[.115,.176,.0096],'Ash',0x92552d,.0014,.0048)
        for s in (-1,1):
            plank(item,[x+.0527*s,0.,.0016],[.0095,.170,.0053],'Ash',0xb7763d,.001,.002)
            plank(item,[x,.0824*s,.0016],[.112,.011,.0053],'Ash',0xa36535,.001,.002)
        face = np.array([[x-.048,-.077,.0012],[x+.048,-.077,.0012],
                         [x+.048,.077,.0012],[x-.048,.077,.0012]])
        uv = np.array([[0.,1.],[1.,1.],[1.,0.],[0.,0.]])
        item.emit(name,face,'stock',uv,np.array([[0,1,2],[2,3,0]]))
        for h in (-.077,.077):
            thread(item,[[x-.047,h,.0015],[x+.047,h,.0015]],.0006,0x653c21)
        # Dents, scrape burns and the narrow dark line where the wax meets wood.
        for _ in range(24):
            y = item.rng.uniform(-.075,.067)
            a = x+item.rng.choice((-1.,1.))*item.rng.uniform(.05,.055)
            q = np.array([[a,y,.00423],[a+.00031,y+.004,.00425],[a-.00019,y+.006,.00421]])
            thread(item,q,[.00006,.00022,.00004],0x684125,n=3)
        transform(item,start,rotate('y',sign*-6.8),[0.,0.,0.])
    for z in (-.059,.056):
        for s in (-1,1):
            pos = [s*.009,z,.00528]
            item.bead('Thread',pos,'stock',[.0028,.0028,.00053],0x3a2319,n=10,m=4)
            ring(item,pos,.00281,.0006,0x9e723a,n=16)
        a = np.linspace(0.,tau,30)
        path = np.stack([.009*np.cos(a),z+.0018*np.sin(a),.0114*np.sin(a)-.002],axis=-1)
        thread(item,path,.00143,0x54321d,'WrappedHide',n=7)
    # Bone point with a broad, flat end for smoothing a used page.
    x = -.109
    path = np.array([[x,-.065,.022],[x-.0005,-.049,.022],[x-.002,.043,.022],[x-.001,.062,.022]])
    thread(item,path,[.00015,.00214,.0027,.0029],0xe0c291,'Ivory',n=10)
    plank(item,[x-.001,.060,.022],[.0076,.015,.0038],'Ivory',0xe0c291,.0009,.0014)
    for h in (-.033,.029):
        a = np.linspace(0.,tau,17)
        path = np.stack([x-.001+.0057*np.cos(a),h+.0012*np.sin(a),.017+.0096*np.sin(a)],axis=1)
        thread(item,path,.0012,0x593424,'WrappedHide')
    # A lanyard with the two promised coins caught separately in its turns.
    cord(item,[(0.,.049,.002),(-.004,.072,.009),(-.015,.101,.013),(-.004,.118,.015),
               (.015,.119,.01),(.025,.102,.006),(.014,.087,.004),(.002,.053,.009)])
    cord(item,[(.001,.052,.006),(.002,-.044,.006),(.009,-.076,.012),(.017,-.097,.014),
               (.023,-.105,.016)],.00147)
    for x,y,turn in ((.017,-.113,-18.),(.038,-.108,22.)):
        cord(item,[(.018,-.095,.014),(x-.004,y+.007,.013),(x-.007,y,.012),
                   (x,y-.008,.012),(x+.007,y,.013),(x+.006,y+.008,.016),
                   (.022,-.099,.018)],.0009)
        add_coin(item,model,[x,y,.017],turn,miniature=True)
        cord(item,[(x-.007,y-.001,.013),(x-.002,y+.001,.019),
                   (x+.006,y+.002,.018),(x+.007,y+.004,.014)],.00051)
    model.node('cord',translation=[0.,.117,.013])


# Reproduce the city's inlaid Zeno board in a portable, close-readable form.
# Preserve point order, the counter counts and the actual throw at WellHouse.
LIGHT = {6:7,9:1,10:2,23:2,24:2,1:1}
DARK = {8:2,11:2,12:2,13:1,14:2,15:2,18:2,20:2}
THROW = [(-.084,.007,17.,2),(.136,-.013,32.,6),(.186,.027,-21.,5)]


@lru_cache(None)
def hardwood():
    """Long interrupted grain, wear from counters and shallow tool marks."""
    n = 768
    rng = np.random.default_rng(115024)
    y,x = np.mgrid[:n,:n].astype('f')/n
    drift = .006*fibres(rng,n,4)+.00086*fibres(rng,n,16)
    scar = np.zeros_like(x)
    for a,b,w,h in ((.267,.14,.044,.089),(.756,.842,.06,.091),(.341,.79,.032,.074)):
        u,v = (x-a)/w,(y-b)/h
        r = np.sqrt(u**2+v**2)
        drift -= .051*u*np.exp(-.53*r*r)
        scar += (.34+.22*np.cos(18.*r))*np.exp(-.74*r*r)
    grain = x+drift
    long = np.cos((35*grain+.36*np.sin(9*tau*grain))*tau)
    short = np.sin((117*grain+.72*np.cos(19*tau*grain))*tau)
    pores = .5*fibres(rng,n,n)+.46*fibres(rng,n,166)
    strokes = np.zeros_like(x)
    for _ in range(207):
        a,b = rng.uniform(0.,1.,2)
        cut(strokes,[(a,b),(a+rng.uniform(-.045,.052),b+rng.uniform(-.015,.015))],
            int(rng.choice([1,1,2])),rng.uniform(-.48,.91))
    strokes = cv2.GaussianBlur(strokes,(0,0),.53)
    worn = np.exp(-np.square((x-.5)*4.53))
    height = .12*long+.14*short+.073*pores-.14*strokes-.21*scar
    base = 194.+14.*long+12.*short-73.*scar+7.*pores+28.*strokes
    base += 14.*fibres(rng,n,8)+18.*worn+9.*fibres(rng,n,25)
    return jpeg(np.stack((base+7.,base,base-4.),axis=2),91),relief(height,1.12)


def die_cube(item):
    """Six visible sides with opposite faces summing to seven."""
    dots = {1:[(0,0)],2:[(-1,-1),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)]}
    dots[3] = dots[2]+[(0,0)]
    dots[5] = dots[4]+[(0,0)]
    dots[6] = dots[4]+[(-1,0),(1,0)]
    size = .0224
    plank(item,[0.,0.,0.],[size]*3,'Ivory',0xece0be,.0015,.003)
    orientation = [np.eye(3),rotate('x',180),rotate('y',90),rotate('y',-90),rotate('x',90),rotate('x',-90)]
    for face,num in zip(orientation,(2,5,1,6,3,4)):
        for a,b in dots[num]:
            pos = face @ [.0058*a,.0058*b,size*.5-.00012]
            item.bead('Ivory',pos,'stock',[.00183,.00183,.00046],0x291e18,n=9,m=5,axis=face)


def draught(item, x,y,z, black):
    base = 0x352620 if black else 0xe2cd9d
    tint = 0xb98149 if black else 0x8b5b35
    a = np.linspace(0.,tau,28,endpoint=False)
    rings = []
    for height,r in ((0.,.0149),(.0011,.0164),(.003,.0167),(.009,.0167),(.011,.0159),(.01145,.0148)):
        rings.append(np.column_stack((x+r*np.cos(a),y+r*np.sin(a),np.full(len(a),z+height))))
    item.sheet('Ivory',np.stack(rings),'stock',base)
    planar(item,rings[0],'Ivory',base,False)
    planar(item,rings[-1],'Ivory',base)
    ring(item,[x,y,z+.01145],.011,.00083,tint,'Ivory',n=24)
    item.bead('Ivory',[x,y,z+.01145],'stock',[.0038,.0038,.00059],tint,n=11,m=4)


def instances(model, pattern, placements):
    """Export a reusable, singly finished pattern in the board's XY plane."""
    transform(pattern,0,np.eye(3)[[0,2,1]],[0.,0.,0.])
    ((material,pos,_,uv,faces,tint,normal),) = pattern.data()
    model.primitive(pattern.name,material,pos,None,uv,faces,tint[:,:3].astype('f')/255.,normal,
                    instances=placements)


def board_men(model):
    """Each point has a pivot. Its children can also be moved separately."""
    stacks = []
    for black,distribution in enumerate((LIGHT,DARK)):
        if sum(distribution.values())!=15:
            raise ValueError('Each player needs fifteen pieces')
        side = ('light','dark')[black]
        checker = Stock('checker_'+side)
        draught(checker,0.,0.,0.,black)
        pieces = []
        for line,count in distribution.items():
            j = line-1 if line<=12 else 24-line
            s = 1 if line<=12 else -1
            x = (j-5.5)*.0415+(-.012 if j<6 else .012)
            name = f'stack_{side}_{line:02}'
            info = dict(line=line,side=side,count=count)
            pivot = model.node(name,translation=[x,.225*s,.01501],extras=info)
            stacks.append(dict(node=name,**info))
            for i in range(count):
                shift = [.0017*np.sin(i),-.036*s*(i%5)+.0014*np.cos(i),(i//5)*.0115]
                pieces.append(dict(name=f'piece_{side}_{len(pieces)+1:02}',parent=pivot,translation=shift))
        instances(model,checker,pieces)
    # Use three orientations of the very same die. The canonical faces in
    # +X, -X, +Y, -Y, +Z, -Z order are 1,6,4,3,2,5. The +Z face is on top.
    pattern = Stock('die')
    die_cube(pattern)
    dice = []
    for i,(x,y,degrees,top) in enumerate(THROW,1):
        turn = rotate('z',degrees) @ rotate('y',{2:0.,6:90.,5:180.}[top])
        dice.append(dict(name=f'die_{i}',translation=[x,y,.02534],
                         rotation=Rotation.from_matrix(turn).as_quat().tolist()))
    instances(model,pattern,dice)
    return dict(throw=[d[-1] for d in THROW],pieces=[15,15],stacks=stacks,
                dice=[d['name'] for d in dice],faces={'+X':1,'-X':6,'+Y':4,'-Y':3,'+Z':2,'-Z':5})


def board(item,model):
    model.resource.update(grain())
    model.resource['Timber_C'],model.resource['Timber_N'] = hardwood()
    stonework.finish('Walnut',0xffffff,.61,colorMap='Timber_C',normalMap='Timber_N')
    plank(item,[0.,0.,.018],[.612,.553,.036],'Ash',0x955a32,.0044,.0083)
    plank(item,[0.,0.,.0375],[.584,.531,.013],'Walnut',0xb47647,.0018,.0035)
    for s in (-1,1):
        plank(item,[0.,s*.269,.0485],[.615,.022,.027],'Ash',0x734126,.0027,.0047)
        plank(item,[s*.297,0.,.048],[.024,.523,.026],'Ash',0x804523,.0034,.0044)
        plank(item,[s*.275,0.,.0441],[.004,.516,.0017],'Ivory',0xd2b981,.00054,.00087)
        plank(item,[0.,s*.249,.0441],[.552,.004,.0017],'Ivory',0xd2b981,.00054,.00087)
        for j in range(26):
            mat,tint = ('Brass',0xd09b42) if j%6==0 else ('Ivory',0xd6b67a)
            plank(item,[(j-12.5)*.02,s*.269,.062],[.007,.013,.0017],mat,tint,.0004,.0009,3)
        for j in range(12):
            x = (j-5.5)*.0415+(-.012 if j<6 else .012)
            base = 0x241d1b if (j+int(s>0))%2==0 else 0xe7d8af
            xy = [[x,.041*s],[x+.016,.206*s],[x+.016,.243*s],[x-.016,.243*s],[x-.016,.206*s]]
            if s<0:
                xy.reverse()
            points = np.column_stack((xy,np.full(5,.045)))
            planar(item,points,'Ivory',base)
            item.bead('Brass',[x,s*.213,.045],'stock',[.0057,.0057,.00088],0xba8951,n=13,m=5)
    for i,r in enumerate((.036,.029,.018,.008)):
        ring(item,[0.,0.,.045],r,.0018,0xcb9956 if i%2 else 0xe3c492,n=31)
    # Pivot at the centre of mass, ready to be lifted from underneath.
    transform(item,0,np.eye(3),[0.,0.,-.03])


@lru_cache(None)
def fig_map():
    rng = np.random.default_rng(8521150)
    n = 512
    fine = fibres(rng,n,n)
    dust = .58*fibres(rng,n,8)+.36*fibres(rng,n,35)+.17*fine
    wrinkles = .22*fibres(rng,n,91)+.08*fine
    sun = np.clip(.32+.56*dust,.0,1.)
    image = 188.+32*sun+15*wrinkles+7*fine
    return jpeg(np.stack([image+10.,image+6.,image-7.],axis=2)),relief(wrinkles,1.16)


def dried_fig(item, where, tone, azimuth, split=False):
    """Collapse the dried skin around its seed pocket and pinch the stalk."""
    start = len(item.buffers)
    n = 60 if not split else 48
    a = np.linspace(-pi*.5,pi*.5,n)[None,:] if split else np.arange(n)[None,:]*(tau/n)
    profile = [(.001,.0003),(.0,.012),(.002,.019),(.007,.023),(.015,.0235),
               (.021,.019),(.026,.012),(.03,.007),(.036,.004),(.04,.002),(.039,.0003)]
    t = np.linspace(0.,1.,23)[:,None]
    z,r = np.moveaxis(PchipInterpolator(np.linspace(0.,1.,len(profile)),profile)(t),-1,0)
    v = item.rng.uniform(0,tau)
    furrow = np.exp(-np.square(3.9*np.sin(5*a+1.7*t+v)))
    folds = .026*np.cos(11*a+3*t+v)+.019*np.cos(18*a-2*t+v)+.037*np.cos(3*a+5*t)
    folds -= .043*furrow
    pinch = .914+.06*np.cos(3*a+t*4)+.028*np.sin(9*a-t)
    radius = r*(1.+folds)
    x = np.sin(a)*radius + .008*t**2
    y = np.cos(a)*radius*pinch + .002*np.sin(v+t)*t
    xy = np.stack((x,y,z*.838+.0018*np.sin(7*a+4*t)*np.sin(pi*t)),-1)
    tint = colour(tone)*(.91+1.67*folds+.14*t-.19*furrow)[:,:,None]
    tint += colour(0xe5bd82)*(.031+.055*np.cos(13*a+v+2.*t)**6)[:,:,None]
    tint[:5] *= np.linspace(.36,.88,5)[:,None,None]
    item.sheet('Fruit',xy,'stock',tint,cyclic=not split,flip=True,scale=.054)
    # A small ragged collar at the dry end, with a warm straw-coloured stem.
    thread(item,[[.006,0.,.029],[.007,0.,.034],[.013,.002,.036]],[.0028,.0019,.0011],0x9a6a34,n=7)
    if split:
        # Half of a longitudinal cut, scattered with hundreds of pale seeds.
        u = np.linspace(0.,1.,20)[None,:,None]
        cut_face = xy[:,:1]*(1.-u)+xy[:,-1:]*u
        cut_face[:,:,1] += .0024*np.sin(u[0,:,0]*pi)[None,:]*np.sin(pi*t)
        patch = np.broadcast_to(colour(0x914424),cut_face.shape).copy()
        patch[:,[0,1,-2,-1]] = colour(0xbd8043)
        item.sheet('Fruit',cut_face,'stock',patch,cyclic=False,scale=.044)
        for j in range(163):
            angle = item.rng.uniform(0,tau)
            rho = np.sqrt(item.rng.uniform(.01,1.))
            pos = [.017*np.sin(angle)*rho,.0014-.0021*rho**2,.011+.0089*np.cos(angle)*rho]
            color = (0xe5b455,0xe1ce83,0xf3de8f,0xbb7736)[j%4]
            item.bead('Ivory',pos,'stock',[.00064,.00056,.00114],color,n=5,m=4,axis=rotate('y',-np.degrees(angle)))
        # Turn the cut face toward the diner and rest the peel on the dish.
        transform(item,start,rotate('x',-62),[0.,-.014,.0])
    floor = min(buf[1][:,2].min() for buf in item.buffers[start:])
    where = np.asarray(where) - [0.,0.,floor]
    transform(item,start,rotate('z',azimuth),where)


def figs(item,model):
    model.resource['Fruit_C'],model.resource['Fruit_N'] = fig_map()
    stonework.finish('Fruit',0xffffff,.77,colorMap='Fruit_C',normalMap='Fruit_N')
    rng = np.random.default_rng(865)
    n = 512
    y,x = np.mgrid[:n,:n]/n
    grit = .51*fibres(rng,n,n)+.38*fibres(rng,n,93)+.27*fibres(rng,n,17)
    clay = 192.+22*grit+18.*fibres(rng,n,9) + 11.*np.cos(111*tau*y+.6*np.sin(3*tau*x))
    model.resource['Slip_C'] = jpeg(np.stack([clay+12.,clay+4.,clay-5.],axis=2))
    model.resource['Slip_N'] = relief(grit+.19*np.sin(114*tau*y),.42)
    stonework.finish('Clay',0xffffff,.69,colorMap='Slip_C',normalMap='Slip_N')
    z,r = np.array([(.0,.001),(.0,.053),(.0016,.058),(.008,.071),(.018,.081),
                    (.019,.083),(.021,.082),(.021,.08),(.019,.079),(.012,.068),
                    (.006,.054),(.004,.041),(.004,.0005)]).T
    theta = np.linspace(0.,tau,79,endpoint=False)[None,:]
    r = r[:,None]*(1.+.005*np.sin(7.*theta))
    clay = np.stack([r*np.cos(theta),r*np.sin(theta),z[:,None]+r*.009*np.sin(4*theta)],axis=-1)
    tint = np.broadcast_to(colour(0xb2673c),clay.shape).copy()
    tint[[2,4,7,8]] *= .61
    tint[[9,10,11,12]] = colour(0xd3a669)
    item.sheet('Clay',clay,'stock',tint,scale=.108)
    for zz,rr,shade in ((.017,.081,0x583422),(.021,.0818,0xd7aa6b),(.020,.079,0x614132)):
        ring(item,[0.,0.,zz],rr,.0013,shade,'Clay',n=64)
    for pos,col,a in (([.036,.022,.0044],0x784128,-19),([-.011,.039,.0044],0xa6703e,38),
                      ([-.043,.006,.0044],0x593625,57),([.038,-.023,.0044],0xb2763b,48),
                      ([-.011,-.028,.004],0x946030,-15)):
        dried_fig(item,pos,col,a,split=pos[1]<-.025)


def portable(key, model):
    stonework.finish('Ivory',0xffffff,.51)
    stonework.finish('Clay',0xffffff,.75)
    stonework.finish('CopperEdge',0xffffff,.56,.56)
    item = Stock(key)
    if key=='coin':
        add_coin(item,model)
        meta = dict(kind='currency',origin='centre',diameter=.016,
                    inspect=dict(size=.019,pitch=6,yaw=-7))
    elif key=='tablet':
        writing_tablet(item,model)
        meta = dict(kind='evidence',origin='hinge',sockets=['cord'],
                    inspect=dict(size=.286,pitch=9,yaw=-7))
    elif key=='board':
        board(item,model)
        meta = dict(kind='game',origin='centre',inspect=dict(size=.625,pitch=2,yaw=-1),
                    **board_men(model))
    elif key=='figs':
        figs(item,model)
        meta = dict(kind='food',origin='base',inspect=dict(size=.184,pitch=36,yaw=-13))
    else:
        raise ValueError('Unknown object '+key)
    if key!='figs':
        transform(item,0,np.eye(3)[[0,2,1]],[0.,0.,0.])
    meta.update(unit='metre',displayNormal='+Y' if key=='figs' else '+Z',forward='+Z',up='+Y')
    return item,meta
