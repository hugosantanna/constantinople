"""Sculpture and iron bier for the invented chamber beneath Daphne.

All positions are in the undercroft's XY frame, relative to finished floor.
The architecture and light sources belong to the caller. Deliberately no
inscriptions, interaction actors, placed meshes or campaign state here.
"""
from math import sin, cos, pi, exp, sqrt
import numpy as np
from mason import matfactors, shade


def _unit(a):
    return a / np.maximum(1.e-10, np.linalg.norm(a, axis=-1, keepdims=True))


def _patch(p, m, grid, c=1., uv=None, closed=False, reverse=False):
    """Smooth carved surface. Rows rise, columns run east across the front."""
    a = np.array(grid, float)
    h, w, _ = a.shape
    down, across = np.gradient(a, axis=(0, 1))
    if closed:
        across[:, 0] = across[:, -1] = (a[:, 1] - a[:, -2]) * .5
    n = _unit(np.cross(down, across))
    if uv is None:
        u = np.linalg.norm(np.diff(a, axis=1), axis=2).mean(axis=0)
        v = np.linalg.norm(np.diff(a, axis=0), axis=2).mean(axis=1)
        uv = np.stack(np.meshgrid(np.r_[0, u.cumsum()], np.r_[0, -v.cumsum()]), -1)
        uv /= matfactors(m)
    ij = np.arange(h*w).reshape(h, w)[:-1, :-1, None]
    faces = np.concatenate((ij + [0, w, w+1], ij + [0, w+1, 1]), axis=0).reshape(-1, 3)
    if reverse:
        n = -n
        faces = faces[:, ::-1]
    rot = np.array(((p.c, p.s, 0.), (-p.s, p.c, 0.), (0., 0., p.k)))
    pos = a.reshape(-1, 3) @ rot + (p.x, p.y, p.z)
    nor = n.reshape(-1, 3) @ (rot / p.k)
    rgba = c.reshape(-1, 4) if isinstance(c, np.ndarray) else shade(c)
    if m == 'Ivory':
        # Slightly warmer, darker runs on the carved field and undercuts.
        x,y,z = a.reshape(-1, 3).T
        patch = .972 + .017*np.sin(49*x+4*z)*np.cos(31*y+13*z)
        patch -= .105*np.clip((.23-y)*8.,0.,1.) + .061*np.maximum(0.,-n[:,:,2].ravel())
        patch -= .057*np.maximum(0.,np.sin(56*x+9*z)+np.cos(18*z)-.94)
        rgba = np.tile(np.asarray(rgba,dtype=float),(len(pos),1))
        rgba[:,:3] *= patch[:,None]
    p.mesh.raw(m, pos, nor, np.asarray(uv).reshape(-1, 2), faces, rgba)


def _cord(p, m, points, radius, c=1., sides=6, squash=1., axis=(0., 1., 0.), folds=0., caps=False):
    """Tapered carved moulding. Terminals go into the underlying stone."""
    points = np.asarray(points)
    t = _unit(np.gradient(points, axis=0))
    if np.linalg.norm(points[-1] - points[0]) < .00001:
        t[0] = t[-1] = _unit(points[1] - points[-2])
    u = _unit(np.cross(axis, t))
    v = np.cross(t, u)
    a = np.linspace(0., 2*pi, sides + 1)[None, :, None]
    dr = u[:, None] * np.sin(a) + v[:, None] * np.cos(a) * squash
    if folds:
        dr *= 1. + .105*np.sin(folds*a + np.arange(len(points))[:, None, None]*1.64)
    shell = points[:, None] + dr*np.asarray(radius).reshape(-1, 1, 1)
    _patch(p, m, shell, c, closed=True)
    if caps:
        if folds:
            # Fan about the centre, since a fluted section isn't convex.
            for j in range(sides):
                p.face(m,[points[0],shell[0,j],shell[0,j+1]],c*.74,normal=-t[0])
                p.face(m,[points[-1],shell[-1,j+1],shell[-1,j]],c*.74,normal=t[-1])
        else:
            p.face(m,shell[0,:-1],c*.74,normal=-t[0])
            p.face(m,shell[-1,-2::-1],c*.74,normal=t[-1])


def _disc(p, m, x, y, z, r, d, c=1., n=12, height=1.):
    """Boss with a splayed rim normal to the wall or ironwork."""
    a = np.linspace(0, 2*pi, n + 1)
    rim = [(x + r*cos(t), y, z + r*sin(t)*height) for t in a]
    lip = [(x + .81*r*cos(t), y+d, z + .81*r*sin(t)*height) for t in a]
    for i in range(n):
        p.face(m, [rim[i], lip[i], lip[i+1], rim[i+1]], c)
        p.face(m, [(x, y+d, z), lip[i+1], lip[i]], c)


