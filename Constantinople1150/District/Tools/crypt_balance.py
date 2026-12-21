"""Check and summarize a CheckVault.ps1 -CryptBalance run without launching Unreal."""
from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import groupby, product
import json
from math import isfinite
from operator import itemgetter
from pathlib import Path
from statistics import median

from vault_balance import WEAPONS
from yard_balance import GROUP, ROOT

RESULT = 'Saved/DistrictReview/VaultCheck/result.txt'
ROUTES = ('standard', 'coffer')
RANKS = (1, 4)
TRIAL = itemgetter('seed', 'weapon', 'route', 'rank')
POSITION = itemgetter('seed', 'floor', 'room')
METRICS = ('seconds', 'pressure', 'loss')
INTS = 'rank seed floor room delay roomSeed layout treasure boss foes flasks used alive station near x y'.split()
FLOATS = 'enemyHP enemyPower seconds pressure overlap dealt startHP hp loss walk'.split()
FIELDS = set(INTS + FLOATS + 'weapon route kind outcome stage'.split())


def fields(line, prefix, expected):
    pairs = [token.partition('=') for token in line.removeprefix(prefix).split()]
    row = {key: value for key, _, value in pairs if value}
    if not line.startswith(prefix) or len(row) != len(pairs) or row.keys() != expected:
        raise ValueError(f'Malformed or duplicate fields in {line[:100]!r}')
    return row


def room(line):
    r = fields(line, 'crypt balance ', FIELDS)
    # Unreal's FName comparison ignores case. Preserve one spelling per kit.
    r['weapon'], r['kind'] = r['weapon'].lower(), r['kind'].lower()
    for key in INTS:
        r[key] = int(r[key])
    for key in FLOATS:
        r[key] = float(r[key])
    if r['outcome'] in ('stall', 'error'):
        raise ValueError(f"{r['outcome']} at {r['stage']} in {TRIAL(r)}, floor {r['floor']} room {r['room']}")
    if (not all(isfinite(r[k]) for k in FLOATS) or not 0 < r['seconds'] <= 120
            or not 0 <= r['overlap'] <= r['pressure'] <= r['seconds'] or not 0 <= r['walk'] < 20
            or not 0 <= r['dealt'] <= r['enemyHP'] or min(r['enemyPower'], r['enemyHP'], r['startHP']) <= 0
            or min(r['hp'], r['loss']) < 0 or r['hp'] + r['loss'] < r['startHP'] - .15
            or not 0 <= r['used'] <= r['flasks'] or not 0 <= r['alive'] <= r['foes'] <= 6
            or r['foes'] != len(r['kind'].split('+')) or not 0 <= r['roomSeed'] < 2**32
            or set(r['kind'].split('+')) - {'hound', 'sentinel', 'ferryman', 'keeper', 'archer'}
            or not 1 <= r['layout'] <= 12 or not 1 <= r['floor'] <= 10 or not 1 <= r['room'] <= 3
            or r['boss'] not in (0, 1) or (r['room'] == 1 and r['boss']) or (r['room'] == 3 and not r['boss'])
            or (r['boss'] and r['kind'] not in ('keeper', 'sentinel', 'ferryman'))):
        raise ValueError(f'Invalid combat data in {TRIAL(r)}, floor {r["floor"]} room {r["room"]}')
    return r


def plan(rows, crypt):
    """A detached result can only establish the observed range, especially if all runs died."""
    seeds = {r['seed'] for r in rows}
    weapons = {r['weapon'] for r in rows}
    delay = rows[0]['delay']
    banks = {r['floor'] for r in rows if r['station'] == 1}
    floors = next(iter(banks), None)
    if crypt is not None:
        if (not isinstance(crypt, dict) or not isinstance(crypt.get('weapons'), str)
                or any(type(crypt.get(k)) is not int for k in ('count', 'first', 'floors', 'delay'))):
            raise ValueError('Invalid crypt settings in receipt.')
        first, count, floors = crypt['first'], crypt['count'], crypt['floors']
        kits = crypt['weapons'].lower()
        expected = set(WEAPONS) if kits == 'all' else set(kits.split('+'))
        if (not 1 <= count <= 20 or not 1 <= floors <= 10 or delay != crypt['delay']
                or seeds != set(range(first, first + count)) or weapons != expected):
            raise ValueError('Trials do not match the receipt settings.')
    if (not 1 <= min(seeds) <= max(seeds) < 2**31 or len(seeds) != max(seeds) - min(seeds) + 1
            or len(seeds) > 20 or not weapons.issubset(WEAPONS) or delay not in (0, 4, 8)
            or any(r['delay'] != delay for r in rows) or len(banks) > 1):
        raise ValueError('Inconsistent seed range, weapons, delay or target floor.')
    return set(product(seeds, weapons, ROUTES, RANKS)), floors


