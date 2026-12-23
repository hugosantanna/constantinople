"""Build the balance page and its data files from the Regia C++ sources.

    python build.py                       write data/*.json and index.html
    python build.py --check               fail if either is out of date
    python build.py --against origin/main list what this checkout changes

The C++ stays the only place to edit a number. Everything written here is
generated, and committed so that anyone with the repository can open the page.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from statistics import median
import subprocess
import sys

import model
import source
import training
import vault

HERE = Path(__file__).resolve().parent
DATA = HERE / 'data'
PAGE = HERE / 'index.html'
TEMPLATE = HERE / 'page.html.in'
TOKEN = '@@DATA@@'
SLOTS = ('weapon', 'shield', 'head', 'torso', 'hands', 'legs', 'feet', 'charm')
FAR = .25  # share of the group median before a weapon is listed
FEW = 3    # hits


def assemble(src: source.Source) -> dict[str, dict]:
    """Every data file, in the order the page presents them."""
    data = {
        'talents': training.talents(src),
        'callings': training.callings(src),
        'gear': training.gear(src),
        'spells': training.spells(src),
        'effects': training.effects(src),
        'creatures': training.creatures(src),
        'difficulty': training.difficulty(src),
        'chapter': training.chapter(src),
        'expedition': vault.expedition(src),
        'progression': {**vault.progression(src), 'coins': training.coins(src)},
        'rules': training.rules(src),
        'matchups': model.matchups(src),
    }
    data['watch'] = {'items': watch(data, src)}
    # Compare and publish what a reader of the files would load.
    return json.loads(json.dumps(data, ensure_ascii=False, allow_nan=False))


# Observations worth a conversation. Each states what was compared.

def watch(data: dict, src: source.Source) -> list[dict]:
    items = []

    def add(key, title, text, at, system):
        items.append({'id': key, 'title': title, 'text': text, 'at': at, 'system': system})

    talents = {t['id']: t for t in data['talents']['talents']}
    callings = data['callings']['callings']
    gear, spells = data['gear'], data['spells']['spells']
    weapons = {w['id']: w for w in gear['weapons']}
    foes = {c['id']: c['name'] for c in data['creatures']['creatures']}

    for t in talents.values():
        silent = [m for m in ('training', 'vault') if not t[m]]
        if not silent:
            continue
        where = {'training': 'training', 'vault': 'the Bell Vault'}
        users = [c for c in callings if t['id'] in c['talents'] and c['vaultWeapons']]
        text = f'No rule in {" or ".join(where[m] for m in silent)} reads this talent.'
        if 'vault' in silent and users:
            text += ' ' + ' '.join(
                f'The {c["name"]} kit takes it into the vault with {listed([weapons[w]["name"] for w in c["vaultWeapons"]])}.'
                for c in users)
        add(f'talent-{t["id"]}', f'{t["name"]} does nothing in {listed([where[m] for m in silent])}', text, t['at'], 'talents')

    changed = [t for t in talents.values() if t['training'] and t['vault'] and effect(t['training']) != effect(t['vault'])]
    if changed:
        add('talents-differ', f'{len(changed)} talents do something else in the vault',
            f'{listed([t["name"] for t in changed])}. The in-game description covers training. '
            'Compared the rules each mode reads.', changed[0]['at'], 'talents')

    # A vault kit replaces the profile, so anything outside every kit stays in training.
    kits = [c for c in callings if c['vaultWeapons']]
    worn = {g for c in kits for g in c['gear'].values() if g}
    idle = {kind: [g['name'] for g in gear[kind] if g['id'] not in worn] for kind in ('armour', 'seals')}
    spare = {c['pointsLeft'] for c in kits}
    text = 'Each expedition weapon loads a fixed calling with its own gear, spells and talents, and no talent screen.'
    if spare - {0}:
        text += f' The kits leave {" or ".join(map(str, sorted(spare)))} of {data["talents"]["points"]["value"]} points unspent.'
    for kind, names in idle.items():
        if names:
            text += f' {"Armour that never enters" if kind == "armour" else "Seals that never enter"}: {listed(names)}.'
    add('vault-kits', 'Expeditions ignore training progress', text, data['progression']['weapons'][0]['at'], 'expedition')

    # Read what one room hands to the next. Listed only while the code still says so.
    try:
        _, at = src.find('DelveExpedition.cpp', r'H\.HP=FCryptChoice::OnEntry\([^;]*; H\.Mana=Mana; '
                         r'H\.LastHurt=H\.LastSpell=G\.Clock; V\.Pack=Pack; V\.Flasks=Flasks; V\.Kills=Kills;'
                         r'V\.BestCombo=Best; V\.Elapsed=Time;V\.Damage=Damage;V\.BestHit=High; V\.Phase=')
        add('no-boons', 'No boons or curses between rooms',
            'Only health, mana, flasks, the satchel and run statistics carry into the next room. '
            f'The only choice after a fight is the door: {listed([d["name"] for d in data["expedition"]["doors"]])}.',
            at, 'expedition')
    except source.Moved:
        pass

    tough = [c for c in data['creatures']['creatures'] if c['health']['expert'] > c['health']['regular']]
    master = next(d for d in data['difficulty']['levels'] if d['id'] == 'expert')
    if tough and 'no extra health' in master['text'].lower():
        add('expert-health', f'{master["name"]} adds health to {len(tough)} creatures',
            f'Its description says "{master["text"]}" That holds for Leon only. Compared creature health with Veteran.',
            master['at'], 'difficulty')

    carried = {s for c in callings for s in c['spells']}
    for s in spells:
        if s['id'] not in carried:
            add(f'spell-{s["id"]}', f'No calling carries {s["name"]}',
                'Compared with the three readied spells of every calling.', s['at'], 'spells')

    pace = data['matchups']['vault']['pace']
    for ranged in (False, True):
        group = {w: pace[w] for w in pace if (weapons[w]['family'] == 'bow') is ranged}
        if len(group) < 3:
            continue
        kind = 'ranged' if ranged else 'melee'
        for field, stroke in (('dps', 'light'), ('heavyDps', 'heavy')):
            middle = median(row[field] for row in group.values())
            for w, row in group.items():
                share = row[field] / middle - 1
                if abs(share) > FAR:
                    add(f'pace-{w}-{stroke}',
                        f'{weapons[w]["name"]} {stroke} damage rate is {abs(share):.0%} {"above" if share > 0 else "below"} its group',
                        f'{row[field]:.1f} damage per second before armour in the vault, counting one arrow or one target per blow. '
                        f'The median of the {len(group)} {kind} weapons is {middle:.1f}.',
                        weapons[w]['at'], 'matchups')

    items += deadly(data['matchups'], weapons, foes, data)
    ids = [i['id'] for i in items]
    assert len(set(ids)) == len(ids), 'Repeated observation id'
    return items


def effect(facts) -> list:
    return [(f['label'], f['value']) for f in facts]


def deadly(matchups, weapons, foes, data):
    """The first floor where an unguarded hero falls in a few heavy hits."""
    v = matchups['vault']
    at = {c['id']: c['at'] for c in data['creatures']['creatures']}
    out = []
    for foe in v['foes']:
        first = None
        for i, floor in enumerate(v['floors']):
            kits = [w for w in v['weapons'] if 0 < v['take'][w][foe][i][3] <= FEW]
            if kits:
                first = floor, kits, [v['take'][w][foe][i][3] for w in kits]
                break
        if not first:
            continue
        floor, kits, hits = first
        name = foes[foe.split(':')[-1]] + (' (guardian)' if ':' in foe else '')
        out.append({'id': f'deadly-{foe.replace(":", "-")}',
                    'title': f'{name} fells a kit in {min(hits)} heavy hits from floor {floor}',
                    'text': f'Unguarded heavy blows against full health, bell route. On floor {floor}: '
                            + listed([weapons[w]['name'] for w in kits]) + '.',
                    'at': at[foe.split(':')[-1]], 'system': 'matchups'})
    return out


def listed(names) -> str:
    names = list(names)
    return names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1] if names else ''


# Output

def encode(data) -> str:
    return lines(data) + '\n'


def lines(node, depth: int = 1) -> str:
    """JSON with one space of indent. Plain lists stay on one line to keep diffs short."""
    items = node.values() if isinstance(node, dict) else node if isinstance(node, list) else ()
    if not items or (isinstance(node, list) and not any(isinstance(i, (dict, list)) for i in items)):
        return json.dumps(node, ensure_ascii=False)
    pad = '\n' + ' ' * depth
    if isinstance(node, dict):
        body = [f'{json.dumps(k, ensure_ascii=False)}: {lines(v, depth + 1)}' for k, v in node.items()]
        return '{' + pad + (',' + pad).join(body) + pad[:-1] + '}'
    return '[' + pad + (',' + pad).join(lines(v, depth + 1) for v in node) + pad[:-1] + ']'


def revision(src: source.Source) -> dict:
    """The last commit to touch a file this tool reads. Stable across other commits."""
    paths = [f'{source.FOLDER}/{name}' for name in sorted(src.files)]
    run = subprocess.run(['git', '-C', str(source.REPO), 'log', '-1', '--format=%h %cd', '--date=short', src.ref or 'HEAD', '--', *paths],
                         capture_output=True, text=True)
    game, _, date = run.stdout.strip().partition(' ')
    return {'game': game or 'unknown', 'date': date}


def page(data: dict, stamp: dict) -> str:
    template = TEMPLATE.read_text('utf-8')
    if template.count(TOKEN) != 1:
        raise source.Moved(f'{TEMPLATE.name} needs exactly one {TOKEN}.')
    body = json.dumps({**data, 'revision': stamp}, ensure_ascii=False, separators=(',', ':'))
    return template.replace(TOKEN, body.replace('</', '<\\/'))


def embedded(html: str) -> dict:
    """The data object inside a built page."""
    lead = '<script type="application/json" id="data">'
    start = html.index(lead) + len(lead)
    return json.loads(html[start:html.index('</script>', start)])


def write(path: Path, text: str) -> None:
    """Readers see the old file or the new one, never half of either."""
    path.parent.mkdir(exist_ok=True)
    draft = path.with_name(path.name + '.new')
    draft.write_bytes(text.encode('utf-8'))
    os.replace(draft, path)


def stale(data: dict, src: source.Source, folder: Path = HERE) -> list[str]:
    """Differences between the committed output and the game."""
    problems = []
    for name, wanted in data.items():
        path = folder / 'data' / f'{name}.json'
        try:
            found = json.loads(path.read_text('utf-8'))
        except (OSError, ValueError):
            problems.append(f'data/{name}.json is missing or unreadable')
            continue
        if found != wanted:
            problems.append(f'data/{name}.json  ' + first(found, wanted))
    for path in sorted((folder / 'data').glob('*.json')):
        if path.stem not in data:
            problems.append(f'data/{path.name} is not written by this tool')
    try:
        html = (folder / PAGE.name).read_text('utf-8')
        shown = embedded(html)
    except (OSError, ValueError):
        return problems + ['index.html is missing or unreadable']
    stamp = shown.pop('revision', {})
    if shown != data:
        problems.append('index.html  ' + first(shown, data))
    elif html != page(data, stamp):
        problems.append('index.html was built from another page.html.in')
    return problems


def first(old, new) -> str:
    rows = compare(old, new)
    if rows:
        return line(rows[0]) + (f'  (and {len(rows) - 1} more)' if len(rows) > 1 else '')
    return 'only line references or order changed'


# Comparison

def key(entry):
    """A stable name for a list entry, so an insertion does not shift the rest."""
    if not isinstance(entry, dict):
        return None
    if 'floor' in entry:
        return f'floor {entry["floor"]}'
    if 'mode' in entry and 'name' in entry:
        return f'{entry["mode"]} {entry["name"]}'
    for field in ('id', 'label', 'name', 'step', 'rank'):
        if field in entry:
            return f'{field} {entry[field]}' if field in ('step', 'rank') else str(entry[field])
    return None


def keyed(items: list) -> dict | None:
    names = [key(i) for i in items]
    if None in names or not names:
        return None
    seen: dict[str, int] = {}
    out = {}
    for name, item in zip(names, items):
        seen[name] = seen.get(name, 0) + 1
        out[name if seen[name] == 1 else f'{name} #{seen[name]}'] = item
    return out


def compare(old, new, path=(), at='') -> list[tuple]:
    """Rows of (path, before, after, source line). None marks an absent side."""
    if old == new:
        return []
    if isinstance(old, dict) and isinstance(new, dict):
        at = new.get('at') or old.get('at') or at
        rows = []
        for name in [*new, *(k for k in old if k not in new)]:
            # raw repeats a fact's shown value. Keep it only when value hides the change.
            if name == 'at' or (name == 'raw' and old.get('value') != new.get('value')):
                continue
            if name not in old:
                rows.append((path + (name,), None, new[name], at))
            elif name not in new:
                rows.append((path + (name,), old[name], None, at))
            else:
                rows += compare(old[name], new[name], path + (name,), at)
        return rows
    if isinstance(old, list) and isinstance(new, list):
        a, b = keyed(old), keyed(new)
        if (a or not old) and (b or not new):
            return compare(a or {}, b or {}, path, at)
        if len(old) == len(new) and any(isinstance(x, (list, dict)) for x in old + new):
            return [row for i, (x, y) in enumerate(zip(old, new)) for row in compare(x, y, path + (str(i + 1),), at)]
    return [(path, old, new, at)]


def shown(entry) -> str:
    if entry is None:
        return 'none'
    if isinstance(entry, dict):
        return str(entry.get('value') or entry.get('name') or entry.get('title') or 'present')
    if isinstance(entry, list):
        return '[' + ', '.join(shown(e) for e in entry) + ']'
    return str(entry)


def line(row) -> str:
    path, old, new, at = row
    if old is None:
        change = f'added {shown(new)}'
    elif new is None:
        change = f'removed {shown(old)}'
    else:
        change = f'{shown(old)} -> {shown(new)}'
    where = (new or {}).get('at', at) if isinstance(new, dict) else at
    return '  '.join(p for p in (' / '.join(path), change, where) if p)


def report(before: dict, after: dict, markdown: bool = False) -> str:
    """Changed inputs first. Derived tables only count, so a PR stays readable."""
    derived = ('matchups', 'watch')
    rows = [r for r in compare(before, after) if r[0][0] not in derived]
    tail = []
    for name in derived:
        count = len(compare(before.get(name), after.get(name)))
        if count:
            tail.append(f'{name}: {count} derived value{"s" if count != 1 else ""} moved')
    if not rows and not tail:
        return 'No balance changes.'
    if not markdown:
        return '\n'.join([*map(line, rows), *tail])
    cell = lambda text: str(text).replace('|', '\\|').replace('\n', ' ')
    table = ['| Value | Before | After | Source |', '|---|---|---|---|']
    table += [f'| {cell(" / ".join(p))} | {cell(shown(a))} | {cell(shown(b))} | '
              f'{(b.get("at", at) if isinstance(b, dict) else at) or ""} |' for p, a, b, at in rows]
    return '\n'.join(table + ([''] + tail if tail else []))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    task = parser.add_mutually_exclusive_group()
    task.add_argument('--check', action='store_true', help='Write nothing. Fail if the output is out of date')
    task.add_argument('--against', metavar='REF', help='List balance changes since a Git revision')
    parser.add_argument('--markdown', action='store_true', help='With --against, print a table for a pull request')
    parser.add_argument('--source', type=Path, help='Read another copy of the Regia source folder')
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding='utf-8')
    if args.markdown and not args.against:
        parser.error('--markdown needs --against.')
    if args.source and not (args.check or args.against):
        parser.error('--source only compares. Use it with --check or --against.')
    if args.against and subprocess.run(['git', '-C', str(source.REPO), 'rev-parse', '--verify', '--quiet',
                                        args.against + '^{commit}'], capture_output=True).returncode:
        parser.error(f'Git has no revision named {args.against}. Fetch it first.')
    src = source.Source(args.source)
    try:
        data = assemble(src)
        if args.against:
            print(report(assemble(source.Source(ref=args.against)), data, args.markdown))
            return 0
        if args.check:
            problems = stale(data, src)
            if problems:
                print('\n'.join(problems))
                print('Run python build.py in Constantinople1150/Balance and commit the result.')
                return 1
            print(f'{len(data)} data files and index.html match the game.')
            return 0
        html = page(data, revision(src))
        for name, content in data.items():
            write(DATA / f'{name}.json', encode(content))
        write(PAGE, html)
        for path in sorted(DATA.glob('*.json')):
            if path.stem not in data:
                print(f'data/{path.name} is not one of ours. Remove it if it is left over.')
    except (source.Moved, OSError) as problem:
        print(f'Balance page not built. {problem}', file=sys.stderr)
        return 2
    print(f'Wrote {len(data)} data files and index.html ({len(html.encode()) // 1024} KB) from {len(src.files)} sources.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