def _halo(p, m, x, y, z, radius, wire, c=1., n=24, scale=1.):
    path = [(x + radius*cos(t), y, z + scale*radius*sin(t))
            for t in np.linspace(0, 2*pi, n+1)]
    _cord(p, m, path, wire, c, sides=5)



# Heights from the chin, half width, projection and jaw advancement.
_FACE = np.array([
    (-.009, .019, .037, .033), (.000, .029, .050, .034),
    (.014, .046, .065, .023), (.027, .058, .074, .012),
    (.044, .063, .078, .010), (.059, .068, .080, .006),
    (.077, .072, .083, .003), (.093, .076, .085, .001),
    (.106, .077, .084, .000), (.116, .078, .083, .000),
    (.129, .078, .088, .000), (.138, .078, .091, .000),
    (.153, .079, .090, .000), (.180, .081, .086, -.002),
    (.202, .076, .077, -.004), (.223, .056, .062, -.009), (.241, .024, .032, -.012)
]).T


def _portrait(p, variant):
    # A high-relief, three-quarter section, with the back set into the field.
    wide = (1., .914, 1.055)[variant]
    def skin(x, z):
        depth, jaw = [np.interp(z, _FACE[0], col) for col in _FACE[2:]]
        r = np.interp(z, _FACE[0], _FACE[1]) * wide
        u = abs(x)/wide
        hollow = exp(-((u-.032)/.027)**2)
        bone = .010*exp(-((z-.087)/.019)**2 - ((u-.047)/.021)**2)
        bone += (.005,.006,.003)[variant]*exp(-((z-.048)/.021)**2 - (u/.030)**2)
        bone += hollow*(.004*exp(-((z-.133)/.011)**2) - .008*exp(-((z-.109)/.012)**2))
        return .225 + jaw + depth * sqrt(max(0., 1-(x/r)**2)) + bone

    a = np.linspace(-pi/2, pi/2, 21)
    grid = []
    for z, r, depth, jaw in _FACE.T:
        row = [(x, skin(x, z), z) for x in wide*r*np.sin(a)]
        grid.append([(-.88*r*wide, .138, z)] + row + [(.88*r*wide, .138, z)])
    _patch(p, 'Ivory', grid)
    # Long straight bridge, blunt tip and flared alae.
    bridge = []
    for z, r, d in [(.060, .013, .003), (.068, .017, .020), (.076, .016, .029),
                    (.086, .011, .023), (.110, .009, .014), (.132, .013, .005), (.145, .020, -.002)]:
        row = []
        for u in (-1., -.73, -.39, 0., .39, .73, 1.):
            x = u*r*wide
            tip = max(0., 1.-abs(u)**1.35)*(1.,.855,1.08)[variant]
            y = skin(x, z) + (d+.002)*tip - .002
            if z <= .076:
                y += .007*exp(-((abs(u)-.73)/.22)**2)
            row.append((x, y, z + .001*abs(u) if z < .068 else z))
        bridge.append(row)
    _patch(p, 'Ivory', bridge, .985)

    # Pursed mouth, closed. The incision is only a few millimetres deep.
    lips = []
    for h, d in [(-.009, -.002), (-.005, .004), (-.001, .003),
                 (.000, .0015), (.002, .0045), (.005, .004), (.009, -.002)]:
        row = []
        for u in np.linspace(-1., 1., 9):
            x = u*.025*wide
            z = .043 + h*(1-.82*u*u) - (.0025,.0005,.004)[variant]*u*u
            if h > .001:
                z += .002*exp(-((abs(u)-.27)/.22)**2)
            row.append((x, skin(x, z) + d*(1-u*u) - .002*u*u, z))
        lips.append(row)
    _patch(p, 'Ivory', lips, .92)

    for s in (-1, 1):
        _disc(p, 'Ivory', .074*s*wide, .211, .088, .012, .020, .93, 7, 2.12)
        _disc(p, 'Ivory', .011*s*wide, .320, .068, .004, .0018, .59, 5, .6)
        eye = []
        for h, d in [(-1.28, -.003), (-1., .002), (0., .005),
                     (.77, .004), (1., .006), (1.56, -.001)]:
            row = []
            for u in np.linspace(-1, 1, 9):
                x = (.032*wide + u*.020*wide)
                taper = 1 - .85*u*u
                z = .110 + (.0015,.0022,-.0003)[variant]*u + h*(.008,.0086,.0076)[variant]*taper
                row.append((s*x, skin(x, z) + d*(1-u*u) - .002*u*u, z))
            eye.append(row[::s])
        _patch(p, 'Ivory', eye, .97)
        ix = s*.032*wide + (.0007, -.0005, -.0007)[variant]
        iy = skin(ix, .110)+.004
        _disc(p, 'Ivory', ix, iy, .109, .0056, .002, .69, 7, .93)
        _disc(p, 'Ivory', ix, iy+.0018, .109, .0029, .0009, .37, 6)
        for form, r, col in [([(.010,.110),(.021,.104),(.032,.102),(.043,.104),(.053,.111)], .00145, .93),
                             ([(.009,.108),(.021,.115),(.033,.118),(.044,.117),(.054,.111)], .0019, .69),
                             ([(.008,.127),(.021,.133),(.035,.136),(.052,.132),(.064,.123)], .0031, .75)]:
            slope = (0.,.045,-.082)[variant]
            line = [(s*x*wide, skin(x*wide,z)+.002, z+slope*(x-.032)) for x,z in form]
            _cord(p, 'Ivory', line, [.0006, r, r, .8*r, .0006], col, 5)

    # Small wavy locks cut from the same stone. The second figure wears a veil.
    crown = []
    for rise, rx, ry in [(-.015,.072,.078), (.0,.086,.099), (.023,.091,.103),
                         (.042,.087,.098), (.065,.069,.079), (.078,.045,.052), (.086,.005,.013)]:
        row = []
        for t in np.linspace(-2.36, 2.36, 31):
            key = t*11. - 30*rise
            scallop = .0034*sin(key) + .0019*cos(2*key)
            low = max(0., (1.-rise/.086))
            z = (.170 if variant == 0 else .191) + rise - low*((.088 if variant == 0 else .098)*(1.-cos(t)) + .005*sin(t*8))
            row.append(((rx+scallop)*wide*sin(t), .225+(ry+scallop)*cos(t), z))
        crown.append(row)
    _patch(p, 'Ivory', crown, .83 if variant != 1 else .92)
    if variant == 2:
        beard = []
        for z, r, depth in [(-.070,.008,.068),(-.058,.030,.087),(-.026,.048,.098),
                            (.004,.062,.099),(.030,.069,.095),(.060,.076,.090)]:
            row = []
            for t in np.linspace(-pi/2, pi/2, 17):
                flute = .003*sin(16*t+28*z)
                y = .224 + (depth+flute)*cos(t)
                zz = z + .043*(1-cos(t)) - (.027 if z == .060 else 0)*exp(-(t/.43)**2)
                row.append(((r+flute)*sin(t),y,zz))
            beard.append(row)
        _patch(p, 'Ivory', beard, .79)
        for s in (-1, 1):
            _cord(p, 'Ivory', [(s*x,y,z) for x,y,z in [(.001,.320,.059),(.014,.320,.056),
                  (.026,.316,.050),(.035,.311,.039),(.040,.301,.021)]],
                  [.004,.009,.009,.008,.002], .81)
    elif variant == 1:
        hood = []
        for depth, spread in [(0.,.06),(.029,.043),(.076,.015),(.092,.006),(.099,.0),(.090,-.008)]:
            row = []
            for t in np.linspace(-2.58, 2.58, 23):
                w = .104 + spread + .006*cos(t*7)
                row.append((w*sin(t)*(1+max(0,abs(t)-1.64)), .213+depth*(1-.24*abs(t)),
                            .133+(.135+spread)*cos(t)-max(0,abs(t)-1.54)*.143))
            hood.append(row)
        _patch(p, 'Ivory', hood, .95, reverse=True)
    else:
        for t in np.linspace(-1.42, 1.42, 12):
            x = .083*sin(t)
            y = .225+.096*cos(t)
            z = .172-.088*(1.-cos(t))
            _cord(p, 'Ivory', [(x*.93,y-.004,z-.013),(x,y,z),(x+.005,y+.004,z+.015),
                  (x+.002,y+.001,z+.030),(x-.006,y-.006,z+.043)],
                  [.005,.011,.013,.013,.008], .81+.026*sin(6*t), sides=6)



