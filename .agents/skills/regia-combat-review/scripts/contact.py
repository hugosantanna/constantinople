"""Read a local Bell Vault take. Isolate a contact without replaying Unreal."""
import argparse
import base64
from collections import defaultdict
from hashlib import sha256
import html
import io
import json
import math
from pathlib import Path
import re
import struct
import wave

import defence
import joints


FPS, RATE = 30, 32000
SCENES = ("TestVault", "Vault", "VaultSolo", "VaultPack")
DAMAGE = {"hit", "crit", "guard"}
RECEIPT = "Saved/DistrictReview/Yard/{}/{}/result.txt"


def require(ok, problem):
    if not ok:
        raise ValueError(problem)


def local(root, relative):
    path = (root / relative).resolve()
    require(path.is_relative_to(root), "Evidence must stay in the selected run")
    return path


def close_view(request, shot, lines):
    """Check the launch position before any pilot input or angle override."""
    close = request.get("vault_close_view", False)
    require(type(close) is bool and (not close or shot in ("Vault", "VaultSolo", "VaultPack")),
            "Invalid close view request")
    found = [line for line in lines if line.startswith("vaultStartCamera")]
    require(found == (["vaultStartCamera yaw=22.0 zoom=0.975"] if close else []),
            "Starting camera disagrees with receipt")
    return close


def receipt(path):
    root = path.resolve().parent
    run = json.loads(path.read_text(encoding="utf-8-sig"))
    group, shot = run["group"], run["shot"]
    require(run["schema"] == 1 and run["status"] == "passed" and run["exit_code"] == 0,
            "Expected a passed Yard run. Inspect incomplete or failed runs in Regia.log first.")
    require(re.fullmatch(r"[A-Za-z0-9_-]+", group) and shot in SCENES, "Unknown take")
    evidence = run["evidence"]
    report = RECEIPT.format(group, shot)
    require(evidence["result"].replace("\\", "/") == report, "Unexpected report path")
    report = local(root, report)
    data = report.read_bytes()
    require(sha256(data).hexdigest() == evidence["result_sha256"], "Changed result.txt")
    request = run["request"]
    require(request["fps"] == FPS and 1 <= request["frames"] <= 3600, "Unexpected frame count or rate")
    build = run["build"]
    if run["target"] == "editor":
        binary = build["editor_module_sha256"]
        revision = run["checkout"]["head"]
        origin = "Editor checkout at capture. Compiled revision unverified."
    else:
        require(run["target"] in {"packaged", "launcher"} and build["stamp"] == "verified",
                "Missing verified package stamp")
        binary, revision = build["shipping_sha256"], build["git_commit"]
        origin = "Windows package verified by Yard at capture."
    require(re.fullmatch("[0-9a-f]{64}", binary) and re.fullmatch("[0-9a-f]{40}", revision),
            "Missing source or binary identity")
    identity = dict(group=group, shot=shot, target=run["target"], renderer=run["renderer"],
                    revision=revision, binary=binary, origin=origin, language=run["language"],
                    size=[request["width"], request["height"]], result=sha256(data).hexdigest())
    lines = data.decode("utf-8-sig").splitlines()
    identity["close_view"] = close_view(request, shot, lines)
    return run, identity, report.parent, lines


def timeline(lines, count):
    states, events = [], defaultdict(list)
    require("complete=1" in lines and "PASS vault encounter" in lines, "Incomplete encounter")
    last = -1
    for line in lines:
        if line.startswith("event "):
            _, frame, serial, kind, element, actor, target, amount = line.split()
            require(int(frame) == len(states) and int(serial) > last, "Events out of order")
            last = int(serial)
            require(math.isfinite(float(amount)), "Invalid event amount")
            # FName may keep the casing of an earlier engine use in Shipping.
            events[int(frame)].append(dict(serial=last, kind=kind.casefold(), type=element.casefold(),
                                           actor=int(actor), target=int(target), amount=float(amount)))
        elif line.startswith("vault "):
            _, frame, phase, clock, weapon, action, hp, stamina, mana, damage, alive, combo, iron, x, y, pitch = line.split()
            i = int(frame)
            require(i == len(states), "Missing or repeated simulation frame")
            contacts = [e for e in events[i] if e["kind"] in DAMAGE]
            outgoing = sum(e["amount"] for e in contacts if e["actor"] == 0 and e["target"] > 0)
            before = states[-1]["damage"] if states else 0
            require(abs(float(damage) - before - outgoing) < .16,
                    f"Frame {i} damage disagrees with impacts. Inspect the native trace.")
            states.append(dict(frame=i, phase=int(phase), clock=float(clock),
                               weapon=weapon.casefold(), action=action.casefold(),
                               hp=float(hp), stamina=float(stamina), mana=float(mana), damage=float(damage),
                               hits=outgoing, alive=int(alive), combo=int(combo), pitch=float(pitch)))
    require(len(states) == count and len(events) == count, "Incomplete timeline")
    return states, events


