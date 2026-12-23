"""Check the reader, the catalogue's coverage of the game code and the built page.

Run with  python -B -X utf8 balance_test.py
"""
from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
from functools import lru_cache
import io
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

import build
import model
import source
from source import Moved, Source, value

# The warden below was worked out by hand from the tables at this revision.
# Later balance changes leave it alone.
PINNED = '23c2ad70355dfd7bac7f3e0c03a7b5eb0125c896'
STAGED = re.compile(r'Test|Check|Capture|Film|Walk|Proof|Balance')
DISPLAY = re.compile(r'HUD|Menu|Draw|Effects|FX|Stage|Marks|Audio|Sound|Paint')


@lru_cache(maxsize=None)
def game() -> Source:
    return Source()


@lru_cache(maxsize=None)
def data() -> dict:
    return build.assemble(game())


def mode(name: str) -> str:
    return 'vault' if name.startswith(('Delve', 'Crypt')) else 'training'


def scan(pattern: str, *files: str):
    """(captured text, file:line) in live game code, found without the table reader."""
    src = game()
    for name in files or [n for n in src.names() if not STAGED.search(n)]:
        for m in re.finditer(pattern, src.text(name)):
            yield m[1], src.at(name, m.start())


def facts(node, path=''):
    """Every dict that carries a source line, with a readable path."""
    if isinstance(node, dict):
        if isinstance(node.get('at'), str):
            yield path, node
        for k, v in node.items():
            yield from facts(v, f'{path}/{k}')
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from facts(v, f'{path}/{build.key(v) or i}')


def quiet(*argv) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    out.reconfigure = lambda **_: None
    with redirect_stdout(out), redirect_stderr(err):
        code = build.main(list(argv))
    return code, out.getvalue() + err.getvalue()


class Reader(unittest.TestCase):
    def folder(self, **files):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        for name, text in files.items():
            (Path(home.name) / f'{name}.cpp').write_text(text, 'utf-8')
        return Source(Path(home.name))

    def test_literals(self):
        for text, expected in {'.15f': .15, '26': 26, '-1': -1, '3u': 3, '1.e-6f': 1e-6, 'true': True,
                               'NAME_None': None, 'INDEX_NONE': None, '"axe"': 'axe', 'FName("axe")': 'axe',
                               'TEXT("a, b (c)")': 'a, b (c)', r'TEXT("a \"b\"")': 'a "b"',
                               '{1,{2,.5f},{}}': [1, [2, .5], []], 'W*2.f': 'W*2.f'}.items():
            self.assertEqual(value(text), expected, text)
        self.assertIsInstance(value('26'), int)
        self.assertIsInstance(value('26.f'), float)

    def test_split_ignores_quotes_and_brackets(self):
        self.assertEqual(source.split('"a,b",f(1,2),{3,4}'), ['"a,b"', 'f(1,2)', '{3,4}'])

    def test_comments_keep_lines(self):
        text = 'a /* 1\n2 */ b // "c\n"// kept" d'
        plain = source.uncomment(text)
        self.assertEqual(len(plain), len(text))
        self.assertEqual(plain.count('\n'), 2)
        self.assertIn('"// kept"', plain)
        self.assertNotIn('"c', plain)

    def test_calls_and_lines(self):
        src = self.folder(Kit='\n// Weapon("ghost",9)\nauto Weapon=[&](int A){};\nWeapon("axe",\n  36,.23f);\n  G.Weapon("no",1);\n')
        rows = src.calls('Kit.cpp', 'Weapon')
        self.assertEqual([(r.args, r.at) for r in rows], [(['axe', 36, .23], 'Kit.cpp:4')])
        with self.assertRaises(Moved):
            src.calls('Kit.cpp', 'Armor')

    def test_table_rows_carry_their_own_line(self):
        src = self.folder(Kit='FRow Rack[]={\n {"a",{1,2}},\n {"b",{3}}\n};')
        self.assertEqual([(r.args, r.at) for r in src.table('Kit.cpp', r'FRow Rack\[\]=')],
                         [(['a', [1, 2]], 'Kit.cpp:2'), (['b', [3]], 'Kit.cpp:3')])

    def test_find_needs_exactly_one_match(self):
        src = self.folder(Kit='x=.5f;\nx=.7f;\ny = 3 ;')
        self.assertEqual(src.one('Kit.cpp', r'y = (\d+)'), (3, 'Kit.cpp:3'))
        for pattern in (r'z=([.\d]+)f', r'x=([.\d]+)f'):
            with self.assertRaises(Moved):
                src.one('Kit.cpp', pattern)
        with self.assertRaises(Moved):
            src.table('Kit.cpp', 'Missing=')
        with self.assertRaises(Moved):
            src.text('Gone.cpp')

    def test_percent(self):
        self.assertEqual([source.pct(x) for x in (1.1, .75, 1.0)], ['+10%', '-25%', '+0%'])