def _robes(p, kind):
    lead = (-1, 1, 1)[kind]
    # A fluted tunic below the girdle. The moving knee takes a little slack
    # out of the cloth, and the foot beneath that knee steps out of the field.
    skirt = []
    for z, r, depth in [(.407,.225,.126),(.428,.230,.134),(.459,.222,.130),(.540,.223,.131),
                        (.767,.196,.143),(.881,.182,.133),(1.045,.176,.139),
                        (1.243,.151,.129),(1.348,.151,.119)]:
        row = []
        for t in np.linspace(-1.805, 1.805, 37):
            bulge = exp(-((t-.47*lead)/.48)**2)
            flute = 19*t + 2.1*z + 1.8*bulge*(z-.54) + kind
            fold = .009*sin(flute) + .006*sin(.51*flute)
            y = .145 + (depth+fold)*cos(t) + bulge*.034*exp(-((z-.806)/.27)**2)
            x = (r+fold)*sin(t) - lead*.031*(z-.947)
            row.append((x, y, z + (.035*bulge + .009*cos(6*t))*(1.27-z)))
        skirt.append(row)
    _patch(p, 'Ivory', skirt, .88)
    _cord(p, 'Ivory', skirt[1][::2], .007, .97, 5)

    for side in (-1,1):
        q = p.sub(side*.093, .195, .321, -side*(11 if side == lead else 21))
        length = .205 if side == lead else .171
        q.box('Ivory', 0., .042, .0, .098, length, .059, .021, .88)
        _cord(q, 'Ivory', [(0., .043+length*.505,.024), (0., .057+length*.37,.033),
              (0., .031,.062), (0.,.014,.106), (0.,.005,.150)],
              [.016,.045,.056,.052,.042], .96, 8, .90, axis=(1.,0.,0.))

    # The overfold is gathered over one hip. Its scalloped border and the
    # successive diagonal undercuts deliberately break the vertical flutes.
    cloth = []
    for z, r, d, hem in [(.884,.212,.178,1.),(.899,.215,.183,1.),(.925,.214,.179,1.),
                         (.953,.210,.179,.94),(.993,.205,.178,.88),(1.035,.198,.171,.85),
                         (1.105,.190,.175,.69),(1.224,.176,.168,.37),(1.306,.166,.149,.18),
                         (1.393,.159,.132,.0),(1.461,.167,.145,.0),
                         (1.563,.198,.161,.0),(1.664,.224,.146,.0),
                         (1.706,.221,.137,.0),(1.754,.174,.108,.0),
                         (1.793,.096,.079,.0),(1.810,.061,.066,.0)]:
        row = []
        for t in np.linspace(-1.801, 1.801, 26):
            u = sin(t)*lead
            wave = (.081*u + .202*u*u + .011*kind*cos(4*t))*hem
            flute = .010*cos(15*t+z*8.)+.005*sin(22*t-z*10.)
            row.append(((r+flute)*sin(t), .141+(d+flute)*cos(t), z+wave))
        cloth.append(row)
    _patch(p, 'Ivory', cloth, .96)
    for i in (1,4):
        _cord(p, 'Ivory', cloth[i], .008, .99, 5)
    neck = []
    for z,r,d in [(1.721,.096,.053),(1.788,.069,.054),(1.854,.055,.048),(1.928,.060,.052)]:
        neck.append([(r*sin(t),.202+d*cos(t),z) for t in np.linspace(-2.2,2.2,13)])
    _patch(p, 'Ivory', neck, .96)
    mantle = []
    for h,r,d in [(0., .226,.139),(.02,.225,.161),(.054,.216,.164),
                  (.075,.205,.146),(.10,.189,.154),(.138,.157,.147),
                  (.153,.142,.141),(.165,.119,.123),(.193,.088,.114),(.205,.068,.093)]:
        row=[]
        for t in np.linspace(-1.68,1.68,21):
            u = sin(t)
            pull = (.055*u*lead+.021*u*u)*(1.-h/.205)
            fold = .008*sin(12*t+32*h)
            z = 1.588+h+.061*u*u*(1.-h/.205)+pull
            row.append(((r+fold)*u,.167+(d+fold)*cos(t),z))
        mantle.append(row)
    _patch(p,'Ivory',mantle,.93)
    _cord(p,'Ivory',mantle[1],.009,.82,5)
    _cord(p,'Ivory',mantle[6],.007,.99,5)
    _disc(p,'Ivory',lead*.133,.290,1.696,.041,.028,.91,10)
    _disc(p,'DullGold',lead*.133,.318,1.696,.025,.006,.77,10)
    _disc(p,'Ivory',lead*.133,.324,1.696,.012,.006,.94,8)

    # Tunic bands, settled into the front of the girdle.
    for z in (1.353,1.386):
        line = [(.166*sin(t),.148+.153*cos(t),z+.025*sin(t)**2)
                for t in np.linspace(-1.55,1.55,15)]
        _cord(p, 'Ivory', line, .010, .84, 5)


