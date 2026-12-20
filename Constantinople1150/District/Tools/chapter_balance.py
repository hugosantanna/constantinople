"""Compare the three encounters for all six callings in a native Regia Check."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from html import escape
from itertools import product
from pathlib import Path
import re

from yard_balance import LEVELS, STARTS, find_report

TIERS = dict(zip(LEVELS, ('Apprentice', 'Veteran', 'Master')))
ROOMS = {2: ('Nave', 2), 4: ('Crypt aisle', 5), 6: ('Bell keeper', 1)}
TRIALS = tuple((step, 'light') for step in ROOMS) + ((6, 'flask'), (6, 'magic'))
KEYS = tuple((level, build, step, policy)
             for level, build in product(LEVELS, STARTS) for step, policy in TRIALS)
SPELLS = {'spark': 'Spark', 'flame': 'Firebrand', 'frost': 'Hoarfrost', 'storm': 'Thunderhead'}
LINE = re.compile(
    r'chapter (\w+) step=(\d+) enemy=(\d+) seconds=(\d+\.\d{2}) winner=([01]) hp=(\d+\.\d) '
    r'actions=(\d+) tier=(\w+) start=(\d+\.\d) max=(\d+\.\d) foe=(\d+\.\d) stamina=(\d+\.\d) '
    r'policy=(\w+) red=(\d+) spell=(\w+) casts=(\d+)'
)


@dataclass(frozen=True)
class Clash:
    number: int
    time: float
    won: bool
    hp: float
    actions: int
    start: float
    maximum: float
    foe: float
    stamina: float
    red: int
    spell: str
    casts: int


def read(lines):
    """An early defeat is data. Missing enemies after a victory are an error."""
    entries = {key: [] for key in KEYS}
    success = False
    for text in lines:
        if success and text.strip():
            raise ValueError('Unexpected content after the end of Check.')
        if text.startswith(('FAILED', 'success=')) and text != 'success=1':
            raise ValueError('Unreal did not finish successfully. Inspect result.txt.')
        if text == 'success=1':
            success = True
        if not text.startswith('chapter '):
            continue
        m = LINE.fullmatch(text.casefold())
        if not m:
            raise ValueError('Run Check with the expanded chapter test. Unsupported row ' + text[:120])
        (role, step, number, time, winner, hp, actions, tier, start, maximum,
         foe, stamina, policy, red, spell, casts) = m.groups()
        key = (tier, role, int(step), policy)
        if key not in entries:
            raise ValueError(f'Unknown chapter encounter {key!r}')
        row = Clash(int(number), float(time), winner == '0', float(hp), int(actions),
                    float(start), float(maximum), float(foe), float(stamina), int(red), spell, int(casts))
        if row.red > 3 or (policy == 'light' and row.red):
            raise ValueError(f'Invalid red flask count in {key!r}')
        if policy == 'magic':
            if row.spell not in SPELLS or not 0 < row.casts <= 120:
                raise ValueError(f'Missing or invalid offensive spell in {key!r}')
        elif row.spell != 'none' or row.casts:
            raise ValueError(f'Unexpected spell in {key!r}')
        if (row.won and row.foe > 0) or (not row.won and row.hp > 0):
            raise ValueError(f'Winner and remaining health disagree in {key!r}')
        group = entries[key]
        count = ROOMS[key[2]][1]
        if row.number != len(group)+1 or row.number > count or (group and not group[-1].won):
            raise ValueError(f'Unexpected enemy order or extra entry after a defeat in {key!r}')
        if not (0 < row.time <= 60 and 0 < row.start <= row.maximum < 100000 and
                row.hp <= row.maximum and row.foe < 100000 and row.stamina < 100000):
            raise ValueError(f'Invalid vitals or clock in {key!r}')
        expected = row.maximum
        if group:
            if group[-1].maximum != row.maximum:
                raise ValueError(f'Maximum health changed mid-wave in {key!r}')
            expected = min(row.maximum, group[-1].hp + .08*row.maximum)
        # Start, maximum and closing HP are independently rounded to tenths.
        if abs(expected-row.start) > .11:
            raise ValueError(f'Health did not carry forward in {key!r} at enemy {row.number}')
        group.append(row)
    if not success:
        raise ValueError('A single completed Check result is required.')
    for key, group in entries.items():
        if not group or (group[-1].won and len(group) != ROOMS[key[2]][1]):
            raise ValueError(f'Missing encounter data for {key!r}')
        if group[0].maximum != entries[key[0], key[1], 2, 'light'][0].maximum:
            raise ValueError(f'Inconsistent starting health for {key!r}')
    return entries


def cell(group, step):
    last = group[-1]
    outcome = 'Cleared' if last.won else f'Fell at {last.number}/{ROOMS[step][1]}'
    percent = last.hp*100/last.maximum
    duration = sum(e.time for e in group)
    status = 'win' if last.won else 'loss'
    stats = ''.join(
        f'<tr><th scope="row">{e.number}</th><td>{e.time:.2f}</td><td>{e.start:g} → {e.hp:g}</td>'
        f'<td>{e.stamina:g}</td><td>{e.foe:g}</td><td>{e.actions}</td></tr>' for e in group)
    return (
        f'<details class="{status}"><summary><span>{outcome}</span>'
        f'<b>{duration:.2f} s</b><small>{percent:.0f}% health left</small>'
        f'<i><em style="width:{percent:.2f}%"></em></i></summary>'
        f'<div class="sheet"><table><caption>{ROOMS[step][0]} · {last.maximum:g} max HP</caption>'
        '<thead><tr><th>Foe</th><th>Sec</th><th>HP in → out</th><th>Stam.</th><th>Foe HP</th><th>AI</th></tr>'
        f'</thead><tbody>{stats}</tbody></table></div></details>'
    )


def rematch(data, level, build):
    fight = [data[level, build, 6, policy][0] for policy in ('light', 'flask', 'magic')]
    cells = []
    for e in fight:
        status = 'win' if e.won else 'loss'
        outcome = f'{e.hp:g} HP left' if e.won else f'Fell · {e.foe:g} foe HP'
        stock = f' · {e.red} red' if e.red else ''
        casts = f' · {e.casts} casts' if e.casts else ''
        cells.append(f'<td class="{status}"><strong>{outcome}</strong>'
                     f'<small>{e.time:.2f} s{stock}{casts}</small></td>')
    return (f'<tr><th scope="row">{build.capitalize()}<small>{SPELLS[fight[-1].spell]}</small></th>'
            + ''.join(cells) + '</tr>')


def html(data, title):
    tiers = []
    for level, label in TIERS.items():
        passed = sum(data[level, build, step, 'light'][-1].won for build in STARTS for step in ROOMS)
        panels = []
        for build in STARTS:
            entries = ''.join(f'<div><h4>{name}</h4>{cell(data[level,build,step,"light"],step)}</div>'
                              for step, (name, _) in ROOMS.items())
            panels.append(f'<article><h3>{build.capitalize()}</h3>{entries}</article>')
        rematches = ''.join(rematch(data, level, build) for build in STARTS)
        tiers.append(f'<section id="{level}"><h2>{label} <span>{passed} / 18 rooms cleared with light attacks</span></h2>'
                     + ''.join(panels) +
                     f'<div class="sheet results" tabindex="0" role="region" aria-label="{label} rematches">'
                     f'<table><caption>{label} · Keeper rematches</caption><thead><tr>'
                     '<th>Calling</th><th>Light attacks</th><th>Add red flask</th><th>Add flask and spell</th>'
                     f'</tr></thead><tbody>{rematches}</tbody></table></div></section>')
    tabs = ' '.join(f'<a href="#{level}">{label}</a>' for level, label in TIERS.items())
    header = Path(__file__).with_name('chapter_balance.html.in').read_text(encoding='utf-8')
    return header.replace('<!-- TIERS -->', ''.join(tiers)).replace('<!-- NAV -->', tabs).replace(
        '<!-- RUN -->', escape(title))


def summaries(data):
    for level in LEVELS:
        yield TIERS[level] + '   /   health left after each room'
        yield 'Calling        Nave          Crypt         Keeper        + Flask       + Flask and spell'
        for build in STARTS:
            items = []
            for step, policy in TRIALS:
                e = data[level, build, step, policy][-1]
                items.append(f'{100*e.hp/e.maximum:.0f}%' if e.won else f'fell at {e.number}/{ROOMS[step][1]}')
            yield f'{build:<15}' + ''.join(f'{item:<14}' for item in items).rstrip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--group', help='Yard capture group. Defaults to the newest Check.')
    parser.add_argument('--output', type=Path, help='New local HTML file. Prints a table even without this option.')
    args = parser.parse_args()
    try:
        path = find_report(args.group)
        data = read(path.read_text(encoding='utf-8-sig').splitlines())
        title = path.parent.parent.name
        print(title, '·', len(data), 'trials including Keeper rematches,', sum(map(len, data.values())), 'fights')
        print('Forward movement and light attacks. Final two columns test the Keeper again with resources.')
        print('\n'.join(summaries(data)))
        if args.output:
            page = html(data, title)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open('x', encoding='utf-8') as f:
                f.write(page)
            print(args.output)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
