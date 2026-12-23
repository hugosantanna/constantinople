"""The duel rules of the Bronze Yard, its hunts and the fights of Chapter I.

Tables come from YardKit, YardTrees and YardHunt. Single numbers come from the
rule that uses them. The Bell Vault half of each file is merged from vault.py.
"""
from __future__ import annotations

from math import acos, degrees, pi

import model
import vault
from source import Source, fact, pct

N = r'([-+]?[.\d]+)f?'
LEVELS = ('easy', 'regular', 'expert')
KIT, TREES, PROFILE = 'YardKit.cpp', 'YardTrees.cpp', 'YardProfile.cpp'
BATTLE, STRIKE, HUNT, TRAINER = 'YardBattle.cpp', 'YardStrike.cpp', 'YardHunt.cpp', 'YardTrainer.cpp'
EFFORT, CHAPTER = 'YardEffort.h', 'ChapterRun.cpp'


def tidy(number):
    """25.0 reads as 25. Long floats from our own arithmetic are cut to three places."""
    if isinstance(number, float):
        number = round(number, 3)
        return int(number) if number == int(number) else number
    return number


def get(src: Source, name: str, pattern: str) -> tuple[list, str]:
    values, at = src.find(name, pattern.replace('#', N))
    return [tidy(v) for v in values], at


def lines(src: Source, name: str, pattern: str) -> tuple[list, list[str]]:
    """Like get, with a line for each value. For rules that span several lines."""
    values, at = src.spots(name, pattern.replace('#', N))
    return [tidy(v) for v in values], at


def show(number, unit: str = '') -> str:
    return f'{tidy(number):g}{unit}'


def metres(cm) -> str:
    return f'{cm / 100:g} m'


def one(src, name, pattern, label, form, note='') -> dict:
    """A fact from one captured value. form is a suffix or a function."""
    (number,), at = get(src, name, pattern)
    shown = form(number) if callable(form) else show(number, form)
    return fact(label, shown, at, number, note)


def plus(unit: str = ''):
    return lambda n: f'{tidy(n):+g}{unit}'


def points(n) -> str:
    return f'{n * 100:+g} points'


def raised(n) -> str:
    """A bonus added to a base of 1, such as spell power."""
    return pct(1 + n)


def share(n) -> str:
    return f'{tidy(n * 100):g}%'


def times(n) -> str:
    return f'×{tidy(n):g}'


def facing(cosine) -> str:
    """The widest angle a dot product allows."""
    return f'{degrees(acos(cosine)):.0f}°'


def listed(names) -> str:
    return ' and '.join([', '.join(names[:-1]), names[-1]] if len(names) > 1 else names)


def roster(src: Source) -> list:
    """The creature table. Name is argument 5, weapon 1 and body spacing the last."""
    return src.table(HUNT, r'static const FYardQuarry Roster\[\]=')


def carriers(src: Source, weapon: str) -> str:
    return listed([r.args[5] for r in roster(src) if r.args[1] == weapon])


# --- Talents ---------------------------------------------------------------

def attribute_facts(src: Source) -> dict[str, list]:
    """Talents applied to the character sheet. Both modes read this sheet."""
    def p(*args, **kw):
        return one(src, PROFILE, *args, **kw)

    (ink_mana, ink_regen), ink = get(src, PROFILE, r'if\(Has\("ink"\)\)\{S\.Mana\+=#;S\.ManaRegen\+=#;\}')
    (shell_hp, shell_resist), shell = get(src, PROFILE, r'if\(Has\("shell"\)\)\{S\.HP\+=#;S\.Resist\+=#;\}')
    return {
        'iron': [p(r'Has\("iron"\)\?#', 'Weapon damage', pct, 'Every weapon except bows and the crossbow.')],
        'wall': [p(r'Has\("wall"\)\?#', 'Stamina cost of blocking', pct)],
        'wedge': [p(r'Has\("wedge"\)\?#', 'Armour penetration', points)],
        'step': [p(r'Has\("step"\)\?#', 'Movement speed', pct),
                 p(r'if\(Has\("step"\)\)S\.Stamina\+=#', 'Maximum stamina', plus())],
        'fletch': [p(r'Has\("fletch"\)\?#', 'Bow and crossbow damage', pct)],
        'breath': [p(r'if\(Has\("breath"\)\)S\.StaminaRegen\+=#', 'Stamina recovery', plus(' per second'))],
        'ink': [fact('Maximum mana', f'{ink_mana:+g}', ink, ink_mana),
                fact('Mana recovery', f'{ink_regen:+g} per second', ink, ink_regen)],
        'focus': [p(r'if\(Has\("focus"\)\)S\.SpellPower\+=#', 'Spell damage and healing', raised)],
        'shell': [fact('Maximum health', f'{shell_hp:+g}', shell, shell_hp),
                  fact('Elemental resistance', points(shell_resist), shell, shell_resist)],
    }


def duel_facts(src: Source) -> dict[str, list]:
    """Talents that act during a training fight."""
    counter, counter_at = get(src, STRIKE, r'if\(B\.Has\("riposte"\)\)B\.CounterTime=#')
    bonus, bonus_at = get(src, STRIKE, r'if\(Counter\)\{Power\*=#')
    sunder, sunder_at = get(src, STRIKE, r'A\.Has\("sunder"\)\)B\.Effects\.Add\("sunder",#')
    armour, armour_at = get(src, STRIKE, r'"sunder"\)>0\?#')
    flight, flight_at = get(src, STRIKE, r'A\.Has\("needle"\)&&Heavy&&Flight>=#')
    eye, eye_at = get(src, STRIKE, r'if\(FarEye\)Power\*=#')
    (slip, roll), slip_at = get(src, EFFORT, r'Has\("slip"\)\?#:#')
    (safe, plain), safe_at = get(src, BATTLE, r'A\.Has\("slip"\)\?#:#')
    (jolt, spark), jolt_at = get(src, STRIKE, r'More>0\?#:#')
    (strong,), _ = get(src, BATTLE, r'Strong=A\.Draw>#')
    src.find(STRIKE, r'Counter=Edge&&A\.CounterTime>0')
    return {
        'riposte': [fact('Next melee hit after a parry', pct(bonus[0]), bonus_at, bonus[0],
                         'A blocked hit uses it up. A miss does not.'),
                    fact('Time to use it', show(counter[0], ' s'), counter_at, counter[0])],
        'sunder': [fact('Target armour', pct(armour[0]), armour_at, armour[0],
                        'Heavy melee hits. Stopped by a guard that holds.'),
                   fact('Lasts', show(sunder[0], ' s'), sunder_at, sunder[0])],
        'needle': [fact('Charged shot damage', pct(eye[0]), eye_at, eye[0],
                        f'A draw above {share(strong)} or a heavy shot, crossbow included.'),
                   fact('Arrow must fly', metres(flight[0]), flight_at, flight[0])],
        'slip': [fact('Dodge cost', f'{roll} to {slip} stamina', slip_at, slip),
                 fact('Untouchable for', f'{plain} to {safe} s', safe_at, safe)],
        'echo': [one(src, STRIKE, r'More=A\.Has\("echo"\)\?#', 'Burn and chill last', plus(' s')),
                 fact('Stamina removed by shock', f'{spark} to {jolt}', jolt_at, jolt)],
        'refuge': [one(src, STRIKE, r'SpellPower\+\(A\.Has\("refuge"\)\?#', 'Mend restores', plus(' health')),
                   one(src, STRIKE, r'Art\.Ward\+\(A\.Has\("refuge"\)\?#', 'Ward lasts', plus(' s'))],
    }


def both_modes(shared: list, below: list) -> list:
    """The sheet applies in both modes. The vault list repeats it, sometimes with a note worth keeping."""
    notes = {(f['at'], f['raw']): f['note'] for f in below if f.get('note')}
    lines = {f['at'] for f in shared}
    return ([{**f, 'note': notes[f['at'], f['raw']]} if (f['at'], f['raw']) in notes else f for f in shared]
            + [f for f in below if f['at'] not in lines])


