"""Daylight for the open shops of the Mese, by one rule.

Since 22 December 2026 every wall and roof of the district really keeps out the
light of the sky. The twelve shops beside and opposite the bakery are now lit
only by what comes in through their fronts, and the camera, which exposes for
the sunlit street, showed them nearly black by day. One lamp in the opening of
each shop stands for the daylight that enters there. It is no lamp of the period
and has no fitting: the eye takes it for the light of the open front.

STRENGTH is the one dial for all shops: 1 is the recommended setting, 0 is off.
It works in the Unreal importer: change it, run the import, no bake is needed.
Seen from the road the shops stay on average just under the bakery at 1 (it is to
remain the brightest room of the street) and are level with it at 1.5. From the covered
walk the camera adapts: above about 1.2 a room hardly looks brighter any more.
The lamps of the sunny side follow the sun (see SUN); STRENGTH counts for them too.

Read twice, so that place and setting cannot drift apart:
- by the bake: world.py calls daylight() once, after everything else. It only
  ADDS rows to the lights of world.json; no row that exists is touched. It also
  writes the review route MeseShops.
- by the Unreal importer: install.py asks settings() for each light of
  world.json (None for every light that is not one of these) and hands it to
  dress().
Plain Python on purpose: Unreal's Python has no numpy.

By day only. In the scene file the rows carry the tag ShopDay, which the web
edition knows as daylight. In Unreal the lamp gets the tag HouseSky: the same
strength by day (x .634), but switched off at night, while ShopDay keeps an
eighth of its light all night.
"""
from math import atan2,cos,degrees,hypot,radians,sin
import hashlib

STRENGTH=1.

# Lux near the lamp before the hour's factor: 1 lux by day. The light falls off
# evenly to nothing at its reach, without the hot spot that an ordinary lamp
# makes on whatever stands beside it. A steeper falloff (3.5) only darkened the
# back walls, which are what one sees from the road.
LUX=1.58
FALLOFF=2.5
KELVIN=5400
BEYOND=2.2          # metres the light would reach beyond the back wall
INSIDE=.65          # metres behind the front line of the shop
HEIGHT=2.15         # metres above the shop's floor
FLOOR=.065          # shop floor above the street's datum
# The lamp shines only into the shop, as daylight does: full light up to the
# first angle from the way in, none beyond the second. Without this it lit the
# pavement of the covered walk three times as bright as the wall beside it.
PROFILE=(78.,112.)

# The sunny side. From late morning to late afternoon the sun stands before the
# fronts of the south side and shines on the pavement at their thresholds. The
# camera then closes down, and with a lamp that never changes these shops looked
# dim again from the road. In truth that pavement throws much more light into
# them. So their lamps follow the sun: 1 + SUN times the light when it stands
# before the front, just the ordinary light in the morning and after sunset. With 3
# they look at midday like the shops on the bakery's side. 0 switches it off.
# FACING: sun direction times front (0 = beside it, 1 = straight before it),
# where the rise begins and where it is complete.
SUN=3.
FACING=(.05,.5)
NOON=56.5           # where the sun stands at midday, world degrees (SkyOrbit.h)

# street.market_blocks(), street.streetFrame and the openings that house.structure
# and avenue.front_body build: name, place and turn in street metres, width, depth.
MILION=(-128.,116.,-.46);ANGLE=-16.15
SHOPS=[
    ('House_01',-27.,  -9.25,  0., 9.6, 8.65),      # silversmith
    ('House_02',-36.5, -9.26,  0., 9.18,8.12),      # cloth
    ('House_03',-46.9, -9.39,  0.,11.44,9.41),      # ceramics
    ('House_04',-26.83, 9.27,180., 9.38,8.52),      # grocer, next to the bakery
    ('House_05',-36.25, 9.35,180., 9.28,8.49),      # druggist
    ('House_06',-46.16, 9.21,180.,10.37,8.63),      # money changer
    ('House_07',-62.26,-9.27,  0., 9.41,8.33),      # tavern
    ('House_08',-72.6, -9.25,  0.,11.1, 9.76),      # druggist
    ('House_09',-83.38,-9.35,  0.,10.28,8.48),      # yarn
    ('House_10',-61.63, 9.30,180., 9.35,8.71),      # candles
    ('House_11',-72.1,  9.26,180.,11.48,9.3),       # jeweller
    ('House_12',-83.2,  9.28,180.,10.54,8.49)]      # cloth
