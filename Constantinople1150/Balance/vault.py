"""The Bell Vault: practice hall, expeditions, loot and weapon ranks.

Rules are written as the C++ they come from. In a snippet # captures a number,
@ matches one without capturing it and a space matches any whitespace.
"""
from __future__ import annotations

from math import floor
import re

from source import Moved, Source, fact, pct

DIGITS = r'-?(?:\d+\.?\d*|\.\d+)'
FOES = ('hound', 'archer', 'sentinel', 'ferryman')
GUARDIANS = ('keeper', 'ferryman', 'sentinel')
FLOORS = range(1, 11)


def cap(src: Source, name: str, code: str) -> tuple[list, str]:
    """Numbers marked # in a snippet that must appear once, and the first one's line."""
    values, lines = caps(src, name, code)
    return values, lines[0]


def caps(src: Source, name: str, code: str) -> tuple[list, list[str]]:
    """The same numbers with a line for each. Use it when a rule spans several lines."""
    pattern = ''
    for part in re.split(r'([#@ ])', code):
        pattern += {'#': f'({DIGITS})[fu]?', '@': f'{DIGITS}[fu]?', ' ': ' '}.get(part) or re.escape(part)
    return src.spots(name, pattern)


def one(src: Source, name: str, code: str):
    values, at = cap(src, name, code)
    if len(values) != 1:
        raise Moved(f'Mark exactly one number in {code!r}.')
    return values[0], at


def rule(src, label, shown, name, code, note='', raw=None):
    """A fact from one captured number. shown is a format string or a function of it."""
    number, at = one(src, name, code)
    text = shown(number) if callable(shown) else shown.format(number)
    return fact(label, text, at, raw(number) if raw else number, note)


def cut(multiplier: float) -> str:
    return f'×{multiplier:g}'


def share(fraction: float) -> str:
    return f'{round(fraction * 100, 1):g}%'


def unreal_round(x: float) -> int:
    """FMath::RoundToFloat rounds halves up."""
    return floor(x + .5)


def tidy(x):
    x = round(x, 3)
    return int(x) if x == int(x) else x


# Shared tables -------------------------------------------------------------

def rack(src):
    """The eleven expedition weapons in save order."""
    rows = []
    for row in src.table('CryptLoot.cpp', r'constexpr FArm Rack\[\]='):
        key, en, pt, use, use_pt, price = row.args
        price = list(price) + [0] * (3 - len(price))
        rows.append({'id': key, 'name': en, 'pt': pt, 'use': use, 'usePt': use_pt, 'at': row.at,
                     'unlock': dict(zip(('iron', 'silver', 'amber'), price))})
    return rows


def kits(src) -> dict:
    """Weapon to the starting build whose gear, spells and talents it brings."""
    return {row.args[0]: row.args[1] for row in src.table('Delve.cpp', r'static const FKit Rack\[\]=')}


def roster(src) -> dict:
    names = ('life', 'stamina', 'mana', 'armor', 'resist', 'poise', 'damage', 'speed', 'reach', 'rate',
             'pierce', 'guard', 'spacing')
    return {row.args[0]: dict(zip(names, row.args[-13:]), name=row.args[5], pt=row.args[6], at=row.at,
                              weakness=row.args[3], affinity=row.args[4])
            for row in src.table('YardHunt.cpp', r'static const FYardQuarry Roster\[\]=')}


def spawn(src) -> dict:
    """What FDelve::Spawn sets before a floor scales it."""
    base = roster(src)
    hp, hp_at = cap(src, 'Delve.cpp', 'S.HP=Boss?(V.Mode==EDelveMode::Solo?#:#):Dog?#:Bow?#:Iron?#:#;')
    damage, damage_at = cap(src, 'Delve.cpp', 'S.Damage*=Boss?#:Dog?#:Bow?#:#;')
    poise, poise_at = cap(src, 'Delve.cpp', 'S.Poise=Boss?#:Iron?#:Dog?#:#;')
    move, move_at = cap(src, 'Delve.cpp', 'S.Move*=Boss?#:Dog?#:#;')
    pick = {
        'keeper': (hp[1], damage[0], poise[0], move[0]),
        'hound': (hp[2], damage[1], poise[2], move[1]),
        'archer': (hp[3], damage[2], poise[3], move[2]),
        'sentinel': (hp[4], damage[3], poise[1], move[2]),
        'ferryman': (hp[5], damage[3], poise[3], move[2]),
    }
    return {key: {'hp': h, 'damage': base[key]['damage'] * d, 'damageScale': d, 'poise': p,
                  'move': base[key]['speed'] * m, 'moveScale': m, 'armor': base[key]['armor'],
                  'soloHp': hp[0], 'bossDamage': base[key]['damage'] * damage[0],
                  'at': {'hp': hp_at, 'damage': damage_at, 'poise': poise_at, 'move': move_at}}
            for key, (h, d, p, m) in pick.items()}


def depth_rules(src) -> dict:
    """Every scaling constant in FDelve::PopulateCrypt."""
    name = 'CryptThreats.cpp'
    rank, rank_at = cap(src, name, 'FMath::Min(Depth-1,#)+#*FMath::Max(0,Depth-#)+(Room.Treasure?#:0.f)')
    clamp, clamp_at = one(src, name, 'FMath::Clamp(Room.Depth,1,#)')
    count, count_at = cap(src, name, 'First?#:#+(Depth>=#)+(Depth>=#)+(Depth>=#)+int32(Room.Treasure)')
    foe, foe_at = caps(src, name, 'S.HP=FMath::RoundToFloat(S.HP*(#+#*Rank)); S.Damage*=#+#*Rank; S.Poise*=#+#*Rank;')
    boss, boss_at = caps(src, name, 'S.HP=FMath::RoundToFloat((#+#*Rank)*Vitality); S.Poise=#+#*Rank; S.Damage*=#+#*Rank;')
    life, life_at = cap(src, name, 'Vitality=Kind=="sentinel"?#:Kind=="ferryman"?#:1.f')
    iron, iron_at = one(src, name, 'if(Iron)S.Armor=#')
    return {'rank': rank, 'rankAt': rank_at, 'cap': clamp, 'capAt': clamp_at, 'count': count, 'countAt': count_at,
            'foe': foe, 'foeAt': foe_at, 'boss': boss, 'bossAt': boss_at,
            'vitality': {'keeper': 1, 'sentinel': life[0], 'ferryman': life[1]}, 'vitalityAt': life_at,
            'iron': iron, 'ironAt': iron_at}


def rank_of(rules, level, coffer) -> float:
    early, slope, late, bonus = rules['rank']
    level = max(1, min(level, rules['cap']))
    return min(level - 1, early) + slope * max(0, level - late) + (bonus if coffer else 0)


def foes_in(rules, level, coffer) -> int:
    _, base, *steps = rules['count']
    return base + sum(level >= s for s in steps) + int(coffer)


def loot_rules(src) -> dict:
    name = 'CryptLoot.cpp'
    bonus, bonus_at = one(src, name, 'Bonus=Treasure?#:0;')
    iron, iron_at = cap(src, name, 'Drop.Iron=#+Bonus+(Floor>=#?#:0);')
    silver, silver_at = cap(src, name, 'Drop.Silver=#+int32(Seed%#)+Bonus+(Boss?#:0)+FMath::Min(Floor-1,#);')
    amber, amber_at = one(src, name, 'Drop.Amber=Bonus+(Boss?#:0);')
    bells, bells_at = one(src, name, 'Drop.Trophies=Boss?#:0;')
    return {'bonus': bonus, 'bonusAt': bonus_at, 'iron': iron, 'ironAt': iron_at, 'silver': silver,
            'silverAt': silver_at, 'amber': amber, 'amberAt': amber_at, 'bells': bells, 'bellsAt': bells_at}


def drop(loot, level, boss, coffer) -> dict:
    """Lowest and highest roll for one cleared room."""
    extra = loot['bonus'] if coffer else 0
    iron = loot['iron'][0] + extra + (loot['iron'][2] if level >= loot['iron'][1] else 0)
    base, sides, guardian, deepest = loot['silver']
    silver = base + extra + (guardian if boss else 0) + min(level - 1, deepest)
    amber = extra + (loot['amber'] if boss else 0)
    return {'iron': [iron, iron], 'silver': [silver, silver + sides - 1], 'amber': [amber, amber]}