def talents(src: Source) -> dict:
    points_value, points_at = src.one('Yard.h', r'Coins=\d+,Points=(\d+)')
    names = {}
    for school in ('wind', 'veil'):
        names[school], _ = src.find('YardMenuDraw.cpp', rf'if\(Id=="{school}"\)return YARD\("(\w+)","(\w+)"\);')
    names['steel'], _ = src.find('YardMenuDraw.cpp', r'return YARD\("(\w+)","(\w+)"\); \} FTint SchoolColor')
    sheet, duel, below = attribute_facts(src), duel_facts(src), vault.talent_facts(src)
    chosen = model.builds(src)
    rows = []
    for row in src.calls(TREES, 'Study'):
        key, school, tier, parent, name, pt, text, text_pt = row.args
        shared = sheet.get(key, [])
        rows.append({
            'id': key, 'school': school, 'tier': tier, 'parent': parent, 'cost': study_cost(src),
            'name': name, 'pt': pt, 'text': text, 'textPt': text_pt, 'at': row.at,
            'training': shared + duel.get(key, []),
            'vault': both_modes(shared, below.get(key, [])),
            'builds': [b for b, kit in chosen.items() if key in kit['talents']],
        })
    unknown = (set(sheet) | set(duel) | set(below)) - {r['id'] for r in rows}
    if unknown:
        raise ValueError(f'Rules for talents the game no longer has: {sorted(unknown)}')
    order = list(dict.fromkeys(r['school'] for r in rows))
    spent = sorted({len(kit['talents']) for kit in chosen.values()})
    return {'points': fact('Talent points', show(points_value), points_at, points_value,
                           f'Each calling has already spent {" or ".join(map(str, spent))} of them. '
                           'Nothing in the game grants more.'),
            'schools': [{'id': s, 'name': names[s][0], 'pt': names[s][1]} for s in order],
            'talents': rows}


def study_cost(src: Source) -> int:
    """Learning always takes one point. The game never reads the T.Cost set in YardTrees.cpp."""
    src.find(PROFILE, r'Next\.Talents\.Add\(Id\);Next\.Points--;')
    return 1


# --- Callings --------------------------------------------------------------

def callings(src: Source) -> dict:
    kits, plans = vault.kits(src), model.builds(src)
    total = src.one('Yard.h', r'Coins=\d+,Points=(\d+)')[0]
    rows = []
    for row in src.calls(TREES, 'Build'):
        key, name, pt, text, text_pt = row.args[:5]
        plan = plans[key]
        rows.append({
            'id': key, 'name': name, 'pt': pt, 'text': text, 'textPt': text_pt, 'at': row.at,
            'gear': plan['gear'], 'spells': plan['spells'], 'talents': plan['talents'],
            'pointsLeft': total - len(plan['talents']),
            'stats': model.attributes(src, plan['gear'], plan['talents']),
            'vaultWeapons': [w for w, b in kits.items() if b == key],
        })
    return {'callings': rows}


# --- Gear ------------------------------------------------------------------

def worn_facts(src: Source) -> dict[str, list]:
    """Bonuses the character sheet adds for a named piece. Used in both modes."""
    def pair(part, item, a, b, *labels):
        values, at = get(src, PROFILE, rf'if\(Wears\("{part}","{item}"\)\)\{{S\.{a}#;S\.{b}#;\}}')
        return [fact(label, form(v), at, v) for v, (label, form) in zip(values, labels)]

    per = plus(' per second')
    src.find('DelvePlayer.cpp', r'Base=Tool=="crossbow"\?\(Heavy\?')
    return {
        'sun': pair('charm', 'sun', r'HP\+=', r'HPRegen\+=', ('Maximum health', plus()), ('Health recovery', per)),
        'wave': pair('charm', 'wave', r'Stamina\+=', r'StaminaRegen\+=',
                     ('Maximum stamina', plus()), ('Stamina recovery', per)),
        'owl': pair('charm', 'owl', r'Mana\+=', r'ManaRegen\+=', ('Maximum mana', plus()), ('Mana recovery', per)),
        'balance': pair('charm', 'balance', r'Poise\+=', r'GuardCost\*=',
                        ('Poise', plus()), ('Stamina cost of blocking', pct)),
        'knot': pair('charm', 'knot', r'ManaRegen\+=', r'StaminaRegen\+=',
                     ('Mana recovery', per), ('Stamina recovery', per)),
        'fare': [one(src, PROFILE, r'if\(Wears\("charm","fare"\)\)S\.Resist\+=#', 'Elemental resistance', points),
                 one(src, STRIKE, r'"charm"\)=="fare"\)B\.Mana=FMath::Min\(B\.Stats\.Mana,B\.Mana\+#',
                     'Mana from a timed parry', plus(), 'Training only.')],
        'robe': pair('torso', 'robe', r'Mana\+=', r'Resist\+=',
                     ('Maximum mana', plus()), ('Elemental resistance', points)),
        'bracers': [one(src, PROFILE, r'Wears\("hands","bracers"\)\?#', 'Bow attack rate', pct,
                        'In training it only shortens the reload, crossbow included. In the vault the crossbow ignores it.')],
    }


def weapon_notes(src: Source) -> dict[str, list]:
    """Rules in the duel code that name a single weapon."""
    (axe, other), drain = get(src, STRIKE, r'W\.Id=="axe"\?#:#')
    (inside, close), spear = get(src, STRIKE, r'Distance<#\)Force\*=#')
    (long_draw, short_draw), draw = get(src, BATTLE, r'Full=W\.Id=="longbow"\?#:#')
    (bolt, long_arrow, arrow), speed = get(src, STRIKE, r'W\.Id=="crossbow"\?#:W\.Id=="longbow"\?#:#')
    (floor, less), reload = get(src, BATTLE, r'Bolt\?FMath::Max\(#,Total-#\)')
    (bracers,), _ = get(src, PROFILE, r'Wears\("hands","bracers"\)\?#')
    rate = next(r.args[7] for r in src.calls(KIT, 'Weapon') if r.args[0] == 'crossbow')
    # Creatures never pay for close quarters. The body solver keeps wide ones out of it.
    src.find(STRIKE, r'W\.Id=="spear"&&A\.Creature\.IsNone\(\)&&Distance<')
    wide = [r for r in roster(src) if r.args[-1] >= inside]
    return {
        'axe': [fact('Stamina drained through a guard', f'{share(axe)} of damage', drain, axe,
                     f'Other weapons drain {share(other)}. The {carriers(src, "axe")} carry an axe too.')],
        'mace': [one(src, STRIKE, r'W\.Id=="mace"\?#', 'Poise damage', times,
                     f'Bashes and spells included. The {carriers(src, "mace")} carry a mace too.')],
        'staff': [one(src, PROFILE, r'W\.Id=="staff"\?#', 'Stamina cost of blocking', pct)],
        'spear': [fact('Damage at close quarters', times(close), spear, close,
                       f'Closer than {metres(inside)}. Creatures are exempt, and {len(wide)} of {len(roster(src))} '
                       'are too wide to come that close.')],
        'froststaff': [one(src, PROFILE, r'if\(W\.Id=="froststaff"\)S\.SpellPower\+=#',
                           'Spell damage and healing', raised, 'Adds to the Focus talent.')],
        'bow': [fact('Full draw', show(short_draw, ' s'), draw, short_draw),
                fact('Arrow speed', show(arrow / 100, ' m/s'), speed, arrow)],
        'longbow': [fact('Full draw', show(long_draw, ' s'), draw, long_draw),
                    fact('Arrow speed', show(long_arrow / 100, ' m/s'), speed, long_arrow)],
        'crossbow': [fact('Bolt speed', show(bolt / 100, ' m/s'), speed, bolt),
                     fact('Reload', f'1 s ÷ attack rate, less {less:g} s', reload, less,
                          f'Never under {floor:g} s. The fastest gear reaches {max(floor, 1 / (rate * bracers) - less):.1f} s.')],
    }


def parry_facts(src: Source) -> dict[str, tuple]:
    (buckler, kite, other), at = get(src, 'Yard.h', r'Item=="buckler"\?#:Item=="kite"\?#:#')
    return {'buckler': (buckler, at), 'kite': (kite, at), 'roundshield': (other, at), None: (other, at)}


