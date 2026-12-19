"""Original animated trades for the landing. All distances are metres.

Equipment is part of the worker's skin with rigid weights on dedicated
bones. Pose samples contain the tool, both palms and the supporting feet.
A separate, solid cask stays on the ground after the cooper leaves.
"""
from pathlib import Path
import json,struct
from math import cos,sin,pi,tau
import numpy as np
from stonework import DATA,OUT,Piece,surfaces,writebytes,digest,emit
from mason import Frame
from motion import Pose,angle,motion,ease,LR,vector_rotation
from bakers import extra,tool,settle,reach,track
from wardrobe import Person
import ensemble,tailor

FOLDER=OUT/'Dockhands'
V=np.array
DESIGNS={
 'BalePorter':Person('BalePorter',27,1.769,4,0x894d3b,.504,0x33241b,0x543623,hat=0xbb9458,
                 linen=True,mass=.162,muscle=.483,trim=0xc29950,beard=.369,rolled=True),
 'WaterCarrier':Person('WaterCarrier',35,1.659,1,0x427271,.169,0x473326,0x6b563f,scarf=0xcd9d72,
                 mass=.138,trim=0xbca174,boot=.182,rolled=True),
 'DockCooper':Person('DockCooper',46,1.756,2,0xd0b684,.459,0x513329,0x563321,hat=0x853e2c,
                 linen=True,mass=.238,muscle=.35,beard=.65,trim=0x653725,rolled=True),
 'YardSweep':Person('YardSweep',38,1.696,0,0x957438,.399,0x432d1e,0x57371f,
                 linen=True,mass=.11,trim=0x393e3e,beard=.461,rolled=True),
}
# The tool master in neutral pose, the actor, and its rig phase.
COOPER=(12.69,20.214)
RIM=.874
BARREL_Y=.687
HITS=(.174,.339,.547,.715)
CYCLE=5.46
KIDS=('QuayGreen','QuayBrick','QuayIndigo')
CHILD_COLORS=((0x38685a,0xedc473,0x613925),(0xb85838,0xf3d7ae,0x613c25),
              (0x40567e,0xb19147,0x2e211d))


def materials():
    for name in ('Wood','Iron','Cedar','Rope','Sackcloth','LeatherUmber','CopperThin'):
        if name in surfaces:
            surfaces['Held'+name]=dict(surfaces[name],person=True)


def pack(f):
    # A small load of folded wool with a pair of cross lashings.
    for j in range(4):
        f.box('Sackcloth',.003*cos(j),0.,-.113+.056*j,.435,.222,.062,.022,
              c=[.87,.864,.57,.95][j],grain=1)
    for x in (-.112,.112):
        for i in range(2):
            p=x+.008*i
            for s in (-1,1):
                f.rod('Rope',(p,-.11,s*.116),(p,.11,s*.116),.0056,n=6,c=.652)
                f.rod('Rope',(p,s*.111,-.104),(p,s*.111,.105),.0056,n=6,c=.67)
    for s in (-1,1):
        f.rod('Rope',(-.217,s*.111,.02),(.217,s*.111,.02),.0054,c=.583)
        f.rod('Rope',(s*.217,-.111,.02),(s*.217,.111,.02),.0054,c=.58)
    f.ring('Rope',.115,.023,.118,.024,.0051,n=12,sides=5,c=.71)


def jug(f):
    # A narrow foot and two raised loop handles, carried close to the chest.
    f.lathe('CopperThin',0.,0.,0.,[(-.228,.052),(-.219,.077),(-.207,.063),
           (-.179,.077),(-.106,.126),(-.011,.157),(.054,.153),(.107,.136),
           (.158,.079),(.181,.056),(.227,.056),(.238,.065),(.249,.062),
           (.247,.05),(.198,.049),(.165,.057),(.147,.063)],n=26,c=.68)
    for s in (-1,1):
        last=(.131*s,0.,.04)
        for j in range(1,16):
            v=j/15.
            pt=(s*(.131-.076*v+.087*sin(pi*v)),0.,.04+.17*v)
            f.rod('CopperThin',last,pt,.011,n=8,c=.612)
            last=pt
    f.drum('Wood',0,0,.231,.052,.026,16,b=.003)


def mallet(f):
    f.rod('Cedar',(0.,-.119,0.),(0.,.217,0.),.019,n=17,end=.028,c=.712)
    f.lathe('Wood',0.,.191,0.,[(-.084,.036),(-.078,.044),(-.063,.05),
            (.056,.05),(.069,.046),(.076,.038)],n=14,c=.762)
    for z in (-.059,.043):
        f.drum('Iron',0.,.191,z,.052,.014,16,b=.002,c=.57)


