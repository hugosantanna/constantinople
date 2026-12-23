"""Derived numbers for the balance page: build attributes, damage and hits to a kill.

Each function follows one place in the game code. The constants come from there.
Change the C++ first, then this arithmetic if the shape of the formula moved.
"""
from __future__ import annotations

from functools import lru_cache
from math import ceil, floor
import re
from types import SimpleNamespace

from source import Moved, Source, close

F = r'([.\d]+)f?'
LEVELS = ('easy', 'regular', 'expert')
FOES = ('hound', 'archer', 'sentinel', 'ferryman')
BOSSES = ('keeper', 'ferryman', 'sentinel')
RANKS, FLOORS = (1, 2, 3, 4), tuple(range(1, 11))


def tidy(x):
    """At most three decimals, and no trailing .0 on whole numbers."""
    if isinstance(x, float):
        x = round(x, 3)
        return int(x) if x.is_integer() else x
    return x


def whole(x: float) -> int:
    """FMath::RoundToFloat."""
    return floor(x + .5)


def key(field: str) -> str:
    """HPRegen becomes hpRegen, Stamina becomes stamina."""
    return 'hp' + field[2:] if field.startswith('HP') else field[0].lower() + field[1:]


# ---------------------------------------------------------------- equipment

@lru_cache(maxsize=8)
def items(src: Source) -> dict:
    """Everything a fighter can wear, from the calls in YardKit.cpp."""
    bow, two, one = src.find('YardKit.cpp', rf'W\.Block=Family=="bow"\?{F}:Hands==2\?{F}:{F};')[0]
    found = {}
    for row in src.calls('YardKit.cpp', 'Weapon'):
        name, family, kind, hands, damage, pierce, reach, rate, cost, weight = row.args[:10]
        found[name] = SimpleNamespace(
            id=name, slot='weapon', family=family, type=kind, hands=hands, damage=damage, pierce=pierce,
            reach=reach, speed=rate, cost=cost, weight=weight, armor=0, magic=0, element=None, mana=0,
            block=bow if family == 'bow' else two if hands == 2 else one)
    frost, other = src.find('Yard.h', rf'Magic<=0\.f\?0\.f:Id=="froststaff"\?{F}:{F};')[0]
    for var, name in re.findall(r'auto&\s*(\w+)=Weapon\("(\w+)"', src.text('YardKit.cpp')):
        weapon = found[name]
        weapon.magic, weapon.element = src.find(
            'YardKit.cpp', rf'{var}\.Magic={F}; {var}\.Element=("\w+");')[0]
        weapon.mana = frost if name == 'froststaff' else other
    for row in src.calls('YardKit.cpp', 'Armor'):
        name, slot, material, rating, weight = row.args[:5]
        found[name] = SimpleNamespace(
            id=name, slot=slot, family='armor', type=material, hands=1, armor=rating, weight=weight,
            block=row.args[8] if len(row.args) > 8 else 0)
    return found