def parse(text, crypt=None):
    lines = text.strip().splitlines()
    if len(lines) < 4 or lines[0] != 'Regia Bell Vault commandlet':
        raise ValueError('Expected a completed crypt commandlet report.')
    # An unlabelled sweep is the original rehearsal. Experiments must
    # identify themselves even when a result is copied without its receipt.
    pilot = 'baseline'
    if lines[1].startswith('crypt pilot '):
        pilot = lines.pop(1).removeprefix('crypt pilot ')
        if pilot not in ('nokite', 'earlyguard') or len(lines) < 4:
            raise ValueError('Invalid crypt pilot report.')
    if crypt is not None and (not isinstance(crypt, dict) or crypt.get('pilot', 'baseline') != pilot):
        raise ValueError('The crypt pilot does not match its receipt.')
    # A failed exported sweep can still tell us exactly which door stalled.
    rows = [dict(room(line), pilot=pilot) for line in lines[1:-2]]
    if lines[-1] != 'success=1':
        raise ValueError('The crypt commandlet did not finish successfully.')
    missing, floors = plan(rows, crypt)
    encounters, bosses = {}, {}
    for key, trial in groupby(rows, TRIAL):
        if key not in missing:
            raise ValueError(f'Duplicate or unexpected trial {key}')
        missing.remove(key)
        floor, index, flasks, ended = 1, 1, 2, False
        for r in trial:
            where = f'{key}, floor {floor} room {index}'
            if ended or (r['floor'], r['room']) != (floor, index) or (floors and floor > floors):
                raise ValueError(f'Skipped, repeated or extra room at {where}')
            coffer = r['route'] == 'coffer'
            bank = r['boss'] and floor == floors
            station = 1 if bank else 3 if coffer else 2
            if (r['station'] != station or r['treasure'] != (coffer and (floor, index) != (1, 1))
                    or r['flasks'] != flasks):
                raise ValueError(f'Inconsistent route, station or supplies at {where}')
            pos = POSITION(r)
            identity = pos, r['treasure']
            encounter = tuple(r[k] for k in ('roomSeed', 'layout', 'kind', 'enemyHP', 'enemyPower'))
            if (encounters.setdefault(identity, encounter) != encounter
                    or bosses.setdefault(pos, r['boss']) != r['boss']):
                raise ValueError(f'Different encounters for the same seed and door at {where}')
            death = r['outcome'] == 'loss'
            if death:
                if r['stage'] != 'death' or r['hp'] or r['near'] or r['walk']:
                    raise ValueError(f'Inconsistent death at {where}')
            elif (r['outcome'] != 'win' or r['stage'] != ('bank' if bank else 'advance')
                  or r['near'] != station or r['alive'] or not r['hp'] or r['dealt'] != r['enemyHP']):
                raise ValueError(f'Inconsistent clear or exit at {where}')
            ended = death or bank
            flasks += r['boss'] - r['used']
            floor, index = (floor + 1, 1) if r['boss'] else (floor, index + 1)
        if not ended:
            raise ValueError(f'Unfinished trial {key}')
    if missing:
        raise ValueError(f'Missing {len(missing)} trials, including {min(missing)}')
    losses = sum(r['outcome'] == 'loss' for r in rows)
    deposits = sum(r['stage'] == 'bank' for r in rows)
    totals = dict(runs=losses + deposits, rooms=len(rows), wins=len(rows) - losses,
                  losses=losses, deposits=deposits, stalls=0, errors=0)
    footer = fields(lines[-2], 'PASS crypt sweep ', totals.keys())
    if any(int(footer[k]) != v for k, v in totals.items()):
        raise ValueError('Native totals disagree with the recorded trials.')
    return rows, totals


