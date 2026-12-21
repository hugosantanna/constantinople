"""Small masonry houses and open workshops stepping up the harbour road.

Street coordinates are set in quay_plan. Build around a real sill, with the
entrance facing local +Y. The stone base takes up the crossfall, so each
storey and its work surfaces stay level. No church mesh is instanced.
"""
from math import ceil, dist
import stonework as sw
from monastery_fronts import window, Bay, RIMS, slope
from monastery_front_work import WOOD, curtain, hanging, herb
from quay_plan import COURT

# Lower coat, upper coat, corner/footing stone, clay and timber paint.
FACES=(
    ('ShellWash','WardManganaPlaster','Rubble','MarlPans',(109,159,162)),
    ('WardManganaPlaster','AshWash','PaleBrick','UmberPans',(157,176,167)),
    ('EarthGreen','ShellWash','Blocks','RosePans',(166,187,160)),
    ('PaleBrick','ShellWash','Rubble','WeatheredPans',(116,159,189)),
    ('AshWash','WardManganaPlaster','Rubble','RosePans',(112,166,194)),
    ('ShellWash','EarthGreen','Battered','UmberPans',(177,147,103)),
)
LEVEL=3.32
DOORWAY=1.345
REVEAL=.34


def add_swing(p,k):
    # The same pin contract as a domestic door in the next street. Share the
    # six leaves and the gameplay obstruction test, not the building shell.
    from monastery_fronts import FRONTS
    key='FH_Abbey'+FRONTS[k].name+'Door'
    assert key in sw.mesh_records,key
    p.instance(key,-.62,.076,0.,static=False,style='StreetLatch')


def balcony(p,q,b,w,finish,gallery=False,landing=False):
    """Timber curb, through joists, pegged rails, braces and open shadow."""
    paint=FACES[finish][-1]
    depth=1.64 if landing else 1.107 if gallery else .847
    run=w-.19
    n=max(3,ceil(run/1.254))
    b.slab('Collision',0,depth*.5,0.,run,depth,.164)
    for j in range(6):
        p.box('Cedar',0,depth*(j+.5)/6.,-.096,run,depth/6.-.004,.096,.007,
              c=.69+.109*p.rng.random(),grain=1)
    for j in range(n+1):
        x=(run-.144)*(j/n-.5)
        p.box(WOOD,x,depth*.5,-.236,.137,depth+.187,.151,.012,.81,grain=2)
        p.beam('Cedar',(x,.09,-.989),(x,depth*.863,-.211),.108,.12,.82)
        p.box(WOOD,x,.047,-1.084,.157,.106,.612,.006,.69,grain=3)
        if landing and j==n:continue
        p.box(WOOD,x,depth-.056,0.,.104,.112,1.011,.006,c=paint,grain=3)
        q.drum('Cedar',x,depth-.056,1.013,.077,.082,8,.77,b=.014)
        q.rod('Iron',(x,depth+.002,.82),(x,depth+.019,.82),.018,n=6)
    def rail(f,g,z,l):
        for h in (.111,.851):
            f.box(WOOD,0,0,h,l,.065,.089,.009,.71,grain=1)
        f.box('Cedar',0,0,.939,l+.043,.109,.064,.009,.82,grain=1)
        for i in range(1,max(2,round(l/.147))):
            x=l*(i/round(l/.147)-.5)
            if i%3:
                g.box(WOOD,x,0.,.195,.036,.049,.669,.004,c=paint,grain=3)
            else:
                g.lathe(WOOD,x,0,.194,[(0,.033),(.19,.027),(.29,.043),(.324,.054),
                         (.369,.039),(.41,.022),(.65,.03)],n=7,c=.91)
        z.box('Collision',0,0,-.012,l,.105,1.026)
    y=depth-.064
    rail(p.sub(y=y),q.sub(y=y),b.sub(y=y),run)
    for s in (-1,1):
        if landing and s==1:continue
        def at(f):
            return f.sub(s*(run*.5-.049),y*.5,0.,90.)
        rail(at(p),at(q),at(b),y)
    if not landing:
        # A household's use of its balcony is visible from the street.
        h=q.sub(-run*.169,depth+.017,1.016)
        if finish in (1,3,4):
            hanging(h,1.123,1.21,'Indigo','Saffron',.27,overfold=.12)
        else:
            for j in range(2):
                herb(h.sub(.503*j,-.232,-.995,63.*j,k=.67))


