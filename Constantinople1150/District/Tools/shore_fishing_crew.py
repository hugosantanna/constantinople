"""Animated hands, gear and costumes. All targets are in each actor's frame."""
from math import cos,sin,pi,tau
from pathlib import Path
import json
import struct

import numpy as np
from bakers import extra,tool,settle,reach,track
import ensemble
import tailor
import stonework as sw
import shore_fishing_gear as gear
from wardrobe import Person
from motion import angle,LR,motion,Pose,ease

V=np.array
DESIGNS={
 'FH_FishHauler':Person('FH_FishHauler',37,1.786,4,0x3b6363,.474,0x38271b,0x573927,
        hat=0xb64e36,linen=True,trim=0xd8c289,rolled=True,beard=.65,mass=.204,muscle=.441),
 'FH_FishMender':Person('FH_FishMender',59,1.704,2,0xa27241,.423,0x827465,0x634839,
        trim=0x44484a,cut='receding',rolled=True,beard=.86,mass=.15,muscle=.23),
 'FH_FishSorter':Person('FH_FishSorter',45,1.683,3,0x3e5569,.169,0x49311f,0x584934,
        trim=0xb99558,scarf=0xcc9864,rolled=True,mass=.213,boot=.182),
 'FH_FishCarrier':Person('FH_FishCarrier',26,1.743,0,0x854437,.50,0x332117,0x42321f,
        trim=0xc5a55b,hat=0xc7ad7f,linen=True,rolled=True,beard=.271,muscle=.328),
 'FH_VineCarrier':Person('FH_VineCarrier',34,1.659,5,0x6b442e,.143,0x35261b,0x635030,
        trim=0xd0a165,scarf=0x65836b,rolled=True,mass=.167,boot=.176),
 'FH_FishDriver':Person('FH_FishDriver',47,1.728,2,0x415663,.427,0x453427,0x564125,
        trim=0x9d673f,hat=0xbf945c,linen=True,rolled=True,beard=.76,mass=.18,muscle=.298),
 'FH_WineCarrier':Person('FH_WineCarrier',41,1.747,3,0x5d3931,.42,0x4d3621,0x67452e,
        trim=0x9e925c,scarf=0xa59679,rolled=True,mass=.145,muscle=.32,beard=.82),
 'FH_StoreCarrier':Person('FH_StoreCarrier',29,1.721,5,0x667668,.416,0x4c2e1b,0x61452b,
        trim=0xc0a85a,hat=0x603126,linen=True,rolled=True,beard=.32,mass=.098,muscle=.26)
}
MODELS=tuple(DESIGNS)
LEAD=(.293,.105,1.021)


def equip(o):
    body=len(o.rig.H)
    if o.name.endswith('Carrier'):
        extra(o,['Creel','BasketLoad'])
        load={'FH_VineCarrier':'grapes','FH_WineCarrier':'wine',
              'FH_StoreCarrier':'goods','FH_FishCarrier':'fish'}[o.name]
        tool(o,'Creel',lambda f:gear.basket(f,False))
        tool(o,'BasketLoad',lambda f:gear.cargo(f,load))
    elif o.name=='FH_FishDriver':
        extra(o,['LeadGrip'])
        tool(o,'LeadGrip',gear.lead)
    elif o.name=='FH_FishSorter':
        extra(o,['Bonito'])
        tool(o,'Bonito',lambda f:gear.fish(f,.348,83.))
    else:
        extra(o,['LeftLine','RightLine','Spar'])
        first=len(o.buffers)
        tool(o,'Spar',gear.working_net)
        # Continuous weights across the net. The edge over the spar is
        # fixed. Each cork and neighbouring cord follows the nearest hand.
        for _,v,w,*_ in o.buffers[first:]:
            x,y,z=v.T
            lift=np.clip((.712-y)/.19,0,1)
            left=np.clip(.5+x/.536,0,1)
            w[:,-3:]=np.c_[lift*left,lift*(1.-left),1.-lift]
        if o.name.endswith('Mender'):
            extra(o,['Shuttle'])
            tool(o,'Shuttle',gear.shuttle)
    # These root children use tool coordinates based at (0, 0, 0).
    # Export a matching bind origin, including the inverse of the small
    # costume-specific root translation. UE skins against this transform.
    o.rig.offsets[body:]=-o.rig.H[0]
    return o


