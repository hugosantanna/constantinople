"""Audit or compare native Bronze Yard hunt checks. No engine launch is needed."""
from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from decimal import Decimal
from html import escape
from itertools import product
from pathlib import Path
from statistics import median

from yard_balance import LEVELS, STARTS, find_report

FOES = ('ferryman', 'sentinel', 'gryphon', 'basilisk')
EXPANDED = FOES + ('archer', 'hound')
GUARDIANS = EXPANDED + ('keeper', 'lion')
LEVEL = dict(zip(LEVELS, ('Apprentice', 'Veteran', 'Master')))
KEYS = tuple(product(LEVELS, STARTS, FOES))
ALL_KEYS = tuple(product(LEVELS, STARTS, EXPANDED))
CURRENT_KEYS = tuple(product(LEVELS, STARTS, GUARDIANS))
ROW = re.compile(r'hunt (\w+) (\w+) (\w+) (\d{1,2}\.\d{2}) winner=([01]) moves=([1-9]\d*)')
TOTALS = re.compile(r'huntChecks=(\d+) hunts=(\d+) finished=(\d+) hunterWins=(\d+)')
METHOD = ('Each matchup runs once. The script advances into range and repeats light attacks. '
          'The clock includes the countdown and finish. Moves count enemy actions queued. '
          'These fixed-seed results cannot predict player win rates.')


@dataclass(frozen=True)
class Hunt:
    seconds: Decimal
    won: bool
    moves: int

    def label(self):
        return f'{"W" if self.won else "L"} {self.seconds:.2f}s / {self.moves}'


@dataclass
class Run:
    name: str
    checks: int
    rows: dict[tuple[str, str, str], Hunt]

    @property
    def foes(self):
        if len(self.rows) == len(CURRENT_KEYS):
            return GUARDIANS
        return EXPANDED if len(self.rows) == len(ALL_KEYS) else FOES


def parse(text: str, name: str = 'Check') -> Run:
    """Keep pre-audio hunt runs comparable. YardEvidence audits the other suites."""
    lines = text.lstrip('\ufeff').strip().splitlines()
    if (not lines or lines[-1] != 'success=1' or any(
            s.lstrip().startswith(('FAILED', 'success=', 'complete=')) for s in lines[:-1])):
        raise ValueError(f'{name} did not pass. Inspect the complete native Check report.')
    rows, totals = {}, None
    for line in lines:
        if line.startswith('huntChecks'):
            match = TOTALS.fullmatch(line)
            if not match or totals is not None:
                raise ValueError('Malformed or duplicate hunt summary.')
            totals = tuple(map(int, match.groups()))
        elif line.split(maxsplit=1)[:1] == ['hunt']:
            match = ROW.fullmatch(line.casefold())
            if not match:
                raise ValueError(f'Invalid hunt result {line!r}.')
            level, build, foe, seconds, winner, moves = match.groups()
            key = level, build, foe
            if key not in CURRENT_KEYS or key in rows or not 0 < Decimal(seconds) <= 70:
                raise ValueError(f'Unknown, duplicate or invalid hunt {line!r}.')
            rows[key] = Hunt(Decimal(seconds), winner == '0', int(moves))
    keys = ALL_KEYS if any(k[2] not in FOES for k in rows) else KEYS
    if any(k[2] not in EXPANDED for k in rows):
        keys = CURRENT_KEYS
    if set(rows) != set(keys):
        raise ValueError(f'Expected {len(keys)} distinct hunts in {name}, found {len(rows)}.')
    wins = sum(h.won for h in rows.values())
    if (not totals or totals[0] < 2 * len(keys) or not 0 < wins < len(keys)
            or totals[1:] != (len(keys), len(keys), wins)):
        raise ValueError('Native hunt summary disagrees with the completed matchups.')
    return Run(name, totals[0], rows)


def load(group):
    path = find_report(group)
    print(path)
    return parse(path.read_text(encoding='utf-8-sig'), path.parents[1].name)


def stats(run, keys=None):
    if keys is None:
        keys = run.rows
    group = [run.rows[k] for k in keys]
    return (f'{sum(h.won for h in group)}/{len(group)}',
            f'{median(h.seconds for h in group)}s',
            f'{median(h.moves for h in group):g}',
            str(sum(h.moves == 1 for h in group)))