def gear(src: Source) -> dict:
    (bow, two, single), _ = get(src, KIT, r'W\.Block=Family=="bow"\?#:Hands==2\?#:#')
    (rime, ember), _ = get(src, 'Yard.h', r'Id=="froststaff"\?#:#')
    charge = {}
    for name, key in (('Ember', 'emberblade'), ('Frost', 'froststaff')):
        (power, element), _ = src.find(KIT, rf'{name}\.Magic={N}; {name}\.Element="(\w+)"')
        charge[key] = (tidy(power), str(element))
    down, quirks = vault.weapon_facts(src), weapon_notes(src)
    weapons = []
    for row in src.calls(KIT, 'Weapon'):
        key, family, kind, hands, damage, pierce, reach, rate, cost, weight, name, pt, text, text_pt = row.args
        magic, element = charge.get(key, (0, None))
        vault_row = down.get(key, {})
        weapons.append({
            'id': key, 'name': name, 'pt': pt, 'text': text, 'textPt': text_pt, 'at': row.at,
            'family': family, 'type': kind, 'hands': hands, 'damage': damage, 'pierce': pierce,
            'reach': reach, 'rate': tidy(rate), 'stamina': cost, 'weight': weight,
            'block': bow if family == 'bow' else two if hands == 2 else single,
            'magic': magic, 'element': element,
            'manaOnHit': 0 if not magic else rime if key == 'froststaff' else ember,
            'vaultUse': vault_row.get('use', ''), 'vaultText': vault_row.get('text', ''),
            'facts': quirks.get(key, []),
        })
    notes = {r.args[0]: r.args[1:] for r in src.calls(KIT, 'Note')}
    shield_en, _ = src.find(KIT, r'D\.DetailEN=Id=="buckler"\?TEXT\(("[^"]+")\): Id=="kite"\?TEXT\(("[^"]+")\):TEXT\(("[^"]+")\)')
    shield_pt, _ = src.find(KIT, r'D\.DetailPT=Id=="buckler"\?TEXT\(("[^"]+")\): Id=="kite"\?TEXT\(("[^"]+")\):TEXT\(("[^"]+")\)')
    for i, key in enumerate(('buckler', 'kite', 'roundshield')):
        notes[key] = [shield_en[i], shield_pt[i]]
    worn, windows = worn_facts(src), parry_facts(src)
    armour, seals = [], []
    for row in src.calls(KIT, 'Armor'):
        key, slot, material, rating, weight, price, name, pt = row.args[:8]
        text, text_pt = notes.get(key, ['', ''])
        facts = worn.get(key, [])
        if slot == 'charm':
            seals.append({'id': key, 'name': name, 'pt': pt, 'text': text, 'textPt': text_pt, 'at': row.at,
                          'starter': price == 0, 'earned': earned(src, key), 'facts': facts})
            continue
        if slot == 'shield':
            window, at = windows[key]
            facts = [fact('Parry window', show(window, ' s'), at, window, 'Training.')] + facts
        armour.append({'id': key, 'slot': slot, 'name': name, 'pt': pt, 'at': row.at, 'material': material,
                       'armor': rating, 'weight': weight, 'price': price,
                       'block': row.args[8] if len(row.args) > 8 else 0, 'starter': price == 0,
                       'text': text, 'textPt': text_pt, 'facts': facts})
    return {'weapons': weapons, 'armour': armour, 'seals': seals, 'facts': gear_facts(src)}


def earned(src: Source, key: str) -> str:
    """How a seal is won. The routes are checked against the code that grants them."""
    (first, second), _ = src.find('YardJournal.cpp', r'Path==1\?FName\("(\w+)"\):Path==2\?FName\("(\w+)"\)')
    src.find(BATTLE, r'if\(YardHunt::Completed\(Seals\)\) \{ Profile\.Owned\.AddUnique\("fare"\)')
    return {str(first): 'Close the Blue Knot with the balance verdict',
            str(second): 'Close the Blue Knot with the knot verdict',
            'fare': 'Defeat all six story creatures in hunts'}.get(key, 'On the rack from the start')


def gear_facts(src: Source) -> list:
    (coins_n, coins_d), sale = get(src, PROFILE, r'Next\.Owned\.Remove\(Id\);Next\.Coins\+=\(D->Price\*#\)/#')
    return [
        one(src, 'Yard.h', r'Capacity=#', 'Carry limit', ' kg', 'A heavier outfit cannot be equipped.'),
        fact('Resale', f'{coins_n * 100 // coins_d}% of the price', sale, coins_n / coins_d,
             'Rounded down. Only unequipped purchases can be sold.'),
        *weight_facts(src),
    ]


def weight_facts(src: Source) -> list:
    full = 'At the carry limit, growing evenly with weight.'
    return [
        one(src, PROFILE, r'\*\(1\.f-#\*LoadRatio\); S\.Cost', 'Attack rate from weight', lambda n: pct(1 - n),
            full + ' Training bows only reload slower, and the vault crossbow ignores it.'),
        one(src, PROFILE, r'S\.Cost=W\.Cost\*\(1\.f\+#\*LoadRatio\)', 'Attack cost from weight', lambda n: pct(1 + n),
            full + ' Dodges and bashes cost the same at any weight.'),
        one(src, PROFILE, r'S\.Move\*=[^;]*\*\(1\.f-#\*LoadRatio\)',
            'Movement from weight', lambda n: pct(1 - n), full),
        one(src, PROFILE, r'S\.StaminaRegen\*=\(1\.f-#\*LoadRatio\)', 'Stamina recovery from weight',
            lambda n: pct(1 - n), full + ' Talents and seals add theirs afterwards.'),
    ]


# --- Spells ----------------------------------------------------------------

def durations(src: Source) -> dict:
    """Seconds each element lasts in a duel, with its line."""
    out = {}
    for element, effect in (('fire', 'burn'), ('frost', 'chill')):
        (seconds,), at = get(src, STRIKE, rf'Type=="{element}"\)B\.Effects\.Add\("{effect}",#')
        out[effect] = (seconds, at)
    (seconds,), at = get(src, STRIKE, r'B\.Effects\.Add\("shock",#')
    out['shock'] = (seconds, at)
    return out


def spells(src: Source) -> dict:
    times_, cast = get(src, BATTLE, r'Total=Key=="storm"\?#:Key=="mend"\?#:Key=="spark"\?#:Key=="ward"\?#:#')
    seconds = dict(zip(('storm', 'mend', 'spark', 'ward', None), times_))
    (late, early), release = get(src, BATTLE, r'Total\*\(Key=="storm"\?#:#')
    (bolt, shard, ember), speed = get(src, STRIKE, r'X\.Spell=="spark"\?#:X\.Spell=="frost"\?#:#')
    flight = {'spark': bolt, 'frost': shard, 'flame': ember}
    (radius,), circle = get(src, STRIKE, r'X\.Target\)>#')
    (magic, steel), ward_at = get(src, STRIKE, r'Ward\?\(Magic\?#:#')
    (_, spark), jolt_at = get(src, STRIKE, r'More>0\?#:#')
    lasts, below = durations(src), vault.spell_facts(src)
    src.find(BATTLE, r'A\.Mana-=Spell->Cost;A\.LastSpell=Clock;A\.Cooldowns\.Add\(Key,Spell->Cooldown\);')
    status = {'flame': ('Burns for', 'burn'), 'frost': ('Chills for', 'chill'),
              'spark': ('Shocks for', 'shock'), 'storm': ('Shocks for', 'shock')}
    rows = []
    for row in src.calls(KIT, 'Art'):
        key, kind, mana, damage, cooldown, heal, ward, name, pt, text, text_pt = row.args
        total = seconds.get(key, seconds[None])
        lands = tidy(total * (late if key == 'storm' else early))
        facts = [fact('Cast time', show(total, ' s'), cast, total, 'Mana and cooldown are spent as it begins.'),
                 fact('Leaves the hand after' if key in flight else 'Takes effect after', show(lands, ' s'), release, lands)]
        if key in flight:
            facts.append(fact('Projectile speed', show(flight[key] / 100, ' m/s'), speed, flight[key]))
        if key == 'storm':
            facts.append(fact('Strike radius', metres(radius), circle, radius,
                              'Centred on where the target stood when the cast began.'))
        if key in status:
            label, effect = status[key]
            facts.append(fact(label, show(lasts[effect][0], ' s'), lasts[effect][1], lasts[effect][0]))
            if effect == 'shock':
                facts.append(fact('Stamina removed', show(spark), jolt_at, spark))
        if key == 'ward':
            facts += [fact('Damage from weapons', pct(steel), ward_at, steel),
                      fact('Damage from spells', pct(magic), ward_at, magic)]
        rows.append({'id': key, 'name': name, 'pt': pt, 'text': text, 'textPt': text_pt, 'at': row.at,
                     'type': kind, 'mana': mana, 'damage': damage, 'cooldown': tidy(cooldown),
                     'heal': heal, 'ward': ward, 'training': facts, 'vault': below.get(key, [])})
    return {'spells': rows}


# --- Buffs and debuffs -----------------------------------------------------