def _hand(p, wrist, end, curl, side):
    a, b = np.array(wrist), np.array(end)
    span = b-a
    across = _unit(np.array([span[2],0.,-span[0]]))*side
    _cord(p, 'Ivory', [a-.035*_unit(span),a,a+.5*span,b,b+.008*_unit(span)],
          [.028,.031,.041,.040,.021], .965, 8, .70, caps=True)
    # Four separate ridges follow the grip with lightly varied lengths.
    for i in range(4):
        root = b + (.026-.0175*i)*across
        reach = _unit(span)*(.061-.010*abs(i-1.35))
        _cord(p, 'Ivory', [root-.021*_unit(span), root+[0,.010,0],
              root+reach*.55+[0,.014,0],root+reach*.93+[0,-curl*.86,0],
              root+reach+[0,-curl,0]], [.008,.0105,.0095,.008,.004], .93+.012*i, 5, caps=True)
    _cord(p, 'Ivory', [a+span*.22+.019*across,a+span*.62+.042*across,
          b+.043*across+[0,.011,0],b+.020*across+.47*span+[0,.019,0]],
          [.010,.016,.014,.005], .985, 6, caps=True)


def _gesture(p, kind):
    # Keeper of the staff, keeper of the lamp, keeper of a sealed roll.
    for s in (-1, 1):
        if kind == 0 and s == -1:
            wrist, palm, curl = (-.270,.316,1.501),(-.314,.361,1.560),.042
        elif kind == 0:
            wrist, palm, curl = (.129,.335,1.480),(.066,.342,1.529),.025
        elif kind == 1:
            wrist, palm, curl = (s*.134,.352,1.264),(s*.066,.379,1.257),.027
        else:
            wrist, palm, curl = (s*.175,.332,1.355+s*.039),(s*.101,.365,1.399+s*.039),.035
        a = np.array((s*.222,.221,1.349 if kind == 1 else 1.378))
        b = np.array(wrist)
        _cord(p, 'Ivory', [(s*.121,.158,1.700),(s*.168,.155,1.673),(s*.193,.180,1.625),
              (s*.214,.189,1.548), (s*.222,.201,1.474),a, a+[0.,.006,-.027]],
              [.072,.083,.083,.073,.082,.068,.032],.92,14,1.08,folds=5,caps=True)
        # Form the bent elbow separately so none of the radial folds invert.
        # End the sleeve in a close cuff just behind the exposed wrist.
        sleeve = [a-(b-a)*.08, a, a+(b-a)*.24, a+(b-a)*.53,
                  a+(b-a)*.75, a+(b-a)*.90, b]
        _cord(p, 'Ivory', sleeve,[.039,.073,.078,.063,.065,.049,.042],.97,12,folds=4)
        _cord(p, 'Ivory', [sleeve[-3],sleeve[-2],b,b+.042*(b-a)],
              [.069,.061,.056,.044],.83,10,caps=True)
        _hand(p, wrist, palm, curl, -s)

    if kind == 0:
        p.rod('Ivory',(-.327,.336,.314),(-.327,.336,1.949),.022,.92,9)
        for z,r in [(.344,.036),(1.822,.031),(1.866,.039)]:
            p.drum('Ivory',-.327,.336,z,r,.035,8,.92)
        _disc(p,'Ivory',-.327,.325,1.972,.065,.029,.97,12,1.21)
        _disc(p,'Ivory',-.327,.354,1.972,.039,.009,.84,9,1.20)
        _disc(p,'Ivory',-.327,.363,1.972,.014,.006,.94,7)
    elif kind == 1:
        p.lathe('Ivory',0,.357,1.253,[(.000,.052),(.019,.052),(.030,.034),
                (.054,.089),(.073,.099),(.084,.091),(.087,.062),(.103,.050)],14,.90)
        p.drum('Ivory',0,.357,1.356,.035,.002,10,.53)
        _halo(p,'Ivory',-.097,.356,1.333,.031,.009,.89,12)
        _cord(p,'Ivory',[(.055,.353,1.315),(.092,.353,1.322),(.120,.353,1.331),
              (.139,.353,1.344),(.147,.353,1.363)], [.038,.030,.022,.017,.016], .94, 8, caps=True)
        p.drum('Ivory',.147,.353,1.363,.011,.002,9,.52)
    else:
        p.rod('Ivory',(-.184,.345,1.342),(.184,.345,1.483),.045,.97,11)
        for i in (-1, 1):
            p.rod('Ivory',(i*.173,.345,1.412+i*.066),(i*.192,.345,1.412+i*.074),.051,.84,10)
        _disc(p,'Ivory',0,.380,1.408,.036,.021,.78,10)
        _disc(p,'Ivory',0,.397,1.408,.023,.009,.94,10)