def participants(lines, states):
    # Enemies keep their ids until the end of a trial, including shots
    # or falls that can reach the mix after the owner leaves the fight.
    result = {}
    for line in lines:
        if not line.startswith("participant "):
            continue
        _, frame, actor, name = line.split()
        frame, actor = int(frame), int(actor)
        require(0 <= frame < len(states) and states[frame]["phase"] == 1 and actor > 0
                and actor not in result and re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,63}", name),
                "Invalid participant in combat recording")
        result[actor] = name.casefold()
    return result


def orders(lines, states, requested, mix):
    """Show the decisions delivered to Play, including changes to held buttons."""
    stamps = [line for line in lines if line.startswith("vaultDelay=")]
    require(type(requested) is int and requested in (0, 4, 8) and
            (not requested and not stamps or stamps == [f"vaultDelay={requested}"]),
            "Input delay disagrees with receipt")
    last, rows = -1, []
    for line in lines:
        if not line.startswith("order "):
            continue
        match = re.fullmatch(r"order (\d+) ([A-Za-z][A-Za-z0-9_]{0,63}) ([01]) ([01]) ([01])", line)
        require(match, "Invalid controller decision")
        f, press, guard, repeat, go = match.groups()
        f = int(f)
        require(last < f < len(states) and f >= requested, "Decision outside controller timeline")
        last = f
        if mix["first"] <= f < mix["end"]:
            rows.append(dict(frame=f, decided=f-requested, press=press.casefold(),
                             guard=guard == "1", repeat=repeat == "1", use=go == "1",
                             action=states[f]["action"]))
    require(not requested or last >= 0, "Missing delayed decisions")
    return rows


def matches(row, focus):
    hits = [e for e in row if e["kind"] in DAMAGE]
    outgoing = [e for e in hits if e["actor"] == 0 and e["target"] > 0]
    if focus == "multi":
        return len({e["target"] for e in outgoing}) >= 2
    if focus == "outgoing":
        return bool(outgoing)
    if focus == "incoming":
        return any(e["actor"] > 0 and e["target"] == 0 for e in hits)
    if focus == "recovery":
        return any(e["actor"] == 0 and e["kind"] == "dodge" and e["type"] == "recover" for e in row)
    if focus == "defeat":
        return any(e["actor"] > 0 and e["target"] == 0 and e["kind"] == "kill" for e in row)
    return any(e["kind"] == focus for e in row)


