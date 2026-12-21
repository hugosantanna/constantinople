"""Read both disposable expedition profiles. Never open a player's live chest."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import zlib

from yard_balance import GROUP, ROOT

# CryptStore::Transfer v1. The save rack order differs from the practice menu.
RACK = 'sword longsword axe mace staff spear bow longbow crossbow emberblade froststaff'.split()
GOODS = ('iron', 'silver', 'amber', 'bells')
RECORD = struct.Struct('<IIQ24iI')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def decode(raw):
    require(len(raw) == RECORD.size, 'Wrong chest record size')
    tag, version, revision, *v, checksum = RECORD.unpack(raw)
    require(tag == 0x544C564D and version == 1, 'Expected a version 1 MVLT chest')
    require(zlib.crc32(raw[:-4]) == checksum, 'Damaged chest checksum')
    require(revision > 0 and min(v) >= 0, 'Invalid revision or negative chest value')
    return dict(revision=revision, departure=v[0], deposit=v[1], returns=v[2], floor=v[3],
                chest=v[4:8], receipt=v[8:12], ranks=v[12:23], equipped=v[23])


def read_take(folder, shot):
    def file(name):
        path = (folder / shot / name).resolve(strict=True)
        require(path.is_relative_to(folder) and path.is_file(), 'Expected a file inside the test group')
        return path

    run = json.loads(file('run.json').read_text('utf-8-sig'))
    result = f'Saved/DistrictReview/Yard/{folder.name}/{shot}/result.txt'
    evidence = run['evidence']
    require(run['schema'] == 1 and run['status'] == 'passed' and run['exit_code'] == 0
            and run['group'] == folder.name and run['shot'] == shot and not evidence['failed_lines']
            and evidence['result'] == result, f'Expected a successful {shot} receipt')
    proof = file(result).read_bytes()
    require(sha256(proof).hexdigest() == evidence['result_sha256'], f'Changed {shot} report')
    lines = proof.decode('utf-8-sig').splitlines()
    require(lines.count('complete=1') == 1 and 'PASS expedition walk' in lines
            and not any(x.startswith('FAILED') for x in lines), f'Incomplete {shot} walk')
    saves = {}
    for key in 'AB':
        with file(f'Saved/ManganaExpeditions/Chest{key}.sav').open('rb') as stream:
            saves[key] = decode(stream.read(RECORD.size + 1))
    return run['build'], lines, saves


def audit(group, yard):
    require(GROUP.fullmatch(group), 'Use one Yard group name')
    base = yard.resolve(strict=True)
    folder = (base / group).resolve(strict=True)
    require(folder.parent == base and folder.name == group, 'Expected a local Yard group')
    build, log, first = read_take(folder, 'TestExpedition')
    resumed, again, second = read_take(folder, 'TestExpeditionLoad')
    binary = build.get('shipping_sha256') or build.get('editor_module_sha256') or ''
    require(build == resumed and re.fullmatch('[a-f0-9]{64}', binary), 'Mismatched expedition builds')
    for lines, checks in [(log, ('boss weapon at risk', 'banked at stairs', 'forge paid once')),
                          (again, ('saved boss weapon', 'lost satchel', 'chest protected after death'))]:
        for action in checks:
            require(sum(bool(re.fullmatch(r'PASS \d+ crypt ' + action, line)) for line in lines) == 1,
                    'Missing or repeated event ' + action)
    drops = [line.partition(' weapon=')[2].lower() for line in log if line.startswith('crypt drop ')]
    rooms = [line for line in log if line.startswith('crypt room ')]
    require(rooms and len(drops) == 1 and drops[0] in RACK[2:], 'Expected one new boss weapon')
    reward = re.search(r' floor=2 .* iron=(\d+) silver=(\d+) amber=(\d+) bells=(\d+)$', rooms[-1])
    require(reward and reward[4] == '1', 'Missing floor two satchel with one trophy')
    goods = list(map(int, reward.groups()))
    ranks = [1, 1] + [0] * (len(RACK) - 2)
    ranks[RACK.index(drops[0])] = 1
    older, newer = sorted(first, key=lambda key: first[key]['revision'])
    bank, forge = first[older], first[newer]
    require(bank == dict(revision=bank['revision'], departure=1, deposit=1, returns=1, floor=2,
                         chest=goods, receipt=goods, ranks=ranks, equipped=1),
            'Deposit differs from the final room and boss prize')
    require(forge == dict(bank, revision=bank['revision'] + 1, ranks=[1, 2, *ranks[2:]],
                          chest=[goods[0] - 1, *goods[1:]]), 'Expected exactly one iron for longsword rank two')
    require(second[newer] == forge and second[older] == dict(forge, revision=forge['revision'] + 1, departure=2),
            'Reload or death changed the stored loot, weapon or spare slot')
    return dict(group=group, binary=binary, weapon=drops[0], deposit=dict(zip(GOODS, goods)),
                after_death=dict(zip(GOODS, forge['chest'])), longsword=forge['ranks'][1])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--group', required=True)
    cli.add_argument('--yard-root', type=Path, default=ROOT / 'Checks/Yard')
    cli.add_argument('--json', action='store_true')
    args = cli.parse_args()
    try:
        proof = audit(args.group, args.yard_root)
    except (ValueError, OSError, KeyError, TypeError) as error:
        cli.error(str(error))
    if args.json:
        print(json.dumps(proof))
    else:
        print(f"PASS {args.group} · kept {proof['weapon']} and rank {proof['longsword']} longsword")
        print('After reload and death', proof['after_death'])


if __name__ == '__main__':
    main()