def _trestle(p):
    # Yoked ends and through-tenons in a heavy oak frame.
    p.box('PalaceOak',0.,0.,.168,1.922,.174,.182,.014,.83,chip=.64,grain=1)
    for s in (-1,1):
        t=p.sub(.787*s)
        t.box('PalaceOak',0.,0.,0.,.246,1.162,.127,.023,(184,197,215),chip=.65,grain=2)
        t.box('PalaceOak',0.,0.,.091,.163,.436,.400,.016,.72,chip=.58,grain=3)
        t.box('PalaceOak',0.,0.,.465,.242,1.072,.146,.015,(207,219,232),chip=.42,grain=2)
        t.box('DullIron',.130*s,0.,.139,.035,.072,.256,.006,.92)
        for side in (-1,1):
            m=t.sub(a=0. if side==1 else 180.)
            m.beam('PalaceOak',(0.,.411,.077),(0.,.213,.507),.169,.175,(190,211,226))
            m.box('Iron',0.,.491,.006,.253,.067,.128,.006,.83)
            m.box('Iron',0.,.413,.452,.249,.063,.163,.007,.83)
            m.box('DullIron',0.,.538,.485,.134,.015,.107,c=.95)
            _disc(m,'Bronze',0.,.542,.537,.028,.014,.75,7)
            m.rod('DullIron',(-.105,.358,.192),(.105,.358,.192),.022,.91,6)
            m.rod('PalaceSilver',(-.133,.412,.526),(.133,.412,.526),.016,.78,6)