def highlights(run, before):
    """Call attention to extremes without claiming statistically significant odds."""
    rows = run.rows
    for title, pick in [('Shortest', min), ('Longest', max)]:
        level, build, foe = key = pick(rows, key=lambda k: rows[k].seconds)
        noun = 'move' if rows[key].moves == 1 else 'moves'
        yield (f'{title} encounter · {LEVEL[level]}, {build.title()} against {foe.title()}, '
               f'{rows[key].seconds}s and {rows[key].moves} {noun}.')
    for level in LEVELS:
        for result, verb in [(True, 'won'), (False, 'lost')]:
            sweep = [b.title() for b in STARTS if all(rows[level, b, f].won == result for f in run.foes)]
            if sweep:
                who = 'All builds' if len(sweep) == len(STARTS) else names(sweep)
                yield f'{LEVEL[level]} · {who} {verb} against every creature.'
            creatures = [f.title() for f in run.foes if all(rows[level, b, f].won != result for b in STARTS)]
            if 0 < len(creatures) < len(run.foes):
                yield f'{LEVEL[level]} · {names(creatures)} {verb} against every build.'
    if before:
        common = [k for k in rows if k in before.rows]
        if before.foes != run.foes:
            yield (f'Roster changed · {len(common)} shared matchups. Only identical matchups '
                   'and groups with the same opponents have a comparison.')
        flipped = [k for k in common if rows[k].won != before.rows[k].won]
        gains = sum(rows[k].won for k in flipped)
        yield f'Winner changes · {len(flipped)} total, {gains} in the script’s favour and {len(flipped)-gains} against.'
        key = max(common, key=lambda k: abs(rows[k].seconds - before.rows[k].seconds))
        delta = rows[key].seconds - before.rows[key].seconds
        if delta:
            level, build, foe = key
            yield f'Largest clock change · {LEVEL[level]}, {build.title()} against {foe.title()}, {delta:+.2f}s.'


def names(items):
    return ', '.join(items[:-1]) + ' and ' + items[-1] if len(items) > 1 else items[0]


def tables(run, before=None):
    def compare(current, old):
        return f'{old} → {current}' if old != current else current

    def summary(label, keys, single_foe=False):
        values = stats(run, keys)
        if before and (before.foes == run.foes or single_foe and keys[0] in before.rows):
            values = tuple(map(compare, values, stats(before, keys)))
        return (label, *values)

    columns = ('Script wins', 'Median clock', 'Median moves', 'One move')
    for i, (title, labels) in enumerate([('Difficulty', LEVELS), ('Build', STARTS), ('Creature', run.foes)]):
        body = [summary(LEVEL.get(label, label.title()), [k for k in run.rows if k[i] == label], i == 2)
                for label in labels]
        if i == 0:
            body.append(summary('All hunts', list(run.rows)))
        yield title, (title, *columns), body

    for level in LEVELS:
        def cell(build, foe):
            key = level, build, foe
            value = run.rows[key].label()
            return compare(value, before.rows[key].label()) if before and key in before.rows else value

        yield (LEVEL[level], ('Build', *(f.title() for f in run.foes)),
               [(b.title(), *(cell(b, f) for f in run.foes)) for b in STARTS])


def describe(run, before=None):
    print(METHOD)
    print('W and L show the script result. Each cell gives the encounter clock / enemy moves.')
    if before:
        print(f'{before.name} -> {run.name}. Unchanged numbers appear once.')
    print(f'{run.name} passed {run.checks} hunt checks.')
    for line in highlights(run, before):
        print(line)
    for label, header, body in tables(run, before):
        print(f'\n{label}' if label != header[0] else '')
        lines = [[v.replace('→', '->') for v in row] for row in [header, *body]]
        widths = [max(map(len, column)) for column in zip(*lines)]
        for row in lines:
            print('  '.join([row[0].ljust(widths[0])] + [c.rjust(w) for c, w in zip(row[1:], widths[1:])]))