@lru_cache(maxsize=8)
def rules(src: Source) -> SimpleNamespace:
    """The constants inside FYard::Attributes, with its conditional bonuses in order."""
    file = 'YardProfile.cpp'
    base = {}
    for field, text in re.findall(r'(\w+)=([.\d]+)', src.find('Yard.h', r'struct FYardStats \{([^}]*)\}')[0][0]):
        base[key(field)] = float(text)
    r = SimpleNamespace(base=base)
    r.load_cap = src.one(file, rf'LoadRatio=FMath::Clamp\(S\.Weight/S\.Capacity,0\.f,{F}\)')[0]
    r.fletch, r.iron = src.find(file, rf'S\.Damage=W\.Damage\*\(Bow\?\(Has\("fletch"\)\?{F}:1\.f\):'
                                      rf'\(Has\("iron"\)\?{F}:1\.f\)\);')[0]
    r.pierce_cap, r.wedge = src.find(file, rf'S\.Pierce=FMath::Min\({F},W\.Pierce\+\(Has\("wedge"\)\?{F}:0\.f\)\);')[0]
    r.bracers, r.speed_load = src.find(
        file, rf'S\.Speed=W\.Speed\*\(Bow&&Wears\("hands","bracers"\)\?{F}:1\.f\)\*\(1\.f-{F}\*LoadRatio\);')[0]
    r.cost_load = src.one(file, rf'S\.Cost=W\.Cost\*\(1\.f\+{F}\*LoadRatio\);')[0]
    r.wall, r.staff = src.find(file, rf'S\.GuardCost=\(Has\("wall"\)\?{F}:1\.f\)\*\(W\.Id=="staff"\?{F}:1\.f\);')[0]
    r.step, r.move_load = src.find(file, rf'S\.Move\*=\(Has\("step"\)\?{F}:1\.f\)\*\(1\.f-{F}\*LoadRatio\);')[0]
    r.poise, r.poise_armor = src.find(file, rf'S\.Poise={F}\+{F}\*S\.Armor;')[0]
    r.regen_load = src.one(file, rf'S\.StaminaRegen\*=\(1\.f-{F}\*LoadRatio\);')[0]

    text = src.text(file)
    start = text.index('{', text.index('FYardStats FYard::Attributes'))
    body = text[start:close(text, start)]
    r.bonuses = []
    for m in re.finditer(r'if\((?:Has\("(\w+)"\)|Wears\("(\w+)","(\w+)"\)|W\.Id=="(\w+)")\)\s*(\{[^}]*\}|[^;]*;)', body):
        talent, slot, worn, weapon, effect = m.groups()
        changes = re.findall(r'S\.(\w+)([+*])=([.\d]+)f?;', effect)
        if len(changes) != effect.count(';'):
            raise Moved(f'Unread bonus in FYard::Attributes: {m[0]}')
        when = ('talent', talent) if talent else (slot or 'weapon', worn or weapon)
        r.bonuses.append((when, [(key(f), op, float(n)) for f, op, n in changes]))
    # Seven conditions sit inside the formulas above. Any other must be a bonus.
    if len(re.findall(r'Has\("|Wears\("|W\.Id=="', body)) != 7 + len(r.bonuses):
        raise Moved('FYard::Attributes has a condition this port does not read.')
    return r


def exact(src: Source, gear: dict, talents) -> dict:
    """FYard::Attributes without display rounding."""
    r, shop, s = rules(src), items(src), dict(rules(src).base)
    worn = [shop[i] for i in gear.values() if i]
    w = shop[gear['weapon']]
    has, bow = set(talents), w.family == 'bow'
    s['armor'] += sum(i.armor for i in worn)
    s['weight'] += sum(i.weight for i in worn)
    s['block'] = max([s['block']] + [i.block for i in worn])
    load = min(max(s['weight'] / s['capacity'], 0), r.load_cap)
    s['damage'] = w.damage * ((r.fletch if 'fletch' in has else 1) if bow else (r.iron if 'iron' in has else 1))
    s['pierce'] = min(r.pierce_cap, w.pierce + (r.wedge if 'wedge' in has else 0))
    s['reach'] = w.reach
    s['speed'] = w.speed * (r.bracers if bow and gear.get('hands') == 'bracers' else 1) * (1 - r.speed_load * load)
    s['cost'] = w.cost * (1 + r.cost_load * load)
    s['guardCost'] = (r.wall if 'wall' in has else 1) * (r.staff if w.id == 'staff' else 1)
    s['move'] *= (r.step if 'step' in has else 1) * (1 - r.move_load * load)
    s['poise'] = r.poise + r.poise_armor * s['armor']
    s['staminaRegen'] *= 1 - r.regen_load * load
    for (slot, name), changes in r.bonuses:
        if (name in has) if slot == 'talent' else (gear.get(slot) == name):
            for field, op, n in changes:
                s[field] = s[field] + n if op == '+' else s[field] * n
    return s


def attributes(src: Source, gear: dict, talents) -> dict:
    """The stat sheet of a loadout, as the game computes it."""
    return {k: tidy(v) for k, v in exact(src, gear, talents).items()}


@lru_cache(maxsize=8)
def builds(src: Source) -> dict:
    """The six callings from YardTrees.cpp, with every slot present."""
    shop = items(src)
    slots = [row.args[0] for row in src.calls('YardKit.cpp', 'Slot')]
    out = {}
    for row in src.calls('YardTrees.cpp', 'Build'):
        name, clothes, spells, talents = row.args[0], *row.args[5:8]
        gear = dict.fromkeys(slots)
        gear.update({shop[i].slot: i for i in clothes})
        out[name] = {'gear': gear, 'spells': spells, 'talents': talents}
    return out


