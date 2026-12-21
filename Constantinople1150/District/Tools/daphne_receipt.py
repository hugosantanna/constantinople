"""Verify the five packaged Yard.ps1 takes in Docs/DaphnePlaytest.md.

Run from District with Tools/daphne_receipt.py --west PalaceWest --south
PalaceSouth --retreat PalaceRetreat. Only disposable Yard groups are inputs.
"""
from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass
import json
from pathlib import Path
import re
import stat

from crypt_receipt import GOODS, RACK, read_take, require
from yard_balance import GROUP, ROOT


@dataclass(frozen=True)
class Route:
    seed: int
    risk: bool
    puzzle: str
    landmark: int
    layout: int
    rooms: int
    foes: int
    goods: tuple[int, ...]


# First-room observations for the two fixed rolls in DaphnePlaytest.md.
WEST = Route(1150, False, 'goal=8 weights=3,6,5', 3, 10, 2, 1, (1, 2, 0, 0))
SOUTH = Route(1151, True, 'goal=11 weights=5,7,4', 7, 12, 3, 3, (2, 4, 1, 0))
FIRST, LOAD = 'TestExpedition', 'TestExpeditionLoad'


def local_file(root, relative):
    """Reject links at every level before read_take opens any test slot."""
    path = root
    for part in relative.parts:
        path /= part
        info = path.lstat()
        reparse = getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        require(not stat.S_ISLNK(info.st_mode) and not reparse, f'Linked path in Yard evidence: {relative}')
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, f'Expected a private file: {relative}')
    return path


def unique(pairs):
    require(len({key.casefold() for key, _ in pairs}) == len(pairs), 'Ambiguous run.json keys')
    return dict(pairs)


def receipt(root, group, shot, route, retreat):
    # Check the request before consulting any chest. Reuse read_take for the
    # group, shot, result path, digest, success and binary record checks.
    take = Path(group, shot)
    metadata = local_file(root, take / 'run.json')
    run = json.loads(metadata.read_text('utf-8-sig'), object_pairs_hook=unique)
    request, build, evidence = run['request'], run['build'], run['evidence']
    require(type(run['schema']) is int and type(run['exit_code']) is int and
            type(evidence['failed_lines']) is int and type(evidence['pass_lines']) is int and
            not run.get('error') and not evidence.get('read_error'), 'Invalid Yard receipt')
    require(type(request['daphne_seed']) is int and request['daphne_seed'] == route.seed and
            request['daphne_risk'] is route.risk and request['daphne_retreat'] is retreat and
            request['expedition_walk'] is False, 'Wrong Daphne seed, route or retreat request')
    frames = request['frames']
    require(type(frames) is int and 600 <= frames <= 3600, 'Invalid expedition frame count')
    executable = {'packaged': 'Regia-Win64-Shipping.exe', 'launcher': 'Regia.exe'}
    require(run['target'] in executable and build['executable'] == executable[run['target']] and
            re.fullmatch('[0-9a-f]{64}', build['executable_sha256']) and
            re.fullmatch('[0-9a-f]{64}', build['shipping_sha256']) and
            build.get('editor_module_sha256') is None, 'Expected a packaged shipping build')
    if run['target'] == 'packaged':
        require(build['executable_sha256'] == build['shipping_sha256'], 'Wrong shipping executable')
    require(build.get('level', 'FirstHill') == 'FirstHill' and
            ((build['stamp'] == 'missing' and build.get('git_commit') is None) or
             (build['stamp'] == 'verified' and re.fullmatch('[0-9a-f]{40}', build['git_commit']))),
            'Mismatched First Hill package stamp')

    local_file(root, take / 'Saved/DistrictReview/Yard' / take / 'result.txt')
    for slot in 'AB':
        local_file(root, take / f'Saved/ManganaExpeditions/Chest{slot}.sav')
    actual, lines, slots = read_take(root / group, shot)
    require(actual == build and evidence['pass_lines'] == sum(s.startswith('PASS ') for s in lines),
            'Inconsistent build or pass count')
    renderer = run.get('renderer')
    iron = request.get('iron', False)
    require(type(iron) is bool, 'Invalid interface request')
    if iron or renderer is not None:
        require(renderer in ('nullrhi', 'offscreen') and
                request.get('logic_only') is (renderer == 'nullrhi'), 'Inconsistent renderer')
    walk(lines, frames, route, shot == LOAD, retreat, renderer, iron)
    return build, slots


