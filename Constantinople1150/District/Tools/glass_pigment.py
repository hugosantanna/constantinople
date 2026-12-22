"""Colour plate conventions shared by the UE importer and Blender masters."""

INSCRIBED=('Panel_NorthWitnesses_C','Panel_Patriarchs_C','Panel_Alexandrians_C',
           'Panel_SouthWitnesses_C','Panel_SouthernBishops_C','Panel_Vestibule_C',
           'Panel_Emperors_C')
SOFT_EDGE=('Panel_Apse_C','Panel_Gabriel_C','Panel_Michael_C')
INK=(.009,.014,.055)
TINT=(1.,2.,6.)

def lettering(r):
    return r.get('mosaic') in INSCRIBED

def field_join(r):
    return lettering(r) or r.get('mosaic') in SOFT_EDGE
