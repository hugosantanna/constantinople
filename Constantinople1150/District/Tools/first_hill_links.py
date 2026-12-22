"""Connect the resident loft, the Milion and the imperial landing for walk tests."""
import json
import math

from campaign import DEST
from riding_path import approach
from stonework import TESTS, inspection, stop


def section(name, first, last):
    """Select an authored stretch in either direction. Keep its floor heights."""
    rows = json.loads((TESTS / (name + '.json')).read_text('utf-8-sig'))['stops']
    names = [row[0] for row in rows]
    if names.count(first) != 1 or names.count(last) != 1:
        raise ValueError(f'Check the endpoints of {name} from {first} to {last}')
    a, b = names.index(first), names.index(last)
    leg = rows[min(a, b):max(a, b) + 1]
    if any(row[7] for row in leg[1:]):
        raise ValueError(f'{name} has a second placement')
    return [(name + '_' + row[0], *row[1:4]) for row in (leg if a < b else reversed(leg))]


def route(name, points, dusk=False):
    """Only the first step places the visitor. Every other step uses gameplay collision."""
    result = []
    distance = 0.
    for i, (label, x, y, z) in enumerate(points):
        if i:
            gap = math.dist((x, y), points[i - 1][1:3])
            if not .2 < gap < 55.:
                raise ValueError(f'Check the join at {name} {label} ({gap:.2f} m)')
            distance += gap
        _, a, b, _ = points[i + 1] if i + 1 < len(points) else points[i - 1]
        yaw = math.degrees(math.atan2(b - y, a - x))
        prefix = '_' if i % 10 and i + 1 < len(points) else ''
        result.append(stop(f'{prefix}{i:03d}{label}', x, y, z, -5., yaw, .32, i == 0, dusk))
    inspection(name, result)
    print(f'{name}   {len(result)} stops   {distance:.1f} m planned')


def palace_round_trip():
    """Leave the church, visit the palace, lap the arena and return on foot."""
    palace = section('ChalkeToCourt', 'View000', '_Step014')
    street = section('EastCoast', 'Clerks_48', 'Clerks_50')
    street += section('Headway', 'North', 'Start')
    street += section('SideWalk', '_Main', 'Overhang')
    street += section('Exchange', 'ToWest', 'Stalls')
    path = palace + palace[-2::-1] + street
    # MarketGate and Racecourse share the west track. On exit the gate
    # view already stands on the setts, facing the lane into the market.
    path += section('MarketGate', 'Market', 'West')
    path += section('Racecourse', 'AtTheStand', 'GateView')
    path += section('GateMarket', 'Lane', 'Exchange')
    path += street[-2::-1] + palace[:1]

    # Bound the distance between checks on the long arena straights.
    # These intermediate stops stay on the original line and never teleport.
    points = [path[0]]
    for start, end in zip(path, path[1:]):
        steps = math.ceil(math.dist(start[1:3], end[1:3]) / 20.)
        for j in range(1, steps):
            xyz = [a + (b - a) * j / steps for a, b in zip(start[1:], end[1:])]
            points.append((f'{end[0]}_Approach{j}', *xyz))
        points.append(end)
    return points


def build(scene):
    # Leave the shop on the same paving used by the arriving donkey. At
    # the fork, take the dyers' street uphill and skirt the north portico.
    pier = approach(scene)
    fork = [row[0] for row in pier].index('Fork')
    city = section('HomeWalk', 'Loft', 'Street')
    if pier[-1][0] != 'House' or math.dist(pier[-1][1:], city[-1][1:]) > .25:
        raise ValueError('The rider and the pedestrian no longer meet at Vines Lane')
    city.extend(reversed(pier[fork:-1]))
    city += section('ManganaWalk', '_Bend', 'North')
    city += section('NorthWalk', 'Steps', '_Turn')
    city += section('Artisans', 'West', 'Alley')
    city += section('Trades', 'Courts_34', 'Courts_34')
    city += section('Trades', 'Homes_14', 'Market_11')
    city += section('Headway', 'Start', 'Mile')

    # The two legs share the exact Milion stop. Follow the south side of
    # Hagia Sophia to the palace, gardens and imperial landing.
    sea = section('Headway', 'Mile', 'North')
    sea += section('EastCoast', 'Clerks_50', 'Clerks_48')
    sea += section('FirstHillToSea', 'View000', 'View139')
    route('HomeToMilion', city)
    route('MilionToHome', city[::-1], True)
    route('MilionToSea', sea)
    route('SeaToMilion', sea[::-1], True)
    route('PalaceRoundTrip', palace_round_trip())


if __name__ == '__main__':
    build(json.loads((DEST / 'world.json').read_bytes()))
