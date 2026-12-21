"""Geometry shared between the offline sky baker and Unreal's Python runtime.

Keep this module and the importer independent of OpenCV, NumPy and Pillow.
"""
MOON = 'LunarSurface4K_M'
SIZE = 4096
STARS = 'BrightSky1150_M'
HEMISPHERE = 2048
RADIUS = 1000


def texture(api,name,width,height):
    """Avoid the generic mask group's resolution and derivative defaults."""
    u=api['u']
    plate=api['texture'](name,'Masks')
    props=dict(lod_group=u.TextureGroup.TEXTUREGROUP_SKYBOX,
               lod_bias=0, max_texture_size=max(width,height),
               address_x=u.TextureAddress.TA_CLAMP, address_y=u.TextureAddress.TA_CLAMP,
               filter=u.TextureFilter.TF_TRILINEAR,
               mip_gen_settings=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE,
               never_stream=False)
    changed={k:v for k,v in props.items() if plate.get_editor_property(k)!=v}
    if changed:
        api['setprops'](plate,**changed)
        api['save'](plate)
    api['req'](all(plate.get_editor_property(k)==v for k,v in props.items()),
               'Celestial texture settings failed for '+name)
    # Editor-only query includes device limits and LOD bias. A second
    # check in the native sky route covers the actual target platform.
    measure=(getattr(plate,'blueprint_get_built_texture_size',None) or
             getattr(plate,'get_built_texture_size',None))
    if measure:
        size=measure()
        dims=(int(size.x),int(size.y))
        api['req'](dims==(width,height),f'{name}: unexpected built texture size {dims}')
        api['info'](f'{name} built {dims[0]} x {dims[1]}, trilinear, no forced residency')
    return plate