def melee_arcs(src) -> dict:
    """Half angles and target limits of FDelve::Contact by weapon."""
    name = 'DelveStrike.cpp'
    half, half_at = caps(src, name, 'Half=Point?(Heavy?#:#):Maul?(Heavy?#:#): Pole?(Heavy?#:#):Long?(Heavy?#:#):Heavy?#:Finisher?#:#;')
    limit, limit_at = cap(src, name, 'Limit=Heavy?#:Point?(Finisher?#:#):Maul?#:Long||Pole?#:#;')
    heavy, thrust, stab, maul, wide, edge = limit
    table = {
        'spear': (half[1], half[0], stab, half_at[1]), 'mace': (half[3], half[2], maul, half_at[3]),
        'staff': (half[5], half[4], wide, half_at[5]), 'froststaff': (half[5], half[4], wide, half_at[5]),
        'longsword': (half[7], half[6], wide, half_at[7]),
    }
    for key in ('sword', 'axe', 'emberblade'):
        table[key] = (half[10], half[8], edge, half_at[10])
    return {'arc': table, 'finisherArc': half[9], 'heavyLimit': heavy, 'spearFinisher': thrust,
            'finisherAt': half_at[9], 'limitAt': limit_at}


# Facts that other files merge ------------------------------------------------

def talent_facts(src) -> dict:
    """Talents with a rule in the vault. A missing key means no effect there."""
    sheet = 'YardProfile.cpp'

    def stat(label, shown, code, note='', raw=None):
        return rule(src, label, shown, sheet, code, note, raw)

    regen = one(src, 'DelvePlayer.cpp', 'S.StaminaRegen*(H.Guarding?@:#)')[0]
    riposte, riposte_at = cap(src, 'DelvePlayer.cpp', 'H.Has("riposte")?#:#')
    slip, slip_at = cap(src, 'DelvePlayer.cpp', 'Has("slip")?#:#')
    ward, ward_at = cap(src, 'DelveEnemies.cpp', 'H.Has("refuge")?#:#')
    window = one(src, 'DelveView.h', 'Lead=@,Counter=#')[0]
    echo, echo_at = one(src, 'DelveStrike.cpp', 'H.Has("echo")?#:1.f')
    far, _ = one(src, 'DelveStrike.cpp', 'S.Distance>#&&H.Has("needle")')
    return {
        'iron': [stat('Melee damage', pct, '(Has("iron")?#:1.f)')],
        'wall': [stat('Stamina lost per block', pct, 'S.GuardCost=(Has("wall")?#:1.f)')],
        'wedge': [stat('Armour ignored', lambda n: f'+{n * 100:g} points', '(Has("wedge")?#:0.f)')],
        'riposte': [fact('Counter after a parry', cut(riposte[0]), riposte_at, riposte[0],
                         f'Every resident counters for {cut(riposte[1])} in the vault, so this adds '
                         f'{pct(riposte[0] / riposte[1]).lstrip("+")}. The window is {window:g} s.')],
        'step': [stat('Movement', pct, 'S.Move*=(Has("step")?#:1.f)'),
                 stat('Stamina', '+{:g}', 'if(Has("step"))S.Stamina+=#')],
        'fletch': [stat('Bow and crossbow damage', pct, '(Has("fletch")?#:1.f)')],
        'breath': [stat('Stamina per second', '+{:g}', 'if(Has("breath"))S.StaminaRegen+=#',
                        f'The vault multiplies recovery by {regen:g} while the guard is down.')],
        'needle': [rule(src, 'Long shots', pct, 'DelveStrike.cpp', 'S.Power*(Long?#:1.f)',
                        f'Beyond {far / 100:g} m. Quick shots count here. Training needs a charged shot.')],
        'slip': [fact('Roll cost', f'{slip[0]:g} stamina', slip_at, slip[0],
                      f'Down from {slip[1]:g}. The longer evasion only exists in training.')],
        'ink': [stat('Mana', '+{:g}', 'if(Has("ink")){S.Mana+=#'),
                stat('Mana per second', '+{:g}', 'if(Has("ink")){S.Mana+=@;S.ManaRegen+=#')],
        'focus': [stat('Spell damage and Mend', lambda n: f'+{n * 100:g}%', 'if(Has("focus"))S.SpellPower+=#')],
        'shell': [stat('Health', '+{:g}', 'if(Has("shell")){S.HP+=#'),
                  stat('Resistance', lambda n: f'+{n * 100:g} points', 'if(Has("shell")){S.HP+=@;S.Resist+=#',
                       'Only the Bell Keeper’s storm and second toll read resistance in the vault.')],
        'echo': [fact('Spell cooldowns', pct(echo), echo_at, echo,
                      'Burn and chill keep their normal length. Shock drains no stamina here.')],
        'refuge': [fact('Damage taken under Glass ward', cut(ward[0]), ward_at, ward[0],
                        f'{cut(ward[1])} without it. The longer ward and the extra Mend only exist in training.')],
    }


def spell_facts(src) -> dict:
    act, act_at = cap(src, 'DelvePlayer.cpp', 'Fast?#:Long?#:#,Fast?#:Long?#:#')
    hit = 'DelveStrike.cpp'
    speed, speed_at = cap(src, hit, 'Spell=="spark"?#:#')
    reach = rule(src, 'Range', '{:g} cm', hit, 'S.Spell.IsNone()?H.Stats.Reach:#')
    count, count_at = cap(src, hit, 'Left=Arc?#:#')
    near, near_at = cap(src, hit, '>(Arc?#:#)')
    power, power_at = cap(src, hit, 'S.Power*(Arc?#:#)')

    def cast(kind):
        i = {'fast': 0, 'long': 1, 'plain': 2}[kind]
        return fact('Cast time', f'{act[i]:g} s', act_at, act[i], f'Released at {act[i + 3]:g} s.')

    def flight(spark):
        i = 0 if spark else 1
        return [fact('Projectile speed', f'{speed[i]:g} cm/s', speed_at, speed[i]), dict(reach)]

    ward, ward_at = cap(src, 'DelveEnemies.cpp', 'H.Has("refuge")?@:#')
    tick, tick_at = cap(src, 'Delve.h', 'FirstTick=#,TickSpan=#,TickHeat=#')
    aim = 'Aimed at the cursor. It strikes at release instead of after the long training delay.'
    return {
        'spark': [cast('fast'), *flight(True),
                  fact('Chains to', f'{count[0]:g} more foes', count_at, count[0], f'Within {near[0]:g} cm.'),
                  fact('Chain damage', cut(power[0]), power_at, power[0]),
                  rule(src, 'Current in water', cut, hit, '0.f,S.Power*#', 'Only if the first foe stands in a channel.'),
                  rule(src, 'Delays the next attack', '+{:g} s', hit, 'E.Recovery+=#',
                       'Replaces the stamina loss of training. Foes here do not spend stamina.')],
        'frost': [cast('plain'), *flight(False),
                  rule(src, 'Freezes on a direct hit', '{:g} s', hit, 'E.Info.Frozen=#; E.FrostGate=@',
                       'Guardians are slowed and never frozen.'),
                  fact('Bursts to', f'{count[1]:g} more foes', count_at, count[1], f'Within {near[1]:g} cm. Slows only.'),
                  fact('Burst damage', cut(power[1]), power_at, power[1]),
                  rule(src, 'Slows for', '{:g} s', hit, 'F.Effects.Add("frost",#)')],
        'mend': [cast('long')],
        'ward': [cast('fast'), fact('Damage taken', cut(ward[0]), ward_at, ward[0], 'One value for steel and magic.')],
        'storm': [dict(cast('long'), note=aim),
                  rule(src, 'Blast radius', '{:g} cm', hit, 'FVector::Dist2D(At,E.Body.Feet)>#+E.Info.Radius',
                       'Hits every foe inside at full damage.'),
                  rule(src, 'Reach', '{:g} cm', 'DelvePlayer.cpp', 'GetClampedToMaxSize(#),5'),
                  rule(src, 'Current in water', cut, hit, 'At,@,Power*#', 'If the blast touches a channel.')],
        'flame': [cast('plain'), *flight(False),
                  rule(src, 'Burns for', '{:g} s', hit, 'F.Effects.Add("burn",#)'),
                  fact('Burn tick', f'{tick[2]:g} damage', tick_at, tick[2],
                       f'First after {tick[0]:g} s, then every {tick[1]:g} s. Ignores armour.')],
    }


