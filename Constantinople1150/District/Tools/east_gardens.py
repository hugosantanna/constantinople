"""Palace downhill from the older apartments, First Hill campaign only."""


def build(world):
    import monastery_garden
    import east_magnaura, east_peristyle, east_sigma, east_orchards, east_nea, east_gold, east_loggia
    import east_watch, east_grove, east_kitchens, east_slopes, east_enclosure, east_porphyra
    import east_hawsers, east_westwood, east_westhill, east_bread, east_elysium
    monastery_garden.plants()
    districts=(east_magnaura, east_peristyle, east_sigma, east_orchards, east_nea, east_gold,
               east_loggia, east_watch, east_grove, east_kitchens, east_slopes, east_enclosure,
               east_porphyra, east_hawsers, east_westwood, east_westhill,
               east_bread, east_elysium)
    return {m.__name__.removeprefix('east_'):m.build(world) for m in districts}


def populate(world,street):
    import east_magnaura, east_households, east_kitchens, east_slopes, east_work
    east_magnaura.add(world,street)
    east_kitchens.add(world,street)
    east_slopes.add(world,street)
    east_households.build(world,street)
    world['eastPalaceJobs']=east_work.add(world,street)
