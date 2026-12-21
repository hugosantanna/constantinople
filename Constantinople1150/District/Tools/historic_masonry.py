"""Campaign wall assignments for First Hill. See Docs/HistoricMasonry.md.

The caller applies the returned component overrides. No geometry, actor,
source slot, existing recipe or mesh record is edited here.
"""
from district_surfaces import material
import masonry_craft as craft
import stonework as sw


PREFIX = 'FH_Masonry'
BODY = (
    'WestScreen', 'EntranceFront', 'SouthPorch', 'UpperWesternWindows',
    'StoneAisles', 'Tower_WN', 'Tower_WS', 'Tower_EN', 'Tower_ES',
    'Hemicycle_WN', 'Hemicycle_WS', 'Hemicycle_EN', 'Hemicycle_ES',
    'CrownHall0', 'CrownHall180', 'SouthernGalleries0', 'SouthernGalleries180',
    'CrownWN', 'CrownWS', 'CrownEN', 'CrownES',
    'OuterBayWestNorth', 'OuterBayWestSouth', 'OuterBayEastNorth', 'OuterBayEastSouth',
    'WindowReturns0', 'WindowReturns1', 'DomeTransitions', 'LightWall',
    'Axial0', 'Axial180', 'WestWindow', 'Sanctuary', 'ImperialWall',
)
COURT = (
    'CourtBay', 'CourtWest', 'CourtBayDoor', 'CourtWestDoor',
    'Atrium0', 'Atrium1', 'Atrium2', 'AtriumCorner', 'BaptismalHall',
    'Skeuophylakion', 'SouthOctagon', 'PorchesOfOctagon', 'EastPorchOfOctagon',
    *(f'CourtBay_Join{i}' for i in range(1,20)),
    *(f'CourtWest_Join{i}' for i in range(1,7)),
)
SERVICE = ('NorthPerimeter', 'NorthService', 'ClerksGarden', 'CourtyardOfClerks',
           'SouthClergy', 'CourtsWest', 'ReadingHouses')
PALACE = ('CourtRanges', 'WatchRoom', 'CourtsOfPalace', 'PalaceEnclosure', 'FH_PalaceEnclosure')
CRYPT = ('GroveCryptEntry', 'GroveCryptFlight', 'GroveCryptVaults')


def _wall(bond, detail=None):
    a={'OldBrick':bond, 'PaleBrick':bond}
    if detail:
        a.update(RedBrick=detail, FiredPatch=detail)
    return a


# A slot is atomic. The bakery's red brick includes a hearth floor and the
# crypt's carved panel uses its own instance of the ashlar. Omit both.
GROUPS = (
    (BODY, _wall('Sophia','Facing')),
    (('GreatDome',), _wall('Drum','Facing')),
    (COURT, _wall('Atrium','Facing')),
    (SERVICE, _wall('Precinct')),
    (PALACE, _wall('Enclosure','Palace')),
    (('Weather_Bakehouse',), {'OldBrick':'Oven'}),
    (CRYPT, {'GroveVaultAshlar02':'Vault'}),
)


def assignments(world):
    """Resolve only explicit wall slots present in this campaign cut."""
    for models, slots in GROUPS:
        for model in models:
            rec=world['meshes'].get(model)
            if not rec:
                continue
            for slot,key in slots.items():
                if slot in rec['materials']:
                    metres=craft.BONDS[key].metres
                    if tuple(world['materials'][slot]['metres'])!=(metres,metres):
                        raise ValueError(f'Wall UV scale changed on {model}.{slot}')
                    yield model,slot,key


def register(world):
    """Add only required wall maps. Return {original_model: {slot: surface}}."""
    changes={}
    recipes={}
    maps={}
    for model,slot,key in assignments(world):
        base=PREFIX+key
        if base not in maps:
            # The ordinary district cache checks the recipe and all three
            # image digests. Keep this temporary table out of the city bake.
            saved=sw.surfaces.get(base)
            try:
                material(craft,key,base,craft.BONDS[key].pixels)
                rec=sw.surfaces[base]
                maps[base]={k:rec[k] for k in ('colorMap','normalMap','armMap')}
            finally:
                if saved is None:
                    sw.surfaces.pop(base,None)
                else:
                    sw.surfaces[base]=saved
        # Reuse only the new maps across these variants. Preserve the
        # calibrated per-slot colour and Unreal weathering flag exactly.
        name=base+{'PaleBrick':'Pale', 'FiredPatch':'Fired'}.get(slot,'')
        source=world['materials'][slot]
        recipes[name]={**source, **maps[base]}
        changes.setdefault(model,{})[slot]=name
    world['materials'].update(recipes)
    return changes