def effects(src: Source) -> dict:
    lasts = durations(src)

    def last(key, note=''):
        return fact('Lasts', show(lasts[key][0], ' s'), lasts[key][1], lasts[key][0], note)

    def strike(*args, **kw):
        return one(src, STRIKE, *args, **kw)

    def hunt(*args, **kw):
        return one(src, HUNT, *args, **kw)

    (awake_hush, hush), hush_at = get(src, HUNT, r'Time=A\.AwakenedAt>=0\.f\?#:#; B\.Effects\.Add\("hush"')
    (awake_rime, rime), rime_at = get(src, HUNT, r'Time=A\.AwakenedAt>=0\.f\?#:#; B\.Effects\.Add\("rime"')
    (magic, steel), ward_at = get(src, STRIKE, r'Ward\?\(Magic\?#:#')
    ward = next(r for r in src.calls(KIT, 'Art') if r.args[0] == 'ward')
    (big, small), stagger = get(src, STRIKE, r'Stagger\?#:#\);')
    (_, spark), jolt_at = get(src, STRIKE, r'More>0\?#:#')
    (slow, _, _, _), regen = get(src, BATTLE, r'"shock"\)>0\?#:A\.Guarding\?#:Rest\?#:#')
    (rime_mana, ember_mana), _ = get(src, 'Yard.h', r'Id=="froststaff"\?#:#')
    duel = duel_facts(src)
    stopped = 'A ward or a guard that holds stops it.'
    rows = [
        ('burn', 'Burn', 'debuff', 'both', f'Firebrand, an Ember blade hit that spends {ember_mana} mana, or the Basilisk’s heavy bite', [
            last('burn', stopped),
            one(src, BATTLE, r'A\.HP-#\*Dt\*\(1\.f-A\.Stats\.Resist\)', 'Damage', ' per second',
                'Only elemental resistance changes it. Health and poise do not recover while it burns.'),
            hunt(r'B\.Effects\.Add\("burn",FMath::Max\(B\.Effects\.FindRef\("burn"\),#', 'From the Basilisk', ' s')]),
        ('chill', 'Chill', 'debuff', 'both', f'Hoarfrost, a Staff of rime hit that spends {rime_mana} mana, or the Ferryman’s heavy hook', [
            last('chill', stopped),
            one(src, TRAINER, r'"chill"\)>0\?#', 'Movement speed', pct),
            hunt(r'B\.Effects\.Add\("chill",#', 'From the Ferryman', ' s')]),
        ('shock', 'Shock', 'debuff', 'both', 'Spark, Thunderhead, or the Archer’s full draw', [
            last('shock', stopped),
            fact('Stamina recovery', times(slow), regen, slow),
            fact('Stamina removed at once', show(spark), jolt_at, spark, 'Spells only.'),
            hunt(r'B\.Effects\.Add\("shock",FMath::Max\(#', 'From the Archer', ' s')]),
        ('sunder', 'Sundered armour', 'debuff', 'both', 'Split rings talent, or the Sentinel’s heavy mace', [
            duel['sunder'][1], duel['sunder'][0],
            hunt(r'B\.Effects\.Add\("sunder",#', 'From the Sentinel', ' s', 'A ward stops this one too.')]),
        ('hush', 'Hush', 'debuff', 'player', 'The Bell Keeper’s heavy strike', [
            fact('All readied spells locked for', show(hush, ' s'), hush_at, hush, stopped),
            fact('After she awakens', show(awake_hush, ' s'), hush_at, awake_hush)]),
        ('rime', 'Rime', 'debuff', 'player', 'The Porphyry Lion’s heavy paw', [
            fact('All flasks locked for', show(rime, ' s'), rime_at, rime, stopped),
            fact('After it awakens', show(awake_rime, ' s'), rime_at, awake_rime)]),
        ('stagger', 'Stagger', 'debuff', 'both', 'Poise reduced to zero, a parry, or a broken guard', [
            fact('From lost poise', show(big, ' s'), stagger, big, 'No action is possible. Poise then refills.'),
            strike(r'if\(!Shot\) \{ StartAction\(Side,"stagger",#', 'From a parry', ' s', 'Melee attackers only.'),
            strike(r'StartAction\(1-Side,"stagger",#', 'From a broken guard', ' s')]),
        ('flinch', 'Flinch', 'debuff', 'both', 'Any clean hit on a fighter who is standing or walking', [
            fact('Lasts', show(small, ' s'), stagger, small)]),
        ('ward', 'Ward', 'buff', 'both', 'Glass ward spell', [
            fact('Lasts', show(ward.args[6], ' s'), ward.at, ward.args[6]),
            fact('Damage from weapons', pct(steel), ward_at, steel),
            fact('Damage from spells', pct(magic), ward_at, magic),
            strike(r'B\.Poise-=Force\*\(Ward\?#', 'Poise damage taken', pct)]),
        ('counter', 'Riposte', 'buff', 'both', 'Riposte talent, after a timed parry', list(duel['riposte'])),
        ('chain', 'Third cut', 'buff', 'both', 'Three melee swings in a row that reach the target', [
            strike(r'if\(A\.Chain==0\)Force\*=#', 'Damage of the third hit', pct, 'Every melee weapon. Blocked and parried swings count.'),
            strike(r'A\.Combo=#;', 'Time allowed between hits', ' s', 'A miss starts the count again.')]),
    ]
    return {'effects': [{'id': f'training-{key}', 'name': name, 'kind': kind, 'mode': 'training', 'on': on,
                         'source': source, 'facts': facts} for key, name, kind, on, source, facts in rows]
            + vault.effects(src)}


# --- Creatures -------------------------------------------------------------

STATS = ('life', 'stamina', 'mana', 'armor', 'resist', 'poise', 'damage', 'speed', 'reach', 'rate', 'pierce',
         'guard', 'spacing')


def life_scale(src: Source) -> tuple[dict, str]:
    (easy, iron, other), at = get(src, 'YardHunt.h', r'Difficulty=="easy"\?#:Difficulty=="expert"\?\(Bulwark\?#:#')
    return {'easy': easy, 'iron': iron, 'expert': other}, at


def creature_health(src: Source, key: str, life: float) -> dict:
    scale, _ = life_scale(src)
    return {'easy': tidy(life * scale['easy']), 'regular': life,
            'expert': tidy(life * scale['iron' if key == 'sentinel' else 'expert'])}


def contact_facts(src: Source) -> dict[str, list]:
    def hunt(*args, **kw):
        return one(src, HUNT, *args, **kw)

    (awake_hush, hush), hush_at = get(src, HUNT, r'Time=A\.AwakenedAt>=0\.f\?#:#; B\.Effects\.Add\("hush"')
    (awake_rime, rime), rime_at = get(src, HUNT, r'Time=A\.AwakenedAt>=0\.f\?#:#; B\.Effects\.Add\("rime"')
    (pull,), pull_at = get(src, HUNT, r'GetSafeNormal2D\(\)\*#; B\.Effects\.Add\("chill"')
    (fade,), _ = get(src, TRAINER, r'A\.Impulse\*=FMath::Exp\(-#\*Dt\)')
    return {
        'ferryman': [hunt(r'B\.Effects\.Add\("chill",#', 'Heavy hit chills', ' s'),
                     fact('Heavy hit pulls you in at', show(pull / 100, ' m/s'), pull_at, pull,
                          f'Fades fast. About {pull / fade / 100:.2g} m in total.')],
        'sentinel': [hunt(r'B\.Effects\.Add\("sunder",#', 'Heavy hit sunders armour', ' s')],
        'gryphon': [hunt(r'B\.Stamina-#', 'Heavy hit removes stamina', '')],
        'basilisk': [hunt(r'B\.Effects\.Add\("burn",FMath::Max\(B\.Effects\.FindRef\("burn"\),#',
                          'Heavy hit burns', ' s')],
        'archer': [hunt(r'B\.Effects\.Add\("shock",FMath::Max\(#', 'Full draw shocks', ' s')],
        'hound': [hunt(r'FMath::Min\(#,B\.Mana\)', 'Heavy hit steals mana, up to', '',
                       'Limited by what the Hound can still hold.')],
        'keeper': [fact('Heavy hit locks spells', show(hush, ' s'), hush_at, hush)],
        'lion': [fact('Heavy hit locks flasks', show(rime, ' s'), rime_at, rime)],
    }


def awaken_facts(src: Source) -> dict[str, list]:
    at_half = one(src, HUNT, r'F\.HP>F\.Stats\.HP\*#\)return;', 'Second phase at', lambda n: f'{share(n)} health',
                  'Once per fight, and only if the hit did not kill.')
    (awake_hush, _), hush_at = get(src, HUNT, r'Time=A\.AwakenedAt>=0\.f\?#:#; B\.Effects\.Add\("hush"')
    (awake_rime, _), rime_at = get(src, HUNT, r'Time=A\.AwakenedAt>=0\.f\?#:#; B\.Effects\.Add\("rime"')
    storm = next(r for r in src.calls(KIT, 'Art') if r.args[0] == 'storm')
    src.find(HUNT, r'F\.Mana\+G\.Spells\.FindChecked\("storm"\)\.Cost')
    (armour, move, rate), plates = get(src, HUNT, r'F\.Stats\.Armor\*=#;F\.Stats\.Move\*=#;F\.Stats\.Speed\*=#')
    return {
        'keeper': [at_half,
                   fact('Regains mana', f'{storm.args[2]:+g}', storm.at, storm.args[2],
                        'Enough for one more Thunderhead, with its cooldown cleared.'),
                   fact('Spell lock grows to', show(awake_hush, ' s'), hush_at, awake_hush)],
        'lion': [at_half, fact('Armour', pct(armour), plates, armour),
                 fact('Movement', pct(move), plates, move), fact('Attack rate', pct(rate), plates, rate),
                 fact('Flask lock grows to', show(awake_rime, ' s'), rime_at, awake_rime)],
    }


