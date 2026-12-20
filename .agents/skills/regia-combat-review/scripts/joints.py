"""Optional pose evidence from rendered Regia Bell Vault takes. World units are cm."""
import html
import math


def triple(values, start):
    return tuple(values[start:start + 3])


def nearest(point, root, tip):
    """Shortest 3D distance from a point on the body to the visible weapon axis."""
    delta = [b - a for a, b in zip(root, tip)]
    length2 = sum(d * d for d in delta)
    along = sum((p - a) * d for p, a, d in zip(point, root, delta)) / max(length2, .0001)
    t = min(1, max(0, along))
    return math.dist(point, [a + d * t for a, d in zip(root, delta)])


def footwork(lines, states, anchor):
    """Actual toe travel across consecutive poses. Height is relative to the floor."""
    names = ["Opening", "Return", "Finish", "Heavy", "Evade"]
    actions = ["light", "light", "light", "heavy", "dodge"]
    rows = {}
    for line in lines:
        if not line.startswith("stride "):
            continue
        fields = line.split()
        if len(fields) != 21:
            raise ValueError("Incomplete stride record")
        frame, beat = map(int, fields[1:3])
        phase, travel, left, *points = map(float, fields[3:])
        if (frame in rows or not 0 <= frame < len(states) or not 0 <= beat < len(actions) or
                not 0 <= phase <= 1 or min(travel, left) < 0 or states[frame]["action"] != actions[beat] or
                not all(math.isfinite(x) for x in (travel, left, *points))):
            raise ValueError(f"Invalid or duplicate stride at frame {frame}")
        rows[frame] = dict(frame=frame, beat=names[beat], phase=phase, travel=travel, remaining=left,
                           root=triple(points, 0), ankle_l=triple(points, 3), ankle_r=triple(points, 6),
                           toe_l=triple(points, 9), toe_r=triple(points, 12))
    if anchor not in rows:
        return []
    def continuous(a, b):
        return (a in rows and b in rows and rows[a]["beat"] == rows[b]["beat"]
                and rows[a]["phase"] <= rows[b]["phase"])
    first = last = anchor
    while continuous(first - 1, first):
        first -= 1
    while continuous(last, last + 1):
        last += 1
    for frame in range(first + 1, last + 1):
        a, b = rows[frame - 1], rows[frame]
        for part in ("root", "toe_l", "toe_r"):
            b[part + "_xy"] = round(math.dist(a[part][:2], b[part][:2]), 2)
    return [rows[f] for f in range(first, last + 1)]


def hostile(lines, states, anchor):
    """Group incoming strokes by actor and action start. A cast or a parry may interrupt one."""
    poses = {}
    for line in lines:
        if not line.startswith("incoming "):
            continue
        words = line.split()
        if len(words) != 30:
            raise ValueError("Incomplete incoming strike")
        frame, actor = map(int, words[1:3])
        creature, action = (x.casefold() for x in words[3:5])
        values = list(map(float, words[5:]))
        elapsed, contact, duration, radius, body, reach, angle, *xyz = values
        if (not 0 <= frame < len(states) or actor <= 0 or (frame, actor) in poses or
                not all(math.isfinite(x) for x in values) or min(radius, body) <= 0 or
                reach < 0 or not 0 <= angle <= 180 or action not in ("light", "heavy") or
                not 0 <= elapsed <= duration or not 0 < contact <= duration):
            raise ValueError(f"Invalid or duplicate enemy pose at frame {frame}")
        feet, root, tip, target, chest, eyes = (triple(xyz, i) for i in range(0, 18, 3))
        clearance = nearest(target[:2], root[:2], tip[:2]) - radius
        poses[frame, actor] = dict(frame=frame, actor=actor, creature=creature, action=action,
            start=states[frame]["clock"] - elapsed, ms=round(1000 * (elapsed - contact), 1),
            feet=feet, root=root, tip=tip, target=target, radius=radius, body=body, reach=reach,
            angle=angle, distance=round(math.dist(target[:2], feet[:2]), 1),
            outside=round(max(0., clearance), 1),
            gap=round(min(nearest(p, root, tip) for p in (chest, eyes)), 1))
    incoming = []
    for (frame, actor), marked in sorted(poses.items()):
        if frame != anchor:
            continue
        path = [row for (_, source), row in sorted(poses.items()) if source == actor and
                row["creature"] == marked["creature"] and row["action"] == marked["action"] and
                abs(row["start"] - marked["start"]) <= .002]
        for row in path:
            row["travel"] = round(math.dist(row["feet"][:2], path[0]["feet"][:2]), 1)
        incoming.append(path)
    return incoming


