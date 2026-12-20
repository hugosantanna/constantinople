"""Check source-only street dialogue in the Unreal district. No build or bake.

python -B -X utf8 street_textcheck.py
python -B -X utf8 street_textcheck.py --transcript
python -B -X utf8 street_textcheck.py --project PATH_TO_DISTRICT --json

Reads literal StreetLife pools, SquareVoices and StreetStories Say/Ask/L pairs.
Quick and well IDs refer to data slots. Story ordinals locate calls in this
revision only. Use FStreetTalk::Verify via Develop.cmd CheckYard for playable
branches, then TestCampaign in both languages for input and rendered layout.
"""
import argparse
import ast
from collections import Counter
import csv
import json
from pathlib import Path
import re
import sys


DISTRICT = Path(__file__).resolve().parents[1]
REGIA = 'Source/Regia/'
QUICK = REGIA + 'StreetLife.cpp'
WELL = REGIA + 'SquareVoices.inl'
STORIES = REGIA + 'StreetStories.cpp'
HEADER = REGIA + 'StreetTalk.h'
SOURCES = (QUICK, WELL, STORIES, HEADER, 'Tools/wardrobe.py', 'Tools/routines.py',
           'Tools/square.py', 'Tools/squarefolk.py')
# Say/Ask mirror StreetTalkTest.cpp. Quick and well budgets are editorial
# review limits. The well includes the longer, existing Leontios exchange.
LIMITS = {'quick': 76, 'well': 110, 'say': 190, 'ask': 68, 'label': 40}
SCOPE = ('Literal street dialogue only. Story ordinals are source locations, not save IDs. '
         'CheckYard covers branches. TestCampaign covers controls and rendered layout.')

# Wire order shared by the existing route baker and APassers::Decode.
# These snapshots catch a reordered cast even when the array lengths match.
COSTUMES = (
    ('Buyer', 'Shop'), ('Carver', 'Carver'), ('Dyer', 'Dyer'), ('Visitor', 'Bystander'),
    ('Spinner', 'Spinner'), ('Baker', 'Bakery[0]'), ('Potter', 'Households[3]'),
    ('Pilgrim', 'Pilgrim'), ('Spice', 'Spice'), ('Seller', 'Shop'), ('Widow', 'Bystander'),
    ('Clerk', 'Clerk'), ('Ceramist', 'Households[3]'), ('Tavern', 'Inn'),
    ('Courier', 'Messenger'), ('Reader', 'Reader'), ('Cloth', 'Households[8]'),
    ('Gardener', 'Households[0]'), ('Guest', 'Bystander'), ('Cook', 'Cook'),
)
# Households and Bakery have no per-row C++ identifier. Their English
# fallback label is the review anchor for intentional renames and swaps.
DUTIES = (
    ('vegetables', 'Gardener'), ('poultry', 'Poultry keeper'), ('weaving', 'Weaver'),
    ('pottery', 'Potter'), ('provisions', 'Provisioner'), ('errands', 'Errand runner'),
    ('housework', 'Neighbour'), ('shipping', 'Shipping agent'), ('cloth_trade', 'Cloth merchant'),
)
ROLE_ORDER = {'Households': tuple(label for _, label in DUTIES),
              'Bakery': ('Kneader', 'Oven hand', 'Bread seller', 'Bread customer')}
# One-based IDs are packed into the upper bits of each square.py route.
SQUARE = (
    ('Niketas', 'CourtyardElder'), ('Irene', 'CourtyardGuest'),
    ('Loukas', 'LintelReader'), ('Damianos', 'LintelDyeworker'),
    ('Anna', 'Cloth'), ('Leontios', 'Clerk'), ('Kosmas', 'Reader'), ('Thekla', 'Spinner'),
    ('Andreas', 'Tavern'), ('Kassia', 'Cook'), ('Stephanos', 'Carver'), ('Petros', 'Gardener'),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_sources(project):
    return {file: (project / file).read_text(encoding='utf-8-sig') for file in SOURCES}


def table(files, module, name):
    """Only read literal declarations. Never import the geometry or art modules."""
    file = 'Tools/' + module + '.py'
    for node in ast.parse(files[file], filename=file).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name
                                               for t in node.targets):
            if name == 'TAILORS' and isinstance(node.value, ast.Dict):
                return tuple(ast.literal_eval(key) for key in node.value.keys)
            return ast.literal_eval(node.value)
    raise ValueError(f'{file}: missing {name} data')