def _handle(p):
    # Discs and a saddle overlap the forged drop ring at the pivot.
    p.profile('DullIron',[(-.088,.955),(-.052,.904),(.0,.875),(.052,.904),
                          (.088,.955),(.054,1.013),(.0,1.047),(-.054,1.013)],.006,.022,.93)
    _disc(p,'PalaceSilver',0.,.015,.964,.064,.019,.79,10)
    _disc(p,'Iron',0.,.032,.964,.046,.015,.92,10)
    _disc(p,'UmberBronze',0.,.046,.964,.024,.013,.96,8)
    _halo(p,'Iron',0.,.058,.850,.084,.014,1.,16,1.116)
    p.box('PalaceSilver',0.,.047,.910,.047,.062,.052,.009,.84)


def _bier(p, q):
    q.box('Collision',0.,0.,.564,2.328,.952,.810)
    for s in (-1,1):
        q.box('Collision',s*.787,0.,0.,.259,1.149,.568)
    _trestle(p)
    # Pitched lid with a narrow flattened ridge. Cross-section runs along Y.
    lid=[(-.414,1.175),(.414,1.175),(.427,1.191),(.427,1.219),(.394,1.231),
         (.089,1.367),(.055,1.386),(-.055,1.386),(-.089,1.367),(-.394,1.231),
         (-.427,1.219),(-.427,1.191)]
    cross=p.sub(a=90.)
    cross.profile('Iron',lid,0.,2.272,(189,212,245))
    p.box('DullIron',0.,0.,.611,2.249,.824,.565,.036,(192,213,232),chip=.50)
    for z,w,d,h,b,m,tone in [(.604,2.288,.872,.062,.012,'Iron',.99),
                             (.661,2.263,.841,.016,.004,'PalaceSilver',.86),
                             (1.093,2.264,.844,.021,.005,'PalaceSilver',.79),
                             (1.111,2.291,.866,.049,.012,'Iron',.95),
                             (1.157,2.300,.878,.029,.006,'DullIron',.90),
                             (1.376,2.284,.091,.021,.005,'DullIron',.97)]:
        p.box(m,0.,0.,z,w,d,h,b,tone,chip=.46)
    for s in (-1,1):
        flank=p.sub(a=0. if s==1 else 180.)
        for x in (-.780,.780):
            _handle(flank.sub(x,.410))
        for x in (-1.075,-.983,-.781,-.579,-.476,.476,.579,.781,.983,1.075):
            for z in (.635,1.134):
                _disc(flank,'PalaceSilver',x,.430,z,.013,.010,.82,6)
        for x in (-1.056,-.566,.566,1.056):
            flank.box('Iron',x,.414,.668,.065,.027,.439,.006,.97)
            for z in (.716,1.054):
                _disc(flank,'UmberBronze',x,.426,z,.016,.010,.94,6)
        end=p.sub(1.123*s,0.,0.,-90.*s)
        _handle(end)
        for t in (-1,1):
            end.box('Iron',t*.329,.003,.661,.065,.028,.443,.006,.95)
            for z in (.722,1.042):
                _disc(end,'UmberBronze',t*.329,.015,z,.016,.010,.94,6)
            end.beam('PalaceSilver',(.021*t,.022,1.370),(.389*t,.022,1.213),.022,.021,.85)
        for x in (-.352,-.193,.0,.193,.352):
            _disc(end,'PalaceSilver',x,.018,.638,.014,.010,.85,6)
            _disc(end,'PalaceSilver',x,.018,1.138,.014,.010,.85,6)
        _disc(end,'UmberBronze',0.,.013,1.264,.062,.017,.86,12)
        _disc(end,'PalaceSilver',0.,.029,1.264,.033,.012,.82,9)
        for u in (.566,1.056):
            for j,k in zip(lid[3:8],lid[4:9]):
                p.beam('PalaceSilver',(u*s,j[0],j[1]),(u*s,k[0],k[1]),.047,.024,.83)
            for side in (-1,1):
                p.drum('Bronze',u*s,.051*side,1.385,.014,.017,7,.8)
    _pall(p)