def summarize(rows, totals):
    def stats(group):
        return dict(rooms=len(group), deaths=sum(r['outcome'] == 'loss' for r in group),
                    deposits=sum(r['stage'] == 'bank' for r in group),
                    **{k: round(median(r[k] for r in group), 3) for k in (*METRICS, 'enemyHP')})

    def by(key, bosses=False):
        groups = defaultdict(list)
        for r in rows:
            if not bosses or r['boss']:
                groups[r[key]].append(r)
        return {str(k): stats(group) for k, group in sorted(groups.items())}

    # Do not make a weapon look faster because the pilot died early. Pair
    # only victories with the same weapon, seed, route and room for deltas.
    pairs = defaultdict(dict)
    for r in rows:
        if r['outcome'] == 'win':
            pairs[POSITION(r), r['weapon'], r['route']][r['rank']] = r
    matched = [p for p in pairs.values() if len(p) == 2]
    delta = {k: round(median(p[4][k] - p[1][k] for p in matched), 3) if matched else None for k in METRICS}
    routes = by('route')
    for route, group in routes.items():
        group['deposits_by_rank'] = {
            str(rank): sum(r['stage'] == 'bank' and r['route'] == route and r['rank'] == rank for r in rows)
            for rank in RANKS}
    return dict(delay=rows[0]['delay'], pilot=rows[0]['pilot'], totals=totals, overall=stats(rows), routes=routes,
                weapons=by('weapon'), ranks=by('rank'), boss_floors=by('floor', True),
                rank4_minus_rank1=dict(matched_clears=len(matched), **delta))


def load(*, name=None, result=None, root=ROOT):
    run = crypt = None
    if name is not None:
        if not GROUP.fullmatch(name):
            raise ValueError('Use a Yard group name without path separators.')
        folder = root / 'Checks/Yard' / name / 'CryptBalance'
        run = json.loads((folder / 'run.json').read_text(encoding='utf-8-sig'))
        data = (folder / RESULT).read_bytes()
        if (not isinstance(run, dict) or type(run.get('schema')) is not int or run['schema'] != 1
                or run.get('group') != name or type(run.get('exit_code')) is not int
                or run.get('target') != 'commandlet' or run.get('renderer') != 'nullrhi'
                or run.get('exit_code') != 0 or run.get('status') != 'passed'
                or run.get('result') != RESULT or run.get('result_sha256') != sha256(data).hexdigest()
                or run.get('crypt') is None):
            raise ValueError(f'Failed, changed or incomplete CryptBalance receipt for {name}.')
        crypt = run['crypt']
    else:
        data = result.read_bytes()
    rows, totals = parse(data.decode('utf-8-sig'), crypt)
    return rows, totals, run


def compare(before, after):
    """Keep early defeats in the denominator. Match only rooms both trials reached."""
    def trials(report):
        rows, _, run = report
        build = run.get('build')
        if not isinstance(build, dict):
            raise ValueError('Missing editor identity for comparison.')
        hashes = tuple(build.get(k) for k in ('executable_sha256', 'editor_module_sha256'))
        if any(not isinstance(h, str) or len(h) != 64 or any(c not in '0123456789abcdef' for c in h)
               for h in hashes):
            raise ValueError('Invalid editor hashes for comparison.')
        return hashes, {k: list(group) for k, group in groupby(rows, TRIAL)}

    old_build, old = trials(before)
    new_build, new = trials(after)
    if old_build != new_build:
        raise ValueError('Compare pilots on the same Unreal editor and game module.')
    old_plan, new_plan = (report[2]['crypt'] for report in (before, after))
    if old.keys() != new.keys() or old_plan['floors'] != new_plan['floors']:
        raise ValueError('Compare the same seeds, weapons, routes, ranks and target floor.')
    if before[0][0]['pilot'] != after[0][0]['pilot'] and old_plan['delay'] != new_plan['delay']:
        raise ValueError('Change the pilot or input delay separately.')

    # Entry HP and flasks can diverge. The door, layout and enemies must match.
    draw = itemgetter('floor', 'room', 'roomSeed', 'layout', 'station', 'treasure', 'boss',
                      'kind', 'foes', 'enemyHP', 'enemyPower')
    groups = defaultdict(list)
    for key, current in new.items():
        previous = old[key]
        for a, b in zip(previous, current):
            if draw(a) != draw(b):
                raise ValueError(f"Changed encounter in {key}, floor {a['floor']} room {a['room']}")
        was, now = previous[-1]['stage'] == 'bank', current[-1]['stage'] == 'bank'
        observations = dict(runs=1, shared_rooms=min(len(previous), len(current)),
                            before=int(was), after=int(now), gained=int(now and not was),
                            lost=int(was and not now))
        weapon, route = current[0]['weapon'], current[0]['route']
        family = 'bows' if weapon in ('bow', 'longbow', 'crossbow') else 'other'
        for label in ('all', route, family, weapon, f"rank_{current[0]['rank']}"):
            groups[label].append(observations)

    return dict(group=before[2]['group'], pilot=before[0][0]['pilot'], delay=old_plan['delay'],
                groups={label: {k: sum(row[k] for row in batch) for k in batch[0]}
                        for label, batch in sorted(groups.items())})