def check_cast(files):
    require(table(files, 'wardrobe', 'TAILORS') == tuple(key for key, _ in COSTUMES),
            'Tools/wardrobe.py: TAILORS order changed. Review StreetRoles and costume IDs.')
    require(table(files, 'routines', 'DUTIES') == tuple(key for key, _ in DUTIES),
            'Tools/routines.py: DUTIES order changed. Review Households and route IDs.')
    seats = table(files, 'squarefolk', 'SEATED')
    pairs = table(files, 'square', 'PAIRS')
    require(len(seats) == 4 and all(len(pair) == 2 for pair in pairs),
            'Tools/square.py: expected four seats and pairs of standing speakers')
    models = tuple(seats) + tuple(person[0] for pair in pairs for person in pair)
    require(models == tuple(model for _, model in SQUARE),
            'Tools/square.py: seat or pair order changed. Review SquareVoices IDs.')


# Keep quoted text opaque when looking for braces or commas. Mask comments
# and retain original line numbers. Only ordinary TEXT("...") is supported.
QUOTED = r'"(?:\\.|[^"\\])*"'
TOKEN = re.compile(rf'//[^\n]*|/\*[\s\S]*?\*/|\bTEXT\s*\(\s*(?P<literal>{QUOTED})\s*\)|{QUOTED}')
DECL = re.compile(r'\bconstexpr\s+(FRole|FLine|FSaying)\s+(\w+)\s*(\[\s*\])?\s*=\s*(\{[^;]*\})\s*;')


class Source:
    def __init__(self, file, text):
        self.file = file
        self.values = {}
        self.used = set()

        def mask(match):
            newlines = '\n' * match[0].count('\n')
            if match['literal'] is None:
                return ' ' + newlines
            line = 1 + text.count('\n', 0, match.start())
            key = f'@{len(self.values)}'
            try:
                self.values[key] = line, json.loads(match['literal'])
            except ValueError as exc:
                raise ValueError(f'{file}:{line}: unsupported escape inside TEXT') from exc
            return repr(key) + newlines

        self.code = TOKEN.sub(mask, text)
        missing = re.search(r'\bTEXT\s*\(', self.code)
        if missing:
            line = self.code.count('\n', 0, missing.start()) + 1
            raise ValueError(f'{file}:{line}: expected a single string literal in TEXT')

    def take(self, key):
        require(isinstance(key, str) and key in self.values and key not in self.used,
                f'{self.file}: expected a distinct TEXT literal per field')
        self.used.add(key)
        return self.values[key]

    def finish(self):
        for key, (line, _) in self.values.items():
            require(key in self.used, f'{self.file}:{line}: unrecognised dialogue shape. Review the checker.')

    def pools(self):
        for match in DECL.finditer(self.code):
            kind, name, array, body = match.groups()
            where = f'{self.file}:{self.code.count(chr(10), 0, match.start()) + 1} {name}'
            # A literal pool may contain only braces, commas and masked text.
            require(re.fullmatch(r"(?:[\s{},]|'@\d+')+", body), f'{where}: nonliteral table')
            try:
                data = ast.literal_eval(body.replace('{', '[').replace('}', ']'))
            except (ValueError, SyntaxError) as exc:
                raise ValueError(f'{where}: malformed literal table') from exc
            require(data, f'{where}: empty table')
            yield kind, name, bool(array), data