def broom(f):
    f.rod('Wood',(0.,0.,.192),(0.,0.,1.569),.016,n=16,end=.027,c=.73)
    for j in range(47):
        a=j*2.39996
        r=(j/47.)**.5
        x=r*cos(a)
        y=r*sin(a)
        f.rod('Cedar',(.119*x,.052*y,.001+.014*sin(3*a)**2),
              (.031*x,.031*y,.385+.046*sin(a)),.0073,n=5,c=.64+.176*cos(9*a),end=.009)
    for j in range(3):
        f.drum('Rope',0.,0.,.254+.043*j,.064-.01*j,.032,14,b=.004,c=.726)


def equipment(o,key,form):
    extra(o,[key])
    tool(o,key,form)


def burden(o,t,walking):
    # These two tracks share a grip in the same frame. Pace and rotation
    # come from the walking controller. Let the load settle during a pause.
    jugged=o.name=='WaterCarrier'
    u=t*tau
    p=motion(o.rig,t,'Walk' if walking else 'Idle',o.name)
    p.errors=[]
    p.targets={}
    k=o.k
    base=(.012*sin(u),.308 if jugged else .329,1.11 if jugged else 1.151)
    hold=k*V(base)
    if walking:
        hold+=k*V([.023*sin(u),.004*cos(u),-.016-.019*cos(2*u-.29)])
    else:
        # Counterbalance the weight against a hip and adjust the grip.
        settle_load=ease((t-.04)/.21)*(1.-ease((t-.583)/.304))
        hold+=k*V([.037*settle_load,.015*sin(u),.037*sin(u)-.036*settle_load])
    rot=angle(3.1*sin(u))@angle((1.91 if walking else 4.2)*cos(u),'Y')
    p.bone('WaterJar' if jugged else 'WoolBale',rot,hold,True)
    for s,g in LR:
        anchor=V([g*.177,0.,.12]) if jugged else V([g*.206,-.017,-.105])
        grip=hold+rot@anchor
        reach(p,s,g,grip,rot@V([-.329*g,.977,.135]),
              rot@V([.982*g,.143,-.077] if jugged else [.71*g,.19,-.78]),
              56. if jugged else 36.,thumb=33.,elbow=.23)
    return p.solve()


def cooper(o,t):
    # A group of taps, a rebound and a glance along the hoop. Keep the
    # wooden face on the rim at each strike and the other hand well clear.
    u=t*tau
    raise_hand=max((ease((t-v+.142)/.081)*(1.-ease((t-v+.061)/.061))
                    +.23*ease((t-v)/.021)*(1.-ease((t-v-.021)/.045))) for v in HITS)
    search=ease((t-.761)/.081)*(1.-ease((t-.909)/.091))
    pitch=-14.+51.*raise_hand+16.*search
    lean=12.+3.7*cos(2*u)-3.*raise_hand
    p=Pose(o.rig)
    settle(p,t,lean,[.005+.013*sin(u),.079,-.067+.014*raise_hand],
           twist=-4.+6.*sin(u),gaze=(-9.-13.*sin(u),-44.+13.*search))
    slide=-.143+.043*sin(u)
    j=angle(pitch,'X')
    # The bottom edge on the forward half of the impact face is lowest.
    q=V([0.,.191+.036,-.084])
    base_angle=angle(-14.,'X')
    line=V([slide,BARREL_Y-(.243**2-slide**2)**.5,RIM+.004])
    pole=line-base_angle@q+V([.008*raise_hand,-.035*raise_hand,.135*raise_hand+.067*search])
    p.bone('Mallet',j,pole,True)
    reach(p,'_r',-1,pole,j@V([.23,1.,.13]),[-1.,.13,.168],66.,thumb=51.,elbow=.13)
    reach(p,'_l',1,[.149,.483+.021*sin(u),RIM+.036+.032*search],
          [-.161,1.,-.24],[.372,.04,1.],22.,elbow=.11,thumb=11.)
    return p.solve()


def sweep(o,t):
    # Two strokes, then a return stroke off the ground. The tuft varies
    # angle about its foot, with the bristle edge meeting the paving.
    a=t*tau
    s=sin(2*a-.32)
    lift=.059*max(0.,-cos(2*a-.32))**3+.009*(1.-s*s)
    p=Pose(o.rig)
    settle(p,t,12.1+1.3*sin(a),[.029*s,.021,-.047+.011*cos(2*a)],
           twist=9.*s,roll=-2.1*s,gaze=(15.*s,-37.3+4.*cos(a)))
    foot=V([.46*s+.147,.616+.064*cos(2*a)+.043*sin(a),.012+lift])
    handle=V([-.017+.052*s,.216+.038*cos(2*a),1.512])
    direction=handle-foot
    direction/=np.linalg.norm(direction)
    rot=vector_rotation(V([0.,0.,1.]),direction)
    foot[2]+=abs(rot[2,0])*.114
    p.bone('ReedBroom',rot,foot,True)
    for suffix,g,dist in [('_l',1,1.031),('_r',-1,1.273)]:
        grip=foot+direction*dist
        reach(p,suffix,g,grip,[-.246*g,1.,.091],[g,.262,.12],58.,thumb=39.,elbow=.18)
    return p.solve()