def creatures(src: Source) -> dict:
    guardians, _ = src.find(HUNT, r'YardHunt::Guardian\(FName Id\)\{return Id=="(\w+)"\|\|Id=="(\w+)"')
    contact, awaken, below = contact_facts(src), awaken_facts(src), vault.creature_facts(src)
    rows = []
    for row in roster(src):
        key, weapon, spell, weakness, affinity, name, pt, trait, _, hint, _ = row.args[:11]
        numbers = [tidy(v) for v in row.args[11:]]
        stats = dict(zip(STATS, numbers))
        rows.append({
            'id': key, 'name': name, 'pt': pt, 'trait': ' '.join(trait.split()), 'hint': hint, 'at': row.at,
            'role': 'guardian' if key in guardians else 'story', 'weapon': weapon, 'spell': spell,
            'weakness': weakness, 'affinity': affinity, 'stats': stats,
            'health': creature_health(src, key, stats['life']),
            'contact': contact.get(key, []), 'awaken': awaken.get(key, []),
            'vault': below.get(key, {'spawns': False, 'hp': None, 'damage': None, 'poise': None,
                                     'armor': None, 'facts': []}),
        })
    return {'creatures': rows, 'facts': creature_rules(src)}


def creature_rules(src: Source) -> list:
    (weak, strong), scale = get(src, HUNT, r'Q->Weakness==DamageType\?#:Q->Affinity==DamageType\?#')
    life, at = life_scale(src)
    (rate, move), faster = get(src, HUNT, r'if\(Q\.Id!="sentinel"\)\{S\.Speed\*=#;S\.Move\*=#;\}')
    (iron, cost), stamina = get(src, HUNT, r'S\.Cost=Q\.Id=="sentinel"\?#:#')
    (hound, mana), regen = get(src, HUNT, r'S\.ManaRegen=Q\.Id=="hound"\?#:#')
    (room,), reach_at = get(src, STRIKE, r'Reach=FMath::Max\(Reach,YardHunt::Spacing\(B\.Creature\)\+#\)')
    widest = max(roster(src), key=lambda r: r.args[-1])
    (healing,), _ = get(src, HUNT, r'S\.HPRegen=#;')
    return [
        fact('Damage against a weakness', pct(weak), scale, weak, 'Both modes.'),
        fact('Damage against a resistance', pct(strong), scale, strong, 'Both modes.'),
        fact('Health on Apprentice', pct(life['easy']), at, life['easy'], 'Hunts.'),
        fact('Health on Master', pct(life['expert']), at, life['expert'],
             f'Hunts. The Hollow Sentinel gets {pct(life["iron"])}.'),
        fact('Attack rate on Master', pct(rate), faster, rate, 'All except the Hollow Sentinel.'),
        fact('Movement on Master', pct(move), faster, move, 'All except the Hollow Sentinel.'),
        one(src, HUNT, r'S\.GuardCost=1;S\.SpellPower=#', 'Creature spell damage', share, 'Below Master.'),
        one(src, HUNT, r'Difficulty=="expert"\) \{ S\.SpellPower=#', 'Creature spell damage on Master', share),
        one(src, HUNT, r'S\.StaminaRegen=#', 'Creature stamina recovery', ' per second',
            f'Health recovers {healing:g} per second.' if healing else 'Their health never recovers.'),
        fact('Creature mana recovery', show(mana, ' per second'), regen, mana,
             f'The Kiln Hound recovers {hound:g} and relies on stealing.'),
        one(src, BATTLE, r'A\.Creature=="hound"\)A\.Mana=#', 'Kiln Hound starts with', ' mana', 'The others start full.'),
        fact('Creature attack cost', show(cost, ' stamina'), stamina, cost, f'The Hollow Sentinel pays {iron}.'),
        fact('Your melee reach is at least', f'body spacing + {room:g} cm', reach_at, room,
             f'Bashes included. That is {metres(widest.args[-1] + room)} against the {widest.args[5]}.'),
    ]


# --- Difficulty ------------------------------------------------------------

def difficulty(src: Source) -> dict:
    def three(name, pattern, order=(0, 2, 1)):
        """Ternaries read novice, expert, otherwise. Return easy, regular, expert."""
        values, at = get(src, name, pattern)
        return dict(zip(LEVELS, (values[i] for i in order))), at

    think, think_at = three(TRAINER, r'\*\(Novice\?#:Expert\?#:#')
    react, react_at = three(TRAINER, r'React=Novice\?#:Expert\?#:#')
    defend, defend_at = three(TRAINER, r'Threat&&Dice\.FRand\(\)<\(Novice\?#:Expert\?#:#')
    rest, rest_at = three(TRAINER, r'Rest=Novice\?#:Expert\?#:#')
    slack, slack_at = three(TRAINER, r'Trainer\.Stats\.Reach\+\(Novice\?#:Expert\?#:#')
    pace, pace_at = three(HUNT, r'\*\(Slow\?#:Hard\?#:#')
    pause, pause_at = three(HUNT, r'Pause=Slow\?#:Hard\?#:#')
    (quick, normal), watch_at = get(src, HUNT, r'Seen\.Elapsed>\(Hard\?#:#')
    (timid, bold), brace_at = get(src, HUNT, r'FRand\(\)<\(Slow\?#:#')
    prizes, prize_at = prize(src)
    (soft,), soft_at = get(src, STRIKE, r'if\(Side&&Profile\.Difficulty=="easy"\)Power\*=#')
    life, life_at = life_scale(src)
    (easy_dead, hard_dead), dead_at = get(src, CHAPTER, r'Difficulty=G\.Profile\.Difficulty=="easy"\?#:G\.Profile\.Difficulty=="expert"\?#')
    (dodge_hard, dodge_plain), dodge_at = get(src, HUNT, r'G\.AIReact=G\.Clock\+\(Hard\?#:#\); if\(Iron\)')
    _, calm_at = src.find(HUNT, r'if\(Launcher&&!Slow&&Gap>')
    (near,), _ = get(src, HUNT, r'Exposed=Swing&&[^;]*&&G\.Range<#;')
    (close,), _ = get(src, HUNT, r'if\(Iron&&!Spent&&Gap<#&&G\.Clock<G\.NextStrike\)I\.Block=true;')
    # The Archer and the Keeper leave the player's swing alone on the first level.
    src.find(HUNT, r'if\(!Slow&&Exposed&&Gap<')
    src.find(HUNT, r'if\(Exposed&&G\.Clock<G\.NextStrike&&F\.Stamina>[.\d]+f&&!Slow\)I\.Block=true;')

    def change(n):
        return 'No change' if n == 1 else pct(n)

    rows = []
    for row in src.calls(TREES, 'Level'):
        key, name, pt, text, text_pt = row.args
        damage = soft if key == 'easy' else 1
        dead = {'easy': easy_dead, 'expert': hard_dead}.get(key, 1)
        health = {'easy': life['easy'], 'expert': life['expert']}.get(key, 1)
        facts = [
            fact('Damage you take', change(damage), soft_at, damage, 'From Leon and every creature.' if damage == 1 else
                 'From Leon and every creature, guard drain included. Burn stays the same.'),
            fact('Creature health', change(health), life_at, health,
                 f'The Hollow Sentinel gets {pct(life["iron"])}.' if key == 'expert' else 'Hunts. Leon’s never changes.'),
            fact('Health and damage of the risen', change(dead), dead_at, dead, 'Chapter I.'),
            fact('Leon decides every', show(think[key], ' s'), think_at, think[key], 'On average, about a fifth either way.'),
            fact('Leon reads a swing after', show(react[key], ' s'), react_at, react[key]),
            fact('Leon defends when he reads one', share(defend[key]), defend_at, defend[key],
                 'Rolled again at every decision while the threat lasts.'),
            fact('Leon rests between attacks', show(rest[key], ' s'), rest_at, rest[key]),
            fact('Leon starts a swing beyond his reach by', show(slack[key], ' cm'), slack_at, slack[key]),
            fact('Creatures decide every', show(pace[key], ' s'), pace_at, pace[key]),
            fact('Creatures pause between attacks', show(pause[key], ' s'), pause_at, pause[key],
                 'About half that once below half health, except the Sentinel.'),
            fact('Creatures read a swing after', show(quick if key == 'expert' else normal, ' s'), watch_at,
                 quick if key == 'expert' else normal,
                 f'Within {metres(near)}. ' + ('Only the Sentinel defends on this level.' if key == 'easy' else
                                               'Only the Sentinel, Keeper and Archer defend.')),
            fact('Sentinel raises its shield to a swing', share(timid if key == 'easy' else bold), brace_at,
                 timid if key == 'easy' else bold,
                 f'Rolled at every decision. It also guards between its own attacks inside {metres(close)}.'),
            fact('Creatures dodge arrows', 'Never', calm_at) if key == 'easy' else
            fact('Creatures dodge arrows', f'every {dodge_hard if key == "expert" else dodge_plain:g} s at most', dodge_at,
                 dodge_hard if key == 'expert' else dodge_plain, 'The Sentinel raises its shield instead.'),
            fact('Coins per win needed', show(prizes[key]), prize_at, prizes[key]),
        ]
        rows.append({'id': key, 'name': name, 'pt': pt, 'text': text, 'textPt': text_pt, 'at': row.at,
                     'facts': facts})
    return {'levels': rows}