# What front_body takes off the wide opening on the left and on the right.
LEFT={4:1.34,6:1.582,7:.567,8:1.324,11:1.293}
RIGHT={3:.73,5:.015,6:.353,7:.426,10:.817,12:.313}

def _turn(x,y,a):
    a=radians(a);return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
def opening(shop):
    """Left and right edge of the open front, in the shop's own metres."""
    i=int(shop[0][-2:]);half=(shop[4]-4.10)*.5
    return -1.07-half-.126+LEFT.get(i,0.),-1.07+half+.129-RIGHT.get(i,0.)
def world(shop,x,y,z):
    """Metres in a shop's own frame (+Y looks out to the street) to world metres."""
    u,v=_turn(x,y,shop[3]);u,v=_turn(shop[1]+u,shop[2]+v,ANGLE)
    return MILION[0]+u,MILION[1]+v,MILION[2]+z

def front(shop):
    """The way the front of a shop looks, in world metres."""
    a=radians(ANGLE+shop[3]);return -sin(a),cos(a)
def sunny(shop):
    x,y=front(shop);a=radians(NOON);return x*cos(a)+y*sin(a)>0.

def rows():
    """name, world place, value, reach in cm, kelvin, way in (yaw): one lamp a shop."""
    out=[]
    for shop in SHOPS:
        left,right=opening(shop);at=world(shop,.5*(left+right),-INSIDE,FLOOR+HEIGHT)
        out.append((shop[0],at,LUX,round(100.*(shop[5]+BEYOND)),KELVIN,ANGLE+shop[3]-90.))
    return out

TAG='ShopDay';BY_DAY_ONLY='HouseSky'
def settings(x,y,z,tag):
    """The shop and the way in of the shop lamp at this world place, else None."""
    if tag!=TAG:return None
    for shop,(_,at,_,_,_,way) in zip(SHOPS,rows()):
        if max(abs(a-b) for a,b in zip(at,(x,y,z)))<.0005:return shop,way
    return None

def dress(api,actor,c,own):
    """Called by install.py for each of these lamps; api is its globals()."""
    shop,way=own;setprops,R=api['setprops'],api['R']
    setprops(actor,tags=['Regia',BY_DAY_ONLY])
    actor.set_actor_rotation(R(pitch=0.,yaw=way,roll=0.),False)
    setprops(c,intensity=float(LUX*STRENGTH),use_inverse_squared_falloff=False,light_falloff_exponent=FALLOFF,
             ies_texture=profile(api),use_ies_brightness=False,cast_shadows=True,source_radius=45.,
             specular_scale=.1,volumetric_scattering_intensity=.03,
             max_draw_distance=6100.,max_distance_fade_range=1560.)
    if SUN and sunny(shop):
        setprops(c,intensity=float(LUX*STRENGTH*(1.+SUN)),light_function_material=sunlight(api,front(shop)),
                 disabled_brightness=1./(1.+SUN))

def sunlight(api,way):
    """The light function of the sunny side: 1 when the sun stands before the
    front, 1/(1+SUN) when it does not. One material, made again only when its
    text changes. The usual node for the sun's direction gives zero inside a
    light function (Unreal 5.9 does not fill ResolvedView in its light function
    atlas), so one line reads it from the view itself."""
    u,edit=api['u'],api['edit'];key='/Game/Minerals/ShopSunlight'
    code=('float s=saturate((dot(View.AtmosphereLightDirection[0].xyz,float3(%.6f,%.6f,0.))-%.4f)/%.4f);\n'
          'return (1.+%.4f*s*s*(3.-2.*s))/(1.+%.4f);')%(*way,FACING[0],FACING[1]-FACING[0],SUN,SUN)
    sig='SUN1_'+hashlib.sha256(code.encode()).hexdigest();made=api['lookup'](key)
    if made and api['cache'].get(key)==sig:return made
    if made:edit.delete_all_material_expressions(made)
    else:made=api['factory'].create_asset('ShopSunlight','/Game/Minerals',u.Material,u.MaterialFactoryNew())
    api['setprops'](made,material_domain=u.MaterialDomain.MD_LIGHT_FUNCTION)
    node=edit.create_material_expression(made,u.MaterialExpressionCustom,-400,0)
    api['setprops'](node,code=code,output_type=u.CustomMaterialOutputType.CMOT_FLOAT1,description='sun before the front',inputs=[])
    api['req'](edit.connect_material_property(node,'',u.MaterialProperty.MP_EMISSIVE_COLOR),'sunlight of the shops')
    api['save'](made);api['cache'][key]=sig;api['savecache']();return made