@lru_cache(maxsize=8)
def kits(src: Source) -> dict:
    """Bell Vault weapon to the calling it borrows, then the weapon swapped in."""
    out = {}
    for row in src.table('Delve.cpp', r'static const FKit Rack\[\]='):
        weapon, build = row.args
        gear = dict(builds(src)[build]['gear'], weapon=weapon)
        if items(src)[weapon].hands == 2:
            gear['shield'] = None
        out[weapon] = {'build': build, 'gear': gear, 'talents': builds(src)[build]['talents']}
    return out


# ---------------------------------------------------------------- creatures

@lru_cache(maxsize=8)
def creatures(src: Source) -> dict:
    """The hunt roster, with the resistances and health rules around it."""
    fields = ('life stamina mana armor resist poise damage speed reach rate pierce guard spacing').split()
    weak, strong = src.find('YardHunt.cpp', rf'Weakness==DamageType\?{F}:Q->Affinity==DamageType\?{F}:1\.f')[0]
    easy, bulwark, expert = src.find('YardHunt.h', (
        rf'Difficulty=="easy"\?{F}:Difficulty=="expert"\?\(Bulwark\?{F}:{F}\):1\.f'))[0]
    heavy = src.one('YardHunt.h', r'Bulwark=Id==("\w+")')[0]
    out = {}
    for row in src.table('YardHunt.cpp', r'static const FYardQuarry Roster\[\]='):
        c = SimpleNamespace(id=row.args[0], weapon=row.args[1], **dict(zip(fields, row.args[-13:])))
        weakness, affinity = row.args[3:5]
        c.scale = {weakness: weak, affinity: strong}
        c.health = {'easy': c.life * easy, 'regular': c.life,
                    'expert': c.life * (bulwark if c.id == heavy else expert)}
        out[c.id] = c
    return out


def hits(health: float, blow: float) -> int:
    return ceil(health / blow - 1e-9)


# ---------------------------------------------------------------- Bronze Yard

@lru_cache(maxsize=8)
def yard(src: Source) -> SimpleNamespace:
    """Constants from FYard::Act, Impact and the archer's draw."""
    battle, strike = 'YardBattle.cpp', 'YardStrike.cpp'
    c = SimpleNamespace()
    c.bolt_heavy, c.heavy = src.find(battle, rf'Heavy\?\(Bolt\?{F}:{F}\):1\.f\)')[0]
    c.bolt_time, c.bow_heavy_time, c.bow_time, c.heavy_time = src.find(
        battle, rf'Time=Bow\?\(Bolt\?{F}:Heavy\?{F}:{F}\):\(Heavy\?{F}:1\.f\)/A\.Stats\.Speed;')[0]
    c.bolt_reload, c.bolt_less, c.reload, c.less = src.find(
        battle, rf'Bolt\?FMath::Max\({F},Total-{F}\):FMath::Max\({F},Total-{F}\)')[0]
    c.draw, c.pull = src.find(battle, rf'Power={F}\+{F}\*A\.Draw;')[0]
    c.easy = src.one(strike, rf'Side&&Profile\.Difficulty=="easy"\)Power\*={F};')[0]
    c.armor, again = src.find(strike, rf'Mitigation={F}/\({F}\+Effective\);')[0]
    if c.armor != again:
        raise Moved('Training mitigation is no longer A / (A + armour).')
    c.snap, _, c.aimed = src.find('YardHunt.cpp', rf'F\.Draw<\(Gap<219\.f\?{F}:Gap<343\.f\?{F}:{F}\)')[0]
    c.chain = src.one(strike, rf'if\(A\.Chain==0\)Force\*={F};')[0]
    c.far = src.one(strike, rf'A\.Has\("needle"\)&&Heavy&&Flight>={F}')[0]
    c.needle = src.one(strike, rf'if\(FarEye\)Power\*={F};')[0]
    # At half health the Keeper only regains a storm. The Lion takes the other branch.
    src.find('YardHunt.cpp', r'F\.Cooldowns\.Remove\("storm"\); \} else \{ F\.Stats\.Armor\*=[.\d]+f;'
                             r'F\.Stats\.Move\*=[.\d]+f;F\.Stats\.Speed\*=[.\d]+f; \}')
    return c


