"""Food yards on the east of Daphne. Placement is interpretive.

The campaign loads the palace finishes before build(). The life pass can
be made independently and appends only to the existing street roster.
"""
from east_kitchens_levels import HIGH, LOW, GALLERY, WINE, STORES, WEST, SOUTH, NORTH, EAST


def walks():
    """Every marked change of slope has an absolute elevation."""
    from east_kitchens_house import walk
    from east_kitchens_bridge import walk as reception
    return dict(
        KitchenReception=reception(),
        KitchenLodging=walk(),
        KitchenOvens=[(38.,274.9,HIGH),(38.,265.,HIGH),(38.,255.608,HIGH)],
        KitchenPantry=[(37.92,317.,HIGH),(27.,317.,HIGH),(27.,325.,HIGH),
                       (27.,328.6,WINE),(27.,338.209,WINE),(32.475,338.209,WINE),
                       (32.475,342.547,WINE),(32.475,347.807,WINE),(34.699,347.807,WINE)],
        KitchenGarden=[(37.92,291.2,HIGH),(49.6,291.2,HIGH),(65.,291.2,HIGH)],
        KitchenProduce=[(65.,274.9,HIGH),(69.97,279.42,HIGH),(69.97,283.836,HIGH),
                        (80.213,283.836,HIGH),(80.213,290.73,HIGH)],
        KitchenStreet=[WEST,(27.,274.9,HIGH),(38.,274.9,HIGH),(54.,274.9,HIGH),
                       (65.,274.9,HIGH),(65.,290.,HIGH),(65.,303.6,HIGH),
                       (65.,307.784,-1.987),(65.,309.186,-1.987),(65.,313.37,LOW),
                       (65.,317.,LOW),(65.,342.,LOW),SOUTH],
        KitchenDelivery=[NORTH,(100.61,246.,GALLERY),(98.29,249.432,GALLERY),
                         (98.29,260.2,GALLERY),(94.87,260.2,GALLERY),
                         (87.084,260.2,-3.817),(85.136,260.2,-3.817),
                         (77.35,260.2,HIGH),(65.,260.2,HIGH),(65.,274.9,HIGH)],
        KitchenStores=[EAST,(99.78,317.,STORES),(94.87,317.,STORES),
                       (78.55,317.,LOW),(65.,317.,LOW),(53.4,317.,LOW),
                       (40.,317.,HIGH),(37.92,317.,HIGH),(37.92,303.6,HIGH),
                       (37.92,274.9,HIGH)],
        KitchenPortico=[(98.29,260.2,GALLERY),(98.29,266.9,GALLERY),
                        (91.422,266.9,GALLERY),(91.422,303.6,GALLERY),
                        (97.438,313.37,STORES),(97.438,317.,STORES)],
        KitchenWine=[(98.31,317.,STORES),(98.31,320.63,STORES),
                     (98.31,325.82,-8.113),(99.617,328.93,-8.113),
                     (99.617,340.06,LOW),(99.617,345.86,LOW),
                     (65.,345.86,LOW)],
    )


def build(world):
    import stonework as sw
    import east_kitchens_levels as site
    from east_kitchens_hearth import bakehouse
    from east_kitchens_yards import above, below
    from east_kitchens_house import lodging
    import east_kitchens_bridge as bridge
    start=len(sw.chunks)
    base=len(sw.lights)
    site.build()
    bakehouse(world)
    above()
    lodging()
    below()
    bridge.build()
    placed=sw.chunks[start:]
    return dict(west=WEST,south=SOUTH,service=NORTH,stores=EAST,magnaura=bridge.DOOR,
                placements=len(placed),lights=len(sw.lights)-base,walks=list(walks()))


def add(world,street):
    from east_kitchens_life import add as cast
    return cast(world,street)
