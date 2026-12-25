"""Lights of the Bakery on the Mese (package 4), in one table. The soft lamps for
the light that bounces by day are in mese_room_fill.py.

Read twice, so that place and setting cannot drift apart:
- by the bake: bakehouse.lighting() hands every row of POINTS to lamp();
- by the Unreal importer: install.py asks settings() for each light of
  world.json (None for every light that is not this bakery's) and calls
  spots() once for the spill from the oven's arch.
Plain Python on purpose: Unreal's Python has no numpy.

Values are candela before the hour's factor. The game multiplies them:
  Oil      day .126, night .196, flickers       (always lit)
  Vesper   day 0,    night .196, flickers       (reach x 1.32 in install.py)
  ShopDay  day .634, night .126, steady
A spot is not collected by the game: its candela are final, it is steady,
and with night=True it carries the tag Wick, which hides it by day.

Traps: a new TAG must not be used (the web edition takes an unknown tag for
an oil lamp that always burns); rows must keep seven values; install.py casts
shadows only for room fills above 17, so every shadow is set here by name.
"""
from math import cos,radians,sin

# street.streetFrame (MILION, ANGLE) and bread.LOT, as plain numbers.
def _turn(x,y,a):
    a=radians(a);return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
_LOT=_turn(-16.533,9.47,-16.15)
ORIGIN=(-128.+_LOT[0],116.+_LOT[1],-.46+.061)
ANGLE=-16.15+180.
def world(x,y,z):
    """Shop metres to world metres; the shop's +Y looks out to the Mese."""
    u,v=_turn(x,y,ANGLE);return ORIGIN[0]+u,ORIGIN[1]+v,ORIGIN[2]+z

# A shadow is only worth its cost from near by: the limits of install.py's
# harbour posts (GrovePost).
NEAR=dict(max_draw_distance=6100.,max_distance_fade_range=1560.)
def _soft(radius,scatter,**kw):
    return dict(cast_shadows=True,source_radius=float(radius),specular_scale=.10,
                volumetric_scattering_intensity=float(scatter),**NEAR,**kw)

# name, tag, shop (x,y,z), candela, reach in cm, kelvin, settings
POINTS=[
    # The fire over the hot core and the lamp under the dome's crown keep the
    # places and values package 1 tuned; they now stop at the masonry.
    ('fire',   'Oil',    (1.519,-7.627,1.253), 37.,  217, 1820, _soft(9.,.3)),
    ('dome',   'Oil',    (.549,-7.457,1.353),  6.3,  322, 2110, _soft(9.,.3)),
    # Glow of the smoke chamber. It hangs IN the bread mouth, on the fire's
    # side and beside the peel's path. In front of the mouth (y -6.45) it lit
    # the oven from the viewer's side and burnt the sill and the loaf.
    ('chamber','Oil',    (1.00,-6.79,1.20),    1.7,  300, 1900, _soft(8.,.2,indirect_lighting_intensity=.6)),
    # Hanging glass lamps over the counter and the kneading table, at about a
    # sixth of the old strength (57): a darker room raises the exposure, and
    # faces already clip in the red at night. 1.8 and 2.0 cd at night; measured
    # copies of single oil lamps give up to 1.7 (AUDIT-3, b4). As low as the
    # seller's face allows. The light stands 30 cm under the oil: at 10 cm
    # (z 2.24) the oil's bottom glowed white like an electric lamp.
    ('counter','Vesper', (-2.54,-3.62,2.05),   9.,   471, 2650, _soft(5.,.25)),
    ('table',  'Vesper', (2.773,-3.133,2.05),  10.,  471, 2650, _soft(5.,.25)),
    # Lamp on the wall spike by the scales, and the clay lamp in the niche. (The
    # key 'bracket' is the old name; tools and notes use it.)
    ('bracket','Vesper', (-4.60,-3.92,1.80),   1.5,  260, 2550, _soft(4.,.2)),
    ('niche',  'Vesper', (5.10,-3.145,1.475),  .4,   130, 2300, _soft(2.,.3)),
    # The lamp beside the oven burns by day too (tag Oil); its flame has no
    # style, so it always shows. It is there for the mood: what makes that
    # corner readable is 'back left'. At night its glow must stay below the
    # oven's (Oil counts 1.56 times more then), at flame height, or it reads as
    # an electric wall light. A third as strong as it was and with half the
    # reach: at 1.3 it coloured the whole wall up to the window by day.
    ('by oven','Oil',    (-1.55,-7.70,1.92),   .40,  200, 2400, _soft(4.,.3)),
    # Daylight. The two lamps of the open front must REACH the oven, whose face
    # stands 5.3 m away: at the old 6.08 and 5.21 m it got 18 and 0 per cent of
    # their light and stood in the dark by day. Weaker and warmer than before
    # (19.4 and 18.8, 6230 and 6690 K). Shadows are set by name, because
    # install.py gives them only to fills above 17.
    ('front left', 'ShopDay',(-1.509,-1.018,2.474),12.,  800,5500,dict(cast_shadows=True,specular_scale=.12)),
    ('front right','ShopDay',(2.639,-1.137,2.118), 11.6, 800,5500,dict(cast_shadows=True,specular_scale=.12)),
    # Light of the left and of the two back windows, without shadows. The left
    # one stood 60 cm from the wall (-4.412,-3.253,2.46) and burnt a white patch
    # into it; without it the seller's face and the bowls go black from the left.
    # Without the back ones the back corners go black (near-black 94 per cent).
    ('left',      'ShopDay',(-3.90,-2.31,2.00),    4.,   416,6000,dict(specular_scale=.12)),
    ('back right','ShopDay',(3.296,-7.064,2.265),  5.23, 381,6200,dict(specular_scale=.12)),
    ('back left', 'ShopDay',(-3.312,-6.884,2.251), 4.12, 367,5990,dict(specular_scale=.12)),
]
# name, night only, shop (x,y,z), (turn from the shop's +Y, degrees down),
# candela, reach in cm, kelvin, (inner, outer) half angle, settings
# The first burns day and night. By day it stays weak: at 4 cd it burnt the
# oven hand's face (Bread/Peel). At night both add up to 13 cd. They scatter
# almost nothing: the smoke right beside them showed them as a round brown glow
# under the arch's crown. The cone's upper edge stays below that crown.
SPOTS=[
    ('MeseHearthSpill',     False,(.70,-6.45,1.50),(0.,22.), .6, 700,1900,(18.,44.),_soft(12.,.03,soft_source_radius=20.,indirect_lighting_intensity=.6)),
    ('MeseHearthSpillNight',True, (.70,-6.45,1.50),(0.,22.), 12.4,700,1900,(18.,44.),_soft(12.,.02,soft_source_radius=20.,indirect_lighting_intensity=.6)),
]