def add(rows, src, key, kind, pair):
    require(isinstance(pair, (list, tuple)) and len(pair) == 2,
            f'{src.file} {key}: expected one EN and one pt-BR literal')
    (line, en), (other, br) = map(src.take, pair)
    for lang, value, number in (('en', en, line), ('pt-BR', br, other)):
        where = f'{src.file}:{number} {key} {lang}'
        require(value.strip() and value.isprintable(), f'{where}: blank or control character')
        size = len(value.encode('utf-16-le')) // 2
        require(size <= LIMITS[kind], f'{where}: {size} UTF-16 units exceeds {LIMITS[kind]}')
    require(en.strip() != br.strip(), f'{src.file}:{line} {key}: identical EN and pt-BR text')
    rows.append(dict(id=key, kind=kind, file=src.file, line=line, en=en, pt_br=br))


def quick(rows, src):
    roles = set()
    counts = {}
    for kind, name, array, values in src.pools():
        require(kind in ('FRole', 'FLine'), f'{src.file}: unexpected {kind} table')
        groups = values if kind == 'FRole' and array else [values]
        require(name not in counts, f'{src.file}: duplicate table {name}')
        if name in ROLE_ORDER:
            require(len(groups) == len(ROLE_ORDER[name]), f'{src.file}: wrong count for {name}')
        counts[name] = len(groups)
        for index, group in enumerate(groups):
            slot = f'{name}[{index}]' if kind == 'FRole' and array else name
            key = f'quick/{slot}'
            if kind == 'FRole':
                require(isinstance(group, list) and len(group) == 2, f'{src.file} {slot}: missing role or replies')
                label, group = group
                add(rows, src, key + '/label', 'label', label)
                if name in ROLE_ORDER:
                    expected = ROLE_ORDER[name][index]
                    require(rows[-1]['en'] == expected,
                            f'{src.file} {slot}: expected {expected}. Review role order or rename.')
                roles.add(slot)
            require(isinstance(group, list) and len(group) == 4, f'{src.file} {slot}: expected four replies')
            for i, pair in enumerate(group, 1):
                add(rows, src, f'{key}/{i}', 'quick', pair)
            for lang in ('en', 'pt_br'):
                require(len({row[lang].strip() for row in rows[-4:]}) == 4,
                        f'{src.file} {slot}: repeated {lang} reply')
    src.finish()
    for pool in ROLE_ORDER:
        require(pool in counts, f'{src.file}: missing {pool} table')
    require(counts.get('Children') == 3, f'{src.file}: expected three child roles')
    mapping = re.search(r'\bStreetRoles\s*\[\s*\]\s*=\s*\{([^;]*)\}\s*;', src.code)
    require(mapping, f'{src.file}: missing StreetRoles')
    entries = re.sub(r'\s+', '', mapping[1]).rstrip(',').split(',')
    require(len(entries) == len(COSTUMES), f'{src.file}: StreetRoles count differs from TAILORS')
    for value, (costume, role) in zip(entries, COSTUMES):
        require(value == '&' + role and role in roles,
                f'{src.file}: StreetRoles for {costume} should reference {role}')


def well(rows, src):
    pools = list(src.pools())
    require(len(pools) == 1 and pools[0][:3] == ('FSaying', 'SquareVoices', True),
            f'{src.file}: expected SquareVoices')
    cast = pools[0][3]
    require(len(cast) == len(SQUARE), f'{src.file}: speaker count differs from square.py')
    for number, (entry, (name, _)) in enumerate(zip(cast, SQUARE), 1):
        require(isinstance(entry, list) and len(entry) == 5, f'{src.file}: incomplete voice {number}')
        line, speaker = src.take(entry[0])
        require(speaker == name, f'{src.file}:{line}: voice {number} expected {name}, found {speaker}')
        add(rows, src, f'well/{name}/first', 'well', entry[1:3])
        add(rows, src, f'well/{name}/again', 'well', entry[3:5])
        for lang in ('en', 'pt_br'):
            require(rows[-1][lang] != rows[-2][lang], f'{src.file}:{line}: repeated {name} greeting')
    src.finish()


