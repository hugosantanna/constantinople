"""Read balance values out of the Regia C++ sources, with the line each came from.

Nothing here knows a game number. A table or a rule that no longer matches is an
error, so a refactor in the game cannot leave an old value on the page.
"""
from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
FOLDER = 'Constantinople1150/District/Source/Regia'
REPO = HERE.parents[1]
NUMBER = re.compile(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?[fFuU]*')
STRING = re.compile(r'"((?:[^"\\]|\\.)*)"')


class Moved(ValueError):
    """The code changed shape. Update the matching rule beside this tool."""


@dataclass(frozen=True)
class Row:
    """One parsed call or table row. args holds Python values, raw C++ otherwise."""
    args: list
    at: str


def value(text: str):
    """Turn one C++ literal into a Python value. Expressions stay as source text."""
    text = text.strip()
    if text.startswith('{') and text.endswith('}'):
        return [value(part) for part in split(text[1:-1])]
    if text in ('NAME_None', 'nullptr', 'INDEX_NONE'):
        return None
    if text in ('true', 'false'):
        return text == 'true'
    literal = re.fullmatch(r'(?:TEXT|FName)\(\s*("(?:[^"\\]|\\.)*")\s*\)', text)
    quoted = STRING.fullmatch(literal[1] if literal else text)
    if quoted:
        return quoted[1].replace('\\"', '"').replace('\\\\', '\\')
    if NUMBER.fullmatch(text):
        return number(text)
    return text


def number(text: str):
    plain = text.rstrip('fFuU')
    return int(plain) if re.fullmatch(r'[-+]?\d+', plain) else float(plain)


def split(text: str) -> list[str]:
    """Split on top-level commas, ignoring brackets and quoted text."""
    parts, depth, start, quoted, i = [], 0, 0, False, 0
    while i < len(text):
        c = text[i]
        if quoted:
            if c == '\\':
                i += 1
            elif c == '"':
                quoted = False
        elif c == '"':
            quoted = True
        elif c in '([{':
            depth += 1
        elif c in ')]}':
            depth -= 1
        elif c == ',' and not depth:
            parts.append(text[start:i])
            start = i + 1
        i += 1
    if text[start:].strip():
        parts.append(text[start:])
    return parts


def close(text: str, start: int) -> int:
    """Index of the bracket that closes the one at start."""
    depth, quoted, i = 0, False, start
    while i < len(text):
        c = text[i]
        if quoted:
            if c == '\\':
                i += 1
            elif c == '"':
                quoted = False
        elif c == '"':
            quoted = True
        elif c in '([{':
            depth += 1
        elif c in ')]}':
            depth -= 1
            if not depth:
                return i
        i += 1
    raise Moved(f'Unbalanced brackets after {text[start:start + 60]!r}')


def uncomment(text: str) -> str:
    """Blank comments without moving any character, so line numbers survive."""
    pattern = re.compile(r'"(?:[^"\\\n]|\\.)*"|//[^\n]*|/\*.*?\*/', re.S)
    return pattern.sub(lambda m: m[0] if m[0][0] == '"' else re.sub(r'[^\n]', ' ', m[0]), text)


class Source:
    """The game code in the working tree, or in any Git revision."""

    def __init__(self, folder: Path | None = None, ref: str | None = None):
        self.folder = Path(folder) if folder else REPO / FOLDER
        self.ref = ref
        self.files: dict[str, tuple[str, list[int]]] = {}

    def text(self, name: str) -> str:
        if name not in self.files:
            if self.ref:
                run = subprocess.run(['git', '-C', str(REPO), 'show', f'{self.ref}:{FOLDER}/{name}'],
                                     capture_output=True)
                if run.returncode:
                    raise Moved(f'{name} is missing at {self.ref}.')
                raw = run.stdout.decode('utf-8-sig')
            else:
                path = self.folder / name
                if not path.is_file():
                    raise Moved(f'{name} is missing from {FOLDER}.')
                raw = path.read_text('utf-8-sig')
            body = uncomment(raw.replace('\r\n', '\n'))
            self.files[name] = body, [m.start() for m in re.finditer('\n', body)]
        return self.files[name][0]

    def names(self) -> list[str]:
        if self.ref:
            run = subprocess.run(['git', '-C', str(REPO), 'ls-tree', '--name-only', f'{self.ref}:{FOLDER}'],
                                 capture_output=True, text=True, check=True)
            found = run.stdout.split()
        else:
            found = [p.name for p in self.folder.iterdir()]
        return sorted(n for n in found if n.endswith(('.cpp', '.h', '.inl')))

    def at(self, name: str, offset: int) -> str:
        self.text(name)
        return f'{name}:{bisect_right(self.files[name][1], offset - 1) + 1}'

    def calls(self, name: str, function: str) -> list[Row]:
        """Every call such as Weapon("sword", ...). The first argument must be a string."""
        text = self.text(name)
        rows = []
        for m in re.finditer(rf'(?<![\w.>:]){function}\(\s*(?=")', text):
            opening = text.index('(', m.start())
            end = close(text, opening)
            rows.append(Row([value(a) for a in split(text[opening + 1:end])], self.at(name, m.start())))
        if not rows:
            raise Moved(f'No {function}("...") calls in {name}.')
        return rows

    def table(self, name: str, declaration: str) -> list[Row]:
        """Rows of a braced initialiser. declaration is a regex ending before the brace."""
        text = self.text(name)
        found = list(re.finditer(declaration + r'\s*(?=\{)', text))
        if len(found) != 1:
            raise Moved(f'Expected one table {declaration!r} in {name}, found {len(found)}.')
        opening = found[0].end()
        inner, base = text[opening + 1:close(text, opening)], opening + 1
        rows = []
        for part in split(inner):
            lead = len(part) - len(part.lstrip())
            rows.append(Row(value(part) if part.strip().startswith('{') else [value(part)],
                            self.at(name, base + lead)))
            base += len(part) + 1
        return rows

    def find(self, name: str, pattern: str) -> tuple[list, str]:
        """Values of the capture groups in a pattern, and the line of the first."""
        values, lines = self.spots(name, pattern)
        return values, lines[0]

    def spots(self, name: str, pattern: str) -> tuple[list, list[str]]:
        """Values of the capture groups and the line of each. The pattern must match exactly once.

        Spaces in the pattern match any run of whitespace, including none.
        """
        text = self.text(name)
        found = list(re.finditer(pattern.replace(' ', r'\s*'), text))
        if len(found) != 1:
            raise Moved(f'Expected one match in {name}, found {len(found)}: {pattern}')
        m = found[0]
        starts = [m.start(i + 1) for i in range(m.re.groups)] or [m.start()]
        return ([value(g) if g is not None else None for g in m.groups()],
                [self.at(name, max(s, m.start())) for s in starts])

    def one(self, name: str, pattern: str):
        """A single captured value and its line."""
        values, at = self.find(name, pattern)
        if len(values) != 1:
            raise Moved(f'Capture exactly one value in {pattern!r}.')
        return values[0], at


def fact(label: str, shown: str, at: str, raw=None, note: str = '') -> dict:
    """One line on the page. raw is the number itself, for drafts and comparisons."""
    row = {'label': label, 'value': shown, 'at': at}
    if raw is not None:
        row['raw'] = raw
    if note:
        row['note'] = note
    return row


def pct(multiplier: float) -> str:
    """1.1 becomes +10%, 0.75 becomes -25%."""
    change = round((multiplier - 1) * 100, 1)
    return f'{change:+g}%'