def walk(lines, frames, route, loading, retreat, renderer=None, iron=False):
    """Follow DaphneWalk.cpp in order, tying detail lines to their check frames."""
    # Ignore optional rendering and acoustics diagnostics. Reject extra,
    # repeated or contradictory expedition events even with a fresh digest.
    markers = re.compile(r'\s*(?:UI map|PASS|FAILED|daphne|crypt|complete)\b', re.I)
    # The path sampler uses DaphneTrail::EStop, distinct from room IDs.
    destination = 5 if route.risk else 3
    sample = re.compile(fr'daphne path [0-9]{{1,4}} stop=[12{destination}] at=.+ target=.+ left=[0-9]+')
    events = deque(line for line in lines if markers.match(line) and not sample.fullmatch(line))
    frame = 0

    def expect(pattern):
        matched = re.fullmatch(pattern, events.popleft() if events else '')
        require(matched, f'Missing, repeated or unexpected event. Expected {pattern}')
        return matched

    def step(label, *, same_frame=False):
        nonlocal frame
        at = int(expect(r'PASS ([0-9]{1,4}) crypt ' + label)[1])
        require((at == frame if same_frame else frame < at < frames), f'Invalid frame for {label}')
        frame = at
        return at

    expect('UI map v1 FirstHill')
    step('resident upstairs', same_frame=True)
    step('palace chest reloaded' if loading else 'fresh chest', same_frame=True)
    step('palace trail graph', same_frame=True)
    rich = int(route.risk)
    expect(f'daphne seed={route.seed} rich={rich} retreat={int(retreat)} load={int(loading)}')
    step('home chest available')
    step('equipped at home')
    step('palace stair')
    step('walked down to workshop')
    # Older takes have no input label. Rendered Iron already exercised
    # the pointer before the pilot started labelling the input device.
    rendered = renderer == 'offscreen'
    coffer = route.risk and not loading
    labelled = bool(events and events[0].startswith('daphne winch input='))
    if labelled:
        require(renderer is not None, 'Winch input without renderer')
        device = 'pad' if loading else 'pointer' if rendered and coffer else 'keyboard'
        expect(f'daphne winch input={device} renderer={"rendered" if rendered else "null"}')
    at = step('winch unlatched')
    expect(f'daphne puzzle {at} {route.puzzle}')
    old_clicks = events and re.fullmatch(r'PASS \d+ crypt pointer winch language', events[0])
    pointer = coffer and rendered and (iron or labelled or bool(old_clicks))
    if pointer:
        step('pointer winch language')
        step('pointer winch language')
        step('right click frees cursor')
        step('reopen winch with cursor')
        step('pointer next lever')
        step('pointer previous lever')
    step('winch balanced')
    if pointer:
        step('pointer selected without committing')
    step('route selected')
    if pointer:
        step('hover preserves chosen route', same_frame=True)
        step('pointer confirm restores play')
    at = step('landmark on foot')
    expect(f'daphne landmark {at} room={route.landmark}')
    at = step('palace briefing and patrol')
    fight = expect(f'daphne fight {at} ' + r'metres=([0-9]{1,4}\.[0-9]{2}) '
                   f'layout={route.layout} foes={route.foes} rooms={route.rooms}')
    require(float(fight[1]) >= 42, 'Short palace walk')
    step('map before descent')
    step('workshop pause')
    step('first encounter')
    at = step('room loot at risk')
    goods = ' '.join(f'{key}={amount}' for key, amount in zip(GOODS, route.goods))
    expect(f'crypt room {at} floor=1 slot=0 count={route.rooms} layout={route.layout} theme=0 '
           f'boss=0 treasure={rich} kills={route.foes} ' + r'hp=[0-9]{1,3}\.[0-9] ' + goods)
    if retreat:
        step('retreat confirmation')
    else:
        at = step('reach chosen station')
        expect(f'crypt choice {at} station={2 if loading else 1}')
        step('lost satchel' if loading else 'banked at stairs')
    step('safe workshop landing')
    step('loft after expedition')
    step('workshop chest saved')
    if retreat or loading:
        step('chest protected after retreat' if retreat else 'chest protected after death', same_frame=True)
    step('guardian bell required at forge')
    step('home travel controls')
    step('home quit confirmation')
    step('ready to leave again')
    expect('PASS expedition walk')
    expect('complete=1')
    require(not events and lines[-1] == 'complete=1', 'Trailing expedition evidence')