def wounds(lines, states, events, names, requested=False):
    """Reconcile the defeat panel with the damage events, excluding duplicate kill amounts."""
    rows = [line.split() for line in lines if line.startswith("wound ")]
    if not rows and not requested:
        return []
    reasons = ("open", "storm", "echo", "flank", "drained", "chip", "windup", "flask", "stagger", "escape")
    incoming = [(f, e) for f, contacts in events.items() for e in contacts if
                e["target"] == 0 and e["actor"] > 0 and e["kind"] in DAMAGE and e["amount"] > 0][-3:]
    require(len(rows) == len(incoming) and rows and (not requested or len(rows) == 3),
            "Missing or extra wounds in defeat report")
    result = []
    for entry, (f, hit) in zip(rows, incoming):
        _, stamp, creature, action, lost, index = entry
        reason = int(index)
        require(0 <= reason < len(reasons) and (reasons[reason] == "chip") == (hit["kind"] == "guard"),
                "Guard result disagrees with last blows")
        require(names.get(hit["actor"]) == creature.casefold() and
                action.casefold() in {"cut", "lunge", "slam", "storm", "echo", "arrow"},
                "Unknown blow or incorrect attacker")
        require(abs(hit["amount"] - float(lost)) <= .056 and
                -.0011 <= states[f]["clock"] - float(stamp) <= 1/FPS + .0011,
                "Time or health lost disagrees with impact")
        result.append(dict(frame=f, attacker=creature.casefold(), stroke=action.casefold(),
                           loss=float(lost), opening=reasons[reason]))
    frame, last = incoming[-1]
    require(states[frame]["hp"] == 0 and states[-1]["phase"] == 4 and
            any(e["kind"] == "kill" and e["target"] == 0 and e["actor"] == last["actor"]
                and e["serial"] > last["serial"] and e["amount"] == last["amount"] for e in events[frame]),
            "The last wound was not the lethal hit")
    return result


def sound(folder, frame, count):
    """Extract the original stereo mix. Measure energy without attributing it to a voice."""
    first, end = max(0, frame - 12), min(count, frame + 24)
    result = io.BytesIO()
    with wave.open(str(local(folder, "Yard.wav")), "rb") as src:
        require((src.getframerate(), src.getnchannels(), src.getsampwidth()) == (RATE, 2, 2)
                and abs(src.getnframes() - count * RATE / FPS) <= 1, "Unexpected Yard.wav format or duration")
        start = round(first * RATE / FPS)
        length = round(end * RATE / FPS) - start
        src.setpos(start)
        samples = src.readframes(length)
        require(len(samples) == length * 4, "Truncated mix")
    levels = []
    for i in range(first, end):
        lo, hi = [round(f * RATE / FPS) - start for f in (i, i + 1)]
        peak = max(abs(v) for v, in struct.iter_unpack("<h", samples[lo*4:hi*4]))
        levels.append(round(peak / 32768, 5))
    with wave.open(result, "wb") as dst:
        dst.setparams((2, 2, RATE, length, "NONE", "not compressed"))
        dst.writeframes(samples)
    return dict(first=first, end=end, peak=levels, sha256=sha256(result.getvalue()).hexdigest()), result.getvalue()


def voices(folder, mix, count):
    """Starts admitted to the recorded mix. A wind-up may be cut short later."""
    track = local(folder, "Yard.tsv")
    if not track.exists():
        return None
    data = track.read_bytes()
    lines = data.decode("utf-8-sig").splitlines()
    require(lines and lines[0] == "frame\tkind\tactor\tweapon\tspell\tframes", "Unexpected Yard.tsv header")
    starts = []
    prior = -1
    for line in lines[1:]:
        fields = line.split("\t")
        require(len(fields) == 6, "Malformed Yard.tsv row")
        at, kind, actor, weapon, spell, length = fields
        at, actor, length = int(at), int(actor), int(length)
        require(prior <= at < count and at >= 0, "Audio starts outside the take or out of order")
        require(actor >= 0 and length > 0 and kind and weapon and spell, "Invalid audio cue")
        prior = at
        if mix["first"] <= at < mix["end"]:
            starts.append(dict(frame=at, actor=actor, kind=kind.casefold(), weapon=weapon.casefold(),
                               spell=spell.casefold(), samples=length))
    return dict(starts=starts, sha256=sha256(data).hexdigest())


def image_at(run, folder, frame):
    request = run["request"]
    requested = request.get("samples")
    if run["renderer"] != "offscreen":
        return None
    if requested:
        if str(frame) not in requested.split("_"):
            return None
    elif frame % request["step"]:
        return None
    data = local(folder, f"{run['shot']}_{frame:05d}.png").read_bytes()
    require(data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR" and
            struct.unpack(">II", data[16:24]) == (request["width"], request["height"]),
            f"Wrong image at frame {frame}")
    if requested:
        expected = run["evidence"]["image_sha256"][str(frame)]
        require(sha256(data).hexdigest() == expected, f"Changed image at frame {frame}")
    return data


