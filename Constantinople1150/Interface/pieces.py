"""Read the native Collection shot. Reject unfamiliar layouts before pairing frames with names."""

from decimal import Decimal
import json
from pathlib import Path
import re

SPAN = 24
_STRING = r'"(?:[^"\\]|\\.)*"'
_PAIR = rf'T\(({_STRING}),({_STRING})\)'
_NUMBER = r'-?(?:\d+\.?\d*|\.\d+)f?'
# The flat calls mix quoted keys/text (s) with numeric parameters (n).
_SIGNATURES = {"Slot": ("sssss",), "Weapon": ("sssnnnnnnnssss",),
               "Armor": ("sssnnnss", "sssnnnssn"), "Note": ("sss",)}


def _require(value, message):
    if not value:
        raise ValueError(message)


def _read(source, name):
    try:
        cpp = (source / name).read_text("utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"Cannot read {name}") from exc
    # Keep punctuation, whitespace and comment markers inside quoted text.
    cpp = re.sub(rf'({_STRING})|//[^\n]*|/\*.*?\*/|\s+', lambda m: m[1] or "", cpp, flags=re.S)
    return re.sub(rf'TEXT\(({_STRING})\)', r'\1', cpp)


def _strings(code):
    return [json.loads(q) for q in re.findall(_STRING, code)]


def _pairs(code, count, label):
    pairs = [(json.loads(a), json.loads(b)) for a, b in re.findall(_PAIR, code)]
    _require(len(pairs) == count and all(a.strip() and b.strip() for a, b in pairs),
             f"Check YardCollectionDraw.cpp {label} translations")
    return pairs


def _order(source):
    film = _read(source, "YardShowcase.cpp").partition("FYardShowcase::Record(")[2]
    for part in (f"constexprint32Span={SPAN};", "Index=F/Span;", "InItem=F%Span;",
                 "U=float(InItem%12)/12.f;", "Yaw=180.f*((InItem>=12?1.f:0.f)+U*U*(3.f-2.f*U));"):
        _require(part in film, f"Check YardShowcase.cpp Collection timing near {part}")
    cpp = _read(source, "YardCollection.cpp").partition("FYardCollection::Items()")[2]
    catalogue = re.search(r'Catalogue=\{([^{}]+)\};returnCatalogue;', cpp)
    _require(catalogue, "Missing YardCollection.cpp Items catalogue")
    raw = catalogue[1].rstrip(",")
    order = _strings(raw)
    _require(re.fullmatch(r'"[a-z][a-z0-9]*"(?:,"[a-z][a-z0-9]*")*', raw)
             and len(order) == len(set(order)) == 44, "Expected 44 unique YardCollection.cpp item IDs")
    return order


def _equipment(kit, draw):
    slots, items, tips, armour = {}, {}, {}, {}
    for kind, args in re.findall(rf'(?<!\w)(Slot|Weapon|Armor|Note)\(((?:{_STRING}|[^";])*)\);', kit):
        fields = re.findall(rf'{_STRING}|[^,"]+', args)
        sig = "".join("s" if v.startswith('"') else "n" if re.fullmatch(_NUMBER, v) else "?" for v in fields)
        _require(",".join(fields) == args and sig in _SIGNATURES[kind], f"Check YardKit.cpp {kind} arguments")
        key = json.loads(fields[0])
        target = slots if kind == "Slot" else tips if kind == "Note" else items
        _require(key not in target, f"Duplicate YardKit.cpp {kind} {key}")
        text = _strings(args)
        if kind == "Slot":
            slots[key] = text[1:3]
        elif kind == "Note":
            tips[key] = text[1:]
        elif kind == "Weapon":
            items[key] = ("weapon", text[3:5])
            tips[key] = text[5:]
        else:
            slot = text[1]
            items[key] = (slot, text[3:])
            if slot not in ("shield", "charm"):
                armour[key] = tuple(Decimal(x.removesuffix("f")) for x in fields[3:5])
    _require(len(items) == 37 and len(slots) == 8 and set(slots) == {s for s, _ in items.values()}
             and 'W.Slot="weapon";' in kit and "D.Slot=Part;" in kit, "Check YardKit.cpp inventory and slots")

    # The shield descriptions are conditional rather than Note calls.
    shields = [k for k, (s, _) in items.items() if s == "shield"]
    _require(shields == ["buckler", "roundshield", "kite"], "Check YardKit.cpp shields")
    for lang in ("EN", "PT"):
        branch = kit.partition(f'D.Detail{lang}=Id=="buckler"?')[2].partition(";")[0]
        lines = _strings(branch)
        _require(len(lines) == 4 and lines[1] == "kite", f"Check YardKit.cpp shield details {lang}")
        for key, line in zip(shields, (lines[0], lines[3], lines[2])):
            tips.setdefault(key, []).append(line)

    # Advice compares ordinary armour with the lightest or strongest option for that slot.
    _require({"robe", "bracers"} <= armour.keys() & tips.keys()
             and 'if(!Piece->PlainArmour())returnPiece->Description(PT);' in draw
             and "Other=Lightest==Piece?Strongest:Lightest;" in draw,
             "Review YardCollectionDraw.cpp armour comparisons and YardKit.cpp Note calls")
    heavy, light, prefix, unit = _pairs(draw.partition("constTCHAR*Relative=")[2].partition("voidMedallion")[0],
                                       4, "Advice")
    for key, (rating, weight) in armour.items():
        if key in tips:
            continue
        peers = [k for k in armour if items[k][0] == items[key][0]]
        other = min(peers, key=lambda k: armour[k][1])
        if other == key:
            other = max(peers, key=lambda k: armour[k][0])
        delta, diff = rating - armour[other][0], weight - armour[other][1]
        kg = f"{abs(diff):.2f}"
        tips[key] = [f"{prefix[i]}{items[other][1][i]} · {delta:+.0f}{unit[i]} · "
                     f"{mass} kg {(heavy if diff > 0 else light)[i]}" for i, mass in enumerate((kg, kg.replace(".", ",")))]
    _require(set(items) == set(tips), "Check YardKit.cpp Note calls for missing or unknown items")
    return slots, items, tips


def _extras(draw, slots, items, tips):
    titles, _, rest = draw.partition("FStringSlot()const")
    labels, _, advice = rest.partition("FStringAdvice()const")
    _require('boolFlask()const{returnId=="red"||Id=="green"||Id=="blue";}' in draw
             and 'boolBolt()const{returnId=="bolt"||Id=="boltcase";}' in draw
             and 'if(Id=="arrow"||Id=="bolt")returnT(' in labels, "Check YardCollectionDraw.cpp extras")
    slots.update(zip(("supplies", "ammunition", "belt"), _pairs(labels.partition('if(Piece->Slot')[0], 3, "Slot")))
    plain = r'if\(Id=="([a-z]+)"\)return' + _PAIR
    found = re.findall(plain, titles.partition("FStringTitle()const")[2])
    _require([k for k, _, _ in found] == ["red", "blue", "green", "arrow", "bolt"],
             "Check YardCollectionDraw.cpp Title IDs")
    _require([k for k, _, _ in re.findall(plain, advice)] == ["arrow", "bolt"],
             "Check YardCollectionDraw.cpp ammunition advice")
    drink, arrow, bolt, boltcase, bowcase = _pairs(advice.partition("if(!Piece->PlainArmour()")[0], 5, "Advice")
    tips.update(arrow=arrow, bolt=bolt, boltcase=boltcase, bowcase=bowcase)
    for key, en, pt in found:
        if key not in tips:
            tips[key] = drink
        items[key] = ("ammunition" if key in ("arrow", "bolt") else "supplies", (json.loads(en), json.loads(pt)))
    bolts, quiver = _pairs(titles.partition("returnBolt()?")[2], 2, "Title")
    items.update(bowcase=("belt", quiver), boltcase=("belt", bolts))


def load(source: Path) -> list[dict]:
    """Read District/Source/Regia. Frame is the zero-based first frame of each 24-frame turn."""
    order = _order(source)
    _require('boolPlainArmour()const{returnFamily=="armor"&&DetailEN.IsEmpty()&&DetailPT.IsEmpty();}'
             in _read(source, "Yard.h"), "Check the armour effect predicate in Yard.h")
    draw = _read(source, "YardCollectionDraw.cpp")
    slots, items, tips = _equipment(_read(source, "YardKit.cpp"), draw)
    _extras(draw, slots, items, tips)
    _require(order == list(items), "YardCollection.cpp order differs from YardKit.cpp or the HUD extras")
    rows = []
    for i, key in enumerate(order):
        slot, name = items[key]
        label, advice = slots[slot], tips[key]
        _require(all(len(pair) == 2 and all(s.strip() for s in pair) for pair in (name, label, advice)),
                 f"Missing English or Portuguese text for {key}")
        rows.append(dict(id=key, title=name[0], pt=name[1], slot=slot, slot_title=label[0], slot_pt=label[1],
                         description=advice[0], description_pt=advice[1], frame=i * SPAN))
    return rows