def training(src: Source) -> dict:
    c, shop, foes = yard(src), items(src), creatures(src)
    deal, take = {}, {}
    for name, build in builds(src).items():
        s = exact(src, build['gear'], build['talents'])
        w = shop[build['gear']['weapon']]
        bow, bolt = w.family == 'bow', w.id == 'crossbow'
        cycle = 1 / s['speed']
        if bow:
            cycle = (c.bolt_time + max(c.bolt_reload, cycle - c.bolt_less) if bolt
                     else c.bow_time + max(c.reload, cycle - c.less))
        deal[name], take[name] = {}, {}
        for foe in foes.values():
            soft = c.armor / (c.armor + foe.armor * (1 - s['pierce']))
            blow = s['damage'] * soft * foe.scale.get(w.type, 1)
            if w.magic and not bow:
                blow += w.magic * (1 - foe.resist) * foe.scale.get(w.element, 1)
            big = blow * (c.bolt_heavy if bolt else c.heavy)
            hurt = foe.damage * c.armor / (c.armor + s['armor'] * (1 - foe.pierce))
            archer = shop[foe.weapon].family == 'bow'
            small, large = ((c.draw + c.pull * c.snap, c.draw + c.pull * c.aimed) if archer else (1, c.heavy))
            deal[name][foe.id], take[name][foe.id] = {}, {}
            for level in LEVELS:
                health = foe.health[level]
                deal[name][foe.id][level] = {
                    'light': tidy(blow), 'heavy': tidy(big), 'lightHits': hits(health, blow),
                    'heavyHits': hits(health, big), 'dps': tidy(blow / cycle)}
                ease = hurt * (c.easy if level == 'easy' else 1)
                take[name][foe.id][level] = {
                    'light': tidy(ease * small), 'heavy': tidy(ease * large),
                    'lightHits': hits(s['hp'], ease * small), 'heavyHits': hits(s['hp'], ease * large)}
    return {'builds': list(deal), 'creatures': list(foes), 'levels': list(LEVELS), 'deal': deal, 'take': take}


# ---------------------------------------------------------------- Bell Vault

@lru_cache(maxsize=8)
def vault(src: Source) -> SimpleNamespace:
    """Constants from FDelve::Contact, Hit, Hurt, Spawn and PopulateCrypt."""
    c = SimpleNamespace()
    player, strike, foes, spawn, crypt = ('DelvePlayer.cpp', 'DelveStrike.cpp', 'DelveEnemies.cpp',
                                          'Delve.cpp', 'CryptThreats.cpp')
    c.heavy, _, _, c.finish = src.find(
        player, rf'\(Heavy\?{F}:1\.f\)\*\(Counter\?H\.Has\("riposte"\)\?{F}:{F}:Finisher\?{F}:1\.f\)')[0]
    c.shot, c.volley, c.breach, c.pierce = src.find(
        strike, rf'A\.Power\*\(!Heavy\?{F}:Count\?{F}:Cross\?{F}:{F}\);')[0]
    c.fan = src.one(strike, r'Heavy&&Weapon=="bow"\?(\d+):0')[0] * 2 + 1
    c.breach_pierce = src.one(strike, rf'Pierce=Breach\?FMath::Max\(H\.Stats\.Pierce,{F}\)')[0]
    c.point = src.one(strike, rf'Distance<115\?[.\d]+f:Distance>=158\?{F}:1\.f')[0]
    c.armor, again = src.find(strike, rf'1\.f-F\.Stats\.Resist:{F}/\({F}\+Armour\);')[0]
    c.ward, same = src.find(foes, rf'Damage\*=Circle\?1\.f-S\.Resist:{F}/\({F}\+Armour\);')[0]
    if c.armor != again or c.ward != same:
        raise Moved('Vault mitigation is no longer A / (A + armour).')
    c.slam, c.lunge = src.find(foes, rf'Action\.Power\*\(Slam\?{F}:Lunge\?{F}:1\.f\)')[0]
    c.storm = src.one(foes, rf'Action\.Power\*\(Storm\?{F}:[.\d]+f\),true,true')[0]
    c.far = src.one(strike, rf'S\.Distance>{F}&&H\.Has\("needle"\)')[0]
    c.needle = src.one(strike, rf'S\.Power\*\(Long\?{F}:1\.f\)')[0]
    if not re.search(r'Bulwark&&F\.AwakenedAt>=0&&E\.Pattern%2==0\?"cut":!Dog&&\(E\.Pattern%2==1\|\|Shield\)\?"slam":"cut"',
                     re.sub(r'\s', '', src.text(foes))):
        raise Moved('Vault foes now pick their blows another way. Review the heavy blow in the vault table and its notes.')

    c.crossbow = src.find(player, rf'Tool=="crossbow"\?\(Heavy\?{F}:{F}\):')[0]
    c.heavy_base, c.light_base, c.fastest, c.slowest = src.find(
        player, rf'FMath::Clamp\(\(Heavy\?{F}:{F}\)/H\.Stats\.Speed,{F},{F}\)')[0]
    c.heavy_span, c.weight_span, c.span = src.find(
        player, rf'Span=Ranged\(Tool\)\?1\.f:Fast\?[.\d]+f:Heavy\?{F}:Weight\?{F}:{F};')[0]
    c.weighty = re.findall(r'"(\w+)"', src.find(player, r'bool\s+Weight=([^;]+);')[0][0])
    c.reload = src.one(player, rf'"reload",{F}/Tune\.Speed')[0] / src.one('DelveTuning.h', r'Speed=(\d+)')[0]

    # Spawn values, then the rank curve of a generated room.
    c.hp = dict(zip(('hound', 'archer', 'sentinel', 'ferryman'),
                    src.find(spawn, rf':Dog\?{F}:Bow\?{F}:Iron\?{F}:{F};\s*S\.Damage')[0]))
    boss, dog, bow, rest = src.find(spawn, rf'S\.Damage\*=Boss\?{F}:Dog\?{F}:Bow\?{F}:{F};')[0]
    c.boss_damage, c.damage = boss, {'hound': dog, 'archer': bow, 'sentinel': rest, 'ferryman': rest}
    c.linear, c.late, c.bend = src.find(
        crypt, rf'Rank=FMath::Min\(Depth-1,(\d+)\)\+{F}\*FMath::Max\(0,Depth-(\d+)\)')[0]
    c.deepest = src.one(crypt, r'Depth=FMath::Clamp\(Room\.Depth,1,(\d+)\)')[0]
    c.foe_hp = src.find(crypt, rf'S\.HP\*\({F}\+{F}\*Rank\)')[0]
    c.foe_damage = src.find(crypt, rf'S\.Damage\*={F}\+{F}\*Rank;\s*S\.Poise\*=')[0]
    c.boss_hp = src.find(crypt, rf'\({F}\+{F}\*Rank\)\*Vitality\)')[0]
    c.boss_scale = src.find(crypt, rf'S\.Damage\*={F}\+{F}\*Rank;\s*E\.Body\.HP=')[0]
    iron, hook, bell = src.find(crypt, rf'Vitality=Kind=="sentinel"\?{F}:Kind=="ferryman"\?{F}:{F};')[0]
    c.vitality = {'sentinel': iron, 'ferryman': hook, 'keeper': bell}
    c.boss_armor = {'sentinel': src.one(crypt, rf'if\(Iron\)S\.Armor={F};')[0]}
    c.rank = src.one('CryptLoot.cpp', r'DamageStep=(\d+)')[0]
    return c


