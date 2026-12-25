"""Light that bounces in the room of the Bakery on the Mese, by day only.

Daylight that falls on a wall or a floor is thrown back, so in nature no shade in
a room is empty. In this room the game has no such light: the paving of the lane
behind the shop (piece SouthLane, lanes.south_lane) is one slab of 99 by 38 metres
that runs under the whole row of houses. Its upper face has a gap, and that gap lies
under this shop: there the engine's light model sees the slab's underside from
behind, takes the room above for solid matter and lets no ray through. (The other
shops stand over the unbroken part.) So whatever no lamp or sunbeam hits by day was
black: the back of the man at the oven, the seller's robe below the counter, the
end of the counter, the side of the oven.

These lamps stand for the missing light: one for the left wall, one for the right
wall, one for the sunlit floor, one for what comes in low from the open front. They
are no lamps of the period and have no fitting. Their measure is not taste: with
that slab taken out of the light model the engine calculates the bounce of this
room itself, and the lamps are fitted to those pictures.

They have no shadows, no gloss and no glow in the haze, and they do not bounce
again: they are the bounce. A light without shadows shines through walls. So they
hang low, look 25 degrees down and shine in a cone that ends below the ceiling, and
their reach ends at the opposite wall; the lamp of the floor looks up and ends just
above the ceiling boards. So nothing to speak of gets into the loft, the covered
walk or the grocer's shop.

STRENGTH is the one dial: 1 is the recommended setting, 0 is off. It works in the
Unreal importer: change it, run the import, no bake is needed. If the slab is ever
repaired, the engine makes this light itself: then set STRENGTH to 0.

Read twice, like shops_light: by the bake (world.py calls bounce() once, after
the shops' daylight; it only ADDS rows to the lights of world.json) and by the
importer (install.py asks settings() for each light and hands it to dress()).
Plain Python on purpose: Unreal's Python has no numpy.

By day only: in the scene file the rows carry the tag ShopDay, which the web
edition knows as daylight; in Unreal the lamp gets the tag HouseSky, which the game
switches off at night (StreetHours.cpp).
"""
import hashlib
import mese_rig

STRENGTH=1.

WIDTH,DEPTH=10.883,8.639                 # the shop, as in bread.py: the lamps' places follow from it
DAY=.634                                 # what the game multiplies ShopDay and HouseSky with by day (LightStudy.cpp)
SOURCE=200.                              # half the size of a wall: soft, without an edge between light and shade
FALLOFF=1.                               # evenly down to nothing at the reach, no hot spot beside the lamp
# Two light profiles: full light up to the first angle from the lamp's axis, none beyond the second.
CONE,HALF=('RoomBounce',38.,62.),('RoomBounceFloor',78.,112.)
# name, shop (x,y,z), (turn from the shop's +Y, degrees up), lux near the lamp by day, reach in cm, kelvin, profile
# Walls and floor throw the light back warm; what comes in from the street is cool.
LAMPS=[
    ('left wall', (-4.60,-4.20,1.10),(-90.,-25.),.25,960,4700,CONE),
    ('right wall',( 4.60,-4.20,1.10),( 90.,-25.),.21,960,4700,CONE),
    ('floor',     ( 0.,  -2.50, .25),(  0., 90.),.20,400,5200,HALF),
    ('front',     ( 0.,   -.50,1.30),(180.,-25.),.15,770,7500,CONE),
]

TAG='ShopDay';BY_DAY_ONLY='HouseSky'
def rows():
    """name, world place, value for the scene file, reach in cm, kelvin, (yaw, pitch), profile."""
    return [(name,mese_rig.world(*at),round(lux/DAY,4),reach,kelvin,(mese_rig.ANGLE+90.+turn,up),prof) for name,at,(turn,up),lux,reach,kelvin,prof in LAMPS]
def settings(x,y,z,tag):
    """The row of the bounce lamp at this world place, else None."""
    if tag!=TAG:return None
    for row in rows():
        if max(abs(a-b) for a,b in zip(row[1],(x,y,z)))<.0005:return row
    return None

def dress(api,actor,c,row):
    """Called by install.py for each of these lamps; api is its globals()."""
    _,_,value,reach,_,(yaw,up),prof=row;setprops,R=api['setprops'],api['R']
    setprops(actor,tags=['Regia',BY_DAY_ONLY])
    actor.set_actor_rotation(R(pitch=float(up),yaw=float(yaw),roll=0.),False)
    setprops(c,intensity=float(value*STRENGTH),use_inverse_squared_falloff=False,light_falloff_exponent=FALLOFF,
             ies_texture=profile(api,prof),use_ies_brightness=False,cast_shadows=False,source_radius=SOURCE,
             specular_scale=0.,volumetric_scattering_intensity=0.,indirect_lighting_intensity=0.,
             max_draw_distance=6100.,max_distance_fade_range=1560.)

def _smooth(a,b,v):
    t=min(1.,max(0.,(v-a)/(b-a)));return t*t*(3.-2.*t)
def profile_text(prof):
    """A light profile as an IES file: straight ahead is 0 degrees, straight back 180."""
    name,a,b=prof;v=range(0,181,2)
    return 'IESNA:LM-63-2002\n[TEST] mese_room_fill.py %s\n[MANUFAC] none\nTILT=NONE\n1 1000 1 %d 1 1 2 0 0 0\n1 1 0\n%s\n0\n%s\n'%(
        name,len(v),' '.join('%d'%q for q in v),' '.join('%.4f'%(1.-_smooth(a,b,q)) for q in v))
def profile(api,prof):
    """The imported profile; it is imported again only when its text changes."""
    key='/Game/Surfaces/'+prof[0];text=profile_text(prof);sig='IES1_'+hashlib.sha256(text.encode()).hexdigest()
    if api['cache'].get(key)!=sig or not api['lookup'](key):
        path=api['root']/'Saved'/(prof[0]+'.ies');path.write_text(text,encoding='ascii',newline='\n')
        api['save'](api['asset'](path,'/Game/Surfaces'));api['cache'][key]=sig;api['savecache']()
    made=api['lookup'](key);api['req'](isinstance(made,api['u'].TextureLightProfile),'light profile of the bounce')
    return made

def bounce():
    """Called once by world.py, after the shops' daylight."""
    from bread import WIDTH as w,DEPTH as d
    from stonework import lamp,lights
    if (w,d)!=(WIDTH,DEPTH):raise ValueError('mese_room_fill: WIDTH and DEPTH differ from bread.py')
    before=len(lights)
    for _,at,value,reach,kelvin,_,_ in rows():lamp(at,TAG,value,reach,kelvin)
    print('bounced light of the bakery:',len(lights)-before,'lamps, strength',STRENGTH)