def weapon_facts(src) -> dict:
    """The rack's own line plus the technique in numbers."""
    arcs = melee_arcs(src)
    hit = 'DelveStrike.cpp'
    lanes = one(src, hit, 'Weapon=="bow"?#:0')[0]
    power = cap(src, hit, '(!Heavy?#:Count?#:Cross?#:#)')[0]
    through = one(src, hit, 'ThroughLimit=#')[0]
    keep = one(src, hit, 'S.Power*=#; continue;')[0]
    breach = one(src, hit, 'FMath::Max(H.Stats.Pierce,#)')[0]
    tip = cap(src, hit, 'Distance<#?#:Distance>=#?#:1.f')[0]
    axe = one(src, hit, 'Force*=#')[0]
    ticks = one(src, 'Delve.h', 'TickHeat=#')[0]
    smash = one(src, hit, 'Raw*=#; Critical=true;')[0]
    maul = cap(src, hit, '(Maul?#:Long?#:Point?#:#)')[0]
    ranged = {
        'bow': f'Heavy fires {2 * lanes + 1:g} arrows at {cut(power[1])} each.',
        'longbow': f'Heavy passes through {through:g} foes and keeps {share(keep)} per pass. '
                   'A raised shield stops it.',
        'crossbow': f'Heavy ignores at least {share(breach)} of armour. Every shot needs a reload.',
    }
    special = {
        'spear': f' {cut(tip[3])} from {tip[2]:g} cm outwards, {cut(tip[1])} inside {tip[0]:g} cm.',
        'mace': f' Highest poise damage at {maul[0]:g} per light hit.',
        'longsword': f' Poise damage {maul[1]:g} per light hit.',
        'axe': f' Poise damage {cut(axe)} into a raised shield.',
        'emberblade': f' Heavy spends the remaining burn at {ticks:g} per tick and throws it onwards.',
        'froststaff': f' Heavy on a frozen foe deals {cut(smash)}.',
    }
    found = {}
    for row in rack(src):
        key = row['id']
        text = ranged.get(key)
        if text is None:
            light, heavy, limit, _ = arcs['arc'][key]
            text = (f'Light sweeps {2 * light:g}° and hits {limit:g}. '
                    f'Heavy sweeps {2 * heavy:g}° and hits {arcs["heavyLimit"]:g}.{special.get(key, "")}')
        found[key] = {'use': row['use'], 'text': text}
    return found


def creature_facts(src) -> dict:
    foes, base = spawn(src), roster(src)
    found = {}
    for key in base:
        if key not in foes:
            found[key] = {'spawns': False, 'hp': None, 'damage': None, 'poise': None, 'armor': None, 'facts': []}
            continue
        it = foes[key]
        at = it['at']
        facts = [
            fact('Health on spawn', f'{it["hp"]:g}', at['hp'], it['hp'],
                 'Before the floor scales it.' if key != 'keeper' else
                 f'Bell stake in Passage. {it["soloHp"]:g} in Solo. Expeditions set their own.'),
            fact('Damage', f'{cut(it["damageScale"])} of the duel value', at['damage'], it['damageScale']),
            fact('Movement', f'{cut(it["moveScale"])} of the duel value', at['move'], it['moveScale']),
        ]
        facts += behaviour(src, key)
        found[key] = {'spawns': True, 'hp': tidy(it['hp']), 'damage': tidy(it['damage']),
                      'poise': tidy(it['poise']), 'armor': tidy(it['armor']), 'facts': facts}
    return found


def behaviour(src, key) -> list:
    """What each ordinary body does in the vault, guardian extras excluded."""
    name = 'DelveEnemies.cpp'
    warn = warnings(src)
    rest, rest_at = caps(src, name, '(Boss?F.AwakenedAt>=0?#:#:Kind=="arrow"?#: F.Creature=="hound"?#:#)')
    if key == 'hound':
        return [
            fact('Pounce warning', f'{warn["lunge"]:g} s', warn['at'], warn['lunge']),
            fact('Bite warning', f'{warn["bite"]:g} s', warn['at'], warn['bite']),
            rule(src, 'Mana lost per unblocked hit', '{:g}', name, 'H.Mana-#'),
            fact('Rest after an attack', f'{rest[3]:g} s', rest_at[3], rest[3]),
        ]
    if key == 'archer':
        return [
            fact('Draw warning', f'{warn["arrow"]:g} s', warn['at'], warn['arrow']),
            rule(src, 'Arrow speed', '{:g} cm/s', name, 'ShaftSpeed=#'),
            rule(src, 'Shoots inside', '{:g} cm', name, 'Bow?Gap<#'),
            fact('Rest after an arrow', f'{rest[2]:g} s', rest_at[2], rest[2]),
        ]
    if key == 'sentinel':
        return [
            fact('Slam warning', f'{warn["slam"]:g} s', warn['at'], warn['slam']),
            rule(src, 'Raises the shield inside', '{:g} cm', name, 'Gap<(Bulwark?@:#)'),
            rule(src, 'Damage through a raised shield', cut, 'DelveStrike.cpp', 'Brace&&!Broken?#:1.f',
                 'Steel only. Fire, frost and shock ignore it.'),
        ]
    if key == 'keeper':
        return [
            fact('Storm warning', f'{warn["storm"]:g} s', warn['at'], warn['storm']),
            fact('Slam warning', f'{warn["slam"]:g} s', warn['at'], warn['slam']),
            rule(src, 'Silence on an unblocked heavy', '{:g} s', name, 'H.Effects.Add("silence",#)'),
            fact('Rest between attacks', f'{rest[1]:g} s', rest_at[1], rest[1], f'{rest[0]:g} s after half health.'),
        ]
    if key == 'ferryman':
        return [
            fact('Hook warning', f'{warn["lunge"]:g} s', warn['at'], warn['lunge']),
            rule(src, 'Pull on an unblocked heavy', '{:g} cm/s', name, 'H.Impulse=-Dir*#'),
        ]
    return []


def warnings(src) -> dict:
    """Seconds between a tell and contact at normal speed."""
    name = 'DelveEnemies.cpp'
    base, at = cap(src, name, 'Kind=="storm"?#:Kind=="arrow"?#:Kind=="lunge"?(F.Creature=="sentinel"?#:#): '
                              'Kind=="slam"?#:F.Creature=="hound"?#:#')
    scale = one(src, name, 'WindScale=#')[0]
    normal = one(src, 'DelveTuning.h', 'Wind=#,')[0]
    echo = one(src, name, 'Contact=#*(F.Effects.FindRef("frost")>0?')[0]
    keys = ('storm', 'arrow', 'rush', 'lunge', 'slam', 'bite', 'cut')
    found = {k: round(v * scale * normal, 3) for k, v in zip(keys, base)}
    return {**found, 'echo': round(echo * scale * normal, 3), 'at': at}


# Buffs and debuffs -----------------------------------------------------------