class Coverage(unittest.TestCase):
    """A rule or a row added to the game must be added to the catalogue."""

    def missing(self, kind, found, known):
        gaps = [f'{at}  {kind} "{name}"' for name, at in found if name not in known]
        self.assertFalse(gaps, 'Not in the catalogue:\n' + '\n'.join(gaps))

    def test_rows(self):
        d = data()
        ids = lambda name, field: {row['id'] for row in d[name][field]}
        gear = ids('gear', 'armour') | ids('gear', 'seals')
        for function, file, known in (
                ('Weapon', 'YardKit.cpp', ids('gear', 'weapons')), ('Armor', 'YardKit.cpp', gear),
                ('Art', 'YardKit.cpp', ids('spells', 'spells')), ('Study', 'YardTrees.cpp', ids('talents', 'talents')),
                ('Build', 'YardTrees.cpp', ids('callings', 'callings')), ('Level', 'YardTrees.cpp', ids('difficulty', 'levels'))):
            found = list(scan(rf'\b{function}\(\s*"(\w+)"', file))
            self.assertTrue(found, function)
            self.missing(function, found, known)
            self.assertEqual({n for n, _ in found} if function != 'Armor' else gear, known)
        found = list(scan(r'\{"(\w+)","\w+","\w+","\w+","\w+",\s*TEXT', 'YardHunt.cpp'))
        self.assertGreaterEqual(len(found), 8)
        self.missing('creature', found, ids('creatures', 'creatures'))

    def test_rows_added_outside_the_tables(self):
        # The same helpers in another file would escape the table reader.
        for function, home in (('Weapon', 'YardKit.cpp'), ('Armor', 'YardKit.cpp'), ('Art', 'YardKit.cpp'),
                               ('Study', 'YardTrees.cpp'), ('Build', 'YardTrees.cpp'), ('Level', 'YardTrees.cpp')):
            src = game()
            for name in src.names():
                if name == home or not name.startswith(('Yard', 'Delve', 'Crypt', 'Chapter')) or STAGED.search(name):
                    continue
                m = re.search(rf'(?<![\w.>:]){function}\(\s*"\w+"\s*,\s*"\w+"', src.text(name))
                self.assertIsNone(m, m and f'{src.at(name, m.start())} declares a {function} row outside {home}')

    def test_talent_rules(self):
        talents = {t['id']: t for t in data()['talents']['talents']}
        found = list(scan(r'\bHas\("(\w+)"\)'))
        self.assertGreater(len(found), 15)
        self.missing('talent', found, talents)
        for name, at in found:
            file = at.partition(':')[0]
            if DISPLAY.search(file):
                continue
            for m in ('training', 'vault') if file == 'YardProfile.cpp' else (mode(file),):
                lines = [f['at'] for f in talents[name][m]]
                self.assertTrue(any(line.startswith(file + ':') for line in lines),
                                f'{at}  talent "{name}" has a {m} rule that talents.json does not cite')

    def test_status_effects(self):
        effects = data()['effects']['effects']
        found = list(scan(r'\bEffects\.Add\(\s*"(\w+)"'))
        self.assertGreater(len(found), 8)
        for name, at in found:
            m = mode(at)
            near = {e['id'] for e in effects if e['mode'] in (m, 'both')
                    and (name in re.split(r'\W', e['id']) or any(f['at'] == at for f in e['facts']))}
            self.assertTrue(near, f'{at}  effect "{name}" is missing from effects.json for {m}')

    def test_seals_and_worn_gear_with_rules(self):
        gear = data()['gear']
        for part, name, at in ((m[1], m[2], game().at('YardProfile.cpp', m.start())) for m in
                               re.finditer(r'Wears\("(\w+)","(\w+)"\)', game().text('YardProfile.cpp'))):
            rows = {g['id']: g for g in gear['seals'] + gear['armour']}
            self.assertIn(name, rows, at)
            self.assertTrue(rows[name]['facts'], f'{at}  {part} "{name}" has a rule but no facts')

    def test_every_vault_kit(self):
        kits = {w: c['id'] for c in data()['callings']['callings'] for w in c['vaultWeapons']}
        rows = re.findall(r'\{"(\w+)","(\w+)"\}', game().text('Delve.cpp'))
        self.assertEqual(dict(rows), kits)