def prize(src: Source) -> tuple[dict, str]:
    (easy, expert, regular), at = get(src, BATTLE, r'Prize=Profile\.Difficulty=="easy"\?#:Profile\.Difficulty=="expert"\?#:#')
    return {'easy': easy, 'regular': regular, 'expert': expert}, at


# --- Chapter I -------------------------------------------------------------

def chapter(src: Source) -> dict:
    (aisle, nave), foes_at = get(src, CHAPTER, r'Total=Keeper\?1:Under\?#:#')
    (keeper_step,), _ = get(src, CHAPTER, r'Keeper=State\.Step==#; const auto Before')
    (nave_step, aisle_step), _ = get(src, CHAPTER, r'BattleHere=State\.Step==#\|\|State\.Step==#')
    (deep, deep_more, high, high_more), hp_at = get(src, CHAPTER, r'B\.Stats\.HP=\(Under\?#\+#\*float\(Kills\):#\+#\*float\(Kills\)\)')
    (deep_hit, high_hit), hit_at = get(src, CHAPTER, r'B\.Stats\.Damage=\(Under\?#:#\)\*Difficulty')
    (easy, expert), _ = get(src, CHAPTER, r'Difficulty=G\.Profile\.Difficulty=="easy"\?#:G\.Profile\.Difficulty=="expert"\?#')
    (deep_plate, high_plate), plate_at = get(src, CHAPTER, r'B\.Stats\.Armor=Under\?#:#')
    (deep_move, faster, high_move), move_at = get(src, CHAPTER, r'B\.Stats\.Move=Under\?#\+Kills\*#:#')
    (deep_rate, high_rate), rate_at = get(src, CHAPTER, r'B\.Stats\.Speed=Under\?#:#')
    (every, which), heavy_at = get(src, CHAPTER, r'Heavy=Under&&\(G\.AICycle\+Kills\)%#==#')
    (slow, quick), wait_at = get(src, CHAPTER, r'G\.NextStrike=G\.Clock\+\(Heavy\?#:#')
    (life, hurt), keeper_at = get(src, CHAPTER, r'B\.Stats\.HP\*=#;B\.Stats\.Damage\*=#')
    level = {'easy': easy, 'regular': 1, 'expert': expert}
    names = {}
    for step, row in enumerate(src.table('ChapterStory.cpp', r'constexpr FBeat Beats\[\]=')):
        names[step] = row.args[0][0]
    bell = next(r for r in roster(src) if r.args[0] == 'keeper')
    bell_stats = dict(zip(STATS, bell.args[11:]))
    bell_life = creature_health(src, 'keeper', bell_stats['life'])
    # The risen keep the elements of the creature whose slot they borrow.
    borrowed = src.one(CHAPTER, r'G\.Profile\.Quarry=Keeper\?"keeper":("\w+");')[0]
    body = next(r for r in roster(src) if r.args[0] == borrowed)
    (weak, strong), scale = get(src, HUNT, r'Q->Weakness==DamageType\?#:Q->Affinity==DamageType\?#')
    (heavy_time, _), _ = get(src, BATTLE, r'\(Heavy\?#:#\)/A\.Stats\.Speed')
    rhythm = 'Sets how long a swing takes. The chapter rules set the time between swings.'

    def risen(step, where, count, base, more, hit, plate, extra):
        return {'step': step, 'name': names[step], 'where': where, 'foes': count,
                'hp': {k: [tidy((base + more * i) * level[k]) for i in range(count)] for k in LEVELS},
                'damage': {k: tidy(hit * level[k]) for k in LEVELS},
                'facts': [fact('Fought one at a time', show(count), foes_at, count),
                          fact('Health of the first', show(base), hp_at, base, f'Each one after has {more} more.'),
                          fact('Damage', show(hit), hit_at, hit, 'Before armour.'),
                          fact('Armour', show(plate), plate_at, plate), *extra]}

    encounters = [
        risen(nave_step, 'Nave', nave, high, high_more, high_hit, high_plate, [
            fact('Attack rate', show(high_rate, ' per second'), rate_at, high_rate, rhythm),
            fact('Walks at', show(high_move / 100, ' m/s'), move_at, high_move),
            fact('Attacks', 'Light only', heavy_at)]),
        risen(aisle_step, 'Crypt aisle', aisle, deep, deep_more, deep_hit, deep_plate, [
            fact('Attack rate', show(deep_rate, ' per second'), rate_at, deep_rate, rhythm),
            fact('First one walks at', show(deep_move / 100, ' m/s'), move_at, deep_move,
                 f'Each one after is {metres(faster)} per second faster.'),
            fact('Heavy blow', f'one attack in {every}', heavy_at, every)]),
        {'step': keeper_step, 'name': names[keeper_step], 'where': 'Below the bell', 'foes': 1,
         'hp': {k: [tidy(bell_life[k] * life)] for k in LEVELS},
         'damage': {k: tidy(bell_stats['damage'] * hurt) for k in LEVELS},
         'facts': [fact('Health against the hunt version', pct(life), keeper_at, life),
                   fact('Weapon damage against the hunt version', pct(hurt), keeper_at, hurt,
                        'Thunderhead and bash are unchanged.'),
                   fact('Second phase and spell lock', 'Same as the hunt', bell.at)]},
    ]
    (soft,), soft_at = get(src, STRIKE, r'if\(Side&&Profile\.Difficulty=="easy"\)Power\*=#')
    src.find(BATTLE, r'if\(ChapterCombat\)return;')
    return {'encounters': encounters, 'facts': [
        one(src, CHAPTER, r'Before\.HP\+A\.Stats\.HP\*#', 'Health back between enemies',
            lambda n: f'{share(n)} of maximum', 'Stamina refills. Mana, flasks and cooldowns carry over.'),
        fact('Damage you take on Apprentice', pct(soft), soft_at, soft, 'On top of the damage in this table.'),
        fact('Light attack to next attack', show(quick, ' s'), wait_at, quick, 'The risen only. From the start of the swing.'),
        fact('Heavy attack to next attack', show(slow, ' s'), wait_at, slow,
             f'The risen only. From the start of the swing, which takes {heavy_time / deep_rate:.2f} s.'),
        one(src, CHAPTER, r'B\.Stats\.Reach=#', 'Reach of the risen', metres),
        one(src, CHAPTER, r'B\.Stats\.Poise=#;B\.Poise', 'Poise of the risen', '', 'They never guard.'),
        fact(f'{str(body.args[3]).capitalize()} damage to the risen', pct(weak), scale, weak,
             f'{str(body.args[4]).capitalize()} deals {pct(strong)}. '
             f'Their elemental resistance is {share(body.args[15])}, as for the {body.args[5]}.'),
        one(src, CHAPTER, r'B\.Stats\.Pierce=#', 'Armour penetration of the risen', share),
        fact('After a defeat', 'The encounter restarts in full', src.find(CHAPTER, r'if\(First\) \{ Kills=0;')[1]),
        fact('Coins', 'None', src.find(BATTLE, r'if\(ChapterCombat\)return;')[1],
             note='Chapter fights never pay the training purse.'),
    ]}


# --- Coins -----------------------------------------------------------------

