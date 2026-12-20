"""Dressed residents by occupation. No figure is an identified person.
Age, family and place of origin are not assigned by occupation or costume.
"""
from pedestrians import *
from dataclasses import dataclass
# Choreographed seats and carrying tracks start from their authored pose.
# New general-purpose Person roles share street conversation by default.
CHOREOGRAPHED=frozenset(('BalePorter','WaterCarrier','DockCooper','YardSweep',
                         'CourtyardElder','CourtyardGuest','LintelReader','LintelDyeworker'))
@dataclass
class Person:
    key:str
    years:int
    height:float
    portrait:int
    dye:int
    hem:float
    hair:int
    eyes:int
    form:tuple=(.836,.087,.077)
    mass:float=.098
    muscle:float=.162
    trim:int=0xca9852
    hose:int=0x795539
    shoe:int=0x573a27
    hat:int=0
    linen:bool=False
    cloak:int=0
    scarf:int=0
    beard:float=0.
    border:bool=False
    purse:bool=False
    cut:str='short'
    boot:float=.261
    rolled:bool=False
    def __call__(self):
        rng=np.random.default_rng(seedfor(self.key))
        features={}
        for names in (['head-round','head-square','head-rectangular','head-oval'],['nose-curve-convex','nose-point-up','nose-hump-incr','nose-greek-incr','nose-point-down'],['chin-cleft-incr','chin-width-incr','chin-triangle','chin-prominent-incr'],['mouth-angles-up','mouth-laugh-lines-in','mouth-scale-horiz-incr','mouth-lowerlip-volume-incr']):
            features[rng.choice(names)]=rng.uniform(.197,.478)
        a=Human('female' if self.portrait%2 else 'male',self.years,self.height,self.mass,self.muscle,self.form,features)
        o=Outfit(self.key,a,skin=self.portrait,dye=self.dye,band=self.trim,lining=self.hose,leather=self.shoe,hair=self.hair,eyes=self.eyes)
        if o.cut.street and self.key not in CHOREOGRAPHED:o.rig.street_person=self.key
        o.exposed(self.rolled);o.brows();o.eyeset();o.hairline('veiled' if self.scarf else 'capped' if self.hat else self.cut)
        if self.beard or (o.cut.street and o.cut.male):o.whiskers(self.beard)
        o.trunk(self.hem,self.border,self.purse,not self.cloak)
        o.sleeves(self.rolled)
        o.boots(self.boot)
        if self.hat:o.hat(self.hat,'linen' if self.linen else 'felt')
        if self.scarf:o.veil(self.scarf,self.trim,rich=self.border)
        if self.cloak:o.mantle(self.cloak,.879 if self.hem>.25 else 1.126)
        return o