def inspect(runfile, focus="multi", occurrence=1, frame=None):
    run, identity, folder, lines = receipt(runfile)
    focus = focus.casefold()
    count = run["request"]["frames"]
    states, events = timeline(lines, count)
    if frame is None:
        found = [f for f in events if matches(events[f], focus)]
        require(1 <= occurrence <= len(found), f"Only {len(found)} frames match {focus!r}")
        frame = found[occurrence - 1]
    else:
        require(occurrence == 1, "Use an occurrence with an event, or select an exact frame")
        focus, found = "frame", [frame]
    require(0 <= frame < count, "Frame outside this recording")
    selected = sorted({max(0, min(count - 1, frame + delta)) for delta in (-6, -2, 0, 2, 6, 12)})
    rows, images = [], {}
    for f in selected:
        data = image_at(run, folder, f)
        if data:
            images[f] = data
        rows.append(dict(**states[f], image=sha256(data).hexdigest() if data else None))
    mix, audio = sound(folder, frame, count)
    delay = run["request"].get("vault_delay", 0)
    evidence = dict(identity=identity, frame=frame, matches=found, focus=focus, frames=rows,
                    samples="_".join(map(str, selected)), missing=[f for f in selected if f not in images],
                    delay=delay, orders=orders(lines, states, delay, mix),
                    audio=mix, context=[dict(frame=f, **e) for f in range(mix["first"], mix["end"]) for e in events[f]],
                    voices=voices(folder, mix, count), verified_samples=bool(run["request"].get("samples")),
                    joints=joints.analyse(lines, states, frame), participants=participants(lines, states))
    evidence["feedback"] = defence.read(lines, states, events, evidence["participants"], mix["first"], mix["end"])
    evidence["wounds"] = wounds(lines, states, events, evidence["participants"], run["request"].get("vault_fall"))
    return evidence, images, audio


STYLE = """
:root{color-scheme:dark;--paper:#f1ecdc;--gold:#f1c780;--ink:#102023;--hair:#334449}
*{box-sizing:border-box}body{font:16px/1.45 system-ui,sans-serif;font-variant-numeric:tabular-nums;
background:#081215;color:var(--paper);margin:auto;padding:clamp(12px,2vw,32px);max-width:1630px}
h1,h2{font:400 clamp(1.8rem,3vw,2.9rem) Georgia,serif;margin:.15em 0}h2{font-size:1.55rem}
small,b,.hot,strong,a{color:var(--gold)}small{letter-spacing:.15em;text-transform:uppercase}
p{color:#b5c7c6;margin:.4rem 0}section{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:1.15em 0}
article{background:var(--ink);border:1px solid var(--hair)}.hot{border-color:var(--gold);background:#2b2b22}
img,.missing{display:block;width:100%;height:auto}.missing{display:grid;place-items:center;aspect-ratio:16/9;color:#e2bb82;background:#11282c}
label{display:block;cursor:zoom-in}input{position:absolute;width:1px;height:1px;opacity:0}
input:focus-visible+img{outline:3px solid var(--gold)}input:checked+img{position:fixed;inset:0;z-index:2;
width:100%;height:100%;object-fit:contain;background:#050b0df5;cursor:zoom-out}
header,footer{padding:.5em .75em}header{display:flex;justify-content:space-between}footer{font-size:.91em}
footer span{display:block;color:#bccbca}summary{cursor:pointer;padding:.6em 0}
aside{display:flex;gap:22px;align-items:center;flex-wrap:wrap;padding-bottom:.7em}
audio{width:min(400px,100%)}.meter{display:flex;align-items:end;gap:2px;height:50px;flex:1;min-width:214px}
i{flex:1;min-height:1px;background:#6bbcb6}i.at{background:var(--gold);outline:1px solid var(--gold)}
table{width:100%;text-align:left;border-collapse:collapse}td,th{border-block:1px solid var(--hair);padding:6px 9px}
details{margin-top:1em;overflow-wrap:anywhere}code{color:var(--gold)}div{overflow:auto}
@media(max-width:950px){section{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:610px){section{display:block}article{margin:.75em 0}body{font-size:14px}}
"""