def place(p,joint,r,where):
    p.bone(joint,r,where,True)


def bearer(o,t,walking):
    a=t*tau
    p=motion(o.rig,t,'Walk' if walking else 'Idle',o.name)
    p.errors=[]
    p.targets={}
    # Carry at belt height. The coat, veil and belt protrude by different
    # amounts when the wearer sets the load against a hip.
    b=V([.014*sin(a),.41 if o.name=='FH_VineCarrier' else .43,.918*o.k])
    if walking:
        b+=V([.019*sin(a+.23),.01*cos(2*a),-.015-.018*cos(2*a-.45)])
    else:
        rest=ease((t-.19)/.19)*(1.-ease((t-.68)/.239))
        b+=V([.033*rest,.011*sin(a),-.039*rest+.01*cos(a)])
    r=angle(3.4*sin(a))@angle(2.7*cos(a),'Y')
    place(p,'Creel',r,b)
    place(p,'BasketLoad',r,b)
    for s,g in LR:
        # Close the fingers across the handle, with the thumb beneath it.
        grip=b+r@V([g*.255,-.011,.269])
        reach(p,s,g,grip,r@V([-.58*g,.68,-.18]),r@V([.15*g,.08,1.]),
              curl=85.,thumb=41.,elbow=-.125,lower=.415)
    return p.solve()


def driver(o,t,walking):
    p=motion(o.rig,t,'Walk' if walking else 'Idle',o.name)
    p.errors=[]
    p.targets={}
    place(p,'LeadGrip',np.eye(3),V(LEAD))
    reach(p,'_l',1,V(LEAD)+[.021,-.015,.015],[-.51,.86,-.26],[.15,.08,1.],
          curl=91.,thumb=39.,elbow=-.15,lower=.38)
    return p.solve()


def haul(o,t):
    # A pair of uneven heaves, then feed the slack back over the rail.
    a=t*tau
    lift=.84*ease((t-.04)/.2)*(1.-ease((t-.25)/.17))
    lift+=ease((t-.48)/.14)*(1.-ease((t-.71)/.247))
    p=Pose(o.rig)
    settle(p,t,19.-11.*lift,[.023*cos(a),.054-.06*lift,-.081+.048*lift],
           twist=6.7*cos(a),roll=2.6*sin(2*a),gaze=(-12.*sin(a),-43.+13.*lift),
           stance=.144,fore=.124)
    place(p,'Spar',np.eye(3),np.zeros(3))
    for s,g in LR:
        delta=V([g*.024*lift,.106-.202*lift+.028*g*cos(a),-.094+.193*lift+.028*g*sin(2*a)])
        place(p,'LeftLine' if g>0 else 'RightLine',np.eye(3),delta)
        grip=delta+V([.279*g,.504,1.243])
        reach(p,s,g,grip,[-.101*g,.99,.11],[g*.21,0.,1.],curl=64.,thumb=46.,elbow=.11)
    return p.solve()


def mend(o,t):
    # Tension the cord with one hand, send the wooden needle through a
    # diamond and bring it back, pulling away to tighten each knot.
    a=t*tau
    sweep=ease((t-.058)/.192)*(1.-ease((t-.43)/.262))
    slack=ease((t-.674)/.115)*(1.-ease((t-.829)/.145))
    p=Pose(o.rig)
    settle(p,t,13.+4.3*sweep,[.021*cos(a),.024,-.052-.014*sweep],
           twist=-3.+6.3*sweep,gaze=(9.-14.*sweep,-35.+4.*slack),stance=.11)
    left=V([.008*cos(2*a),.018*sin(a)-.072*slack,-.06+.036*sweep+.028*slack])
    right=V([-.009*sin(a),.021*cos(a),-.082+.04*sweep])
    place(p,'Spar',np.eye(3),np.zeros(3))
    place(p,'LeftLine',np.eye(3),left)
    place(p,'RightLine',np.eye(3),right)
    reach(p,'_l',1,left+V([.275,.504,1.243]),[-.08,.98,.13],[.38,0.,1.],59.,thumb=43.)
    mid=V([-.217+.246*sweep-.112*slack,.414+.131*sweep-.06*slack,1.108+.042*cos(2*a)])
    r=angle(17.+31.*sin(a))@angle(23.*sin(a+.44),'Y')
    place(p,'Shuttle',r,mid)
    reach(p,'_r',-1,mid+r@V([-.06,0.,.004]),[.36,.84,.026],[-.8,.27,.57],57.,thumb=37.)
    return p.solve()


