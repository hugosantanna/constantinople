"""The east and north returns of the sanctuary entablature.

All projecting ornaments are relief, including the triglyphs, the guttae
under each regula, and the broken meander beneath the raking cornice.
"""
from math import sin,cos,pi
import stonework as sw
from mason import Frame
from palace_apollo_order import FRONT, NORTH, BAYS, WING, ARCH, AZURE, OXIDE, PALE
from palace_apollo_relief import relief, _plume


def _triglyph(worn):
    p=Frame(sw.Piece('FH_ApolloGlyph'+('Lost' if worn else 'Azure')))
    p.box('Lime',0,-.486,0,.607,.112,.699,.009,c=(8,28,51,255))
    for i in (-1,0,1):
        m='StoaFoot' if i==1 and worn else 'Lime'
        c=.924 if m=='StoaFoot' else AZURE
        h=.453 if worn and i==1 else .683
        p.box(m,.199*i,-.526,.681-h,.134,.126,h,.023,c=c,chip=.917)
        if worn:
            x=.199*i
            d=.547 if i==1 else .167
            p.profile('StoaCap',[(x-.052,d),(x+.037,d-.08),(x+.05,d+.012),
                      (x+.011,d+.079),(x-.039,d+.11)],-.586,.013,c=.796)
    p.box('Lime',0,-.523,.625,.651,.152,.124,.009,c=AZURE)
    p.box('MarbleCut',0,-.542,-.133,.692,.172,.075,.014,c=PALE,chip=.764)
    for i in range(6):
        if worn and i in (3,4):continue
        p.drum('StoaCap',(i-2.5)*.107,-.588,-.208,.038,.083,n=7,top=.029,c=.936)
    p.mesh.save(False)
    return p.mesh.name


def _metope():
    p=Frame(sw.Piece('FH_ApolloMetope'))
    # Stylised palmette on a recessed, red-ochre field.
    p.box('Lime',0,-.472,0,.757,.102,.692,.012,c=OXIDE,chip=.985)
    for j in (-3,-2,-1,0,1,2,3):
        a=pi/2-j*.388
        length=.41-.036*abs(j)
        _plume(p,'StoaCap',(0.,.207),(length*cos(a),.213+length*sin(a)),
               .062,-.511,.091,.958,.013*j)
    p.rod('Gilt',(0,-.512,.199),(0,-.6,.199),.052,n=9,c=.82,end=.72)
    for i in (-1,1):
        p.arch('Lime',.113*i,-.538,.157,.059,.078,.036,c=PALE,n=12,start=21,span=303)
    p.mesh.save(False)
    return p.mesh.name


def _mutule():
    p=Frame(sw.Piece('FH_ApolloMutule'))
    p.box('Lime',0,-.703,-.022,.642,.328,.085,.011,c=OXIDE)
    for x in range(6):
        for j in range(3):
            p.drum('StoaCap',(x-2.5)*.104,-.704+(j-1)*.097,-.078,.031,.064,
                   6,c=.911,top=.026)
    p.mesh.save(False)
    return p.mesh.name


def _meander(p,a,b):
    n=round((b-a)/.25)
    length=(b-a)/n
    for j in range(n):
        if j%16 in (2,3) or j%21==4:continue
        x=a+j*length
        ink=p.rng.uniform(.49,.859)
        def line(u,v,w,h):
            x0=x+u*length
            x1=x0+w*length
            z=8.022+v
            p.face('Gilt',[(x0,-.956,z),(x1,-.956,z),(x1,-.956,z+h),(x0,-.956,z+h)],ink)
        line(.0,.024,.112,.077)
        line(.112,.079,.738,.022)
        line(.744,.016,.106,.063)
        line(.321,.016,.423,.022)
        line(.321,.038,.107,.022)
        line(.428,.042,.159,.018)
        line(.85,.016,.15,.022)