def coins(src: Source) -> list:
    prizes, at = prize(src)
    levels = {r.args[0]: r.args[1] for r in src.calls(TREES, 'Level')}
    (pair,), pair_at = get(src, BATTLE, r'Prize\*\(Crossing\(\)\?#:')
    priced = [r for r in src.calls(KIT, 'Armor') if r.args[5] > 0]
    total = sum(r.args[5] for r in priced)
    start, start_at = src.one('Yard.h', r'Coins=(\d+),Points')
    return [
        fact('Starting purse', f'{start} coins', start_at, start),
        *(fact(f'{levels[k]} win', f'{prizes[k]} coins', at, prizes[k],
               'For each round win the match needs. Best of 5 pays three times.' if k == LEVELS[0] else '')
          for k in LEVELS),
        one(src, BATTLE, r'Seals\.Add\(Id\);Bonus\+=#', 'First win over each creature', ' coins', 'Once per creature.'),
        fact('Last Crossing', f'{pair} wins’ worth', pair_at, pair, 'Both guardians in a row.'),
        one(src, BATTLE, r'if\(!Crossed\)Bonus\+=#', 'First completed Crossing', ' coins', 'Once.'),
        fact('Everything for sale', f'{total} coins', priced[0].at, total,
             f'{len(priced)} pieces of armour. Weapons, shields and starter clothes are free.'),
        gear_facts(src)[1],
        one(src, BATTLE, r'FMath::Min\(#-Profile\.Coins', 'Purse limit', ' coins'),
        fact('Drills and targets', 'No coins', src.find(BATTLE, r'if\(Profile\.Mode=="duel"\|\|Hunting\(\)\)')[1]),
    ]


# --- Every other constant --------------------------------------------------