def sort(o,t):
    # Turn a fish over the board, check it and lower it to the wicker rim.
    a=t*tau
    transfer=ease((t-.22)/.33)*(1.-ease((t-.68)/.272))
    lift=sin(pi*transfer)
    p=Pose(o.rig)
    settle(p,t,19.-6.*lift,[-.091+.16*transfer,.089,-.064+.012*lift],
           twist=9.-18.*transfer,roll=-1.+2.4*transfer,gaze=(14.-32.*transfer,-47.+8.*lift),
           stance=.121)
    mid=V([-.196+.398*transfer,.485-.092*lift+.028*sin(2*a),.934+.211*lift+.071*transfer])
    rot=angle(-7.+13.*transfer)@angle(21.*sin(a),'X')@angle(16.*sin(2*a),'Y')
    place(p,'Bonito',rot,mid)
    for s,g in LR:
        grip=mid+rot@V([g*.09,-.011,.016])
        reach(p,s,g,grip,[-.27*g,.94,-.18],[.36*g,.36,.95],42.,thumb=23.,elbow=.23)
    return p.solve()


def worker(name):
    o=equip(DESIGNS[name]())
    if name.endswith(('Carrier','Driver')):
        action=driver if name.endswith('Driver') else bearer
        play=lambda t:action(o,t,False)
        walk=track(name+' walk',48,1.21,lambda t:action(o,t,True))
        seconds=5.37
    else:
        action,seconds={'FH_FishHauler':(haul,5.79),'FH_FishMender':(mend,4.83),
                        'FH_FishSorter':(sort,6.36)}[name]
        play=lambda t:action(o,t)
        walk=None
    idle=track(name,round(seconds*28),seconds,play)
    quiet=track(name+' rest',4,seconds,play)
    return o,struct.pack('<if',len(o.rig.H),100.*o.rig.stride)+idle+quiet+(walk or quiet)


def library(folder,names=MODELS,*,make=worker,group='FishingCrew',sources=()):
    """Cache costly tailoring in the cut. Preserve all full-city finishes."""
    folder=Path(folder)
    if folder.resolve()==(sw.ART/'Scene').resolve():
        raise ValueError('Fishing costumes belong to the First Hill overlay')
    folder.mkdir(parents=True,exist_ok=True)
    cache=folder.parent/group
    cache.mkdir(parents=True,exist_ok=True)
    key=ensemble.street_recipe('bakers.py','mason.py','stonework.py','monastery_craft.py',
                               'shore_fishing_gear.py','shore_fishing_crew.py',*sources)
    saved,nap=ensemble.DATA,tailor.nap
    ensemble.DATA=folder
    tailor.nap=lambda:None
    gear.materials()
    original=sw.surfaces.copy()
    models=[]
    tracks=[]
    try:
        for name in names:
            path=cache/(name+'.json')
            file=folder/(name+'.person')
            track_path=cache/(name+'.anim')
            rec=json.loads(path.read_bytes()) if path.is_file() else {}
            if rec.get('source')!=key or not file.is_file() or not track_path.is_file():
                o,raw=make(name)
                model=ensemble.rig_mesh(o)
                sw.writebytes(track_path,raw)
                rec=dict(source=key,model=model,motion=sw.digest(raw),
                         materials={k:sw.surfaces[k] for k in model['materials'] if k not in original})
                sw.emit(path,rec)
            model=rec['model']
            assert model['key']==name
            raw=track_path.read_bytes()
            assert sw.digest(raw)==rec['motion']
            assert sw.digest(file.read_bytes()+json.dumps(model['materials']).encode())==model['hash']
            sw.surfaces.update(rec['materials'])
            models.append(model)
            tracks.append(raw)
    finally:
        sw.surfaces.update(original)
        ensemble.DATA=saved
        tailor.nap=nap
    return models,b''.join(tracks)