def page(result, images, audio):
    esc = html.escape
    origin, anchor, mix = result["identity"], result["frame"], result["audio"]

    def uri(data, mime):
        return f"data:{mime};base64," + base64.b64encode(data).decode("ascii")

    def style(f):
        return ' class="hot"' if f == anchor else ""

    def fighter(i):
        creature = result["participants"].get(i, "foe")
        return "Resident" if i == 0 else f"{esc(creature.capitalize())} {i}"

    center = next(row for row in result["frames"] if row["frame"] == anchor)
    note = ("Image hashes matched the capture receipt." if result["verified_samples"] and images
            else "Image hashes recorded at review." if images else "No rendered evidence.")
    title = f'{origin["shot"]} · {center["weapon"]} · Frame {anchor}'
    yield f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; media-src data:">
<title>{esc(title)}</title><style>{STYLE}</style>
<small>Regia &nbsp; / &nbsp; The Bell Vault &nbsp; / &nbsp; Combat review</small>
<h1>{esc(title)}</h1><p>{esc(origin["group"])} · {esc(origin["language"])} ·
{origin["size"][0]} × {origin["size"][1]} · 30 fps · {esc(origin["revision"][:12])} · {esc(origin["origin"])}</p>
<p>Compare the pose, trail, target reaction and floating damage. Open a frame to inspect it at full size.</p>
<section>"""
    for row in result["frames"]:
        f = row["frame"]
        offset = "Selected" if f == anchor else f"{(f-anchor)*1000/FPS:+.0f} ms"
        yield f'<article{style(f)}><header><b>{f} &nbsp; {offset}</b>{esc(row["action"])}</header>'
        if f in images:
            source = uri(images[f], "image/png")
            yield (f'<label><input type="checkbox" aria-label="Toggle full view of frame {f}">'
                   f'<img src="{source}" alt="Unreal capture at frame {f}"></label>')
        else:
            yield '<div class="missing">Frame not captured</div>'
        yield (f'<footer>{row["hits"]:g} dealt this frame · {row["damage"]:g} total · {row["combo"]} combo'
               f'<span>Health {row["hp"]:g} &nbsp; Stamina {row["stamina"]:g} &nbsp; Mana {row["mana"]:g}</span></footer></article>')
    yield "</section>"
    if result["missing"]:
        yield f'<p>Capture the missing evidence with <code>-Samples {result["samples"]}</code> in a new group.</p>'
    if result.get("wounds"):
        yield '<h2>Last blows</h2><div><table><thead><tr><th>Frame</th><th>Attacker</th><th>Attack</th><th>Health lost</th><th>Opening</th></tr></thead><tbody>'
        for entry in result["wounds"]:
            yield (f'<tr><td>{entry["frame"]}</td><td>{esc(entry["attacker"])}</td><td>{esc(entry["stroke"])}</td>'
                   f'<td>{entry["loss"]:g}</td><td>{esc(entry["opening"])}</td></tr>')
        yield '</tbody></table></div>'
    if result["orders"] or result["delay"]:
        delay = result["delay"]
        yield (f'<h2>Simulated input</h2><p>{delay} frames of delay ({1000 * delay / FPS:.0f} ms). '
               'A request can wait in the queue or fail. Action is the current animation state after this frame.</p>')
        if result["orders"]:
            yield ('<div><table><thead><tr><th>Decided</th><th>Received</th><th>Press</th>'
                   '<th>Held</th><th>Action</th></tr></thead><tbody>')
            for entry in result["orders"]:
                press = "use" if entry["use"] else entry["press"]
                held = " + ".join(k for k in ("guard", "repeat") if entry[k]) or "–"
                yield (f'<tr{style(entry["frame"])}><td>{entry["decided"]}</td><td>{entry["frame"]}</td>'
                       f'<td>{esc(press)}</td><td>{held}</td><td>{esc(entry["action"])}</td></tr>')
            yield "</tbody></table></div>"
        else:
            yield "<p>No new presses or changes to held buttons in the audio window.</p>"
    yield f'<h2>Native mix</h2><aside><audio controls preload="none" src="{uri(audio,"audio/wav")}"></audio><span class="meter">'
    maximum = max(max(mix["peak"]), 1 / 32768)
    for f, peak in enumerate(mix["peak"], mix["first"]):
        mark = ' class="at"' if f == anchor else ""
        yield f'<i{mark} style="height:{100*peak/maximum:.2f}%" title="Frame {f} · {peak:.5f}"></i>'
    yield f"""</span></aside><p>Frames {mix["first"]} to {mix["end"]-1} · Selected at {(anchor-mix["first"])/FPS:.3f} s.