def _pall(p):
    # The warp runs from the shorter rear fall over the ridge and down the
    # front. The nap lies nearly flat on the lid, opening into folds below the
    # lip. Keep the weave at the same scale along the curved path.
    ridge=[(.000,1.411),(.049,1.411),(.069,1.403),(.096,1.388),
           (.168,1.353),(.246,1.317),(.328,1.280),(.400,1.249),
           (.429,1.237),(.451,1.210),(.461,1.184),(.462,1.125)]
    row=[]
    for side in (-1,1):
        end=.810 if side==-1 else .603
        panel=[(side*y,z,0.) for y,z in ridge]
        for t in (.18,.39,.61,.81,.92,.952,.980,1.):
            panel.append((side*(.462+.024*t),1.125+t*(end-1.125),t))
        row.extend(panel[::-1] if side==-1 else panel[1:])
    path=np.array(row)
    dist=np.r_[0.,np.linalg.norm(np.diff(path[:,:2],axis=0),axis=1).cumsum()]
    across=np.r_[0,.011,.030,.044,np.linspace(.061,.939,31),.956,.970,.989,1.]
    grid=[]
    tint=[]
    for v,(y,z,fall) in zip(dist,path):
        line=[]
        color=[]
        edge=min(1.,(abs(y)/.466)**9)
        for u in across:
            curl = 2*pi*(4.24*u + .16*v)
            fold = sin(curl)+.38*sin(2.*curl+.3)+.27*sin(6.28*u+.8)
            dx = .024*fall*sin(curl*.41) + .009*sin(v*6.)
            x = -.049+.84*(u-.5)+.032*(v-1.)+dx
            out = (.003+.006*edge+.013*fall)*fold
            yy = y + np.sign(y)*edge*out
            zz = z + (1.-edge)*out
            zz += fall*(.129*(u-.58)**2-.067*u + .038*sin(7.*u+v) + .017*sin(17.*u+v))
            zz += fall**24 * (.008*sin(58*u) + .007*cos(110*u))
            line.append((x,yy,zz))
            grain = .91 + .048*cos(25*u+4*v) + .041*sin(16*u-v)
            grain *= 1.-.21*fall**6 - .095*edge*max(0.,sin(21*u+v*4))
            color.append((154*grain,207*grain,193*grain,255))
        grid.append(line)
        tint.append(color)
    grid=np.asarray(grid)
    uv=np.stack(np.meshgrid((across-.5)*.84/.527+.5,(dist-dist[-1]+.348)/.527+.5),axis=-1)
    _patch(p,'Samite1',grid,np.asarray(tint),uv,reverse=True)
    # Raised selvages. The nested bands share the underlying cut grid, so
    # silhouettes agree even on the compound curve where the textile drops.
    dv,du=np.gradient(grid,axis=(0,1))
    outer=grid+.0027*_unit(np.cross(du,dv))
    for flip, strip in ((True,outer),(False,outer[:,::-1])):
        _patch(p,'RedCord',strip[:,:2],.73,reverse=flip)
        _patch(p,'DullGold',strip[:,1:3],.75,reverse=flip)
        _patch(p,'RedCord',strip[:,2:4],.80,reverse=flip)
    for i,hem in enumerate((outer[:4],outer[-4:])):
        _patch(p,'DullGold',hem[1:3,3:-3],.83,reverse=True)
        for j,(x,y,z) in enumerate(hem[-1 if i else 0,2:-2:2]):
            drop=.052+.018*sin(2.7*j+i)+.015*cos(4.*j)
            dx=.006*sin(j*5.)
            _cord(p,'DullGold' if j%3 else 'RedCord',
                  [(x,y,z+.006),(x+dx,y,z-.011),(x-.003,y+.002,z-drop)],
                  [.003,.006,.002],.90,4)


