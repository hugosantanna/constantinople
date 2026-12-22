"""Texture sampler rules shared by the Unreal importer and offline checks."""

OAK_MAPS = frozenset(('Panel_C','Panel_N','Panel_M'))
TRIMS = ('End_VaultEnd_', 'End_EndArchBand_', 'End_NarthexVault_', 'Bay_VaultLight_')


def check_architecture(meshes, materials):
    """Reject missing or character-only surfaces before starting Unreal."""
    for name, mesh in meshes.items():
        for key in mesh['materials']:
            if key not in materials:
                raise ValueError(f'{name} references missing material {key}')
            if materials[key].get('person'):
                raise ValueError(f'{name} uses skeletal-only material {key} on architecture')


def addressing(name, kind):
    """Return U and V address modes, force-residency and the importer revision."""
    # The legacy wood material is also called Panel. Its Diffuse, Normal
    # and ARM maps tile in metres. Only paintings occupy a bounded plate.
    if name in OAK_MAPS:
        return 'wrap','wrap',False,'07'
    if name=='FH_TackPaint_C':
        return 'clamp','clamp',False,'01'
    if name.startswith('FH_GroundTrace'):
        # A field of local street use must never wrap onto the next hill.
        return 'clamp','clamp',False,'01'
    if name.startswith('Panel_'):
        return ('wrap' if name=='Panel_SilverVine_C' else 'clamp'),'clamp',True,'06'
    if name.startswith(TRIMS):
        painted=kind=='Color'
        return 'clamp','clamp',painted,('06' if painted else '05')
    return 'wrap','wrap',False,'03'