def foe(src: Source, name: str, depth: int) -> SimpleNamespace:
    """A generated opponent on the bell route, before any half-health phase."""
    c, boss = vault(src), name.startswith('boss:')
    q = creatures(src)[name.removeprefix('boss:')]
    depth = min(depth, c.deepest)
    rank = min(depth - 1, c.linear) + c.late * max(0, depth - c.bend)
    if boss:
        health = whole((c.boss_hp[0] + c.boss_hp[1] * rank) * c.vitality[q.id])
        damage = q.damage * c.boss_damage * (c.boss_scale[0] + c.boss_scale[1] * rank)
    else:
        health = whole(c.hp[q.id] * (c.foe_hp[0] + c.foe_hp[1] * rank))
        damage = q.damage * c.damage[q.id] * (c.foe_damage[0] + c.foe_damage[1] * rank)
    return SimpleNamespace(id=q.id, hp=health, damage=damage, pierce=q.pierce, resist=q.resist, scale=q.scale,
                           armor=c.boss_armor.get(q.id, q.armor) if boss else q.armor)


def expedition(src: Source) -> dict:
    c, shop = vault(src), items(src)
    names = list(FOES) + ['boss:' + b for b in BOSSES]
    opponents = {(n, d): foe(src, n, d) for n in names for d in FLOORS}
    deal, take, pace = {}, {}, {}
    for weapon, kit in kits(src).items():
        s = exact(src, kit['gear'], kit['talents'])
        w = shop[weapon]
        bow, cross = w.family == 'bow', weapon == 'crossbow'
        light, heavy = s['damage'], s['damage'] * c.heavy
        pierce = [s['pierce'], s['pierce']]
        if bow:
            light *= c.shot
            heavy *= c.breach if cross else c.volley if weapon == 'bow' else c.pierce
            if cross:
                pierce[1] = max(pierce[1], c.breach_pierce)
        elif weapon == 'spear':
            light, heavy = light * c.point, heavy * c.point
        light, heavy = light + w.magic, heavy + w.magic
        kind = w.element or ('pierce' if bow else w.type)

        times = c.crossbow[::-1] if cross else [
            min(max(b / s['speed'], c.fastest), c.slowest) for b in (c.light_base, c.heavy_base)]
        if not bow:
            times = [times[0] * (c.weight_span if weapon in c.weighty else c.span), times[1] * c.heavy_span]
        times = [t + (c.reload if cross else 0) for t in times]
        pace[weapon] = {'lightTime': tidy(times[0]), 'heavyTime': tidy(times[1]),
                        'dps': tidy(light / times[0]), 'heavyDps': tidy(heavy / times[1])}

        def blow(raw, through, e):
            soft = 1 - e.resist if w.element else c.armor / (c.armor + e.armor * (1 - through))
            return max(1, whole(raw * soft * e.scale.get(kind, 1)))

        deal[weapon], take[weapon] = {}, {}
        for n in names:
            deal[weapon][n] = []
            for rank in RANKS:
                power = (100 + c.rank * (rank - 1)) / 100
                row = []
                for d in FLOORS:
                    e = opponents[n, d]
                    a, b = blow(light * power, pierce[0], e), blow(heavy * power, pierce[1], e)
                    row.append([a, b, hits(e.hp, a), hits(e.hp, b)])
                deal[weapon][n].append(row)
            row = []
            for d in FLOORS:
                e = opponents[n, d]
                soft = c.ward / (c.ward + s['armor'] * (1 - e.pierce))
                big = 1 if e.id == 'archer' else c.lunge if e.id == 'hound' else c.slam
                a, b = (max(1, whole(e.damage * soft * m)) for m in (1, big))
                row.append([a, b, hits(s['hp'], a), hits(s['hp'], b)])
            take[weapon][n] = row
    return {'weapons': list(deal), 'foes': names, 'ranks': list(RANKS), 'floors': list(FLOORS),
            'deal': deal, 'take': take, 'pace': pace}