def effects(src) -> list:
    hit, foe, player = 'DelveStrike.cpp', 'DelveEnemies.cpp', 'DelvePlayer.cpp'

    def entry(key, name, kind, on, source, facts):
        return {'id': f'vault-{key}', 'name': name, 'kind': kind, 'mode': 'vault', 'on': on,
                'source': source, 'facts': facts}

    tick, tick_at = cap(src, 'Delve.h', 'FirstTick=#,TickSpan=#,TickHeat=#')
    burn, _ = one(src, hit, 'F.Effects.Add("burn",#)')
    ticks = 1 + int((burn - tick[0]) / tick[1])
    ward, ward_at = cap(src, foe, 'H.Has("refuge")?#:#')
    ward_time = {row.args[0]: row for row in src.calls('YardKit.cpp', 'Art')}['ward']
    flinch, flinch_at = cap(src, hit, 'E.Flinch=E.Info.Boss?#:#')
    down, down_at = cap(src, hit, 'Action(F,"stagger",E.Info.Boss?#:Split?#:#')
    rest, rest_at = cap(src, hit, 'E.Recovery=Split?#:#')
    return [
        entry('counter', 'Counter', 'buff', 'player', 'A timed parry', [
            rule(src, 'Lasts', '{:g} s', 'DelveView.h', 'Lead=@,Counter=#', 'One strike spends it.'),
            rule(src, 'Next strike', cut, player, 'H.Has("riposte")?@:#', 'Light or heavy. Swings faster too.'),
            rule(src, 'Stamina back', '+{:g}', foe, 'H.Stamina+#')]),
        entry('finisher', 'Finisher', 'buff', 'player', 'Every third light hit in a row', [
            rule(src, 'Damage', cut, player, 'Finisher?#:1.f'),
            rule(src, 'Stamina back', '+{:g}', hit, 'H.Stamina=FMath::Min(S.Stamina,H.Stamina+#)', 'Melee only.'),
            rule(src, 'Mana back', '+{:g}', hit, 'H.Mana=FMath::Min(S.Mana,H.Mana+#)', 'Melee only.')]),
        entry('ward', 'Glass ward', 'buff', 'player', 'Glass ward spell', [
            fact('Lasts', f'{ward_time.args[6]:g} s', ward_time.at, ward_time.args[6]),
            fact('Damage taken', cut(ward[1]), ward_at, ward[1], f'{cut(ward[0])} with Sanctuary.')]),
        entry('roll', 'Untouchable', 'buff', 'player', 'Start of a roll', [
            rule(src, 'Lasts', '{:g} s', 'DelveStride.h', 'Protection=#')]),
        entry('rest', 'Rest', 'buff', 'player', 'Taking the bell door', [
            rule(src, 'Heals', lambda n: f'{share(n)} of maximum health', 'CryptChoice.h',
                 'Treasure?0.f:#*Maximum', 'The coffer door heals nothing.')]),
        entry('burn', 'Burning', 'debuff', 'enemy', 'Firebrand or the ember blade', [
            rule(src, 'Lasts', '{:g} s', hit, 'F.Effects.Add("burn",#)', 'A new fire hit renews it.'),
            fact('Tick', f'{tick[2]:g} damage', tick_at, tick[2],
                 f'{ticks} ticks, the first after {tick[0]:g} s and then every {tick[1]:g} s. '
                 'Weapon rank, resistance and weakness apply. Armour does not.')]),
        entry('chill', 'Chilled', 'debuff', 'enemy', 'Hoarfrost, its burst or the staff of rime', [
            rule(src, 'Lasts', '{:g} s', hit, 'F.Effects.Add("frost",#)'),
            rule(src, 'Movement', cut, foe, 'if(F.Effects.FindRef("frost")>0)Rate*=#'),
            rule(src, 'Attack warnings', lambda n: f'{pct(n)} longer'.replace('+', ''), foe,
                 '(F.AwakenedAt>=0?@:1.f)*(F.Effects.FindRef("frost")>0?#:1.f)')]),
        entry('frozen', 'Frozen', 'debuff', 'enemy', 'A direct Hoarfrost shard, or the staff on a chilled foe', [
            rule(src, 'Lasts', '{:g} s', hit, 'E.Info.Frozen=#; E.FrostGate=@', 'Cancels the attack. Never a guardian.'),
            rule(src, 'Cannot repeat for', '{:g} s', hit, 'E.Info.Frozen=@; E.FrostGate=#'),
            rule(src, 'Shatter with a heavy', cut, hit, 'Raw*=#; Critical=true;'),
            rule(src, 'Mana back on Shatter', '+{:g}', hit, 'H.Mana=FMath::Min(H.Stats.Mana,H.Mana+#)')]),
        entry('shock', 'Shocked', 'debuff', 'enemy', 'Spark, Thunderhead or live water', [
            rule(src, 'Delays the next attack', '+{:g} s', hit, 'E.Recovery+=#', 'Adds up per hit.')]),
        entry('stagger', 'Staggered', 'debuff', 'enemy', 'Enough poise damage, or a parry', [
            rule(src, 'After a parry', '{:g} s', foe, 'Action(F,"stagger",#,0,F.Facing());E.Recovery=@'),
            fact('After a poise break', f'{down[2]:g} s', down_at, down[2],
                 f'{down[0]:g} s for a guardian. {down[1]:g} s when an axe heavy splits a raised shield.'),
            fact('Holds its next attack', f'{rest[1]:g} s', rest_at, rest[1], f'{rest[0]:g} s after an axe split.'),
            fact('Cannot repeat for', f'{flinch[1]:g} s', flinch_at, flinch[1], f'{flinch[0]:g} s for a guardian.')]),
        entry('silence', 'Silenced', 'debuff', 'player', 'An unblocked heavy from the Bell Keeper', [
            rule(src, 'Lasts', '{:g} s', foe, 'H.Effects.Add("silence",#)',
                 'Spells only. Blocking or parrying prevents it.')]),
        entry('reeled', 'Reeled in', 'debuff', 'player', 'An unblocked heavy from the Drowned Ferryman', [
            rule(src, 'Pull', '{:g} cm/s', foe, 'H.Impulse=-Dir*#')]),
        entry('mana-bite', 'Mana bite', 'debuff', 'player', 'Any unblocked Kiln Hound hit', [
            rule(src, 'Mana lost', '{:g}', foe, 'H.Mana-#', 'The hound does not store it here.')]),
        entry('off-balance', 'Off balance', 'debuff', 'player', 'Poise overflow or a broken guard', [
            rule(src, 'Lasts', '{:g} s', foe, 'H.GuardDelay=@; Action(H,"stagger",#'),
            rule(src, 'A roll can end it after', '{:g} s', 'Delve.h', 'RecoveryStart=#'),
            rule(src, 'Cannot repeat for', '{:g} s', foe, 'StunGate=#; Pulse(Guard?'),
            rule(src, 'Guard unavailable for', '{:g} s', foe, 'H.Poise=0;H.GuardDelay=#')]),
    ]


# Rules -------------------------------------------------------------------------