class Lines(unittest.TestCase):
    def test_every_reference(self):
        src, wrong, count = game(), [], 0
        for path, row in facts(data()):
            file, _, digits = row['at'].partition(':')
            body = src.text(file).split('\n')
            count += 1
            if not digits.isdigit() or not 1 <= int(digits) <= len(body) or not body[int(digits) - 1].strip():
                wrong.append(f'{path}  {row["at"]} is not a line of code')
                continue
            raw = row.get('raw')
            if isinstance(raw, bool) or not isinstance(raw, (int, float)):
                continue
            here = int(digits) - 1
            literals = lambda text: {abs(float(m[0].rstrip('fFuU'))) for m in source.NUMBER.finditer(text)}
            if abs(raw) in literals(body[here]) or abs(raw) in (0, 1, 2):
                continue
            # A derived number has no literal. A literal next door means a wrong line.
            near = [i + 1 for i in range(max(0, here - 3), min(len(body), here + 4)) if abs(raw) in literals(body[i])]
            if near:
                wrong.append(f'{path}  {raw} is on {file}:{near[0]}, not {row["at"]}')
        self.assertGreater(count, 200)
        self.assertFalse(wrong, '\n'.join(wrong[:20]))


class Page(unittest.TestCase):
    def setUp(self):
        self.html = build.PAGE.read_text('utf-8')

    def test_committed_output_matches_the_game(self):
        self.assertEqual(build.stale(data(), game()), [])

    def test_self_contained(self):
        self.assertNotIn(build.TOKEN, self.html)
        loads = re.findall(r'(?i)<(?:script|img|iframe|link|source|video|audio)\b[^>]*\b(?:src|href)\s*=\s*["\']?(?!data:)[^\s>"\']+'
                           r'|@import|url\(\s*["\']?(?:https?:)?//[^)]*|\bfetch\(|XMLHttpRequest|\bimport\(', self.html)
        self.assertFalse(loads, loads)

    def test_embedded_data(self):
        shown = build.embedded(self.html)
        self.assertRegex(shown['revision']['game'], r'^[0-9a-f]{7,}$')
        self.assertEqual(shown.keys() - {'revision'}, data().keys())

    def test_files_read_back(self):
        for node in (data()['matchups'], {'a': [], 'b': {}, 'c': [1, 'x, [y]'], 'd': [[1], {'e': None}]}):
            text = build.encode(node)
            self.assertEqual(build.json.loads(text), node)
        self.assertIn('\n "c": [1, "x, [y]"],\n', text)

    def test_stale_output_is_named(self):
        changed = {**data(), 'gear': {**data()['gear'], 'weapons': [
            {**w, 'damage': 99} if w['id'] == 'axe' else w for w in data()['gear']['weapons']]}}
        problems = build.stale(changed, game())
        self.assertEqual(len(problems), 2, problems)
        self.assertRegex(problems[0], r'^data/gear\.json .*axe / damage .*-> 99')
        self.assertTrue(problems[1].startswith('index.html'))

    def test_observations(self):
        items = {i['id']: i for i in data()['watch']['items']}
        for t in data()['talents']['talents']:
            self.assertEqual(f'talent-{t["id"]}' in items, not (t['training'] and t['vault']), t['id'])
        self.assertIn('Riposte', items['talents-differ']['text'])
        self.assertNotIn('Firm grip', items['talents-differ']['text'])
        self.assertIn('Knot seal', items['vault-kits']['text'])

    def test_no_boons_is_only_claimed_while_true(self):
        """Carrying one more thing between rooms must drop the claim."""
        self.assertIn('no-boons', [i['id'] for i in data()['watch']['items']])
        with tempfile.TemporaryDirectory() as home:
            for name in game().files:
                (Path(home) / name).write_bytes((game().folder / name).read_bytes())
            path = Path(home) / 'DelveExpedition.cpp'
            text = path.read_text('utf-8-sig')
            self.assertEqual(text.count('V.Flasks=Flasks;'), 1)
            path.write_text(text.replace('V.Flasks=Flasks;', 'V.Flasks=Flasks;V.Boons=Boons;'), 'utf-8')
            items = build.assemble(Source(Path(home)))['watch']['items']
        self.assertNotIn('no-boons', [i['id'] for i in items])


class Comparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data()
        cls.home = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.home.cleanup)
        for name in game().files:
            (Path(cls.home.name) / name).write_bytes((game().folder / name).read_bytes())

    def edited(self, name, change):
        """Assemble with one file changed, then put it back."""
        path = Path(self.home.name) / name
        original = path.read_bytes()
        self.addCleanup(path.write_bytes, original)
        text = original.decode('utf-8-sig').replace('\r\n', '\n')
        after = change(text)
        self.assertNotEqual(text, after)
        path.write_text(after, 'utf-8')
        return build.assemble(Source(Path(self.home.name)))

    def test_planted_change(self):
        damage = next(w['damage'] for w in data()['gear']['weapons'] if w['id'] == 'axe')
        after = self.edited('YardKit.cpp', lambda t: re.sub(
            rf'(Weapon\("axe","haft","cut",1,){damage}\b', rf'\g<1>{damage + 2}', t))
        report = build.report(data(), after)
        self.assertRegex(report, rf'(?m)^gear / weapons / axe / damage  {damage} -> {damage + 2}  YardKit\.cpp:\d+$')
        self.assertIn('matchups: ', report)
        table = build.report(data(), after, markdown=True)
        self.assertRegex(table, rf'(?m)^\| gear / weapons / axe / damage \| {damage} \| {damage + 2} \| YardKit\.cpp:\d+ \|$')

    def test_moved_lines_are_not_changes(self):
        after = self.edited('YardKit.cpp', lambda t: '\n\n' + t)
        self.assertNotEqual(after, data())
        self.assertEqual(build.report(data(), after), 'No balance changes.')

    def test_entries_match_by_name(self):
        old = {'rows': [{'id': 'a', 'n': 1}, {'id': 'b', 'n': 2}]}
        new = {'rows': [{'id': 'c', 'n': 9}, {'id': 'a', 'n': 1}, {'id': 'b', 'n': 3}]}
        self.assertEqual([r[0] for r in build.compare(old, new)], [('rows', 'c'), ('rows', 'b', 'n')])

    def test_revision_from_git(self):
        code, text = quiet('--against', 'HEAD')
        self.assertEqual(code, 0, text)

    def test_moved_rule_is_one_line(self):
        path = Path(self.home.name) / 'YardKit.cpp'
        self.addCleanup(path.write_bytes, path.read_bytes())
        path.write_text('// emptied\n', 'utf-8')
        code, text = quiet('--check', '--source', self.home.name)
        self.assertEqual(code, 2)
        self.assertRegex(text, r'^Balance page not built\. .+\n$')


class Attributes(unittest.TestCase):
    def test_warden_by_hand(self):
        known = subprocess.run(['git', '-C', str(source.REPO), 'cat-file', '-e', PINNED + '^{commit}'],
                               capture_output=True)
        if known.returncode:
            self.skipTest('The pinned revision is missing from a shallow clone.')
        gear = dict(weapon='sword', shield='kite', head='helm', torso='mail', hands='wraps', legs='chausses',
                    feet='boots', charm='sun')
        got = model.attributes(Source(ref=PINNED), gear, ['iron', 'wall', 'riposte'])
        # 25 kg of 38 is a load of .657895. Armour is 7+10+32+2+11+5.
        expected = dict(hp=160, stamina=110, mana=85, hpRegen=1.9, staminaRegen=15.276316, manaRegen=8, damage=28.6,
                        speed=1.416118, armor=67, pierce=.15, reach=158, block=.91, weight=25, capacity=38, move=283.5,
                        resist=0, spellPower=1, poise=63.48, cost=14.282895, guardCost=.75)
        self.assertEqual(got.keys(), expected.keys())
        for name, number in expected.items():
            self.assertAlmostEqual(got[name], number, delta=.00051, msg=name)


if __name__ == '__main__':
    unittest.main()