def finishes(lot):
    lower,upper,foot,roof,paint=FACES[lot.finish]
    if lot.key=='Scales':
        upper='ShellWash'
    if lot.key=='Fleece':
        upper='PaleBrick'
    return lower,upper,foot,roof,paint


def eaves(lot):
    return LEVEL*lot.levels+(.148,.045,.27,.17,.26,.36)[lot.finish]


def rise_of(lot):
    return (lot.width if lot.shape=='end' else lot.depth)*(.201+.011*lot.finish)


def ridge(lot):
    return lot.z+eaves(lot)+rise_of(lot)


def roof(p,q,b,lot,h):
    """Tiled planes share gutter spacing with the existing domestic roofs."""
    k=lot.finish
    tile=FACES[k][3]
    rim=RIMS[tile]
    width,depth=lot.width,lot.depth
    w=width*.5-.035
    front=.49 if lot.shape=='ridge' or lot.shape=='end' else 1.08
    back=-depth-.345
    mid=(back+front)*.5
    # Change the roof direction at small workshops and corners. The
    # lateral overhang ends at the party wall, clear of the next gable.
    a,b0,c,d=(-w,back,h),(w,back,h),(w,front,h),(-w,front,h)
    gable=lot.shape=='end'
    hip=lot.shape in ('gallery','bay')
    rise=rise_of(lot)
    z=h+rise
    if gable:
        l,r=(0.,back,z),(0.,front,z)
        planes=[(b0,c,r,l),(d,a,l,r)]
        for y in (-depth+.116,-.116):
            p.profile(FACES[k][1],[(-w,h-.152),(w,h-.152),(w,h),(0.,z),(-w,h)],y,.221,.899)
        for i in range(-2,3):
            x=i*.171
            height=rise*.49-.064*abs(i)
            q.box('Char',x,.007,h+.18,.13,.016,height,c=.63)
            for j in range(3):
                q.box(WOOD,x,.027,h+.18+height*(j+.5)/3.,.144,.04,.046,c=.69)
        for sign in (-1,1):
            p.beam(WOOD,(sign*w,front-.05,h-.06),(0.,front-.05,z-.05),.096,.133,.825)
    else:
        end=w*(.51 if hip else 1.)
        l,r=(-end,mid,z),(end,mid,z)
        planes=[(a,b0,r,l),(c,d,l,r)]
        if hip:
            planes.extend([(b0,c,r),(d,a,l)])
            for v,t in ((a,l),(b0,r),(c,r),(d,l)):
                p.rod('RoofClay',v,t,.087,c=rim,n=9)
        else:
            for s in (-1,1):
                p.sub(s*(w-.11),mid,0.,90.).profile(FACES[k][1],[
                    (back-mid,h-.14),(front-mid,h-.14),(front-mid,h),
                    (0.,z),(back-mid,h)],0.,.219,.78)
                # A shadow along the verge, an attic vent with dark backing,
                # and the pair of short braces under the tie beam.
                face=p.sub(s*(w+.007),mid,h,-90.*s)
                limb=(front-back)*.5
                face.box(WOOD,0.,0.,-.097,2*limb+.10,.142,.182,.01,c=.797,grain=1)
                for j in (-1.,1.):
                    face.beam('Cedar',(j*(limb+.024),0.,-.028),
                              (0.,0.,rise-.033),.117,.145,c=.77)
                    face.beam(WOOD,(j*limb*.65,0.,.038),(j*.283,.01,rise*.811),.072,.072,c=.68)
                face.box('Char',0.,.02,rise*.208,.583,.054,rise*.474,c=.492)
                for j in range(4):
                    face.box(WOOD,0.,.073,rise*(.208+.141*j),.661,.089,.053,c=.781,grain=1)
    for pts in planes:
        slope(p,q,b,tile,pts)
    p.slab('Panel',0,mid,h-.073,2*w,front-back,.10,c=.55)
    p.rod('RoofClay',l,r,.101,c=rim,n=10)
    n=ceil(dist(l,r)/.422)
    for i in range(1,n):
        def at(t):
            return tuple(x+(y-x)*t/n for x,y in zip(l,r))
        q.rod('RoofClay',at(i-.08),at(i+.09),.12,c=rim,n=9,end=.92)
    if lot.key in ('Hearth','Pans','Drying','Tally'):
        x=.492*w
        u=mid+.253
        hearth=p.sub(x,u,h-.3)
        t=rise+.66
        hearth.box('OldBrick',0.,0.,.09,.62,.596,t,.018,c=.83)
        hearth.box('Blocks',0.,0.,t+.044,.741,.687,.156,.009,c=.801)
        hearth.box('Char',0.,0.,t+.202,.454,.393,.014,c=.43)
        for sign in (-1,1):
            hearth.box('OldBrick',.247*sign,0,t+.184,.097,.475,.171,c=.78)
        hearth.slab('RoofClay',0.,0.,t+.443,.68,.68,.104,.012,c=rim)