def rules(src) -> list:
    hit, foe, player, view = 'DelveStrike.cpp', 'DelveEnemies.cpp', 'DelvePlayer.cpp', 'DelveView.h'
    arcs, warn = melee_arcs(src), warnings(src)

    def r(label, shown, name, code, note='', raw=None):
        return rule(src, label, shown, name, code, note, raw)

    def seconds(label, name, code, note=''):
        return r(label, '{:g} s', name, code, note)

    def group(name, facts):
        return {'mode': 'vault', 'name': name, 'facts': facts}

    names = {row['id']: row['name'] for row in rack(src)}
    sweeps = []
    for key, (light, heavy, limit, at) in arcs['arc'].items():
        sweeps.append(fact(f'{names[key]}, light', f'{2 * light:g}° · {limit:g} foe{"s" if limit != 1 else ""}',
                           at, light, f'Heavy {2 * heavy:g}°.'))
    sweeps += [
        fact('Any heavy', f'up to {arcs["heavyLimit"]:g} foes', arcs['limitAt'], arcs['heavyLimit']),
        fact('Sword, axe and ember blade finisher', f'{2 * arcs["finisherArc"]:g}°', arcs['finisherAt'], arcs['finisherArc']),
        fact('Spear finisher', f'{arcs["spearFinisher"]:g} foes', arcs['limitAt'], arcs['spearFinisher']),
        r('Second and later foes, light', cut, hit, 'Point?1.f:Heavy?@:#', 'The spear keeps full damage.'),
        r('Second and later foes, heavy', cut, hit, 'Point?1.f:Heavy?#:@'),
        r('Extra heavy reach', '+{:g} cm', hit, 'Reach=S.Reach+(Heavy?(Point?@:#):0.f)'),
        r('Extra spear heavy reach', '+{:g} cm', hit, 'Reach=S.Reach+(Heavy?(Point?#:@):0.f)'),
    ]
    shots = [
        r('Quick shot damage', cut, hit, '(!Heavy?#:Count?@:Cross?@:@)'),
        r('Volley, each arrow', cut, hit, '(!Heavy?@:Count?#:Cross?@:@)', 'Recurve bow. On top of the heavy multiplier.'),
        r('Volley arrows', lambda n: f'{2 * n + 1:g}', hit, 'Weapon=="bow"?#:0', raw=lambda n: 2 * n + 1),
        r('Volley spacing', '{:g}°', hit, 'RotateAngleAxis(#*Lane'),
        r('Piercing shot damage', cut, hit, '(!Heavy?@:Count?@:Cross?@:#)', 'Longbow. On top of the heavy multiplier.'),
        r('Piercing shot foes', 'up to {:g}', hit, 'ThroughLimit=#'),
        r('Power kept per pierced foe', share, hit, 'S.Power*=#; continue;'),
        r('Breach damage', cut, hit, '(!Heavy?@:Count?@:Cross?#:@)', 'Crossbow. On top of the heavy multiplier.'),
        r('Breach ignores armour', 'at least {:.0%}', hit, 'FMath::Max(H.Stats.Pierce,#)'),
        r('Breach poise damage', '{:g}', hit, 'Breach?(Shield?@:#)', 'More into a raised shield, below.'),
        r('Breach poise damage into a shield', '{:g}', hit, 'Breach?(Shield?#:@)'),
        r('Crossbow reload', lambda n: f'{n / 100:g} s', player, 'Action(H,"reload",#/Tune.Speed',
          raw=lambda n: n / 100),
    ]
    beat = seconds('Input buffer', 'DelveMotion.cpp', ' Buffer=#; const auto& A=H.Action;')
    knob = {'Speed': 'attack speed', 'Power': 'weapon and spell damage', 'Force': 'enemy damage',
            'Wind': 'enemy warning time', 'Aim': 'aim assist'}
    tuning = []
    for row in src.table('DelveTuning.cpp', r'static const FKnob Options\[\]=')[:len(knob)]:
        field = row.args[0].split('::')[-1]
        if field not in knob:
            raise Moved(f'The practice tuning rows changed at {row.at}.')
        low, high, step, label = row.args[1:5]
        normal = one(src, 'DelveTuning.h', f'{field}=#')[0]
        tuning.append(fact(label, f'{low}% to {high}%', row.at, normal,
                           f'Normal is {normal}%, in steps of {step}. Locked in expeditions.'))
    passage, solo, extra, stake = practice(src)
    return [
        group('Guard and parry', [
            seconds('Parry window, buckler', player, 'Shield=="buckler"?#:Shield.IsNone()?@:@'),
            seconds('Parry window, round or kite shield', player, 'Shield=="buckler"?@:Shield.IsNone()?@:#',
                    'The kite has its own shorter window in training.'),
            seconds('Parry window, no shield', player, 'Shield=="buckler"?@:Shield.IsNone()?#:@'),
            seconds('Wait after lowering the guard', player, 'if(H.Guarding)H.GuardDelay=#'),
            r('Block a light blow', '{:g} stamina', foe, 'S.GuardCost*(Heavy?@:#)*RankGuard',
              'Times guard cost from talents, then sword rank.'),
            r('Block a heavy blow', '{:g} stamina', foe, 'S.GuardCost*(Heavy?#:@)*RankGuard'),
            r('Least a block stops', share, foe, 'FMath::Clamp(S.Block,#,@)'),
            r('Most a block stops', share, foe, 'FMath::Clamp(S.Block,@,#)'),
            seconds('Parried foe staggers for', foe, 'Action(F,"stagger",#,0,F.Facing());E.Recovery=@'),
            seconds('Parried foe holds its attack for', foe,
                    'Action(F,"stagger",@,0,F.Facing());E.Recovery=#', 'Archers are too far away to stagger.'),
        ]),
        group('Strikes', [
            fact('Light attack', 'free', one(src, player, 'Heavy?S.Cost*#:0.f')[1], 0,
                 'No stamina cost in the vault. Training charges for it.'),
            r('Heavy attack stamina', lambda n: f'{cut(n)} weapon cost', player, 'Heavy?S.Cost*#:0.f'),
            r('Heavy damage', cut, player, 'Tune.Power*.01f*(Heavy?#:1.f)'),
            r('Counter damage', cut, player, 'H.Has("riposte")?@:#'),
            r('Finisher damage', cut, player, 'Finisher?#:1.f', 'Third light in a row.'),
            seconds('Melee chain window', view, 'Melee=#,Shot=@'),
            seconds('Bow chain window', view, 'Melee=@,Shot=#'),
            seconds('Light swing before weapon speed', player, 'FMath::Clamp((Heavy?@:#)/H.Stats.Speed'),
            seconds('Heavy swing before weapon speed', player, 'FMath::Clamp((Heavy?#:@)/H.Stats.Speed'),
            seconds('Fastest swing', player, '/H.Stats.Speed,#,@)', 'Before the weight of the weapon is added.'),
            r('Longer light with longsword, axe or mace', cut, player, 'Heavy?@:Weight?#:@'),
            r('Longer light with other melee', cut, player, 'Heavy?@:Weight?@:#'),
            r('Longer heavy', cut, player, 'Fast?@:Heavy?#:Weight?@:@'),
            r('Counter swing time', cut, player, '(100.f/Tune.Speed)*(Fast?#:1.f)', 'A small follow-through is added back.'),
            r('Heavy lands at', lambda n: f'{share(n)} of the swing', player, 'HeavyContact=#'),
            r('Light lands at', lambda n: f'{share(n)} of the swing', player, 'Duration*(Heavy?HeavyContact:Shot?@:#)'),
            beat,
        ]),
        group('Sweeps and targets', sweeps),
        group('Bows and crossbow', shots),
        group('Damage', [
            r('Steel against a foe', lambda n: f'{n:g} / ({n:g} + armour left)', hit,
              'Element?1.f-F.Stats.Resist:#/(@+Armour)', 'Armour left is armour times (1 − pierce).'),
            r('Steel against the player', lambda n: f'{n:g} / ({n:g} + armour left)', foe,
              'Circle?1.f-S.Resist:#/(@+Armour)'),
            r('Weakness', cut, 'YardHunt.cpp', 'Q->Weakness==DamageType?#:', 'The same table as training.'),
            r('Affinity', cut, 'YardHunt.cpp', 'Q->Affinity==DamageType?#:1.f'),
            r('Through a raised shield', cut, hit, 'Brace&&!Broken?#:1.f', 'Steel only.'),
            r('Spear tip', cut, hit, 'Distance<@?@:Distance>=@?#:1.f'),
            r('Spear too close', cut, hit, 'Distance<@?#:Distance>=@?@:1.f'),
            r('Hit streak lasts', '{:g} s', hit, 'V.ComboTime=#', 'A score only. It adds no damage.'),
        ]),
        group('Poise', [
            r('Mace', '{:g}', hit, '(Maul?#:Long?@:Point?@:@)'),
            r('Longsword', '{:g}', hit, '(Maul?@:Long?#:Point?@:@)'),
            r('Spear', '{:g}', hit, '(Maul?@:Long?@:Point?#:@)'),
            r('Other melee', '{:g}', hit, '(Maul?@:Long?@:Point?@:#)'),
            r('Heavy', cut, hit, '*(Heavy?#:Finisher?@:1.f);'),
            r('Finisher', cut, hit, '*(Heavy?@:Finisher?#:1.f);'),
            r('Axe into a raised shield', cut, hit, 'Force*=#'),
            r('Foes recover', '{:g} per second', foe, 'F.Poise-Dt*#'),
            r('Player loses to a heavy', '{:g}', foe, 'H.Poise+=Heavy?#:@'),
            r('Player loses to a light', '{:g}', foe, 'H.Poise+=Heavy?@:#'),
            r('Player recovers', '{:g} per second', player, 'H.Poise-#*Dt'),
        ]),
        group('Roll', [
            seconds('Length', 'DelveStride.h', 'EvadeTime=#'),
            r('Distance', '{:g} cm', 'DelveStride.h', 'EvadeDistance=#'),
            seconds('Untouchable for', 'DelveStride.h', 'Protection=#'),
            r('Cost', '{:g} stamina', player, 'Has("slip")?@:#'),
            seconds('Cooldown', view, 'EvadeMax=#'),
        ]),
        group('Health, stamina and mana', [
            r('Flasks at the start', '{:g}', view, 'Flasks=#', 'Red only. No mana or stamina flasks here.'),
            r('Flask heals', '{:g}', hit, 'FMath::Min(#,H.Stats.HP-H.HP)'),
            seconds('Flask cooldown', view, 'FlaskMax=#'),
            seconds('Drink time', player, 'Action(H,"drink",#,@'),
            seconds('Stamina returns after', player, 'G.Clock-H.LastEffort>#'),
            r('Stamina recovery', cut, player, 'S.StaminaRegen*(H.Guarding?@:#)'),
            r('Stamina recovery with guard up', cut, player, 'S.StaminaRegen*(H.Guarding?#:@)'),
            seconds('Mana returns after', player, 'G.Clock-H.LastSpell>#'),
            seconds('Health returns after', player, 'G.Clock-H.LastHurt>#&&V.Phase'),
            r('Health recovery', cut, player, 'S.HPRegen*#', 'Only while fighting.'),
            r('Movement in a fight', cut, player, 'EDelvePhase::Fight?#:@'),
        ]),
        group('Enchanted weapons', [
            r('Ember blade cut', '{:g} mana', view, 'Item.Id=="emberblade"?#:@'),
            r('Each remaining burn tick adds', '{:g} damage', 'Delve.h', 'TickHeat=#'),
            r('Jumps to', '{:g} more foes', hit, 'FMath::Min(#,Nearby.Num())'),
            r('Jump reach', '{:g} cm', 'Delve.h', 'FlareReach=#'),
            r('Jump damage, close', cut, 'Delve.h', 'FMath::Lerp(#,@,FMath::SmoothStep('),
            r('Jump damage, far', cut, 'Delve.h', 'FMath::Lerp(@,#,FMath::SmoothStep('),
            r('Staff of rime swing', '{:g} mana', view, 'Item.Id=="emberblade"?@:#'),
        ]),
        group('Water channels', [
            seconds('Current lasts', 'DelveWater.h', 'Lifetime=#'),
            r('Current speed', '{:g} cm/s', 'DelveWater.h', 'Speed=#'),
            r('Channel half width', '{:g} cm', 'DelveWater.h', 'Radius=#'),
            r('Spark current', cut, hit, '0.f,S.Power*#'),
            r('Thunderhead current', cut, hit, 'At,@,Power*#', 'Each cast can hit a foe once.'),
        ]),
        group('Enemy attacks', [
            *(fact(label, f'{warn[key]:g} s', warn['at'], warn[key]) for label, key in (
                ('Bite warning', 'bite'), ('Cut warning', 'cut'), ('Pounce or hook warning', 'lunge'),
                ('Arrow warning', 'arrow'), ('Slam warning', 'slam'), ('Shield rush warning', 'rush'),
                ('Storm warning', 'storm'))),
            r('Slam damage', cut, foe, '(Slam?#:Lunge?@:1.f),Slam||Lunge'),
            r('Lunge damage', cut, foe, '(Slam?@:Lunge?#:1.f),Slam||Lunge'),
            r('Attacks warned at once', 'at most {:g}', foe, 'Warnings<#) for(const auto& S',
              'Never two arrows together.'),
            seconds('Gap between two impacts', foe, 'FMath::Abs(Existing-Arrival)<#', 'At least.'),
        ]),
        group('Practice encounters', [
            passage, solo, extra, stake,
        ]),
        group('Practice tuning', tuning),
    ]