def analyse(lines, states, anchor):
    # Do not infer a pose from an old take, NullRHI or an untracked attack.
    blade, marks = {}, {}
    for line in lines:
        if not line.startswith(("blade ", "status ")):
            continue
        parts = line.split()
        if (parts[0] == "blade" and len(parts) not in (23, 34)) or (parts[0] == "status" and len(parts) != 20):
            raise ValueError("Incomplete joint record")
        frame = int(parts[1])
        if not 0 <= frame < len(states):
            raise ValueError("Joint sample outside recording")
        if parts[0] == "status":
            actor = int(parts[2])
            vals = list(map(float, parts[3:]))
            if (len(vals) != 17 or actor <= 0 or (frame, actor) in marks or
                    not all(math.isfinite(x) for x in vals) or min(vals[:2]) < 0 or max(vals[:2]) <= 0):
                raise ValueError(f"Malformed or duplicate joint status at frame {frame}")
            marks[frame, actor] = vals
            continue
        phase = states[frame]
        weapon, action = [word.casefold() for word in parts[2:4]]
        elapsed, contact, duration = map(float, parts[4:7])
        actor = int(parts[7])
        xyz = list(map(float, parts[8:]))
        if (frame in blade or weapon != phase["weapon"] or action != phase["action"] or
                action not in ("light", "heavy") or actor < 0 or len(xyz) != (26 if actor else 15) or
                not all(math.isfinite(n) for n in [*xyz, elapsed, contact, duration]) or
                not 0 <= elapsed <= duration or not 0 < contact <= duration):
            raise ValueError(f"Invalid or duplicate posed blade at frame {frame}")
        feet, root, tip = (triple(xyz, i) for i in (0, 3, 6))
        row = dict(frame=frame, weapon=weapon, action=action, actor=actor, feet=feet, root=root, tip=tip,
                   left=triple(xyz, 9), right=triple(xyz, 12), start=phase["clock"] - elapsed,
                   ms=round((elapsed - contact) * 1000, 1), reach=round(math.dist(feet[:2], tip[:2]), 1))
        if actor:
            chest, head = triple(xyz, 20), triple(xyz, 23)
            if min(xyz[15:17]) <= 0:
                raise ValueError(f"Invalid target dimensions at frame {frame}")
            row.update(radius=xyz[15], height=xyz[16], target=triple(xyz, 17), chest=chest, head=head,
                       gap=round(min(nearest(p, root, tip) for p in (chest, head)), 1))
        blade[frame] = row

    selected = blade.get(anchor)
    swing = []
    if selected:
        swing = [row for row in blade.values() if row["weapon"] == selected["weapon"] and
                 row["action"] == selected["action"] and abs(row["start"] - selected["start"]) <= .002]
    spans = []
    for (frame, actor), sample in sorted(marks.items()):
        kind = "ice" if sample[0] else "burn"
        index = 0 if kind == "ice" else 1
        if marks.get((frame - 1, actor), [0., 0.])[index] > 0:
            continue
        end, drift = frame, 0.
        while marks.get((end + 1, actor), [0., 0.])[index] > 0:
            end += 1
            values = marks[end, actor]
            drift = max(drift, *(math.dist(triple(values, j), triple(sample, j)) for j in range(2, 17, 3)))
        if frame <= anchor + 12 and end >= anchor - 6:
            spans.append(dict(actor=actor, kind=kind, first=frame, last=end, drift=round(drift, 2)))
    result = dict(swing=swing, statuses=spans, stride=footwork(lines, states, anchor))
    if incoming := hostile(lines, states, anchor):
        result["incoming"] = incoming
    return result