# Strength of the haze under the ceiling, 1/m (.05 veiled the racks by day, .03
# still laid a film over them and over the night windows).
HAZE=.02
# Night picture inside the shop: a post-process component counts only while its
# actor is visible, and the game hides every actor tagged Wick by day. Camera
# settings win over it (bias, saturation, contrast, bloom, vignette, local
# exposure), gain and white balance are free. None switches it off.
#   gain: brightness of the finished picture; white: a lower figure makes
#   lamplight less orange and the night outside bluer (default 6500)
# The box is smaller than the room and fades over 1.5 m, so that the picture
# changes from the threshold (y .6) to 90 cm inside while the visitor walks,
# and nothing changes in the portico, the alley or the shops beside. With the
# whole room as the box and 70 cm of blend it switched at the arch.
GRADE=dict(gain=.75,white=4700.,centre=(0.,-4.02,1.10),half=(3.90,3.12,1.20),blend=150.)

def settings(x,y,z,tag):
    """The bakery's own settings for the light at this world place, else None."""
    for _,kind,at,_,_,_,own in POINTS:
        if kind==tag and max(abs(a-b) for a,b in zip(world(*at),(x,y,z)))<.0005:return dict(own)
    return None

def spots(api):
    """Called once by install.py after its own lights; api is its globals()."""
    u=api['u'];made=[grade(api)] if GRADE else []
    for name,night,at,(turn,down),candela,reach,kelvin,(inner,outer),own in SPOTS:
        x,y,z=world(*at)
        actor,c=api['light'](u.SpotLight,name,(100*x,100*y,100*z),candela,
                             api['R'](pitch=-down,yaw=ANGLE+90.+turn,roll=0.),extra='Wick' if night else '')
        api['setprops'](c,attenuation_radius=float(reach),use_temperature=True,temperature=float(kelvin),
                        inner_cone_angle=float(inner),outer_cone_angle=float(outer),**own)
        made.append(actor)
    return made

def grade(api):
    """A trigger box (overlaps only, never blocks) with the night picture in it.
    The component is added through the SubobjectDataSubsystem; this ran in the
    private copies of both light lines and acts only at night. A plain
    PostProcessVolume would not do, it ignores hiding
    (PostProcessVolume.cpp:102-114)."""
    u=api['u'];g=GRADE;x,y,z=world(*g['centre'])
    box=api['spawn'](u.TriggerBox,'MeseNightPicture',(100*x,100*y,100*z),api['R'](pitch=0.,yaw=ANGLE,roll=0.),'Wick')
    root=box.get_component_by_class(u.BoxComponent)
    root.set_box_extent(u.Vector(*(100.*v for v in g['half'])))
    # The game un-hides the actor at night: its outline and icon must not show.
    # The picture component does not look at its parent's flag, only at its own.
    for part in box.get_components_by_class(u.PrimitiveComponent):part.set_editor_property('hidden_in_game',True)
    data=u.get_engine_subsystem(u.SubobjectDataSubsystem);lib=u.SubobjectDataBlueprintFunctionLibrary
    parent=None
    for h in data.k2_gather_subobject_data_for_instance(box):
        if lib.get_associated_object(data.k2_find_subobject_data_from_handle(h))==root:parent=h
    api['req'](parent is not None,'night picture: box component not found')
    made,why=data.add_new_subobject(u.AddNewSubobjectParams(parent_handle=parent,new_class=u.PostProcessComponent))
    c=lib.get_associated_object(data.k2_find_subobject_data_from_handle(made))
    api['req'](isinstance(c,u.PostProcessComponent),'night picture: '+str(why))
    look=c.get_editor_property('settings')
    for k,v in (('color_gain',u.Vector4(1.,1.,1.,g['gain'])),('white_temp',float(g['white']))):
        look.set_editor_property('override_'+k,True);look.set_editor_property(k,v)
    api['setprops'](c,settings=look,unbound=False,blend_radius=float(g['blend']),blend_weight=1.,priority=5.)
    return box