def read(*, name=None, result=None, root=ROOT, against=None):
    if against is not None and name is None:
        raise ValueError('Use two named receipts for a paired comparison.')
    report = load(name=name, result=result, root=root)
    summary = summarize(*report[:2])
    if against is not None:
        summary['comparison'] = compare(load(name=against, root=root), report)
    return dict(group=name, receipt_verified=report[2] is not None, **summary)


def describe(summary):
    t = summary['totals']
    label = summary['group'] or 'Detached report (receipt unchecked)'
    print(f"{label}   pilot {summary['pilot']}   input delay {summary['delay']} frames at 30 Hz   "
          f"{t['deposits']}/{t['runs']} banked   "
          f"deaths {t['losses']}   {t['rooms']} rooms")
    print('Medians include defeats. Pressure counts seconds with at least one attack warning.')
    print('Group           Rooms  Deaths  Banks   Time s  Pressure s  HP lost  Enemy HP')
    for category in ('overall', 'routes', 'weapons', 'ranks', 'boss_floors'):
        groups = {'All': summary['overall']} if category == 'overall' else summary[category]
        prefix = {'boss_floors': 'Boss floor ', 'ranks': 'Rank '}.get(category, '')
        for key, s in groups.items():
            print(f"{prefix + key:<15}{s['rooms']:6} {s['deaths']:7} {s['deposits']:6} "
                  f"{s['seconds']:8.2f} {s['pressure']:11.2f} {s['loss']:8.1f} {s['enemyHP']:9.1f}")
    trials = t['runs'] // (len(ROUTES) * len(RANKS))
    deposits = {route: s['deposits_by_rank'] for route, s in summary['routes'].items()}
    print('Banked at ranks 1 and 4   ' + '   '.join(
        f"{route} {counts['1']}/{trials} and {counts['4']}/{trials}" for route, counts in deposits.items()))
    d = summary['rank4_minus_rank1']
    if d['matched_clears']:
        print(f"Rank 4 minus rank 1 over {d['matched_clears']} matched clears, median change "
              f"{d['seconds']:+.2f} s, {d['pressure']:+.2f} s under pressure, {d['loss']:+.1f} HP lost.")
    else:
        print('No matched clears at both ranks.')
    if 'comparison' in summary:
        ref = summary['comparison']
        print(f"Deposits compared with {ref['group']}   pilot {ref['pilot']}   delay {ref['delay']}")
        print('Group            Runs  Shared rooms  Before  After  Gained  Lost')
        for group, values in ref['groups'].items():
            print(f"{group:<16}{values['runs']:5} {values['shared_rooms']:13} {values['before']:7} "
                  f"{values['after']:6} {values['gained']:7} {values['lost']:5}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--name', help='Yard group with a CryptBalance receipt.')
    source.add_argument('--result', type=Path, help='Detached result.txt, checked without a receipt.')
    parser.add_argument('--against', help='Compare with a named run on the same build and rooms.')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    try:
        summary = read(name=args.name, result=args.result, against=args.against)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        describe(summary)


if __name__ == '__main__':
    main()