def audit(west, south, retreat, yard=ROOT / 'Checks/Yard'):
    require(all(GROUP.fullmatch(name) for name in (west, south, retreat)) and
            len({name.casefold() for name in (west, south, retreat)}) == 3,
            'Supply three distinct Yard group names')
    root = yard.resolve(strict=True)
    # New profile: A1 equips the longsword, B2 records departure, A3 banks
    # the first room. The separate death take writes only B4 on departure.
    equipped = dict(revision=1, departure=0, deposit=0, returns=0, floor=0,
                    chest=[0] * 4, receipt=[0] * 4, ranks=[1, 1] + [0] * (len(RACK) - 2), equipped=1)
    departed = dict(equipped, revision=2, departure=1)
    result = {}
    package = None
    for name, group, route in [('west', west, WEST), ('south', south, SOUTH), ('retreat', retreat, SOUTH)]:
        leaving = name == 'retreat'
        try:
            build, first = receipt(root, group, FIRST, route, leaving)
            if package is None:
                package = build
            require(package == build, 'Mixed package builds')
            goods = list(route.goods)
            bank = dict(departed, revision=3, deposit=1, returns=1, floor=1, chest=goods, receipt=goods)
            if leaving:
                require(not any(p.name.casefold() == LOAD.casefold() for p in (root / group).iterdir()),
                        'Retreat group must not include a reload')
                require(first == {'A': equipped, 'B': departed}, 'Retreat changed a slot or credited loot')
                final = first['B']
            else:
                require(first == {'A': bank, 'B': departed}, 'Expected one first-room deposit and its departure')
                other, second = receipt(root, group, LOAD, route, False)
                require(build == other, 'Mismatched reload build')
                require(second == {'A': bank, 'B': dict(bank, revision=4, departure=2)},
                        'Reload or death changed the receipt, equipment or banked loot')
                final = second['B']
            result[name] = dict(group=group, seed=route.seed, landmark=route.landmark,
                                at_risk=dict(zip(GOODS, goods)), stored=dict(zip(GOODS, final['chest'])),
                                returns=final['returns'], equipped=RACK[final['equipped']])
        except (OSError, KeyError, TypeError, RecursionError, ValueError) as error:
            raise ValueError(f'{group}: {error}') from error
    return dict(binary=package['shipping_sha256'], **result)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for path in ('west', 'south', 'retreat'):
        cli.add_argument('--' + path, required=True, metavar='GROUP')
    cli.add_argument('--yard-root', type=Path, default=ROOT / 'Checks/Yard')
    cli.add_argument('--json', action='store_true')
    args = cli.parse_args()
    try:
        proof = audit(args.west, args.south, args.retreat, args.yard_root)
    except (ValueError, OSError) as error:
        cli.error(str(error))
    if args.json:
        print(json.dumps(proof))
    else:
        print('PASS Daphne 1150 west and 1151 south deposits, reloads, deaths and retreat')
        for route in ('west', 'south', 'retreat'):
            print(proof[route]['group'], proof[route]['stored'])


if __name__ == '__main__':
    main()