def worker(name):
    o=DESIGNS[name]()
    if name=='DockCooper':
        equipment(o,'Mallet',mallet)
        play=lambda t:cooper(o,t)
        idle=track(name,164,CYCLE,play)
    elif name=='YardSweep':
        equipment(o,'ReedBroom',broom)
        play=lambda t:sweep(o,t)
        idle=track(name,144,4.8,play)
    else:
        equipment(o,'WaterJar' if name=='WaterCarrier' else 'WoolBale',
                  jug if name=='WaterCarrier' else pack)
        play=lambda t:burden(o,t,False)
        idle=track(name,108,4.88,play)
    rest=track(name+' rest',3,3.,play)
    walk=rest if name in ('DockCooper','YardSweep') else track(name+' step',48,1.17,lambda t:burden(o,t,True))
    raw=struct.pack('<if',len(o.rig.H),100.*o.rig.stride)
    return o,raw+idle+rest+walk


ORCHARD=('GardenOchre','GardenAsh','GardenOlive')
OTHER_COLORS=((0xb87e44,0x5f321e,0x5c3d26),(0xa19b88,0x702e26,0x292521),
              (0x52654b,0xdfae58,0x683c1e))


def costumes():
    from squarefolk import players,measures,SEATED
    from squarecast import encode
    import civic_action, civic_dress, civic_drill, masons_work, grove_dead
    root=Path(__file__).parent
    key=digest(b''.join((root/file).read_bytes() for file in
        ('dockhands.py','squarefolk.py','squarecast.py','bakers.py','ensemble.py','wardrobe.py',
         'motion.py','figure.py','portrait.py','tailor.py','mason.py','costume.py',
         'street_faces.py','masons_work.py','civic_drill.py','civic_dress.py','court_people.py',
         'grove_dead.py','civic_action.py')
        if (root/file).is_file()))
    FOLDER.mkdir(exist_ok=True,parents=True)
    library={}
    measures()
    normal=tailor.nap
    saved=ensemble.DATA
    tailor.nap=lambda:None
    ensemble.DATA=FOLDER
    try:
        materials()
        civic_drill.materials()
        masons_work.materials()
        for name in (*DESIGNS,*KIDS,*ORCHARD,*civic_dress.ROLES,
                     *masons_work.DESIGNS.values(),*grove_dead.DESIGNS):
            source=FOLDER/(name+'.person')
            target=FOLDER/(name+'.anim')
            path=FOLDER/(name+'.json')
            rec=json.loads(path.read_text('utf-8')) if path.exists() else {}
            if rec.get('source')!=key or not source.is_file() or not target.is_file():
                if name in DESIGNS:
                    o,blob=worker(name)
                elif name in grove_dead.DESIGNS:
                    o,blob=grove_dead.worker(name)
                elif name in masons_work.DESIGNS.values():
                    o,blob=masons_work.worker(name)
                elif name in civic_drill.NAMES:
                    o,blob=civic_drill.worker(name)
                elif name in civic_dress.ROLES:
                    o,blob=civic_action.worker(name)
                else:
                    j=(KIDS+ORCHARD).index(name)%3
                    colors=CHILD_COLORS if name in KIDS else OTHER_COLORS
                    o=players(j,(name,*colors[j]))
                    blob=encode(o,len(SEATED)+j)
                model=grove_dead.rig_mesh(o) if name in grove_dead.DESIGNS else ensemble.rig_mesh(o)
                assert model['key']==name
                writebytes(target,blob)
                rec=dict(source=key,model=model,motion=digest(blob),
                         surfaces={k:surfaces[k] for k in model['materials']})
                emit(path,rec)
            model=rec['model']
            assert digest(target.read_bytes())==rec['motion']
            assert digest(source.read_bytes()+json.dumps(model['materials']).encode())==model['hash']
            surfaces.update(rec['surfaces'])
            library[name]=model
    finally:
        ensemble.DATA=saved
        tailor.nap=normal
    return library


def combine(cast,library):
    # Keep the ordinary three-slot format ahead of the household range.
    raw=(DATA/cast['motions']).read_bytes()
    version,n=struct.unpack_from('<ii',raw)
    assert version==115077 and n==len(cast['people'])
    for name,info in library.items():
        writebytes(DATA/(name+'.person'),(FOLDER/(name+'.person')).read_bytes())
        cast['people'].append(info)
    tracks=b''.join((FOLDER/(name+'.anim')).read_bytes() for name in library)
    cast['motions']='Harbour.regiaanim'
    writebytes(DATA/cast['motions'],struct.pack('<ii',version,n+len(library))+raw[8:]+tracks)
    return cast


if __name__=='__main__':
    # Isolated edit pass, using surface records from the last full build.
    surfaces.update(json.loads((DATA/'world.json').read_text('utf8'))['materials'])
    for key,entry in costumes().items():
        print(key,entry['bones'],'bones',entry['lods'][0][1],'triangles')