def _niche(p, q, variant):
    q.box('Collision', 0., .254, .0, 1.512, .508, 2.48)
    p.box('Verde', 0., .072, .092, 1.438, .144, 1.754, .018, .61)
    p.profile('Verde', [(.661*cos(t), 1.819+.662*sin(t)) for t in np.linspace(0, pi, 23)],
              .072, .143, .61)
    # Three courses, inset at the waist, carry a small round-headed aedicula.
    for z,w,d,h,b,tint in [(0.,1.572,.539,.091,.014,.76),
                           (.084,1.458,.471,.179,.014,.80),
                           (.251,1.562,.548,.075,.011,.92)]:
        p.box('Limestone', 0., d*.5, z, w, d, h, b, tint, chip=.62)
    spring = 1.816
    for s in (-1,1):
        x = .633*s
        p.box('Limestone', x, .193, .320, .198,.386,1.497,.011,.82,chip=.61)
        p.box('MarbleCut', x, .408, .341, .159,.159,.115,.009,.86,chip=.5)
        p.lathe('MarbleCut', x, .407, .448, [(0.,.078),(.034,.083),(.048,.064),
                (.065,.073),(.081,.062),(1.176,.056),(1.201,.073),(1.215,.064),
                (1.26,.084)], 11, .9)
        p.box('Limestone',x,.267,1.698,.253,.534,.118,.015,.97,chip=.5)
        p.box('UmberBronze',x,.508,1.745,.240,.053,.016,c=.80)
    p.arch('Limestone',0.,.193,spring,.504,.386,.210,.75,22)
    p.voussoirs('MarbleCut',0.,.396,spring,.506,.153,.175,11, c=.88,gap=.005)
    p.arch('UmberBronze',0.,.467,spring,.525,.036,.021,.80,23)
    p.arch('Limestone',0.,.473,spring,.658,.040,.029,.97,24)
    # Flutes in the conch fall into the dark stone behind the heads.
    fan = []
    for r,y in [(.389,.133),(.411,.172),(.447,.249),(.489,.335),(.518,.388)]:
        row = []
        for a in np.linspace(0,pi,45):
            t = r + .013*cos(a*22)
            row.append((t*cos(a), y+.019*cos(a*22), spring+t*sin(a)))
        fan.append(row)
    _patch(p, 'Limestone', fan, .78, reverse=True)
    _disc(p,'UmberBronze',0.,.144,1.969,.228,.024,.96,26)
    _halo(p,'DullGold',0.,.159,1.969,.206,.008,.91,24)
    for a in np.linspace(-.38,pi+.38,17):
        def ray(r, da=0., y=.1668):
            return (r*cos(a+da), y, 1.969+r*sin(a+da))
        rim=[ray(.136),ray(.171,-.052),ray(.191),ray(.171,.052)]
        for j in range(4):
            p.face('DullGold',[ray(.169,y=.172),rim[(j+1)%4],rim[j]],.83)
    _robes(p,variant)
    _gesture(p,variant)
    turn = (-8.,7.,2.)[variant]
    _portrait(p.sub(0.,.225,1.843,a=turn).sub(y=-.225),variant)


def dress(p, q):
    """Append art and simple solid collision. Both frames start at floor level."""
    # The west gate has a projecting foot at Y 345.560. Keep the plinth clear.
    for kind,(x,y,a) in enumerate(((-65.95,343.,0.),(-63.61,343.,0.),(-68.,344.74,-90.))):
        _niche(p.sub(x,y,0.,a), q.sub(x,y,0.,a), kind)
    _bier(p.sub(-64.78,344.84), q.sub(-64.78,344.84))