def sash(p,q,b,k,x,sill,w,h,key,number=0):
    kind='screen' if key=='moving' else key
    s=p.sub(x,0.,sill)
    detail=q.sub(x,0.,sill)
    if key=='moving':
        # Closed shutters meet on a single seam. The remaining bars and the
        # hanging cloth are behind the pair, leaving the outward sweep clear.
        s.box('Char',0,-.214,.002,w,.053,h,c=(65,77,83))
        curtain(detail,w,h,k)
        for side,hand in ((-1,'L'),(1,'R')):
            s.box(WOOD,side*(w*.5+.032),-.062,-.017,.083,.194,h+.04,.008,c=.793,grain=3)
            s.instance('FH_QuayLeaf'+hand,side*w*.5,.103,0.,0.,k=1.,limit=116.,
                       static=False,style='HillShutter'+hand)
        for z in (-.112,h):
            s.box('Blocks',0,0,z,w+.305,.384,.112,.015,c=.836)
    else:
        window(s,detail,Bay(x,sill,w,h,kind),k,number,True,kind!='bars')
    # Use a back definition for first-person views from walkable galleries.
    s.box('Char',0,-.322,-.022,w+.04,.069,h+.04,c=(43,41,39))
    b.box('Collision',x,-.183,sill,w,.286,h+.15)