def rules(src: Source) -> dict:
    sheet, sheet_at = get(src, 'Yard.h',
                          r'float HP=#,Stamina=#,Mana=#,HPRegen=#,StaminaRegen=#,ManaRegen=#;')
    (move,), move_at = get(src, 'Yard.h', r'Capacity=\d+,Move=#')

    def battle(*args, **kw):
        return one(src, BATTLE, *args, **kw)

    def strike(*args, **kw):
        return one(src, STRIKE, *args, **kw)

    (floor, per), poise = get(src, PROFILE, r'S\.Poise=#\+#\*S\.Armor')
    (top, bottom), armour = get(src, STRIKE, r'Mitigation=#/\(#\+Effective\)')
    (heavy_time, light_time), swing = get(src, BATTLE, r'\(Heavy\?#:#\)/A\.Stats\.Speed')
    (heavy_at, light_at), contact = get(src, BATTLE, r'Time\*\(Heavy\?#:#\)')
    (bolt_heavy, heavy, plain), power = get(src, BATTLE, r'Heavy\?\(Bolt\?#:#\):#\)')
    (bolt_time, aimed_time, quick_time), shot = get(src, BATTLE, r'Time=Bow\?\(Bolt\?#:Heavy\?#:#\)')
    (bolt_at, aimed_at, quick_at), _ = get(src, BATTLE, r'At=Bow\?\(Bolt\?#:Heavy\?#:#\)')
    (strong_time, loose_time), loose = get(src, BATTLE, r'Strong\?"heavy":"light",Strong\?#:#,')
    (wait_least, wait_less), reload = get(src, BATTLE, r':FMath::Max\(#,Total-#\)')
    (dive, pounce, long_step, short_step), lunge = get(
        src, TRAINER, r'Lunge=X\.Kind=="heavy"\?\(A\.Creature=="gryphon"\?#:A\.Creature=="hound"\?#:#\):#;')
    (point, edge), narrow = get(src, STRIKE, r'Alignment<\(W\.Id=="spear"\?#:#\)')
    (weak, more), draw = get(src, BATTLE, r'Power=#\+#\*A\.Draw')
    (bash_no, bash_shield), bash = get(src, STRIKE, r'A\.Shield\(\)\.IsNone\(\)\?#:#')
    (bash_time, bash_contact), bash_at = get(src, BATTLE, r'StartAction\(Side,"bash",#,#')
    (bash_drain, magic_drain, axe, drain), drain_at = get(src, STRIKE, r'Drain=\(Bash\?#:Magic\?#:Contact\*\(W\.Id=="axe"\?#:#')
    (bare, shielded), hand = get(src, STRIKE, r'B\.Shield\(\)\.IsNone\(\)\?#:#\);')
    (magic_block, shot_block, bash_block), block = get(src, STRIKE, r'Block\*\(Magic\?#:Shot&&B\.Shield\(\)\.IsNone\(\)\?#:Bash\?#')
    (bash_poise, heavy_poise, light_poise), force = get(src, STRIKE, r'Force=\(Bash\?#:Heavy\?#:#')
    (refill,), refill_at = get(src, BATTLE, r'A\.Poise\+#\*Dt')
    (slow, guarded, _, busy), regen = get(src, BATTLE, r'"shock"\)>0\?#:A\.Guarding\?#:Rest\?#:#')
    src.find(BATTLE, r'LastEffort>[.\d]+f&&X\.Kind!="draw"')
    (unready,), _ = get(src, STRIKE, r'B\.GuardDelay=#;')
    (roll_time,), roll = get(src, BATTLE, r'StartAction\(Side,"dodge",#')
    (sweep, dash), dash_at = lines(src, TRAINER, r'X\.Elapsed/#\)\); Step=X\.Heading\*\(#\*Sweep\);')
    gait, gait_at = lines(src, TRAINER, r'X\.Kind=="block"\?#: X\.Kind=="reload"\?#:X\.Kind=="draw"\?#:'
                                        r'X\.Kind=="drink"\?#: X\.Kind=="cast"\?#:Attack\?#:0\.f;')
    (rash, calm), blow = get(src, TRAINER, r'\(Player\.Guarding\|\| Dice\.FRand\(\)<\(Trainer\.Build=="breaker"\?#:#\)')
    breaker = next(r.args[1] for r in src.calls(TREES, 'Build') if r.args[0] == 'breaker')
    (hurt, apart), mend = get(src, TRAINER, r'Can\("mend"\)&&Trainer\.HP<Trainer\.Stats\.HP\*#&&Range>#\)')
    (street, court), field = get(src, BATTLE, r'Radius=Site==0\?#:#;')
    (crypt,), _ = get(src, CHAPTER, r'G\.Radius=#;')
    (far, start), start_at = get(src, BATTLE, r'Start=Profile\.Mode=="drill"\?[.\d]+f:Ranged\?#:#;')
    (slip_cost, dodge_cost), dodge = get(src, EFFORT, r'Has\("slip"\)\?#:#')
    (slip_safe, safe), safe_at = get(src, BATTLE, r'A\.Has\("slip"\)\?#:#')
    (drink, sip), drink_at = get(src, BATTLE, r'StartAction\(Side,"drink",#,#')
    (red, blue, green), stock = get(src, KIT, r'Profile\.Stock=\{\{"red",#\},\{"blue",#\},\{"green",#\}\}')
    windows, window_at = get(src, 'Yard.h', r'Item=="buckler"\?#:Item=="kite"\?#:#')
    names = {r.args[0]: r.args[10] for r in src.calls(KIT, 'Weapon')}
    quirks = []
    for key, facts in weapon_notes(src).items():
        for f in facts:
            quirks.append({**f, 'label': f'{names[key]}: {f["label"][0].lower()}{f["label"][1:]}'})

    groups = [
        ('Base fighter', [
            *(fact(label, show(number, unit), sheet_at, number) for number, (label, unit) in zip(sheet, (
                ('Health', ''), ('Stamina', ''), ('Mana', ''), ('Health recovery', ' per second'),
                ('Stamina recovery', ' per second'), ('Mana recovery', ' per second')))),
            fact('Movement', show(move / 100, ' m/s'), move_at, move),
            fact('Poise', f'{floor} + {per} per point of armour', poise, floor)]),
        ('Weight', [gear_facts(src)[0], *weight_facts(src)]),
        ('Recovery', [
            battle(r'Clock-A\.LastEffort>#', 'Stamina starts returning after', ' s', 'Since the last stamina spent.'),
            fact('Stamina recovery while guarding', times(guarded), regen, guarded),
            fact('Stamina recovery during other actions', times(busy), regen, busy, 'None while a bow is drawn.'),
            battle(r'Clock-A\.LastSpell>#', 'Mana starts returning after', ' s', 'Since the last mana spent.'),
            battle(r'Clock-A\.LastHurt>#&&Rest', 'Health starts returning after', ' s', 'Without damage, at rest.')]),
        ('Attacks', [
            fact('Light melee attack takes', f'{show(light_time, " s")} ÷ attack rate', swing, light_time),
            fact('Heavy melee attack takes', f'{show(heavy_time, " s")} ÷ attack rate', swing, heavy_time),
            fact('Light melee attack lands at', f'{share(light_at)} of its time', contact, light_at),
            fact('Heavy melee attack lands at', f'{share(heavy_at)} of its time', contact, heavy_at),
            fact('Heavy melee attack steps forward', show(long_step, ' cm'), lunge, long_step,
                 f'Light attacks and bashes step {short_step} cm. The Gryphon’s heavy steps {dive} cm, the Hound’s {pounce} cm.'),
            fact('Spear must point within', facing(point), narrow, point,
                 f'Other melee weapons hit within {facing(edge)}.'),
            fact('Heavy attack damage', times(heavy), power, heavy, f'The crossbow gets {times(bolt_heavy)}.'),
            one(src, EFFORT, r'Fighter\.Stats\.Cost\*\(Key=="heavy"\?#', 'Heavy attack stamina', times,
                'A shot charged by holding pays the light cost.'),
            strike(r'if\(A\.Chain==0\)Force\*=#', 'Third hit in a row', times,
                   'Every melee weapon. Blocked and parried swings count.'),
            strike(r'A\.Combo=#;', 'Time allowed between hits', ' s')]),
        ('Bows', [
            fact('Quick bow shot takes', show(quick_time, ' s'), shot, quick_time, f'Leaves at {quick_at} s.'),
            fact('Heavy bow shot takes', show(aimed_time, ' s'), shot, aimed_time, f'Leaves at {aimed_at} s.'),
            fact('Crossbow shot takes', show(bolt_time, ' s'), shot, bolt_time, f'Light or heavy. Leaves at {bolt_at} s.'),
            fact('Bow reload', f'1 s ÷ attack rate, less {wait_less:g} s', reload, wait_less,
                 f'Never under {wait_least:g} s. Attack rate changes nothing else on a bow.'),
            fact('Drawn shot damage', f'×{weak} to ×{tidy(weak + more)}', draw, tidy(weak + more),
                 f'A quick shot deals {times(plain)}. A draw under {(plain - weak) / more:.0%} is weaker than that.'),
            fact('Releasing a drawn shot takes', show(loose_time, ' s'), loose, loose_time,
                 f'{strong_time} s when it counts as heavy.'),
            battle(r'Strong=A\.Draw>#', 'A shot counts as heavy above', lambda n: f'{share(n)} draw'),
            battle(r'!Next\.Hold\|\|X\.Elapsed>=#', 'The string can be held for', ' s')]),
        ('Damage and armour', [
            fact('Armour formula', f'{top} ÷ ({bottom} + armour left after penetration)', armour, top,
                 f'{top} points of armour halve a hit with no penetration.'),
            one(src, PROFILE, r'FMath::Min\(#,W\.Pierce', 'Most penetration possible', share),
            fact('Elemental damage', 'Ignores armour, reduced by resistance',
                 src.find(STRIKE, r'A\.Stats\.SpellPower\*\(1\.f-B\.Stats\.Resist\)')[1]),
            strike(r'if\(!Side&&Profile\.Mode=="drill"\)Power\*=#', 'Your damage in a drill', times)]),
        ('Guard and parry', [
            fact('Parry window with a buckler', show(windows[0], ' s'), window_at, windows[0]),
            fact('Parry window with a kite shield', show(windows[1], ' s'), window_at, windows[1]),
            fact('Parry window otherwise', show(windows[2], ' s'), window_at, windows[2],
                 'A round shield or the weapon alone. Arrows need a shield. Spells and bashes cannot be parried.'),
            battle(r'A\.GuardDelay=#;', 'No parry if you raised guard within', ' s'),
            strike(r'B\.Stamina\+#\);', 'Stamina from a parry', plus()),
            strike(r'if\(!Shot\) \{ StartAction\(Side,"stagger",#', 'A parried attacker staggers for', ' s'),
            fact('Guard drain from a weapon', f'{share(drain)} of its damage', drain_at, drain,
                 f'Before armour, times the strength of the attack. The axe drains {share(axe)}.'),
            fact('Guard drain from a bash', show(bash_drain, ' stamina'), drain_at, bash_drain),
            fact('Guard drain from a spell', show(magic_drain, ' stamina'), drain_at, magic_drain),
            fact('Drain with a shield', times(shielded), hand, shielded, f'{times(bare)} without one.'),
            fact('Block strength against spells', times(magic_block), block, magic_block),
            fact('Block strength against arrows without a shield', times(shot_block), block, shot_block),
            fact('Block strength against a bash', times(bash_block), block, bash_block),
            strike(r'Outcome="break";Damage\*=#', 'Damage through a broken guard', times),
            strike(r'StartAction\(1-Side,"stagger",#', 'A broken guard staggers for', ' s', f'No parry for {unready} s.'),
            strike(r'GetSafeNormal2D\(\)\)>#;', 'Guard covers', lambda n: f'{facing(n)} either side'),
            one(src, EFFORT, r'Fighter\.Stamina>#', 'Stamina needed to raise guard', '')]),
        ('Poise', [
            fact('Light hit', f'{light_poise} poise', force, light_poise, 'Quick shots and spells too.'),
            fact('Heavy hit', f'{heavy_poise} poise', force, heavy_poise, 'Charged shots too.'),
            fact('Bash', f'{bash_poise} poise', force, bash_poise),
            fact('Poise recovery', show(refill, ' per second'), refill_at, refill),
            battle(r'Clock-A\.LastHurt>#\)A\.Poise', 'Poise starts returning after', ' s',
                   'Since the last damage. Blocked hits and burn count.')]),
        ('Movement', [
            *(fact(f'Speed while {doing}', times(n), at, n) for doing, n, at in zip(
                ('guarding', 'reloading', 'drawing a bow', 'drinking', 'casting', 'attacking'), gait, gait_at)),
            one(src, TRAINER, r'Move\.Ahead<0\?#', 'Speed walking backwards', times)]),
        ('Dodge', [
            fact('Cost', show(dodge_cost, ' stamina'), dodge, dodge_cost, f'{slip_cost} with Silk turn.'),
            fact('Untouchable for', show(safe, ' s'), safe_at, safe, f'{slip_safe} s with Silk turn.'),
            fact('Takes', show(roll_time, ' s'), roll, roll_time),
            fact('Carries you', f'{dash * sweep * 2 / pi / 100:.2f} m', dash_at[1], dash,
                 f'Peaks at {show(dash / 100, " m/s")}. Chill does not shorten it.')]),
        ('Bash', [
            one(src, EFFORT, r'if\(Key=="bash"\)return #', 'Cost', ' stamina'),
            fact('Damage with a shield', show(bash_shield), bash, bash_shield,
                 f'{bash_no} without one. Counts as crushing against weaknesses.'),
            fact('Takes', show(bash_time, ' s'), bash_at, bash_time, f'Lands after {bash_contact} s.'),
            strike(r'Reach=Bash\?#', 'Reach', metres),
            strike(r'\(Bash\?#:A\.Stats\.Pierce\)', 'Armour penetration', share)]),
        ('Flasks', [
            fact('Carried', f'{red} health, {blue} mana, {green} stamina', stock, red,
                 'Fresh each round and each chapter fight. Carried between guardians and between the risen.'),
            strike(r'FMath::Min\(A\.Stats\.HP,A\.HP\+#\);', 'Health flask', plus()),
            strike(r'if\(Id=="blue"\)A\.Mana=FMath::Min\(A\.Stats\.Mana,A\.Mana\+#', 'Mana flask', plus()),
            strike(r'if\(Id=="green"\)A\.Stamina=FMath::Min\(A\.Stats\.Stamina,A\.Stamina\+#', 'Stamina flask', plus()),
            strike(r'A\.Cooldowns\.Add\("flask",#', 'Shared cooldown', ' s'),
            fact('Drinking takes', show(drink, ' s'), drink_at, drink, f'Works after {sip} s.')]),
        ('Weapon rules', quirks),
        ('Leon', [
            fact('Heavy attack chance', share(calm), blow, calm, f'{share(rash)} as {breaker}. Always against a raised guard.'),
            one(src, TRAINER, r'\(Warning\|\|Bow\|\|Dice\.FRand\(\)<#\)', 'Dodges instead of blocking', share,
                'Always when he holds a bow or Thunderhead is coming.'),
            fact('Casts Mend below', f'{share(hurt)} health', mend, hurt, f'From beyond {metres(apart)}, if his calling has it.')]),
        ('Arena', [
            fact('Radius', metres(street), field, street, f'{metres(court)} at the Chalke, {metres(crypt)} in Chapter I.'),
            fact('Duels and hunts start at', f'{metres(start)} apart', start_at, start, f'{metres(far)} if either side has a bow.')]),
        ('The Last Crossing', [
            battle(r'Previous\.HP\+#\*A\.Stats\.HP', 'Health back between guardians', lambda n: f'{share(n)} of maximum',
                   'Stamina refills. Mana, flasks and cooldowns carry over.')]),
    ]
    return {'groups': [{'mode': 'training', 'name': name, 'facts': facts} for name, facts in groups]
            + vault.rules(src)}