STYLE = """
* {box-sizing:border-box}
body {margin:0 auto;max-width:73rem;padding:clamp(1rem,4vw,3rem);background:#f7f4ec;color:#162d32;
      font:1rem/1.55 system-ui,sans-serif;font-variant-numeric:tabular-nums}
h1,h2,caption {font:normal 2rem/1.2 Georgia,serif;text-align:left}
h1 {font-size:clamp(2.4rem,6vw,4.5rem);margin:.3rem 0}
h2 {margin:2.3rem 0 .75rem}
header {display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:1.5rem;
        background:#132f33;color:#fffdf5;padding:clamp(1rem,3vw,2rem);border-top:.3rem solid #b58a4a}
header strong {color:#f5d492;letter-spacing:.13em;font-size:.82rem}
dl {display:grid;grid-template-columns:repeat(3,1fr);margin:0;gap:.85rem;flex:1 1 24rem}
dl div {border-left:1px solid #b58a4a;padding-left:clamp(.35rem,1vw,1rem)}
dt {font-size:.85rem;color:#f5d492}
dd {margin:0;font-size:clamp(1.1rem,2.5vw,1.8rem)}
dd small {color:#d8e8e8}
p {max-width:75ch} header p {margin:0;overflow-wrap:anywhere}
a {color:#19575c;text-underline-offset:.25em}
nav {display:flex;flex-wrap:wrap;gap:1rem;margin:1rem 0}
section {overflow:auto;margin:1.5rem 0;break-inside:avoid}
table {width:100%;border-collapse:collapse;white-space:nowrap;text-align:right;background:#fffefa}
caption {font-size:1.55rem;padding-bottom:.55rem}
th,td {padding:.62rem .85rem;border-bottom:1px solid #dbd9d0}
th:first-child {position:sticky;left:0;background:inherit;text-align:left}
thead tr {background:#1e4246;color:white}
tbody tr {background:#fffefa} tbody tr:nth-child(even) {background:#ebece4}
small {display:block;font-size:.83rem;color:#536062}
.win {color:#00614e} .loss {color:#932f1e} .flip {border-left:.25rem solid #9c6814;font-weight:700}
li {margin:.3rem 0}
@media (min-width:60rem) {ul {columns:2;column-gap:3.5rem} li {break-inside:avoid}}
@media (max-width:36rem) {dt,dd small {font-size:.72rem} dl {gap:.3rem} th,td {padding:.5rem}}
@media print {body {background:white;font-size:9pt;padding:0} section {overflow:visible}
th,td {padding:.35rem} nav {display:none} header,thead tr {color:#132f33;background:white}
header strong,dt,dd small {color:#665221} h1 {font-size:24pt} small {font-size:8pt}}
"""


def html(run, before=None):
    title = f'{before.name} → {run.name}' if before else run.name
    comparison = ('Prior values appear above changed results. A bronze edge marks a new winner.'
                  if before else '')
    sections = list(tables(run, before))
    body = [f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hunt balance · {escape(title)}</title><style>{STYLE}</style><body>
<header><div><strong>CONSTANTINOPLE 1150 &nbsp; / &nbsp; THE BRONZE YARD</strong>
<h1>Hunt balance</h1><p>{escape(title)} &nbsp; · &nbsp; {run.checks} checks passed</p></div><dl>"""]
    previous = stats(before) if before and before.foes == run.foes else None
    for i, (name, value) in enumerate(zip(('Script wins', 'Median clock', 'Median moves'), stats(run))):
        prior = f'<small>From {previous[i]}</small>' if previous else ''
        body.append(f'<div><dt>{name}</dt><dd>{value}{prior}</dd></div>')
    body.append(f'</dl></header><main><p>{METHOD}</p><nav aria-label="Report sections">')
    for label, _, _ in sections:
        body.append(f'<a href="#{label}">{label}</a>')
    body.append('</nav><h2>What to replay</h2><ul>')
    body.extend(f'<li>{escape(line)}</li>' for line in highlights(run, before))
    body.append(f'</ul><p>One move counts hunts where the enemy queued a single action. {comparison}</p>')
    for label, header, rows in sections:
        if label == LEVEL[LEVELS[0]]:
            body.append('<h2>All matchups</h2><p>W means the script won. L means it lost. '
                        'Each result shows the encounter clock in seconds followed by the enemy move count.</p>')
        body.append(f'<section tabindex="0" aria-label="{label}" id="{label}"><table><caption>{label}</caption>'
                    '<thead><tr>' + ''.join(f'<th scope="col">{h}</th>' for h in header) + '</tr></thead><tbody>')
        for name, *values in rows:
            body.append(f'<tr><th scope="row">{name}</th>')
            for cell in values:
                old, _, value = cell.rpartition(' → ')
                style = {'W': 'win', 'L': 'loss'}.get(value[0], '')
                if style and old and old[0] != value[0]:
                    style += ' flip'
                prior = f'<small>From {escape(old)}</small>' if old else ''
                body.append(f'<td class="{style}">{prior}{escape(value)}</td>')
            body.append('</tr>')
        body.append('</tbody></table></section>')
    return ''.join(body) + '</main></body></html>\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--group', '--name', help='Check group, defaults to the most recent report')
    parser.add_argument('--before', help='Prior Check group')
    parser.add_argument('--html', type=Path, help='Also create a new standalone HTML file')
    args = parser.parse_args()
    try:
        run = load(args.group)
        before = load(args.before) if args.before else None
        describe(run, before)
        if args.html:
            if args.html.suffix.lower() != '.html':
                raise ValueError('Choose a new .html file.')
            with args.html.open('x', encoding='utf-8') as dest:
                dest.write(html(run, before))
            print(args.html)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
