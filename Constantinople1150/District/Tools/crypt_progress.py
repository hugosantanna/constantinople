"""Check the four-guardian descent and a Bell Vault to Daphne save upgrade."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from crypt_receipt import GOODS, RACK, read_take, require, unique_keys, unlinked
from daphne_receipt import FIRST, LOAD, WEST, local_file
from yard_balance import GROUP

GUARDIANS = ('keeper', 'sentinel', 'ferryman', 'sentinel')
PRIZES = ('axe', 'longbow', 'emberblade', 'froststaff')
# Serial one. Floor, slot, count, layout, theme, boss, coffer, kills, cumulative goods.
DEEP = [
    (1, 0, 2, 7, 1, 0, 0, 1, 1, 2, 0, 0), (1, 1, 2, 12, 1, 1, 0, 2, 2, 5, 1, 1),
    (2, 0, 2, 6, 2, 0, 0, 4, 3, 7, 1, 1), (2, 1, 2, 3, 2, 1, 0, 5, 4, 11, 2, 2),
    (3, 0, 3, 5, 3, 0, 0, 8, 6, 16, 2, 2), (3, 1, 3, 10, 3, 0, 0, 11, 8, 21, 2, 2),
    (3, 2, 3, 3, 3, 1, 0, 12, 10, 26, 3, 3), (4, 0, 3, 2, 0, 0, 0, 15, 12, 32, 3, 3),
    (4, 1, 3, 11, 0, 0, 0, 18, 14, 37, 3, 3), (4, 2, 3, 8, 0, 1, 0, 19, 16, 42, 4, 4),
]
SHORT = [DEEP[0], (1, 1, 2, 9, 1, 1, 1, 2, 3, 7, 2, 1), (2, 0, 2, 6, 2, 0, 0, 4, 4, 9, 2, 1)]


def walk(lines, frames, deep, carry):
    """Match the exact native events in order, allowing timings to vary."""
    marks = re.compile(r'\s*(?:UI map|PASS|FAILED|daphne|crypt|complete)\b', re.I)
    path = re.compile(r'daphne path [0-9]{1,4} stop=[123] at=.+ target=.+ left=[0-9]+')
    events = (s for s in lines if marks.match(s) and not (carry and path.fullmatch(s)))
    frame = 0

    def expect(pattern):
        match = re.fullmatch(pattern, next(events, ''))
        require(match, f'Missing or unexpected event. Expected {pattern}')
        return match

    def steps(*labels):
        nonlocal frame
        for label in labels:
            at = int(expect(r'PASS ([0-9]{1,4}) crypt ' + label)[1])
            require(frame < at < frames, f'Invalid frame for {label}')
            frame = at

    expect('UI map v1 FirstHill')
    expect('PASS 0 crypt resident upstairs')
    if carry:
        after = 'weapon=(?i:froststaff) rank=1 iron=1 silver=6 amber=1 bells=1'
        expect('PASS 0 crypt bell vault chest reloaded')
        expect('daphne carry loaded weapon=(?i:longsword) rank=2 iron=3 silver=9 amber=2 bells=1')
        expect('PASS 0 crypt palace trail graph')
        expect('daphne seed=1150 rich=0 retreat=0 load=1')
        steps('home chest available', 'guardian bell permits rime', 'rime forged without spending bell', 'equipped at home')
        expect(f'PASS {frame} crypt rime equipped and saved')
        expect('daphne carry equipped ' + after)
        steps('palace stair', 'walked down to workshop', 'winch unlatched')
        expect(f'daphne puzzle {frame} {WEST.puzzle}')
        steps('winch balanced', 'route selected', 'landmark on foot')
        expect(f'daphne landmark {frame} room={WEST.landmark}')
        steps('palace briefing and patrol')
        fight = expect(fr'daphne fight {frame} metres=([0-9]{{1,4}}\.[0-9]{{2}}) layout=10 foes=1 rooms=2')
        require(float(fight[1]) >= 42, 'Short palace walk')
        steps('map before descent', 'workshop pause', 'first encounter', 'rime cleared west patrol')
        expect(f'PASS {frame} crypt room loot at risk')
        expect(fr'crypt room {frame} floor=1 slot=0 count=2 layout=10 theme=0 boss=0 treasure=0 kills=1 '
               r'hp=[0-9]{1,3}\.[0-9] iron=1 silver=2 amber=0 bells=0')
        steps('reach chosen station')
        expect(f'crypt choice {frame} station=2')
        steps('lost satchel', 'safe workshop landing', 'loft after expedition', 'workshop chest saved')
        expect(f'PASS {frame} crypt rime and bell kept after death')
        expect('daphne carry home ' + after)
        expect(f'PASS {frame} crypt chest protected after death')
        steps('home travel controls', 'home quit confirmation')
    else:
        expect('PASS 0 crypt fresh chest')
        steps('chest controls', 'longsword selected', 'loft input restored', 'south wing', 'landing on foot',
              'briefing and fitted weapon', 'map before descent', 'expedition display options',
              'no practice kit changes', 'pause in the crypt', 'first encounter')
        rooms = DEEP if deep else SHORT
        for i, (floor, slot, count, layout, theme, boss, rich, kills, iron, silver, amber, bells) in enumerate(rooms):
            at = int(expect(r'crypt room ([0-9]{1,4}) ' + f'floor={floor} slot={slot} count={count} layout={layout} '
                            f'theme={theme} boss={boss} treasure={rich} kills={kills} ' + r'hp=[0-9]{1,3}\.[0-9] '
                            f'iron={iron} silver={silver} amber={amber} bells={bells}')[1])
            require(frame < at < frames, 'Room out of order')
            frame = at
            if boss:
                if deep:
                    expect(f'PASS {at} crypt guardian defeated')
                    expect(f'crypt guardian {at} floor={floor} kind=(?i:{GUARDIANS[floor-1]}) layout=v2')
                expect(f'PASS {at} crypt boss weapon at risk')
                prize = PRIZES[floor-1] if deep else 'staff'
                expect(f'crypt drop {at} weapon=(?i:{prize})')
            expect(f'PASS {at} crypt room loot at risk')
            if i == 0:
                steps('preview doors safely', 'resume at doors')
            steps('reach chosen station')
            station = 1 if i == len(rooms)-1 else 3 if not deep and i == 0 else 2
            expect(f'crypt choice {frame} station={station}')
        steps('four guardians banked at stairs' if deep else 'banked at stairs', 'loft after expedition',
              'inspect home chest', 'four trophies saved at home' if deep else 'forge paid once',
              'beside the chest', 'use physical chest')
    steps('ready to leave again')
    expect('PASS expedition walk')
    expect('complete=1')
    require(next(events, None) is None and lines[-1] == 'complete=1', 'Trailing evidence')


def take(root, group, commit, *, deep=False, carry_build=None):
    carry = carry_build is not None
    shot = LOAD if carry else FIRST
    folder = Path(group, shot)
    meta = local_file(root, folder / 'run.json')
    run = json.loads(meta.read_text('utf-8-sig'), object_pairs_hook=unique_keys)
    request, evidence = run['request'], run['evidence']
    require(isinstance(request, dict) and isinstance(evidence, dict), f'Invalid request for {folder}')
    if deep or carry:
        require({'crypt_deep', 'daphne_carry', 'daphne_seed', 'daphne_risk', 'daphne_retreat'} <= request.keys(),
                f'Missing Daphne flags in {folder}')
    frames, seed = request['frames'], request.get('daphne_seed', 0)
    require(type(frames) is int and 600 <= frames <= 3600 and (not deep or frames == 3600)
            and request['expedition_walk'] is False and request.get('crypt_deep', False) is deep
            and request.get('daphne_carry', False) is carry and type(seed) is int and seed == (WEST.seed if carry else 0)
            and request.get('daphne_risk', False) is False and request.get('daphne_retreat', False) is False,
            f'Wrong request for {folder}')
    # read_take validates the two Bell Vault builds. The palace must reuse that exact D build.
    require(type(evidence['pass_lines']) is int and type(evidence['failed_lines']) is int and
            type(run['schema']) is int and type(run['exit_code']) is int and not run.get('error') and
            not evidence.get('read_error') and run['target'] == 'packaged' and
            (not carry or run['build'] == carry_build), f'Invalid shipping receipt for {folder}')
    local_file(root, folder / 'Saved/DistrictReview/Yard' / folder / 'result.txt')
    for slot in 'AB':
        local_file(root, folder / f'Saved/ManganaExpeditions/Chest{slot}.sav')
    build, lines, slots = read_take(root / group, shot, expected_commit=None if carry else commit)
    require(build == run['build'] and evidence['pass_lines'] == sum(s.startswith('PASS ') for s in lines),
            f'Inconsistent evidence for {folder}')
    walk(lines, frames, deep, carry)
    return build, slots


def audit(deep, carry, yard, from_commit, to_commit):
    require(all(GROUP.fullmatch(g) for g in (deep, carry)) and deep.casefold() != carry.casefold(),
            'Use two distinct Yard group names')
    require(all(re.fullmatch('[0-9a-f]{40}', c) for c in (from_commit, to_commit)) and from_commit != to_commit,
            'Use two distinct full lowercase Git hashes')
    unlinked(yard)
    root = yard.resolve(strict=True)
    d, four = take(root, deep, to_commit, deep=True)
    c, bell = take(root, carry, from_commit)
    require(c['shipping_sha256'] != d['shipping_sha256'], 'Upgrade requires distinct shipping binaries')
    _, palace = take(root, carry, to_commit, carry_build=d)

    def ranks(*prizes, longsword=1):
        return [1, longsword] + [int(name in prizes) for name in RACK[2:]]

    def revisions(slots):
        return {key: slots[key]['revision'] for key in 'AB'}

    # Both runs equip the longsword (A1), depart (B2) and bank once (A3).
    empty = dict(revision=2, departure=1, deposit=0, returns=0, floor=0, equipped=1,
                 chest=[0]*4, receipt=[0]*4, ranks=ranks())
    deposit = dict(empty, revision=3, deposit=1, returns=1)
    deep_bank = dict(deposit, floor=4, chest=[16, 42, 4, 4], receipt=[16, 42, 4, 4], ranks=ranks(*PRIZES))
    require(four == dict(A=deep_bank, B=empty), 'Wrong deep deposit or spare departure')
    bank = dict(deposit, floor=2, chest=[4, 9, 2, 1], receipt=[4, 9, 2, 1], ranks=ranks('staff'))
    forge = dict(bank, revision=4, chest=[3, 9, 2, 1], ranks=ranks('staff', longsword=2))
    require(bell == dict(A=bank, B=forge), 'Wrong original deposit or longsword spend')
    # A5 forges the staff, B6 equips it, A7 departs. Defeat writes neither slot.
    equipped = dict(forge, revision=6, chest=[1, 6, 1, 1], ranks=ranks('staff', 'froststaff', longsword=2), equipped=10)
    require(palace == dict(A=dict(equipped, revision=7, departure=2), B=equipped),
            'Wrong staff purchase, saved equipment or post-defeat balance')
    return dict(from_commit=from_commit, from_binary=c['shipping_sha256'],
                to_commit=to_commit, to_binary=d['shipping_sha256'],
                deep=dict(group=deep, guardians=GUARDIANS, prizes=PRIZES, revisions=revisions(four),
                          stored=dict(zip(GOODS, four['A']['chest']))),
                carry=dict(group=carry, equipped=RACK[palace['A']['equipped']],
                           previous=revisions(bell), revisions=revisions(palace),
                           stored=dict(zip(GOODS, palace['A']['chest']))))


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument('--yard-root', type=Path, required=True)
    for name in ('deep', 'carry', 'from-commit', 'to-commit'):
        cli.add_argument('--' + name, required=True)
    cli.add_argument('--json', action='store_true')
    args = cli.parse_args(argv)
    try:
        proof = audit(args.deep, args.carry, args.yard_root, args.from_commit, args.to_commit)
    except (ValueError, OSError, TypeError, KeyError, RecursionError) as error:
        cli.error(str(error))
    if args.json:
        print(json.dumps(proof))
    else:
        print('PASS', args.deep, *proof['deep']['guardians'], proof['deep']['stored'])
        print('PASS', args.carry, proof['carry']['equipped'], proof['carry']['stored'])


if __name__ == '__main__':
    main()