def matchups(src: Source) -> dict:
    y, v = yard(src), vault(src)
    bows = [w for w in kits(src) if items(src)[w].family == 'bow']
    eyed = [w for w in bows if 'needle' in kits(src)[w]['talents']]
    who = 'Every vault bow has it' if eyed == bows else f'{len(eyed)} of {len(bows)} vault bows have it'
    return {
        'training': training(src),
        'vault': expedition(src),
        'assumes': [
            'Every blow is a clean hit on one target. No guard, ward, parry counter, dodge, status effect or healing.',
            f'Light combo finishers are left out. The third cut deals ×{y.chain:g} in training and ×{v.finish:g} in the vault.',
            'The ember blade and the staff of rime always pay for their enchantment. Without mana they hit for less.',
            'Burn ticks, frozen targets, flares and cut armour are left out.',
            f'Needle eye is left out. In training it adds {y.needle - 1:.0%} to charged shots past {y.far / 100:g} m. '
            f'{who}, worth ×{v.needle:g} past {v.far / 100:g} m.',
            f'Training bows use the quick shot. A full draw reaches ×{y.draw + y.pull:g} and takes longer.',
            'Training lists creatures only. Duels with Leon are not worked out.',
            f'Creature blows in training are the plain hit and the heavy hit, without spells and bashes. For the archer '
            f'they are at least a {y.snap:.0%} draw up close and a {y.aimed:.0%} draw at range.',
            f'A vault bow volley counts one arrow of {v.fan}. Up close several can hit the same body.',
            f'The vault spear is measured at full reach, worth ×{v.point:g}.',
            f'Vault foes use the bell route. The heavy blow is a slam (×{v.slam:g}), a pounce for the hound '
            f'(×{v.lunge:g}) and the same arrow for the archer.',
            'Ordinary vault Sentinels only slam, so read their heavy column. The guardian cuts in phase two alone.',
            f'The Keeper’s vault storm is left out. It deals ×{v.storm:g}, ignores armour and can beat her slam.',
            'Guardians are measured before half health. In the vault they then hit harder and lose armour. '
            'In training only the Lion loses armour, and it speeds up.',
            'Vault pace is damage before armour at rank 1, one arrow or target, with the crossbow reload included. '
            'Heavy blows also spend stamina.',
        ],
    }
