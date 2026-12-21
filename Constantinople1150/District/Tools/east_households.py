"""Working households of the East gardens in the First Hill overlay only.

Call prepare after clipping the study and before generating shell blockers.
Call build after quay_street and before exporting the unified street roster.
"""
from collections import Counter
import stonework as sw

from east_households_plan import survey, VISITS, parcel


def prepare(world):
    """Replace only the exact model and original joinery at each address."""
    lots,_ = survey()
    expected = {}
    for i,v in enumerate(lots):
        if i not in VISITS and v['levels']:
            continue
        model = v['model']
        pose = tuple(round(k,4) for k in v['pose'])
        expected[model,pose] = i
        if model.startswith('QuarterHome'):
            expected[model.replace('QuarterHome','QuarterJoinery'),pose] = i
    kept = []
    removed = []
    for row in world['actors']:
        name = row[0]
        if name.startswith('Quarter'):
            key = name,tuple(round(k,4) for k in row[1:8])
            if key in expected:
                removed.append(expected.pop(key))
                continue
        kept.append(row)
    if expected:
        raise ValueError('Missing East household shells or joinery '+str(expected))
    world['actors'] = kept
    return dict(homes=len(VISITS),gardens=10,private=96-len(VISITS),actors=len(removed))


def build(world,street):
    import east_households_courts as courts
    import east_households_rooms as rooms
    from east_households_lanes import Lanes, paving
    import east_households_life as life
    from east_households_checks import review
    lots,roads = survey()
    start = len(sw.chunks)
    base = len(street.records)
    lanes = Lanes(lots,roads)
    retired = lanes.remove_clutter(world)
    from east_households_support import fittings
    grounded = fittings(world)
    paving(lanes)
    import east_households_verges as verges
    pockets = verges.build(world,lots,lanes)
    ridges = rooms.build(lanes)
    sites = courts.build(lots,lanes,street)
    for row in sw.chunks[start:]:
        if row[-1] in ('HillShutterL','HillShutterR'):
            street.hinges.append((*row[1:4],-1 if row[-1].endswith('L') else 1))
    life.add(lanes,street)
    counts = Counter(row[-1] for row in sw.chunks[start:] if row[-1])
    rows = street.records[base:]
    work = Counter(a.opening for a in lanes.homes)
    summary = dict(types=dict(work),devices=dict(counts),groundedYards=grounded,
                   secondaryMetres=round(lanes.length,2),returns=len(pockets),day=len(rows),
                   night=sum(not r['day'] for r in rows),
                   moving=sum(len(r['points'])>1 for r in rows))
    world['eastHouseholds'] = summary
    homes = []
    for a,v in zip(lanes.homes,lots,strict=True):
        i = a.u
        row = dict(address=i,seed=v['seed'],opening=a.opening,
                   purpose=a.service,levels=a.levels,at=a.at(),yaw=a.yaw,
                   lot=list(parcel(v).exterior.coords)[:-1])
        if i in lanes.entries:
            row['approach'] = list(lanes.entries[i].coords)
        if i in ridges:
            row['ridge'] = ridges[i]
        homes.append(row)
    review(lanes,summary)
    sw.emit(sw.OUT/'Campaign'/'EastHouseholds.json',
            dict(summary=summary,plots=homes,sites=sites,people=rows,
                 displacedDressing=retired,shiftedRoses=lanes.moved,returns=pockets))
    print('East households',summary)
    return summary


def walks():
    """Traversals in district metres for the combined palace checks."""
    from east_households_plan import LINKS
    from east_households_lanes import Lanes
    from east_households_life import along
    from east_households_courts import yard
    lanes = Lanes(*survey())
    portico = yard('portico')
    # The first point on each approach is a street head, never a spawn
    # inside a private building or beyond the shared city border.
    routes = {
        'EastHerbRow': ((293.421,304.49),(301.9,306.5),(325.84,318.72),
                        (326.,315.8),(327.8,299.5),(328.4,293.9),(330.57,294.1)),
        'EastUpperLane': LINKS[1][1],
        # Take the public side of the paving past the deliveries. The porter
        # uses the inner side of this same opening beside the cloth bench.
        'EastStudio': ((300.934,356.48),(300.5,366.1),(299.5,379.2),
                       (305.83,375.32),(319.46,375.54),(323.47,381.92),
                       (322.61,385.14),(322.07,388.5),(327.,390.8),(332.1,391.3)),
        'EastLoaves': ((291.062,399.506),(299.4,401.7),(305.1,403.7),
                       (320.33,410.58),(322.27,412.02),(318.94,424.79),
                       (317.65,430.69),(319.,431.13)),
        'EastWreaths': ((264.641,451.447),(283.5,453.86),(316.1,459.3),
                        (344.,466.9),(352.51,469.19),(353.55,462.06),(354.24,463.09)),
        'EastFruitWalk': ((277.9,479.6),(284.3,489.),(281.8,496.9),
                          (285.92,505.79),(294.51,512.21),(297.63,507.33),
                          (304.19,511.36),portico.pt(-3.12,.67,0.)[:2],
                          portico.pt(.02,.364,0.)[:2],(318.97,512.71),
                          (325.57,509.54),(330.47,507.54)),
        'EastNursery': ((239.981,499.943),(254.2,506.9),*LINKS[35][1]),
        'EastWaterWalk': ((220.612,538.006),*LINKS[36][1]),
        'EastFigWalk': ((203.22,572.207),(216.2,577.7),*LINKS[37][1],
                        (240.6,629.),(230.3,633.8)),
        'EastGardenWell': ((171.508,605.573),(179.7,609.2),(177.5,617.8),
                           (181.5,626.4),(188.,630.4),(194.2,632.2),
                           (192.7,637.6),(194.31,640.4)),
    }
    return {name:along(lanes,pts) for name,pts in routes.items()}