Bars show relative peak level across both channels. Listen for the impact against the whole mix.</p>
<h2>Events</h2><div><table><thead><tr><th>Frame</th><th>Source</th><th>Cue</th><th>Type</th><th>Target ID</th>
<th>Raw value</th></tr></thead><tbody>"""
    for event in result["context"]:
        f = event["frame"]
        yield (f'<tr{style(f)}><td>{f}</td><td>{fighter(event["actor"])}</td>'
               f'<td>{esc(event["kind"])}</td><td>{esc(event["type"])}</td><td>{event["target"]}</td>'
               f'<td>{event["amount"]:g}</td></tr>')
    yield """</tbody></table></div><p>Only hit, crit and guard count as damage. A kill repeats the finishing amount.
Target zero can indicate the resident or an untargeted action. Several contacts can share one sound.</p>"""
    yield from defence.panel(result["feedback"], fighter, style)
    yield from joints.panel(result["joints"], anchor)
    track = result["voices"]
    yield "<h2>Sound starts</h2>"
    if track is None:
        yield "<p>No timing track was recorded. The mix can still be auditioned.</p>"
    elif not track["starts"]:
        yield "<p>No new cues began in this excerpt. Voices from an earlier frame can still be heard.</p>"
    else:
        yield """<p>These cues entered the recorded mix. The offset is measured from the selected frame.
Clip lengths are original lengths. Interruptions and the end of the recording can shorten playback.</p>
<p>The weapon profile can differ from the sound. For example, the hound uses axe damage with
its own jaw, paw and tooth sounds. Older recordings identify enemies by number only.</p>
<div><table><thead><tr><th>Frame</th><th>Offset</th><th>Source</th><th>Sound</th>
<th>Weapon profile</th><th>Spell</th><th>Length</th></tr></thead><tbody>"""
        for cue in track["starts"]:
            f = cue["frame"]
            yield (f'<tr{style(f)}><td>{f}</td><td>{(f-anchor)*1000/FPS:+.0f} ms</td>'
                   f'<td>{fighter(cue["actor"])}</td><td>{esc(cue["kind"])}</td>'
                   f'<td>{esc(cue["weapon"])}</td><td>{esc(cue["spell"])}</td>'
                   f'<td>{cue["samples"]/RATE:.3f} s</td></tr>')
        yield "</tbody></table></div>"
    yield f'<details><summary>Source details</summary><p>{note} The mix digest covers this excerpt.</p>'
    if track is not None:
        yield f'<p>Full timing track at review {track["sha256"]}</p>'
    yield f'<p>Binary {origin["binary"]}</p><p>Report {origin["result"]}</p><p>Mix {mix["sha256"]}</p></details></html>'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Yard run.json captured with TestVault, Vault, VaultPack or VaultSolo")
    select = parser.add_mutually_exclusive_group()
    select.add_argument("--focus", default="multi", help="multi, incoming, outgoing, defeat, recovery or an event name such as parry")
    select.add_argument("--frame", type=int)
    parser.add_argument("--occurrence", type=int, default=1, help="One-based match number (by frame)")
    parser.add_argument("--html", type=Path, help="New offline comparison file")
    args = parser.parse_args()
    try:
        result, images, audio = inspect(args.run, args.focus, args.occurrence, args.frame)
        if args.html:
            require(args.html.suffix.lower() == ".html", "Choose an .html file")
            with args.html.open("x", encoding="utf-8") as file:
                file.writelines(page(result, images, audio))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, KeyError, TypeError, ValueError, wave.Error, EOFError, struct.error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
