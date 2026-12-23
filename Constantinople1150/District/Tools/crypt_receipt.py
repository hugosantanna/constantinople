"""Read both disposable expedition profiles. Never open a player's live chest."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import stat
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


def unique_keys(pairs):
    require(len({key.casefold() for key, _ in pairs}) == len(pairs), 'Ambiguous run.json keys')
    return dict(pairs)


def unlinked(path):
    info = path.lstat()
    reparse = getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    require(not stat.S_ISLNK(info.st_mode) and not reparse, 'Linked path in upgrade evidence')
    return info


def upgrade_build(run, commit):
    """YardRun.ps1 checks RegiaBuild.json against the executable it launched."""
    build = run['build']
    require(run.get('target') == 'packaged' and build.get('level') == 'FirstHill' and
            build.get('stamp') == 'verified' and build.get('git_commit') == commit,
            f'Expected verified packaged FirstHill build {commit}')
    binary = build.get('shipping_sha256')
    require(build.get('executable') == 'Regia-Win64-Shipping.exe' and
            isinstance(binary, str) and re.fullmatch('[0-9a-f]{64}', binary) and
            build.get('executable_sha256') == binary and build.get('editor_module_sha256') is None,
            'Expected a direct Windows shipping executable and matching SHA-256')
    request = run.get('request', {})
    require(isinstance(request, dict) and
            not any(request.get(key) for key in ('daphne_seed', 'daphne_risk', 'daphne_retreat')),
            'Expected a Bell Vault expedition for the upgrade')
    require(not run.get('error') and not run['evidence'].get('read_error') and
            type(run['schema']) is int and type(run['exit_code']) is int and
            type(run['evidence']['failed_lines']) is int, 'Invalid upgrade receipt')


def read_take(folder, shot, *, expected_commit=None):
    def file(name):
        path = folder / shot / name
        if expected_commit is not None:
            # Even a link to another file inside this group can substitute the
            # wrong process's evidence. Reject links before reading a slot.
            current = folder
            for part in path.relative_to(folder).parts:
                current /= part
                info = unlinked(current)
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, 'Expected a private test file')
        path = path.resolve(strict=True)
        require(path.is_relative_to(folder) and path.is_file(), 'Expected a file inside the test group')
        return path

    run = json.loads(file('run.json').read_text('utf-8-sig'), object_pairs_hook=unique_keys)
    require(isinstance(run, dict) and isinstance(run.get('build'), dict) and
            isinstance(run.get('evidence'), dict), f'Invalid {shot} receipt')
    result = f'Saved/DistrictReview/Yard/{folder.name}/{shot}/result.txt'
    evidence = run['evidence']
    require(run['schema'] == 1 and run['status'] == 'passed' and run['exit_code'] == 0
            and run['group'] == folder.name and run['shot'] == shot and not evidence['failed_lines']
            and evidence['result'] == result, f'Expected a successful {shot} receipt')
    if expected_commit is not None:
        upgrade_build(run, expected_commit)
    proof = file(result).read_bytes()
    require(sha256(proof).hexdigest() == evidence['result_sha256'], f'Changed {shot} report')
    lines = proof.decode('utf-8-sig').splitlines()
    require(lines.count('complete=1') == 1 and 'PASS expedition walk' in lines
            and not any(x.startswith('FAILED') for x in lines), f'Incomplete {shot} walk')
    if expected_commit is not None:
        require([s for s in lines if re.match(r'\s*UI map\b', s, re.I)] == ['UI map v1 FirstHill'] and
                [s for s in lines if s.startswith('complete=')] == ['complete=1'] and
                lines[-1] == 'complete=1' and lines.count('PASS expedition walk') == 1 and
                evidence.get('pass_lines') == sum(s.startswith('PASS ') for s in lines),
                f'Ambiguous map, completion or event count in {shot}')
    saves = {}
    for key in 'AB':
        with file(f'Saved/ManganaExpeditions/Chest{key}.sav').open('rb') as stream:
            saves[key] = decode(stream.read(RECORD.size + 1))
    return run['build'], lines, saves


def audit(group, yard, *, from_commit=None, to_commit=None):
    upgrade = from_commit is not None or to_commit is not None
    if upgrade:
        require(all(isinstance(value, str) and re.fullmatch('[0-9a-f]{40}', value)
                    for value in (from_commit, to_commit)) and from_commit != to_commit,
                'Use both --from-commit and --to-commit with distinct full lowercase Git hashes')
    require(GROUP.fullmatch(group), 'Use one Yard group name')
    if upgrade:
        unlinked(yard)
    base = yard.resolve(strict=True)
    if upgrade:
        unlinked(base / group)
    folder = (base / group).resolve(strict=True)
    require(folder.parent == base and folder.name == group, 'Expected a local Yard group')
    build, log, first = read_take(folder, 'TestExpedition', expected_commit=from_commit)
    resumed, again, second = read_take(folder, 'TestExpeditionLoad', expected_commit=to_commit)
    binary = build.get('shipping_sha256') or build.get('editor_module_sha256') or ''
    if upgrade:
        require(binary != resumed['shipping_sha256'], 'Upgrade requires distinct shipping binaries')
    else:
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
    identity = dict(binary=binary)
    if upgrade:
        identity = dict(from_commit=from_commit, from_binary=binary, from_revision=forge['revision'],
                        to_commit=to_commit, to_binary=resumed['shipping_sha256'], to_revision=second[older]['revision'])
    return dict(group=group, **identity, weapon=drops[0], deposit=dict(zip(GOODS, goods)),
                after_death=dict(zip(GOODS, forge['chest'])), longsword=forge['ranks'][1])


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument('--group', required=True)
    cli.add_argument('--yard-root', type=Path, default=ROOT / 'Checks/Yard')
    cli.add_argument('--from-commit', action='append', help='Full TestExpedition Git hash for a First Hill upgrade')
    cli.add_argument('--to-commit', action='append', help='Full TestExpeditionLoad Git hash, required with --from-commit')
    cli.add_argument('--json', action='store_true')
    args = cli.parse_args()
    if args.from_commit or args.to_commit:
        if len(args.from_commit or []) != 1 or len(args.to_commit or []) != 1:
            cli.error('An upgrade requires exactly one --from-commit and one --to-commit')
        args.from_commit, args.to_commit = args.from_commit[0], args.to_commit[0]
    try:
        proof = audit(args.group, args.yard_root, from_commit=args.from_commit, to_commit=args.to_commit)
    except (ValueError, OSError, KeyError, TypeError, RecursionError) as error:
        cli.error(str(error))
    if args.json:
        print(json.dumps(proof))
    else:
        print(f"PASS {args.group} · kept {proof['weapon']} and rank {proof['longsword']} longsword")
        if args.from_commit:
            for side in ('from', 'to'):
                print(side, proof[side + '_commit'], 'shipping', proof[side + '_binary'],
                      'chest revision', proof[side + '_revision'])
        print('After reload and death', proof['after_death'])


if __name__ == '__main__':
    main()