def frontage(p,q,b,lot,i,base,top):
    k=lot.finish
    wall,upper,foot,_,paint=finishes(lot)
    w=lot.width
    h=top-base
    tint=(.828 if i==0 else .962)
    mid=upper if i else wall
    # Local frames face the viewer. Each opening has real jambs and returns.
    def span(x1,x2,z1,z2,m=mid):
        if x2-x1<.003 or z2-z1<.003:return
        x=(x1+x2)*.5
        p.box(m,x,-REVEAL*.5,z1,x2-x1,REVEAL,z2-z1,c=tint)
        b.box('Collision',x,-REVEAL*.5,z1,x2-x1,REVEAL,z2-z1)
    def opening(x0,x1,z,hh,kind,sequence=0):
        span(x0,x1,base,z)
        if kind=='arch':
            p.spandrel(mid,(x0+x1)*.5,-.169,z+hh,(x1-x0)*.5,.341,top,n=18,c=tint,rise=(x1-x0)*.41)
            b.box('Collision',(x0+x1)*.5,-.17,z+hh,x1-x0,.34,top-z-hh)
        else:
            span(x0,x1,z+hh,top)
        sash(p,q,b,k,(x0+x1)*.5,z,x1-x0,hh,kind,sequence)

    if i:
        bays=max(2,int((w+.13)//1.92))
        if lot.shape=='bay':bays=max(2,bays)
        for j in range(bays):
            x=w*((j+.5)/bays-.5)
            start,end=x-w/(2*bays),x+w/(2*bays)
            kind=('casement','moving','arch','screen','casement','slit')[(j+k+2*i+int(lot.u))%6]
            if lot.shape=='bay':kind=('screen','moving','casement')[j%3]
            ww=1.22 if kind=='moving' else min(1.04,w/bays*.507)
            ht=.972 if kind=='moving' else 1.081 if kind!='arch' else .906
            sill=base+(.895 if lot.shape=='gallery' else .981)
            span(start,x-.5*ww,base,top)
            opening(x-.5*ww,x+.5*ww,sill,ht,kind,j)
            # Small amber pools in occupied upper rooms. The house
            # lighting channel goes dark after the evening interval.
            if (lot.key,i,j) in (('Fleece',1,0),('Scales',2,1),('Loom',1,2),
                                 ('Lantern',1,1),('Canvas',1,1),('Lodging',1,0)):
                sw.lamp(p.pt(x+.103,-.111,sill+.313),'HouseLamp',17,192,2100)
            span(x+.5*ww,end,base,top)
        if lot.shape=='gallery' and i==1:
            balcony(p.sub(z=base),q.sub(z=base),b.sub(z=base),w,k,True)
        elif lot.shape=='bay' and i==1:
            for j in range(1,5):
                x=w*(j/5.-.5)
                p.beam('Cedar',(x,.067,base-.724),(x,.537,base-.101),.16,.104,.812)
                p.box(WOOD,x,.163,base-.169,.184,.826,.189,.013,c=.775,grain=2)
        if k in (1,2,3):
            for s in (-1.,1.):
                p.box(WOOD,s*(w*.5-.109),.017,base+.061,.153,.123,h-.116,.009,c=.694,grain=3)
        return

    if lot.opening=='passage':
        half=1.289
        from monastery_craft import arch_bay
        for s in (-1,1):
            x=(half+w*.5)*.5*s
            span(x-.5*(w*.5-half),x+.5*(w*.5-half),-.44,top,foot)
            p.box('Limestone',x,.044,2.117,w*.5-half+.154,.55,.164,.012,c=.783)
        arch_bay(p.sub(y=-.196),b.sub(y=-.196),half*2,.392,2.26,top,rise=.758,
                 m='PaleBrick',rim=.193,trim='Blocks')
        return

    # A staffed counter is an actual recess. The shopkeeper works behind
    # the bench under the same roof, away from the passing crowd.
    if lot.opening in ('counter','court'):
        half=min(1.83,w*.5-.835)
        for s in (-1,1):
            x=s*(w*.5+half)*.5
            span(x-(w*.5-half)*.5,x+(w*.5-half)*.5,base,top)
            p.box(WOOD,s*half,-.052,-.13,.17,.31,2.726,.008,c=.811,grain=3)
            p.box('Blocks',s*half,-.052,-.411,.262,.411,.711,.012,c=.724)
        span(-half,half,2.54,top)
        if lot.work!='cooper':
            span(-half,half,-.392,.785,foot)
        else:
            span(-half,half,-.392,-.106,foot)
        p.box('Cedar',0.,-.057,2.49,2*half+.49,.417,.175,.015,c=.797,grain=1)
        return

    if lot.opening in ('home','room'):
        half=DOORWAY*.5
        for j,s in enumerate((-1.,1.)):
            x=s*(w*.5+half)*.5
            span0,span1=sorted((s*half,s*w*.5))
            if w<4.86:
                span(span0,span1,base,top)
            else:
                span(span0,x-.49,base,top)
                opening(x-.49,x+.49,1.108,1.057,'bars',j)
                span(x+.49,span1,base,top)
            p.box('Blocks',s*(half+.097),-.051,-.326,.198,.5,2.64,.01,.961)
            q.box(WOOD,s*(half-.019),.018,.005,.050,.079,2.24,c=paint,grain=3)
        span(-half,half,2.283,top)
        p.box('Blocks',0.,-.042,2.276,2.087,.522,.253,.012,c=.931)
        p.box('Cedar',0.,.127,2.291,1.591,.151,.187,.012,c=paint,grain=1)
        p.slab('Blocks',0.,-.122,.006,1.522,.53,.217,.01,c=.93)
        add_swing(p,k)
        return

    # Ground floor storage, no door to nowhere on the street.
    for j,x in enumerate((-w*.244,w*.244)):
        start,end=w*(j-1)*.5,w*j*.5
        span(start,x-.61,base,top)
        opening(x-.61,x+.61,1.05,.972,'moving',j)
        span(x+.61,end,base,top)

def return_wall(p,q,b,x,y,turn,length,h,coat,plinth,trim,levels,obstruction):
    f=p.sub(x,y,0.,turn)
    r=q.sub(x,y,0.,turn)
    s=b.sub(x,y,0.,turn)
    f.box(plinth,0.,-.149,-3.34,length,.297,3.80,c=.764)
    f.box(coat,0.,-.147,.46,length,.295,h-.46,c=.891)
    s.box('Collision',0.,-.147,-2.65,length,.295,h+2.65)
    for i in range(1,levels):
        f.box(WOOD,0,-.045,i*LEVEL-.111,length,.131,.144,c=.791,grain=1)
    # Keep an attached party wall blind up to the smaller house's ridge.
    # Above it the higher house can get light from the side.
    if obstruction>=h:return
    if levels>1:
        base=max(.46,obstruction+.077)
        if h-base>.75:
            for sign in (-1.,1.):
                x=(length*.5-.061)*sign
                f.box(WOOD,x,.039,base,.118,.104,h-base,.008,c=.813,grain=3)
                f.beam(WOOD,(x,.037,h-.703),(x-sign*.657,.037,h-.088),.102,.104,.76)
            f.box(WOOD,0.,.027,h-.133,length,.17,.144,.009,c=.707,grain=1)
    for sign in (-1,1):
        xx=sign*length*.269
        for j in range(levels):
            height=j*LEVEL+(1.439 if j==0 else .97)
            if height-.22<obstruction:continue
            ww,hh=(.687,.606) if not j else (.947,1.137)
            f.box('Char',xx,.017,height,ww,.072,hh,c=(52,47,42))
            r.box('Limestone' if not j else WOOD,xx,.064,height-.14,ww+.264,.323,.141,.011,c=.766)
            for a in (-1,1):
                f.box(WOOD,xx+a*ww*.52,.06,height,.086,.14,hh,.009,c=trim,grain=3)
            for n in range(5):
                u=xx+ww*(n-2)*.171
                r.rod('Iron' if not j else 'Cedar',(u,.089,height),(u,.089,height+hh),.016 if not j else .027,c=.679,n=6)
            f.box(WOOD,xx,.081,height+hh,ww+.282,.232,.125,.007,c=.748,grain=1)
            if j:
                g=r.sub(xx+ww*.483,.148,height,-23.)
                g.box(WOOD,.215,0.,0.,.421,.101,hh,.008,c=trim,grain=3)
                for hz in (.115,hh-.174):
                    g.box('Iron',.213,.047,hz,.432,.022,.036,c=.721)


def build(p,q,b,lot,roofs,*,dress_room=None):
    k=lot.finish
    low,upper,foot,tile,paint=finishes(lot)
    p,q,b=(lot.frame(f.mesh) for f in (p,q,b))
    w,d=lot.width,lot.depth
    special=lot.opening=='passage'
    store=lot.opening in ('room','home')
    h=eaves(lot)
    # Brick piers and stone cellar. Keep the opening above a solid sill
    # independent of this subgrade foundation. No invisible rear exits.
    if special:
        # Tilt only the stone floor between the uphill street and the court.
        entry=lot.z-.031
        delta=COURT-entry
        r=p.sub(z=-.031)
        s=b.sub(z=-.031)
        for piece,mat in ((r,'Flags'),(s,'Collision')):
            piece.sub(a=-90.).profile(mat,[(0,-2.86),(d,-2.86),(d,delta),(0.,0.)],0.,w)
        for sign in (-1.,1.):
            for f,m in ((p,foot),(b,'Collision')):
                f.box(m,sign*(w*.25+.672),-d*.5,-.23,(w-2.688)*.5,d-.15,LEVEL+.24,c=.734)
        for i in range(5):
            q.box(WOOD,0.,(-.13-.189*i)*d,LEVEL-.423,w-.12,.177,.189,.011,c=.73,grain=1)
        p.box('Panel',0.,-d*.5,LEVEL-.255,w,d,.115,c=.73)
    else:
        p.slab(foot,0.,-.5*d,-.131,w,d,3.54,c=.799)
        p.slab('Flags',0.,-.5*d,0.,w,d,.138,c=.716)
        b.slab('Collision',0.,-.5*d,0.,w,d,3.56)
        if not store and lot.work!='cooper':
            # A raised plinth hides the sloping street behind a solid wall.
            p.box(foot,0.,-.124,-.85,w,.285,1.414,c=.792)
            b.box('Collision',0.,-.142,-.87,w,.315,1.434)
        elif store:
            for s in (-1,1):
                swidth=w*.5-DOORWAY*.5
                x=(w-swidth)*s*.5
                p.box(foot,x,-.151,-.754,swidth,.334,1.294,c=.768)
                b.box('Collision',x,-.161,-.754,swidth,.322,1.294)
        # The back and party walls sit inside their respective parcel,
        # including at the stair. Their inner faces line a real room.
        return_wall(p,q,b,0.,-d,180.,w-.006,h,upper,foot,paint,lot.levels,0.)
        for s in (-1,1):
            active=-lot.side*s
            return_wall(p,q,b,s*(w*.5-.009),-.5*d,-90.*s,d-.043,h,
                        upper if lot.levels>1 else low,foot,paint,lot.levels,roofs[active])
        if lot.opening in ('counter','court','house'):
            b.box('Collision',0.,-1.854,-.113,w-.18,.24,3.368)
    # The lower storey carries a different use and frame to the rooms above.
    for i in range(lot.levels):
        a,t=i*LEVEL,h if i==lot.levels-1 else (i+1)*LEVEL
        ledge=.483 if i>0 and lot.shape=='bay' else 0.
        if ledge and i==1:
            for s in (-1,1):
                p.box(upper,s*(w*.5-.129),ledge*.5,a,.253,ledge,h-a,c=.886)
                b.box('Collision',s*(w*.5-.129),ledge*.5,a,.253,ledge,h-a)
        base=a if i else .53
        if not i and store:
            for side in (-1,1):
                width=w*.5-DOORWAY*.5
                p.box('Blocks',side*(w-width)*.5,.012,.479,width,.134,.097,.011,c=.849)
        frontage(*(f.sub(y=ledge) for f in (p,q,b)),lot,i,base,t)
        if i:
            p.box(WOOD,0.,ledge-.011,a-.111,w-.011,.219,.192,.013,c=.809,grain=1)
            p.slab('Cedar',0.,(ledge-d)*.5,a,w-.046,d+ledge,.193,c=.691)
            b.slab('Collision',0.,(ledge-d)*.5,a,w-.045,d+ledge,.169)
        if i==0 and not special:
            for x in (-1,1):
                u=x*(w*.5-.109)
                if lot.shape=='end':
                    for j in range(7):
                        q.box('Blocks' if j%3 else 'OldBrick',u,.013,.414+.366*j,
                              .201+.082*(j%2),.147,.352,.009,.824,offset=True)
            ceiling=LEVEL-.213 if lot.levels>1 else h-.215
            p.slab('Panel',0.,-.5*d,ceiling,w-.28,d-.208,.105,c=.633)
            for j in range(5):
                p.box(WOOD,0.,-d*(j+.72)/5.,ceiling-.245,w-.35,.16,.174,.012,c=.656,grain=1)
    roof(p,q,b,lot,h)
    if not special:
        from quay_trades import furnish
        furnish(p,q,b,lot,dress_room=dress_room)
    return h