def project(swing, mark):
    """Overhead weapon in room coordinates. Leave the victim and hero at contact."""
    focus = next(row for row in swing if row["frame"] == mark)
    pos = [row[key] for row in swing for key in ("feet", "root", "tip")]
    if "target" in focus:
        pos.append(focus["target"])
    tx = (min(p[1] for p in pos) + max(p[1] for p in pos)) / 2
    ty = (min(p[0] for p in pos) + max(p[0] for p in pos)) / 2
    scale = 158. / max(175., *(max(abs(p[0] - ty), abs(p[1] - tx)) + 60. for p in pos))

    def xy(p):
        return f"{202 + scale * (p[1] - tx):.2f},{183 - scale * (p[0] - ty):.2f}"

    def disk(p, r, color):
        x, y = xy(p).split(",")
        return (f'<circle cx="{x}" cy="{y}" r="{scale * r:.1f}" fill="{color}" fill-opacity=".22" '
                f'stroke="{color}" stroke-width="1.4"/>')

    yield '<svg width="400" viewBox="0 0 404 365" style="max-width:100%;height:auto" role="img" '
    yield 'aria-label="Overhead path of a single melee stroke, with the selected position in gold">'
    yield '<rect width="404" height="365" rx="9" fill="#0d1c20"/>'
    hostile_swing = "creature" in focus
    yield disk(focus["feet"], focus.get("body", 34), "#ed8969" if hostile_swing else "#a6dcdf")
    if "target" in focus:
        yield disk(focus["target"], focus["radius"], "#a6dcdf" if hostile_swing else "#ed8969")
    path = " ".join(xy(row["tip"]) for row in swing)
    yield f'<polyline points="{path}" fill="none" stroke="#74abae" stroke-width="1.8"/>'
    for row in swing:
        if row is focus:
            continue
        path = xy(row["root"]) + " " + xy(row["tip"])
        yield f'<polyline points="{path}" stroke="#8bc4c7" stroke-opacity=".24" fill="none"/>'
    path = xy(focus["root"]) + " " + xy(focus["tip"])
    yield f'<polyline points="{path}" stroke="#ffca77" stroke-width="4" stroke-linecap="round" fill="none"/>'
    for key in ("left", "right"):
        if key in focus:
            yield disk(focus[key], 5, "#fcf5de")
    yield disk(focus["tip"], 6, "#ffca77")
    yield (f'<path d="M18 334v6h{scale*100:.2f}v-6" fill="none" stroke="#d0dada"/>'
           '<text x="18" y="326" fill="#d0dada" font-size="13">1 m</text></svg>')