def _architrave(f,q,marks,a,b,keys,east):
    # Individual spanning stones bear on the centres of the abaci.
    spans=[a,*[t for t in marks if a<t<b],b]
    for i,(u,v) in enumerate(zip(spans,spans[1:])):
        x=(u+v)*.5
        w=v-u-.009
        c=f.rng.uniform(.84,.973)
        if east and i==len(spans)-2:
            f.profile('Battered',[(u,ARCH-.009),(5.138,ARCH-.009),
                  (5.329,ARCH+.167),(5.114,ARCH+.281),(5.161,ARCH+.425),
                  (4.962,ARCH+.597),(4.994,6.883),(u,6.883)],0,1.022,c=.931)
        else:
            f.box('StoaCap',x,0,ARCH-.009,w,1.015,.651,.018,c=c,chip=1.33,offset=True)
        f.box('MarbleCut',x,-.006,6.871,w+.004,1.118,.106,.014,c=PALE,chip=.99,offset=True)
        f.box('Lime',x,-.537,6.903,w,.073,.049,.004,c=OXIDE)
        if east and i==len(spans)-2:
            f.profile('Battered',[(u,6.958),(5.021,6.958),(4.931,7.182),
                    (5.034,7.258),(4.823,7.534),(4.902,7.75),(u,7.75)],0,.938,c=.883)
        else:
            f.box('StoaFoot',x,0,6.961,w,.951,.803,.011,c=c,chip=1.177,offset=True)
    # Surviving moulding across the room-facing surface.
    f.box('StoaCap',(a+b)*.5,.483,7.491,b-a-.03,.139,.113,.012,c=.818)
    f.box('Lime',(a+b)*.5,.502,7.595,b-a-.083,.151,.093,.012,c=AZURE)

    glyph,worn,plaque,drops=keys
    names=sorted([*marks,*[(u+v)*.5 for u,v in zip(marks,marks[1:])]])
    if not east:names=names[:-1]
    for i,x in enumerate(names):
        f.instance(worn if i in (0,3,7) else glyph,x,0,6.966)
        f.instance(drops,x,0,7.735)
        if i+1==len(names):continue
        mid=(x+names[i+1])*.5
        if (i+int(east))%4 in (0,1):
            f.instance(plaque,mid,0,6.976)
        else:
            f.box('MarbleCut',mid,-.47,6.976,.754,.099,.702,.023,c=.808,chip=1.298)
            f.profile('Lime',[(mid-.315,7.431),(mid-.179,7.449),(mid-.051,7.584),
                      (mid+.148,7.511),(mid+.331,7.581),(mid+.331,7.635),
                      (mid-.33,7.635)],-.518,.013,c=OXIDE)
        if i not in (2,3,6):f.instance(drops,mid,0,7.733)
    # Broad horizontal cornice. The raking bed sits just in from its nose.
    c0=a-.252 if east else a+.013
    c1=b-.061 if east else b-.033
    for z,d,w,h,m,tint in ((7.761,-.156,1.47,.279,'StoaCap',.934),
                            (8.016,-.179,1.522,.142,'MarbleCut',.891),
                            (8.021,-.917,.073,.121,'Lime',AZURE)):
        f.box(m,(c0+c1)*.5,d,z,c1-c0,w,h,.013,c=tint,chip=.99)
    _meander(f,c0+.008,c1-.023)
    q.box('Collision',(a+b)*.5,0,ARCH-.005,b-a,1.068,1.539)
    q.box('Collision',(c0+c1)*.5,-.158,7.704,c1-c0,1.489,.451)


def _pediment(p,q):
    face=[(-8.079,8.127),(4.811,8.127),(4.683,8.228),(4.724,8.28),
          (4.449,8.518),(4.5,8.628),(4.265,8.793),(4.344,8.94),
          (4.204,9.16),(0.,10.292)]
    # A dark ground of worn blue pigment. The inner thickness is exposed
    # masonry where the eastern return has separated.
    p.profile('Lime',face,-.044,.862,c=(12,39,68,255))
    core=[(-7.933,8.073),(4.759,8.073),(4.972,8.214),(4.749,8.404),
          (4.673,8.396),(4.47,8.612),(4.559,8.76),(4.213,8.893),
          (4.161,9.125),(0,10.263)]
    p.profile('Battered',core,.071,.909,c=.916)
    q.profile('Collision',[(-8.076,8.137),(4.824,8.137),(4.162,9.133),(0.,10.32)],
              .024,1.012)
    for s,end in ((-1,8.251),(1,4.221)):
        # Support the rake on the upper course of the tympanum.
        u=end*s
        z=10.302-.266*end
        p.beam('MarbleCut',(0,-.261,10.302),(u,-.261,z),1.044+s*.007,.259,c=PALE)
        p.beam('StoaCap',(0,-.286,10.433),(u*.983,-.286,z+.131+.0045*end),1.126+s*.009,.114,c=.914)
        p.beam('Lime',(0,-.767,10.276),(u*.976,-.767,z-.026+.00638*end),.12+.003*s,.101,c=OXIDE)
        p.beam('Gilt',(0,-.79,10.218),(u*.981,-.79,z-.084+.00505*end),.064+.004*s,.019,c=.624)
        # The inner corner has a much plainer stone soffit.
        p.beam('Battered',(0,.427,10.159),(u*.97,.427,z-.068),.296+.01*s,.26,c=.881)
    # Exposed limestone in the torn end. These blocks step back into
    # the pediment directly above the last intact shaft.
    p.profile('Battered',[(4.155,9.153),(4.172,8.911),(4.375,8.81),
              (4.334,8.751),(4.409,8.629),(4.549,8.764),(4.449,8.956),
              (4.284,8.977),(4.26,9.156)],-.157,.688,c=.934)
    p.profile('StoaFoot',[(4.387,8.567),(4.465,8.312),(4.588,8.298),
              (4.553,8.192),(4.832,8.137),(4.771,8.336),(4.762,8.424),
              (4.592,8.417),(4.481,8.691)],-.178,.702,c=.809)
    p.box('UmberBronze',4.536,-.282,8.631,.262,.092,.059,.009,c=.614)
    p.box('GreenCopper',4.651,-.282,8.604,.048,.106,.087,.013,c=.727)
    relief(p)
    q.profile('Collision',[(-.65,10.41),(.65,10.41),(.507,10.987),
              (.006,11.271),(-.491,11.06)],-.113,.346)


def crown(p,q):
    keys=(_triglyph(False),_triglyph(True),_metope(),_mutule())
    east=p.sub(FRONT,0,0,90)
    eq=q.sub(FRONT,0,0,90)
    _architrave(east,eq,BAYS,-7.916,4.991,keys,True)
    _pediment(east,eq)
    north=p.sub(0,NORTH)
    nq=q.sub(0,NORTH)
    # Terminate the return against the back of the east architrave.
    _architrave(north,nq,WING,-2.558,FRONT-.529,keys,False)
