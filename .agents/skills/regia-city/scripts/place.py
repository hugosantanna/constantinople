"""Keep one place in order: story, bones, grey walk, corner, kit, spread, life. Local files only.

place.py new FOLDER --name NAME    write an empty place.json
place.py check FOLDER              print the next step, or stop work that ran ahead

An approval holds a reference to Hugo's own reply. The script cannot check that he gave it.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "regia-art-review" / "scripts"))
import critique  # noqa: E402

STORY = ("who", "wealth", "arrives", "leaves", "changed", "remember")
LIFE = ("people", "goods", "sound", "night")
STEPS = ("story", "bones", "grey walk", "corner", "kit", "spread", "life and cost")
GAP = 60  # metres of walking per view


def empty(name):
    return {"format": 1, "name": name, "story": {**dict.fromkeys(STORY, ""), "trades": []},
            "bones": {"length_m": 0, "views": [], "stretches": []},
            "grey": {"captures": [], "approved": ""},
            "corner": {"length_m": 0, "critique": "", "approved": ""},
            "kit": [], "spread": {"critique": ""},
            "life": {**dict.fromkeys(LIFE, ""), "frame_ms_before": None, "frame_ms_after": None}}


def said(value):
    return isinstance(value, str) and bool(value.strip())


def reviewed(folder, name):
    """Why this critique does not pass, or nothing."""
    if not said(name):
        return ["attach a `world` critique"]
    path = folder / name
    path = path / "critique.json" if path.is_dir() else path
    if not path.is_file():
        return [f"critique not found: {name}"]
    d = json.loads(path.read_text(encoding="utf-8"))
    bad = critique.problems(d, path.parent)
    if bad:
        return [f"critique: {bad[0]}"]
    if d["stage"] != "world":
        return [f"critique covers {d['stage']}, not world"]
    word, why = critique.verdict(d)
    if not word.startswith("READY"):
        return [f"critique says {word}: {why}"]
    low = [k for k, v in d["scores"].items() if v["score"] < 8]
    return [f"scores below 8: {', '.join(low)}"] if low else []


def missing(d, folder):
    """What each step still needs, in order."""
    story, bones, grey, corner, life = (d[k] for k in ("story", "bones", "grey", "corner", "life"))
    out = {s: [] for s in STEPS}
    out["story"] = [f"say {k}" for k in STORY if not said(story[k])]
    if len({t.strip().casefold() for t in story["trades"] if said(t)}) < 3:
        out["story"].append("name three trades")
    views = bones["views"]
    if bones["length_m"] <= 0:
        out["bones"].append("measure the walk")
    need = max(2, -(-int(bones["length_m"]) // GAP))
    if len(views) < need:
        out["bones"].append(f"list at least {need} walking views")
    out["bones"] += [f"{v.get('id', 'view')}: say the camera and what it ends on" for v in views
                     if not (said(v.get("camera")) and said(v.get("ends_on")))]
    kinds = {s.get("kind") for s in bones["stretches"]}
    if not {"busy", "quiet"} <= kinds <= {"busy", "ordinary", "quiet"}:
        out["bones"].append("mark busy, ordinary and quiet stretches")
    if not grey["captures"]:
        out["grey walk"].append("capture the grey walk")
    out["grey walk"] += [f"capture not found: {c}" for c in grey["captures"] if not (folder / c).is_file()]
    if not said(grey["approved"]):
        out["grey walk"].append("ask Hugo to approve the grey walk")
    if not 60 <= corner["length_m"] <= 100:
        out["corner"].append("choose 60 to 100 m")
    out["corner"] += reviewed(folder, corner["critique"])
    if not said(corner["approved"]):
        out["corner"].append("ask Hugo to approve the corner in the game")
    if not d["kit"]:
        out["kit"].append("list the pieces that made the corner work")
    out["kit"] += [f"{k.get('piece', 'piece')}: needs two states" for k in d["kit"] if k.get("states", 0) < 2]
    out["spread"] = reviewed(folder, d["spread"]["critique"])
    out["life and cost"] = [f"describe {k}" for k in LIFE if not said(life[k])]
    if not (life["frame_ms_before"] and life["frame_ms_after"]):
        out["life and cost"].append("measure frame time before and after")
    return out


def ahead(d, gaps):
    """Work that must wait for an approval Hugo has not given."""
    bad = []
    if gaps["grey walk"] and (said(d["corner"]["critique"]) or said(d["corner"]["approved"])):
        bad.append("The corner was started before the grey walk was approved.")
    if gaps["corner"] and (d["kit"] or said(d["spread"]["critique"])):
        bad.append("Work is spreading before the corner was approved.")
    return bad


def new(a):
    target = a.folder / "place.json"
    if target.exists():
        raise ValueError(f"Already exists: {target}")
    a.folder.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(empty(a.name), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(target.resolve())


def check(a):
    d = json.loads((a.folder / "place.json").read_text(encoding="utf-8"))
    if d.get("format") != 1:
        raise ValueError("Unknown place format.")
    gaps = missing(d, a.folder)
    if bad := ahead(d, gaps):
        raise ValueError(" ".join(bad))
    step = next((s for s in STEPS if gaps[s]), None)
    print(d["name"])
    for s in STEPS:
        print(f"  {'done' if not gaps[s] else 'NEXT' if s == step else 'later':<6}{s}")
    if step:
        print(f"\n{step.capitalize()} still needs:\n  " + "\n  ".join(gaps[step]))
    else:
        print("\nEvery step is recorded.")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    c = p.add_subparsers(dest="command", required=True)
    s = c.add_parser("new")
    s.add_argument("folder", type=Path)
    s.add_argument("--name", required=True)
    s.set_defaults(run=new)
    s = c.add_parser("check")
    s.add_argument("folder", type=Path)
    s.set_defaults(run=check)
    a = p.parse_args()
    a.run(a)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        print(f"Stopped: {exc}", file=sys.stderr)
        sys.exit(2)