# Route definitions refer to stable keys and the list below sets mesh order.
TAILORS={
'Buyer':merchant,
'Carver':carver,
'Dyer':dyer,
'Visitor':wayfarer,
'Spinner':Person('Spinner',48,1.612,3,0x566b57,.105,0x543724,0x493319,mass=.309,scarf=0xa66842,trim=0xdcbd88,boot=.14),
'Baker':Person('Baker',39,1.754,2,0xeed8a4,.515,0x33231e,0x594633,hat=0xe8dfc3,linen=True,mass=.383,beard=.283,purse=True,trim=0x764b36),
'Potter':Person('Potter',29,1.704,0,0x556558,.58,0x543020,0x72542d,form=(.61,.16,.23),hat=0x904529,muscle=.274,hose=0x544b34,boot=.189),
'Pilgrim':Person('Pilgrim',61,1.671,4,0x967658,.217,0x9d876a,0x625038,mass=.017,beard=1.14,cloak=0x403b32,trim=0x875e36,cut='receding'),
'Spice':Person('Spice',32,1.797,6,0x82412e,.384,0x2a2019,0x3e251c,form=(.142,.829,.029),mass=.082,muscle=.24,trim=0xe0ad52,hat=0xcea770,linen=True,border=True,purse=True),
'Seller':Person('Seller',41,1.667,7,0xc68e3d,.107,0x38251e,0x432d1d,form=(.27,.67,.06),mass=.219,trim=0xdbbc92,scarf=0x344d5b,purse=True,boot=.154),
'Widow':Person('Widow',64,1.583,5,0x4e4840,.101,0x7d7163,0x614727,mass=.26,trim=0x6b5d4a,scarf=0x373331,boot=.16),
'Clerk':Person('Clerk',35,1.711,0,0x743622,.253,0x66462b,0x727041,border=True,cut='curly',purse=True,mass=-.132,trim=0xd4b56c),
'Ceramist':Person('Ceramist',26,1.635,1,0x384e69,.156,0x382115,0x695736,form=(.54,.071,.389),mass=.074,trim=0xc99454,scarf=0xd5ac6e,boot=.153),
'Tavern':Person('Tavern',46,1.770,2,0x976647,.577,0x493429,0x52331c,mass=.359,muscle=.344,beard=.47,cut='curly',hose=0xc39861,purse=True),
'Courier':Person('Courier',27,1.738,0,0x8a3123,.567,0x39241b,0x4b2d1e,mass=-.08,muscle=.26,boot=.324,trim=0xca9a5d,hat=0x47312b,cloak=0x596652,purse=True),
'Reader':Person('Reader',43,1.719,2,0x494336,.125,0x4b3125,0x694c2a,beard=.77,trim=0x79634f,cut='receding'),
'Cloth':Person('Cloth',36,1.693,3,0x9d7b41,.108,0x684a33,0x413225,mass=.136,trim=0xd9b669,scarf=0x7a3021,border=True),
'Gardener':Person('Gardener',59,1.685,4,0xa69575,.492,0x998269,0x564637,mass=.045,muscle=.267,trim=0x6b462c,hat=0x8d683c,beard=.68,hose=0x514832,boot=.167),
'Guest':Person('Guest',35,1.808,0,0x364a51,.172,0x543727,0x625133,form=(.644,.254,.102),border=True,beard=.30,trim=0xdaa55c,cloak=0x844431),
'Cook':Person('Cook',53,1.621,3,0xceae7a,.148,0x372a23,0x46301c,mass=.286,scarf=0xf2dfb4,trim=0x835b45,boot=.173)
}
def lineup(names,where='Costumes'):
    from world import restore
    from street import streetFrame
    restore('Silk')
    road=streetFrame(None)
    shots=[]
    for i,name in enumerate(names):
        o=TAILORS[name]()
        t=(.077+i*.381)%1.
        clip='Talk' if i%4==0 else 'Idle' if i%4==2 else 'Walk'
        base=road.sub(-32.7-3.118*i,-.52,-.029,25.*cos(i*3.726))
        key='Study'+o.name+'Test'
        o.snapshot(key,t,clip);place(key,base.pt(0.,0.,0.),base.a)
        def angleview(label,d,phi,z,lens=45.,pause=1.331):
            pos=base.pt(-sin(radians(phi))*d,cos(radians(phi))*d,0.)
            shots.append(stop(label,*pos,degrees(atan2(z-1.698,d)),base.a+phi-90.,wait=pause)+[float(lens)])
        angleview(name,2.718,6.,.944,68.)
        angleview(name+'Head',.893,-16.,o.a.eye[0][2]-.076,49.)
        angleview(name+'Turn',1.442,56.,1.341,61.)
        angleview(name+'Rear',2.219,-163.,1.056,79.)
    inspection(where,shots)
    publish(road.pt(-47.,1.,0.),(4,-14),(-35,-71))
if __name__=='__main__':
    lineup(sys.argv[2:] or list(TAILORS)[2:10],sys.argv[1] if len(sys.argv)>1 else 'Costumes')