def _smooth(a,b,v):
    t=min(1.,max(0.,(v-a)/(b-a)));return t*t*(3.-2.*t)
def profile_text():
    """The light profile as an IES file: straight in is 0 degrees, straight out 180."""
    v=range(0,181,3)
    return 'IESNA:LM-63-2002\n[TEST] shops_light.py\n[MANUFAC] none\nTILT=NONE\n1 1000 1 %d 1 1 2 0 0 0\n1 1 0\n%s\n0\n%s\n'%(
        len(v),' '.join('%d'%a for a in v),' '.join('%.4f'%(1.-_smooth(*PROFILE,a)) for a in v))
def profile(api):
    """The imported profile; it is imported again only when its text changes."""
    key='/Game/Surfaces/ShopDaylight';text=profile_text();sig='IES1_'+hashlib.sha256(text.encode()).hexdigest()
    if api['cache'].get(key)!=sig or not api['lookup'](key):
        path=api['root']/'Saved'/'ShopDaylight.ies';path.write_text(text,encoding='ascii',newline='\n')
        api['save'](api['asset'](path,'/Game/Surfaces'));api['cache'][key]=sig;api['savecache']()
    made=api['lookup'](key);api['req'](isinstance(made,api['u'].TextureLightProfile),'light profile of the shops')
    return made

def daylight():
    """Called once by world.py, after every other light has been declared."""
    from street import market_blocks
    from stonework import lamp,lights
    built=[('House_%02d'%i,x,y,float(turn),w,d) for x,y,turn,w,d,i,_ in market_blocks()]
    if built!=SHOPS:raise ValueError('shops_light: SHOPS differs from street.market_blocks()')
    before=len(lights)
    for _,at,value,reach,kelvin,_ in rows():lamp(at,TAG,value,reach,kelvin)
    views()
    print('daylight of the shops:',len(lights)-before,'lamps, strength',STRENGTH)

def views():
    """MeseShops: review stops before the shops. Existing routes are not edited.
    The two stops with an underscore make no picture: textures, and later the
    night, need a few seconds before the first one counts."""
    from stonework import inspection,stop
    street=('street',0.,0.,0.)
    def gaze(name,frame,x,y,u,v,hgt,fov,night=False,wait=2.4):
        pitch=degrees(atan2(hgt-1.695,hypot(v-y,u-x)));angle=degrees(atan2(v-y,u-x))+ANGLE+frame[3]
        return stop(name,*world(frame,x,y,0.),pitch,angle,wait,True,night)+[float(fov)]
    def walk(name,k,night=False):
        """Under the covered walk, two metres before the front of shop k."""
        shop=SHOPS[k-1];c=.5*sum(opening(shop));return gaze(name,shop,c+1.15,2.05,c-.05,-3.6,1.35,84,night)
    def road(name,k,night=False):
        """From the road, past the column."""
        shop=SHOPS[k-1];c=.5*sum(opening(shop));return gaze(name,shop,c+2.75,7.45,c+.10,-2.2,1.45,56,night)
    inspection('MeseShops',[
        gaze('_Day',street,-31.37,-4.3,-32.17,9.3,2.05,88,False,6.),walk('Grocer',4),walk('Druggist',5),walk('Cashier',6),walk('Silversmith',1),walk('Cloth',2),walk('Ceramics',3),
        road('GrocerRoad',4),road('ClothRoad',2),road('TavernRoad',7),road('CandlesRoad',10),road('JewellerRoad',11),road('YarnRoad',9),
        gaze('RowBakery',street,-20.6,-4.35,-21.9,9.3,2.05,88),gaze('RowGrocer',street,-31.4,-4.3,-32.2,9.3,2.05,88),
        gaze('RowSilver',street,-31.3,4.3,-32.1,-9.3,2.05,88),
        gaze('_Night',street,-31.37,-4.3,-32.17,9.3,2.05,88,True,12.),walk('GrocerNight',4,True),gaze('RowNight',street,-31.4,-4.3,-32.2,9.3,2.05,88,True)])