def practice(src) -> list:
    """Bodies in Passage, Solo and Pack, read from the Spawn calls in order."""
    rows = src.calls('Delve.cpp', 'Spawn')
    line = int(src.find('Delve.cpp', r'if\(Mode==EDelveMode::Pack\)')[1].split(':')[1])
    where = [int(row.at.split(':')[1]) for row in rows]
    first = min(i for i, n in enumerate(where) if n < line and rows[i].args[0] != 'keeper')
    pack_end = next(i for i, n in enumerate(where) if n > line and rows[i].args[0] == 'keeper')
    base = [r for r, n in zip(rows[first:pack_end], where[first:pack_end]) if n < line]
    more = [r for r, n in zip(rows[first:pack_end], where[first:pack_end]) if n > line]
    names = {k: v['name'] for k, v in roster(src).items()}

    def crowd(found):
        kinds = list(dict.fromkeys(r.args[0] for r in found))
        return ', '.join(f'{sum(r.args[0] == k for r in found)} {names[k]}' for k in kinds)

    hp, hp_at = cap(src, 'Delve.cpp', 'V.Mode==EDelveMode::Solo?#:#')
    return [
        fact('Passage', f'{len(base)} foes', base[0].at, len(base), f'{crowd(base)}. The bell then offers the Keeper.'),
        fact('Solo', f'{names["keeper"]}, {hp[0]:g} health', hp_at, hp[0]),
        fact('Pack', f'{len(base) + len(more)} foes', more[0].at, len(base) + len(more), f'Adds {crowd(more)}.'),
        fact('Bell stake in Passage', f'{names["keeper"]}, {hp[1]:g} health', hp_at, hp[1],
             'Health, mana, stamina and flasks carry over. Practice iron stays in the hall.'),
    ]


# Expeditions -------------------------------------------------------------------

