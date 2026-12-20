"""Optional live warnings and guard contacts. Measurements use the posed weapons in cm."""
import html
import math
import re

import joints


def read(lines, states, events, actors, first, end):
    cues, sights, catches = {}, {}, {}
    # The attack may be replaced by a stagger before the contact frame
    # can produce its own incoming row. Join across that boundary by ID.
    tips = {}
    for line in lines:
        if line.startswith("incoming "):
            words = line.split()
            if len(words) != 30:
                raise ValueError("Incomplete incoming strike")
            tips[int(words[2]), int(words[1])] = tuple(map(float, words[18:21]))
    strikes = {event["serial"]: (f, event["actor"], event["kind"])
               for f, row in events.items() for event in row
               if event["kind"] in ("guard", "parry") and event["actor"] > 0 and event["target"] == 0}
    for line in lines:
        if not line.startswith(("parryCue ", "sight ", "guardPose ")):
            continue
        tag, index, *parts = line.split()
        f = int(index)
        if not 0 <= f < len(states):
            raise ValueError(f"{tag} outside recording")
        if tag == "parryCue":
            source, wait, window, available, raised = parts
            source, wait, window = int(source), float(wait), float(window)
            if (source <= 0 or f in cues or not 0 < wait <= .375 or not 0 <= window <= 1 or
                    available not in ("0", "1") or raised not in ("0", "1") or
                    (abs(wait - window) > .00011 and (wait < window) != (available == "1")) or
                    raised == "1" and available != "1"):
                raise ValueError(f"Invalid parry cue on frame {f}")
            status = "raised" if raised == "1" else "open" if available == "1" else "warning"
            cues[f] = dict(frame=f, actor=source, arrival_ms=round(1000*wait, 1),
                           window_ms=round(1000*window, 1), status=status)
        elif tag == "sight":
            lanes, contacts, shields, draw = parts
            lanes, contacts, shields = map(int, (lanes, contacts, shields))
            if (lanes not in (1, 5) or f in sights or not 0 <= float(draw) <= 1 or
                    not 0 <= contacts <= lanes*3 or not 0 <= shields <= lanes):
                raise ValueError(f"Invalid sight on frame {f}")
            sights[f] = dict(frame=f, lanes=lanes, contacts=contacts, shields=shields, draw=float(draw))
        else:
            serial, source, age, shield, *points = parts
            serial, source, age = int(serial), int(source), float(age)
            xyz = list(map(float, points))
            if (len(xyz) != 30 or not all(math.isfinite(x) for x in xyz) or
                    not 0 <= age <= .2401 or not re.fullmatch(r"\w{1,64}", shield) or
                    serial not in strikes or source != strikes[serial][1] or f < strikes[serial][0]):
                raise ValueError(f"Invalid guard contact on frame {f}")
            start, _, kind = strikes[serial]
            feet, chest, eyes, grip, tip, boss, hilt, blade, origin, pin = (
                joints.triple(xyz, i) for i in range(0, 30, 3))
            hand = shield.casefold() != "none"
            ranged = states[f]["weapon"] in ("bow", "longbow", "crossbow")
            enemy = actors.get(source)
            # An archer's bow may be metres away from the arrow being deflected.
            incoming = enemy is not None and enemy != "archer"
            distance = math.dist(pin, boss) if hand else None if ranged else joints.nearest(pin, grip, tip)
            touch = catches.setdefault(serial, dict(frame=start, serial=serial, actor=source, kind=kind,
                guard=shield if hand else "ranged" if ranged else "weapon", samples=[]))
            history = touch["samples"]
            if history and (history[-1]["frame"] >= f or history[-1]["age"] > age):
                raise ValueError(f"Unordered catch samples at {f}")
            previous = tips.get((source, f - 1)) if incoming else None
            tips[source, f] = blade
            history.append(dict(frame=f, age=age, pin=pin, eyes=eyes, grip=grip, tip=tip, boss=boss,
                tip_step=round(math.dist(previous, blade), 2) if previous else None,
                height=round(chest[2]-feet[2], 2), guard_gap=None if distance is None else round(distance, 2),
                incoming_gap=round(joints.nearest(pin, hilt, blade), 2) if incoming else None,
                origin_gap=round(joints.nearest(origin, hilt, blade), 2) if incoming else None,
                drift=round(math.dist(pin, history[0]["pin"]), 2) if history else 0))
    return dict(parry=[cues[f] for f in sorted(cues) if first <= f < end],
                aim=[sights[f] for f in sorted(sights) if first <= f < end],
                catches=[c for c in catches.values() if first <= c["frame"] < end])


def panel(data, fighter, style):
    if data["parry"]:
        yield """<h2>Guard timing</h2><p>Predicted time to impact on the current line.
Open means raising the guard on the next simulation step can parry.
Raised shows the time still available on a held guard.</p>
<div><table><thead><tr><th>Frame</th><th>Threat</th><th>Arrival</th><th>Window</th>
<th>Signal</th></tr></thead><tbody>"""
        for s in data["parry"]:
            f = s["frame"]
            yield (f'<tr{style(f)}><td>{f}</td><td>{fighter(s["actor"])}</td>'
                   f'<td>{s["arrival_ms"]:g} ms</td><td>{s["window_ms"]:g} ms</td><td>{s["status"]}</td></tr>')
        yield "</tbody></table></div>"
    if data["catches"]:
        yield """<h2>Guard contact</h2><p>All distances are in cm. Compare the contact frame against recovery.
Guard measures the flash to the shield boss or the held weapon axis.
Incoming measures the opposing weapon axis, where available. Origin measures that axis
from the simulation point on the resident. Drift tracks the flash in world space.
Tip travel measures the attacker's tooth or weapon tip since the previous frame.</p>"""
        for catch in data["catches"]:
            yield (f'<h3>{fighter(catch["actor"])} · {catch["kind"]} · {html.escape(catch["guard"])}</h3>'
                   '<div><table><thead><tr><th>Frame</th><th>Age</th><th>Chest height</th><th>Guard</th>'
                   '<th>Incoming</th><th>Origin</th><th>Drift</th><th>Tip travel</th></tr></thead><tbody>')
            for s in catch["samples"]:
                f = s["frame"]
                yield f'<tr{style(f)}><td>{f}</td><td>{s["age"]*1000:.0f} ms</td>'
                for name in ("height", "guard_gap", "incoming_gap", "origin_gap", "drift", "tip_step"):
                    yield "<td>–</td>" if s[name] is None else f"<td>{s[name]:.1f}</td>"
                yield "</tr>"
            yield "</tbody></table></div>"
    if data["aim"]:
        yield """<h2>Held sight</h2><p>These are projections through the room before release.
Check the later events for the actual hits. A target can move across several lines.</p>
<div><table><thead><tr><th>Frame</th><th>Draw</th><th>Lines</th><th>Predicted contacts</th>
<th>Shield lines</th></tr></thead><tbody>"""
        for s in data["aim"]:
            f = s["frame"]
            yield (f'<tr{style(f)}><td>{f}</td><td>{s["draw"]:.0%}</td><td>{s["lanes"]}</td>'
                   f'<td>{s["contacts"]}</td><td>{s["shields"]}</td></tr>')
        yield "</tbody></table></div>"