# Parse the three local call signatures in StreetStories. The Family prompt
# has the same two-arm conditional in both languages.
CALL = re.compile(r'\b(Say|Ask|L)\s*\(([^()]*)\)')
FIELD = re.compile(r"(?:(\w+)\?'(@\d+)':)?'(@\d+)'")


def stories(rows, src, header):
    enum = re.search(r'\benum\s+class\s+EReply\b[^{]*\{([^}]*)\}', header.code)
    require(enum, f'{HEADER}: missing EReply')
    allowed = {value.strip() for value in enum[1].split(',')}
    ordinals = Counter()
    for match in CALL.finditer(src.code):
        call, args = match.groups()
        kind = {'L': 'label', 'Say': 'say', 'Ask': 'ask'}[call]
        args = re.sub(r'\s+', '', args)
        if call == 'L' and '@' not in args:
            continue  # Forwarding variables from the two local helpers.
        where = f'{src.file}:{src.code.count(chr(10), 0, match.start()) + 1}'
        key = 'story/' + kind
        if call == 'Ask':
            topic, _, args = args.partition(',')
            name = topic.removeprefix('EReply::')
            require(topic == 'EReply::' + name and name and name in allowed,
                    f'{where}: unknown EReply key {topic}')
            key += '/' + name
        parts = [FIELD.fullmatch(text) for text in args.split(',')]
        require(len(parts) == 2 and all(parts), f'{where}: expected EN and pt-BR literals for {call}')
        en, br = parts
        require(en[1] == br[1], f'{where}: language branches use different conditions')
        ordinals[key] += 1
        key += '/' + str(ordinals[key])
        if en[1]:
            add(rows, src, key + '/' + en[1], kind, (en[2], br[2]))
            key += '/else'
        add(rows, src, key, kind, (en[3], br[3]))
    src.finish()
    require(ordinals['story/say'] and ordinals['story/ask/Leave'],
            f'{src.file}: expected spoken dialogue and a Leave choice')


def audit(files):
    check_cast(files)
    rows = []
    quick(rows, Source(QUICK, files[QUICK]))
    well(rows, Source(WELL, files[WELL]))
    stories(rows, Source(STORIES, files[STORIES]), Source(HEADER, files[HEADER]))
    require(len({row['id'] for row in rows}) == len(rows), 'Duplicate transcript ID')
    return rows


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--project', type=Path, default=DISTRICT, help='District directory containing Source and Tools')
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--transcript', action='store_true', help='Write UTF-8 bilingual TSV to stdout')
    mode.add_argument('--json', action='store_true', help='Write one JSON report to stdout, including failures')
    options = cli.parse_args(argv)
    try:
        rows = audit(read_sources(options.project))
    except (OSError, ValueError, SyntaxError, TypeError, IndexError) as exc:
        if options.json:
            print(json.dumps(dict(schema=1, ok=False, error=str(exc), scope=SCOPE), ensure_ascii=False))
        else:
            print('FAIL:', exc, file=sys.stderr)
        return 1
    counts = Counter(row['kind'] for row in rows)
    if options.json:
        print(json.dumps(dict(schema=1, ok=True, scope=SCOPE, limits_utf16=LIMITS,
                              counts=counts, rows=rows), ensure_ascii=False))
    elif options.transcript:
        writer = csv.DictWriter(sys.stdout, fieldnames=('id', 'kind', 'file', 'line', 'en', 'pt_br'),
                                delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    else:
        print(f'PASS {len(rows)} EN/pt-BR pairs: ' + ', '.join(f'{count} {kind}' for kind, count in counts.items()))
        print(SCOPE)
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    sys.exit(main())