def expedition(src) -> dict:
    deep, foes, loot, base = depth_rules(src), spawn(src), loot_rules(src), roster(src)
    f, b = deep['foe'], deep['boss']
    doors = (('bell', False), ('coffer', True))

    def ordinary(level, coffer):
        rank = rank_of(deep, level, coffer)
        return {'foes': foes_in(deep, level, coffer), 'rank': tidy(rank), 'hp': tidy(f[0] + f[1] * rank),
                'damage': tidy(f[2] + f[3] * rank), 'poise': tidy(f[4] + f[5] * rank)}

    def guardian(key, level, coffer):
        rank = rank_of(deep, level, coffer)
        return {'hp': unreal_round((b[0] + b[1] * rank) * deep['vitality'][key]),
                'damage': tidy(foes[key]['bossDamage'] * (b[4] + b[5] * rank)), 'poise': tidy(b[2] + b[3] * rank)}

    def body(key, level, coffer):
        rank = rank_of(deep, level, coffer)
        return {'hp': unreal_round(foes[key]['hp'] * (f[0] + f[1] * rank)),
                'damage': tidy(foes[key]['damage'] * (f[2] + f[3] * rank))}

    floors = [{'floor': n, **{door: ordinary(n, c) for door, c in doors},
               'bosses': {g: {door: guardian(g, n, c) for door, c in doors} for g in GUARDIANS},
               'loot': {kind: {door: drop(loot, n, boss, c) for door, c in doors}
                        for kind, boss in (('room', False), ('boss', True))}} for n in FLOORS]

    name, choice = 'CryptThreats.cpp', 'CryptChoice.h'
    heal, heal_at = one(src, choice, 'Treasure?0.f:#*Maximum')
    flask, flask_at = one(src, 'DelveExpedition.cpp', 'V.Flasks+(Descend?#:0)')
    secure = src.find('DelveExpedition.cpp', r'if\(!Run->Secure\(V\.Pack\)\)')[1]
    satchel = src.find('CryptLoot.h', r'struct FCryptSatchel')[1]
    extra = fact('Flask after a guardian', f'+{flask:g}', flask_at, flask, 'Either way down. The count carries over.')
    entry_mana = src.find('DelveExpedition.cpp', r'H\.Mana=Mana;')[1]
    carried = fact('Mana', 'carries over', entry_mana, note='Stamina refills. Spell cooldowns reset.')
    found = [
        {'id': 'stairs', 'name': 'Stairs', 'kind': 'safe',
         'text': 'Bank everything and go home. Open after any cleared room.', 'facts': [
             fact('Satchel', 'banked', secure, note='Materials and new weapons reach the chest together.'),
             fact('Next trip', 'starts on floor 1', src.find('Delve.cpp', r'CryptLayout::Make\(Run->Seed\(\),1,0')[1])]},
        {'id': 'bell', 'name': 'Bell', 'kind': 'rest',
         'text': 'Rest, then fight the next room. The satchel stays at risk.', 'facts': [
             fact('Heals', f'{share(heal)} of maximum health', heal_at, heal), extra, carried]},
        {'id': 'coffer', 'name': 'Coffer', 'kind': 'risk',
         'text': 'A harder next room for more materials.', 'facts': [
             fact('Heals', 'nothing', heal_at, 0),
             fact('Foes', '+1 in ordinary rooms', deep['countAt'], 1, 'A guardian still fights alone.'),
             fact('Strength', f'+{deep["rank"][3]:g} rank', deep['rankAt'], deep['rank'][3],
                  f'Worth about two floors past floor {deep["rank"][2]:g}, one before it.'),
             fact('Iron, silver and amber', f'+{loot["bonus"]:g} each', loot['bonusAt'], loot['bonus']),
             dict(extra), dict(carried)]},
    ]

    warn = warnings(src)
    foe = 'DelveEnemies.cpp'
    wake = [
        rule(src, 'Phase two at', lambda n: f'{share(n)} health', foe, 'F.HP<=F.Stats.HP*#'),
        rule(src, 'Phase two damage', cut, foe, 'F.Stats.Damage*=#'),
        rule(src, 'Phase two armour', cut, foe, 'F.Stats.Armor*=#'),
        rule(src, 'Phase two movement', cut, foe, 'F.Stats.Move*=#'),
        rule(src, 'Phase two warnings', cut, foe, '(F.AwakenedAt>=0?#:1.f)*(F.Effects', 'Shorter to read.'),
    ]
    rest, rest_at = cap(src, foe, '(Boss?F.AwakenedAt>=0?#:#')
    hook, hook_at = cap(src, foe, 'F.Creature=="ferryman")E.Recovery=Lunge&&Awake?#:#')
    ram, ram_at = cap(src, foe, 'F.Creature=="sentinel")E.Recovery=Awake&&!Slam&&!Lunge?#:#')
    storm, storm_at = cap(src, foe, 'W.Reach=Storm?(Awake?#:#)')
    ring, ring_at = cap(src, foe, 'W.Inner=#;W.Reach=#')
    toll, toll_at = cap(src, foe, '(Storm?#:#),true,true')
    armour = {k: base[k]['armor'] for k in GUARDIANS} | {'sentinel': deep['iron']}

    def health(key):
        return fact('Health', f'({b[0]:g} + {b[1]:g} × rank)' + ('' if deep['vitality'][key] == 1 else
                    f' × {deep["vitality"][key]:g}'), deep['bossAt'][0] if key == 'keeper' else deep['vitalityAt'],
                    deep['vitality'][key])

    guardians = [
        {'id': 'keeper', 'name': base['keeper']['name'],
         'text': 'Always the first guardian. After half health her bell rings twice.', 'facts': [
             health('keeper'), fact('Armour', f'{armour["keeper"]:g}', base['keeper']['at'], armour['keeper']),
             fact('Storm warning', f'{warn["storm"]:g} s', warn['at'], warn['storm']),
             fact('Storm radius', f'{storm[1]:g} cm', storm_at, storm[1], f'{storm[0]:g} cm in phase two.'),
             fact('Storm damage', cut(toll[0]), toll_at, toll[0], 'Ignores armour and guard. Resistance counts.'),
             fact('Second toll', f'{ring[0]:g} to {ring[1]:g} cm', ring_at, ring[1],
                  f'{warn["echo"]:g} s of warning at {cut(toll[1])}. Phase two only. '
                  'Stand inside or outside the ring. A stagger after the first toll can cancel it.'),
             fact('Rest between attacks', f'{rest[1]:g} s', rest_at, rest[1], f'{rest[0]:g} s in phase two.'),
             rule(src, 'Silence on an unblocked heavy', '{:g} s', foe, 'H.Effects.Add("silence",#)')]},
        {'id': 'ferryman', 'name': base['ferryman']['name'],
         'text': 'Hooks the resident in, strikes, then backs out for the next hook.', 'facts': [
             health('ferryman'), fact('Armour', f'{armour["ferryman"]:g}', base['ferryman']['at'], armour['ferryman']),
             fact('Hook warning', f'{warn["lunge"]:g} s', warn['at'], warn['lunge']),
             rule(src, 'Pull on an unblocked heavy', '{:g} cm/s', foe, 'H.Impulse=-Dir*#'),
             fact('Rest after a hook', f'{hook[1]:g} s', hook_at, hook[1],
                  f'{hook[0]:g} s in phase two, so expect the follow-up.')]},
        {'id': 'sentinel', 'name': base['sentinel']['name'],
         'text': 'Braces behind a shield and rushes. Drops it for a double strike at half health.', 'facts': [
             health('sentinel'), fact('Armour', f'{armour["sentinel"]:g}', deep['ironAt'], armour['sentinel'],
                                      f'Ordinary Sentinels wear {base["sentinel"]["armor"]:g}.'),
             fact('Rush warning', f'{warn["rush"]:g} s', warn['at'], warn['rush']),
             rule(src, 'Rush reach', '{:g} cm', foe, 'if(Rush) { W.Reach=#'),
             fact('Rest between attacks', f'{ram[1]:g} s', ram_at, ram[1],
                  f'{ram[0]:g} s between the two phase two blows.')]},
    ]
    for entry in guardians:
        entry['facts'] += [dict(w) for w in wake]

    patrols = []
    for row in src.table(name, r'static const FPatrol Groups\[\]='):
        en, pt, order = row.args
        patrols.append({'name': en, 'pt': pt, 'at': row.at, 'order': order})

    archers = max(p['order'].count('archer') for p in patrols)

    base_rooms, rooms_at = one(src, 'CryptLayout.cpp', 'Room.Count=#+int32(Floor&1u)')
    plans, plans_at = one(src, 'CryptLayout.h', 'LayoutCount=#')
    themes, themes_at = one(src, 'CryptLayout.cpp', 'Room.Theme=int32((Start+Step*(Level%@))%#)')
    order_at = src.find('CryptLayout.cpp', r'static ECryptGuardian GuardianAt')[1]
    pick_at = src.find(name, r'return Groups\[')[1]
    weapon_at = src.find('CryptLoot.cpp', r'int32 BossWeapon')[1]
    seed_at = src.find('CryptLoot.h', r'uint32 LayoutSeed\(\)const')[1]
    sides = loot['silver'][1]
    unlockable = len(rack(src)) - 2
    varies = [
        {'label': 'Room seed', 'value': 'New every departure', 'at': seed_at,
         'note': 'The departure number fixes every room and roll. Combat never changes them.'},
        {'label': 'Floor length', 'value': f'{base_rooms} or {base_rooms + 1} rooms', 'at': rooms_at,
         'note': 'The last one holds the guardian.'},
        {'label': 'Pillar plans', 'value': f'{plans}', 'at': plans_at, 'note': 'No repeats within a floor.'},
        {'label': 'Gallery themes', 'value': f'{themes}', 'at': themes_at,
         'note': 'All of them in every four floors. Looks and patrol choice, no stat changes.'},
        {'label': 'Patrols', 'value': f'{len(patrols)}', 'at': pick_at,
         'note': 'Each has a fixed order. Deeper floors add its next body.'},
        {'label': 'Guardian order', 'value': f'{len(GUARDIANS)} guardians', 'at': order_at,
         'note': 'The Keeper opens. Every three floors include all of them, never twice in a row.'},
        {'label': 'Door offers', 'value': 'Bell or coffer', 'at': heal_at,
         'note': 'Each door leads to its own room with its own silver roll. The map shows both.'},
        {'label': 'Silver', 'value': f'+0 to +{sides - 1}', 'at': loot['silverAt'], 'note': 'The only random amount.'},
        {'label': 'Guardian weapon', 'value': f'{unlockable} to find', 'at': weapon_at,
         'note': 'Picked from the weapons still missing at departure. None once the rack is full.'},
        {'label': 'Weapon and rank', 'value': 'Chosen at home', 'at': src.find('Delve.cpp', r'Weapon=CryptLoot::Weapon\(Home\.Equipped\)')[1],
         'note': 'The weapon brings its gear, spells and talents. The training talent points do not apply.'},
        {'label': 'Daphne entrance', 'value': 'Bell or coffer first room', 'at': seed_at,
         'note': 'The palace winch picks the entry and a repeatable room seed. This is the only coffer start.'},
    ]
    clamp = deep['cap']
    facts = [
        fact('First room of the first floor', f'{deep["count"][0]} Sentinel', deep['countAt'], deep['count'][0],
             'A lesson before the first patrol. Skipped by the Daphne coffer entrance.'),
        fact('Rooms per floor', f'{base_rooms} or {base_rooms + 1}', rooms_at, base_rooms + .5, 'Even odds.'),
        fact('Rank', f'+1 per floor to floor {deep["rank"][0] + 1:g}, then +{deep["rank"][1]:g}', deep['rankAt'],
             deep['rank'][1]),
        fact('Strength stops growing at', f'floor {clamp}', deep['capAt'], clamp, 'Floors continue. Silver and iron are flat by then too.'),
        fact('Foe health', f'× ({f[0]:g} + {f[1]:g} × rank)', deep['foeAt'][1], f[1]),
        fact('Foe damage', f'× ({f[2]:g} + {f[3]:g} × rank)', deep['foeAt'][3], f[3]),
        fact('Foe poise', f'× ({f[4]:g} + {f[5]:g} × rank)', deep['foeAt'][5], f[5]),
        fact('Guardian damage', f'× ({b[4]:g} + {b[5]:g} × rank)', deep['bossAt'][5], b[5]),
        fact('Guardian poise', f'{b[2]:g} + {b[3]:g} × rank', deep['bossAt'][3], b[3]),
        fact('Foes join on floors', ', '.join(f'{s:g}' for s in deep['count'][2:]), deep['countAt'],
             note=f'From a pair up to {foes_in(deep, clamp, False)}, plus one behind the coffer. '
                  f'At most {archers} archer in each.'),
        fact('Death or leaving', 'loses the satchel', satchel,
             note='Everything unbanked, weapons included. The chest, ranks and equipped weapon stay.'),
        fact('Later rooms', 'start at once', src.find('DelveExpedition.cpp', r'V\.Phase=EDelvePhase::Fight;')[1],
             note='Only the first room waits for the player.'),
    ]
    return {'floors': floors,
            'foes': {key: [{'floor': n, **{door: body(key, n, c) for door, c in doors}} for n in FLOORS]
                     for key in FOES},
            'doors': found, 'patrols': patrols, 'guardians': guardians, 'varies': varies, 'facts': facts}