def panel(data, anchor):
    swing = data["swing"]
    if swing:
        yield '<h2>Weapon path</h2><aside>'
        yield from project(swing, anchor)
        marker = next(row for row in swing if row["frame"] == anchor)
        yield (f'<div style="flex:1;min-width:min(100%,290px)"><b>{html.escape(marker["weapon"])} · '
               f'{html.escape(marker["action"])} · Frame {anchor}</b>'
               '<p>Gold shows the shaft or blade. Dots mark the hands. The line tracks the tip '
               'through the stroke. Blue marks the resident and rust marks the primary target, when known.</p>'
               '<p>Compare the overhead sweep with the actual frames. Reach is horizontal from the resident’s feet. '
               'Gap measures the nearest head or chest socket to the weapon in 3D. A shield, limb, or secondary '
               'target can make contact before the weapon approaches either socket.</p>'
               '<p>Time is measured against scheduled contact on the combat clock. Slowdown can repeat a pose.</p>'
               '</div></aside>')
        yield ('<details><summary>Follow the stroke frame by frame</summary><div><table><thead><tr>'
               '<th>Frame</th><th>Time (ms)</th><th>Reach (cm)</th><th>Tip height (cm)</th>'
               '<th>Primary</th><th>Socket gap (cm)</th></tr></thead><tbody>')
        for row in swing:
            flag = ' class="hot"' if row["frame"] == anchor else ""
            yield (f'<tr{flag}><td>{row["frame"]}</td><td>{row["ms"]:+.1f}</td><td>{row["reach"]}</td>'
                   f'<td>{row["tip"][2]-row["feet"][2]:.1f}</td><td>{row["actor"] or "–"}</td>'
                   f'<td>{row.get("gap", "–")}</td></tr>')
        yield "</tbody></table></div></details>"
    for path in data.get("incoming", []):
        sample = next(row for row in path if row["frame"] == anchor)
        label = html.escape(sample["creature"].capitalize())
        yield f'<h2>Incoming · {label} {sample["actor"]}</h2><aside>'
        yield from project(path, anchor)
        yield (f'<div style="flex:1;min-width:min(100%,290px)"><b>Frame {anchor} · '
               f'{sample["ms"]:+.1f} ms from contact</b>'
               f'<p>The attacker moved {sample["travel"]} cm from its first recorded pose. '
               f'The feet are {sample["distance"]} cm apart. The weapon axis is '
               f'{sample["outside"]} cm outside the resident’s footprint in plan view.</p>'
               '<p>Gold follows the weapon or the line from eyes to canine. Rust marks the attacker. '
               'Blue marks the resident. A gap to the eyes or chest may reflect a low blow, shield '
               'or the edge of a sweep. Compare the damage event and the actual image.</p></div></aside>')
        yield ('<details><summary>Follow the incoming stroke in centimetres</summary><div><table><thead><tr>'
               '<th>Frame</th><th>Time (ms)</th><th>Travel</th><th>Feet apart</th><th>Sector</th>'
               '<th>Outside footprint</th><th>Socket gap</th></tr></thead><tbody>')
        for row in path:
            flag = ' class="hot"' if row["frame"] == anchor else ""
            yield (f'<tr{flag}><td>{row["frame"]}</td><td>{row["ms"]:+.1f}</td><td>{row["travel"]}</td>'
                   f'<td>{row["distance"]}</td><td>{row["reach"]}</td><td>{row["outside"]}</td>'
                   f'<td>{row["gap"]}</td></tr>')
        yield "</tbody></table></div></details>"
    stride = data["stride"]
    if stride:
        yield (f'<h2>Footwork · {stride[0]["beat"]}</h2><p>Travel measures the actual forward push, '
               'excluding a held walk. The other distances are horizontal changes in world space since '
               'the previous pose. A toe near the floor should move less than the body while it bears weight. '
               'Check the film for a pivot or a sidestep before attributing a jump to sliding.</p>')
        yield ('<details><summary>Inspect both feet (cm)</summary><div><table><thead><tr>'
               '<th>Frame</th><th>Travel</th><th>Body Δ</th><th>Left toe Δ</th><th>Right toe Δ</th>'
               '<th>Left height</th><th>Right height</th></tr></thead><tbody>')
        for row in stride:
            flag = ' class="hot"' if row["frame"] == anchor else ""
            yield (f'<tr{flag}><td>{row["frame"]}</td><td>{row["travel"]:.1f}</td>'
                   f'<td>{row.get("root_xy", "–")}</td><td>{row.get("toe_l_xy", "–")}</td>'
                   f'<td>{row.get("toe_r_xy", "–")}</td><td>{row["toe_l"][2]:.1f}</td>'
                   f'<td>{row["toe_r"][2]:.1f}</td></tr>')
        yield "</tbody></table></div></details>"
    if data["statuses"]:
        yield ('<h2>Elemental effects</h2><p>Motion is the largest change from the first pose across the feet, '
               'chest, head and two hands. Ice should hold those joints still. Embers follow the body.</p>'
               '<div><table><thead><tr><th>Foe</th><th>State</th><th>Frames</th><th>Motion (cm)</th>'
               '</tr></thead><tbody>')
        for row in data["statuses"]:
            yield (f'<tr><td>{row["actor"]}</td><td>{row["kind"]}</td><td>{row["first"]}–{row["last"]}</td>'
                   f'<td>{row["drift"]:.2f}</td></tr>')
        yield "</tbody></table></div>"
