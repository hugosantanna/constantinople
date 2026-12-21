"""Keep two palace walks separate from each other and from the ordinary Bell Vault take."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re


# Atlas name -> native seed, risky path, room reached on foot.
ROUTES = {"DaphneWatchers": (1150, False, 3), "DaphneCoffer": (1151, True, 7)}
# Each observation has first, preferred and last offsets in frames. Pick
# inside the visible interval to allow a small change in rendering time.
# Workshop, route and landmark prompts close on the observation tick.
STOPS = {
    "daphne-stair": ("DaphneWatchers", "palace stair", 0, 7, 14),
    "daphne-workshop": ("DaphneWatchers", "walked down to workshop", -18, -6, -1),
    "daphne-winch": ("DaphneWatchers", "winch unlatched", 0, 5, 23),
    "daphne-routes": ("DaphneWatchers", "route selected", -33, -7, -1),
    "daphne-watchers": ("DaphneWatchers", "landmark on foot", -18, -6, -1),
    "daphne-risk": ("DaphneCoffer", "route selected", -33, -7, -1),
    "daphne-coffer": ("DaphneCoffer", "landmark on foot", -18, -6, -1),
    "daphne-landing": ("DaphneCoffer", "safe workshop landing", 0, 7, 32),
    "daphne-deposit": ("DaphneCoffer", "workshop chest saved", 0, 3, 20),
    "daphne-forge-bell": ("DaphneCoffer", "guardian bell required at forge", 0, 3, 9),
    "daphne-home-controls": ("DaphneCoffer", "home travel controls", 0, 3, 12),
    "daphne-home-quit": ("DaphneCoffer", "home quit confirmation", 0, 3, 12),
}


def flags(shot):
    seed, risk, _ = ROUTES[shot]
    return ["-DaphneSeed", str(seed)] + (["-DaphneRisk"] if risk else [])


def native(shot):
    return "TestExpedition" if shot in ROUTES else shot


def observations(shot, lines):
    """Read one complete successful visit. A proposed sample is never a receipt."""
    seed, risk, room = ROUTES[shot]
    heading = f"daphne seed={seed} rich={int(risk)} retreat=0 load=0"
    if ([s for s in lines if s.startswith("daphne seed=")] != [heading]
            or lines.count("PASS expedition walk") != 1 or lines.count("complete=1") != 1
            or any(s.startswith("FAILED") for s in lines)):
        raise ValueError(f"Expected a successful {shot} walk on seed {seed}")
    ticks = {}
    events = ("palace stair", "walked down to workshop", "winch unlatched", "winch balanced",
              "route selected", "landmark on foot", "palace briefing and patrol", "banked at stairs",
              "safe workshop landing", "workshop chest saved")
    if shot == "DaphneCoffer":
        events += ("guardian bell required at forge", "home travel controls", "home quit confirmation",
                   "ready to leave again")
    for event in events:
        pattern = re.compile(r"PASS (\d+) crypt " + re.escape(event))
        matches = [int(m[1]) for line in lines if (m := pattern.fullmatch(line))]
        if len(matches) != 1 or matches[0] <= max(ticks.values(), default=-1):
            raise ValueError(f"Missing, repeated or out-of-order Daphne observation: {event}")
        ticks[event] = matches[0]
    landmark = f"daphne landmark {ticks['landmark on foot']} room={room}"
    if [s for s in lines if s.startswith("daphne landmark ")] != [landmark]:
        raise ValueError(f"Expected the {shot} landmark in room {room}")
    return {key: ticks[event] for key, (route, event, *_) in STOPS.items() if route == shot}


def verify(shot, request, lines):
    seed, risk, room = ROUTES[shot]
    if (type(request.get("daphne_seed")) is not int or request["daphne_seed"] != seed
            or request.get("daphne_risk") is not risk or request.get("daphne_retreat") is not False
            or request.get("expedition_walk") is not False or request.get("fps") != 30):
        raise ValueError(f"Check the palace seed and route flags for {shot}")
    return dict(seed=seed, risk=risk, room=room, ticks=observations(shot, lines))


def matches(meta, screen, frame):
    """A later binary can reach the same place at a different time."""
    visit = meta.get("daphne")
    if not isinstance(visit, dict) or screen not in STOPS:
        return False
    shot, _, start, _, end = STOPS[screen]
    seed, risk, room = ROUTES[shot]
    ticks = visit.get("ticks")
    at = ticks.get(screen) if isinstance(ticks, dict) else None
    return (meta["shot"] == shot and visit.get("seed") == seed and visit.get("risk") is risk
            and visit.get("room") == room and type(at) is int and start <= frame - at <= end)


def propose(shot, lines):
    ticks = observations(shot, lines)
    frames = {key: at + STOPS[key][3] for key, at in ticks.items()}
    return dict(shot=shot, flags=flags(shot), candidates=frames, samples=sorted(frames.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Suggest frames to inspect from a completed Daphne result.txt")
    parser.add_argument("shot", choices=ROUTES)
    parser.add_argument("result", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(propose(args.shot, args.result.read_text("utf-8-sig").splitlines()), indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))