# Progression -------------------------------------------------------------------

def progression(src) -> dict:
    name = 'CryptLoot.cpp'
    goods = ('iron', 'silver', 'amber')
    top, top_at = one(src, 'CryptLoot.h', 'WeaponCount=@,MaxRank=#')
    owned, owned_at = cap(src, 'CryptLoot.h', 'Ranks[WeaponCount]={#,#}')
    if owned != [1, 1]:
        raise Moved(f'The starter weapons changed at {owned_at}.')
    (sword, longsword, step, fit), step_at = cap(src, name, 'Sword=#,Longsword=#,DamageStep=#,FittingStep=#')
    (axe, bow, ember, rime), group_at = cap(src, name, 'Axe=#,Bow=#,Ember=#,Rime=#')
    (melee, ranged), prefer_at = cap(src, name, 'Preferred=Floor==#?Melee:Floor==#?Ranged:Magic')
    fittings = src.table(name, r'constexpr FCryptLoot Fittings\[\]=')
    amber_at = src.find(name, r'if\(Rack\[Index\]\.Unlock\.Amber\)Price\.Amber=Rank;')[1]
    bell_at = src.find(name, r'\(Index==Ember\|\|Index==Rime\)&&Home\.Ranks\[Index\]==0')[1]
    guard_at = src.find(name, r'Home\.Equipped==Sword\?Scale\(100-FittingStep')[1]
    recover_at = src.find(name, r'Home\.Equipped==Longsword\?Scale\(100-FittingStep')[1]
    power_at = src.find(name, r'Scale\(100\+DamageStep\*Steps\(Home\)\)')[1]
    weapons = []
    for i, row in enumerate(rack(src)):
        starter = i in (sword, longsword)
        group = 'starter' if starter else 'melee' if i < bow else 'ranged' if i < ember else 'magic'
        bell = i in (ember, rime)
        steps = [{'rank': n + 2, 'iron': f.args[0], 'silver': f.args[1],
                  'amber': n + 1 if row['unlock']['amber'] else 0} for n, f in enumerate(fittings)]
        weapons.append({'id': row['id'], 'name': row['name'], 'pt': row['pt'], 'at': row['at'], 'starter': starter,
                        'group': group, 'unlock': {**row['unlock'], 'bell': bell}, 'steps': steps,
                        'total': {g: row['unlock'][g] + sum(s[g] for s in steps) for g in goods}})
    ranks = [{'rank': n, 'power': tidy(1 + step * (n - 1) / 100), 'guard': tidy(1 - fit * (n - 1) / 100),
              'recovery': tidy(1 - fit * (n - 1) / 100)} for n in range(1, top + 1)]

    loot = loot_rules(src)
    shortest, length_at = one(src, 'CryptLayout.cpp', 'Room.Count=#+int32(Floor&1u)')
    length = shortest + .5
    banked = {door: dict.fromkeys(goods, 0.) for door in ('bell', 'coffer')}
    gains = []
    for n in FLOORS:
        for door, coffer in (('bell', False), ('coffer', True)):
            room, last = drop(loot, n, False, coffer), drop(loot, n, True, coffer)
            for g in goods:
                banked[door][g] += (length - 1) * sum(room[g]) / 2 + sum(last[g]) / 2
                # No door precedes the very first room from St George.
                if coffer and n == 1:
                    banked[door][g] -= loot['bonus']
        gains.append({'floor': n, **{door: {g: tidy(v) for g, v in banked[door].items()} for door in banked}})
    total = {g: sum(w['total'][g] for w in weapons) for g in goods}
    return {
        'ranks': ranks,
        'rankFacts': [
            fact('Damage per rank', f'+{step:g}%', power_at, step, 'Every weapon. Spells and burn ticks included.'),
            fact('Sword, stamina per block', f'-{fit:g} points per rank', guard_at, fit),
            fact('Longsword, recovery after a missed heavy', f'-{fit:g} points per rank', recover_at, fit),
            fact('Highest rank', f'{top:g}', top_at, top),
            fact('Amber', 'one per current rank', amber_at, note='Only the two enchanted weapons ask for it.'),
        ],
        'weapons': weapons,
        'rackTotal': total,
        'yield': gains,
        'dropFacts': [
            fact('Iron', f'{loot["iron"][0]:g} per room', loot['ironAt'], loot['iron'][0],
                 f'+{loot["iron"][2]:g} from floor {loot["iron"][1]:g}.'),
            fact('Silver', f'{loot["silver"][0]:g} to {loot["silver"][0] + loot["silver"][1] - 1:g} per room',
                 loot['silverAt'], loot['silver'][0],
                 f'+1 per floor below the first, up to +{loot["silver"][3]:g}. +{loot["silver"][2]:g} from a guardian.'),
            fact('Amber', f'{loot["amber"]:g} per guardian', loot['amberAt'], loot['amber'], 'The coffer adds more.'),
            fact('Bell', f'{loot["bells"]:g} per guardian', loot['bellsAt'], loot['bells'],
                 'A trophy. One in the chest permits either enchanted unlock and is never spent.'),
            fact('Enchanted unlock', 'needs a bell', bell_at),
            fact('Coffer', f'+{loot["bonus"]:g} iron, silver and amber', loot['bonusAt'], loot['bonus']),
            fact('Guardian weapon', 'one still missing', prefer_at,
                 note=f'Floor {melee:g} favours melee, floor {ranged:g} bows, deeper floors the enchanted pair. '
                      'Falls back to anything missing.'),
            fact('Found weapons', 'arrive at rank 1', src.find(name, r'!Home\.Ranks\[I\]\)Home\.Ranks\[I\]=1;')[1],
                 note='They save the unlock cost. No duplicates.'),
            fact('Mean yield assumes', f'{length:g} rooms per floor', length_at, length,
                 'The middle silver roll. The coffer column takes the coffer at every door, which excludes the first room.'),
        ],
    }
