"""Read the pinned CMU swordplay trials into the resident's left/forward/up axes."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
SOURCES = json.loads((HERE / "sources.json").read_text(encoding="utf8"))
TRIALS = tuple(SOURCES["sha256"])


def acquire(directory, trial, allow_network=False):
    """Only accept the original encoded data from the selected conversion."""
    checksum = SOURCES["sha256"][trial].lower()
    path = Path(directory) / (trial + ".bvh")
    if path.is_file():
        data = path.read_bytes()
    else:
        if not allow_network:
            raise FileNotFoundError(f"Missing {path}. Run the fetch command first.")
        subject = int(trial.split("_")[0])
        source = f"{SOURCES['mirror']}/{SOURCES['revision']}/data/{subject:03d}/{trial}.bvh"
        with urlopen(source, timeout=45) as response:
            data = response.read(4_000_000)
    if sha256(data).hexdigest() != checksum:
        raise ValueError(f"{trial} does not match the reviewed source file")
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as out:
            out.write(data)
    return data.decode("ascii")


@dataclass
class Take:
    hz: float
    points: dict
    length: int


def decode(text):
    """The conversion prepends a reference pose and uses intrinsic ZYX on all joints."""
    skeleton, motion = text.split("MOTION")
    stack, joints = [], []
    for line in skeleton.splitlines():
        fields = line.split()
        if not fields:
            continue
        if fields[0] in ("JOINT", "ROOT"):
            key = fields[1]
        elif fields[0] == "End":
            key = None
        elif fields[0] == "{":
            stack.append(key)
        elif fields[0] == "}":
            stack.pop()
        elif fields[0] == "OFFSET":
            offset = np.array(fields[1:], dtype=float)
        elif fields[0] == "CHANNELS":
            if fields[-3:] != ["Zrotation", "Yrotation", "Xrotation"] or int(fields[1]) != (3 if joints else 6):
                raise ValueError(f"Unsupported axes at {key}")
            joints.append((key, stack[-2] if joints else None, offset))
    if stack or not joints or joints[0][0] != "Hips":
        raise ValueError("Broken hierarchy")
    count, step, samples = motion.lstrip().split("\n", 2)
    n = int(count.split(":")[1])
    seconds = float(step.split(":")[1])
    tracks = np.fromstring(samples, dtype=float, sep=" ").reshape(n, 3 + 3 * len(joints))
    if not np.all(np.isfinite(tracks)) or not .004 < seconds < .02:
        raise ValueError("Invalid sample values")
    rotations = Rotation.from_euler("ZYX", tracks[:, 3:].reshape(-1, 3), degrees=True).as_matrix()
    rotations = rotations.reshape(n, len(joints), 3, 3)
    coords, world = {}, {}
    for i, (name, parent, offset) in enumerate(joints):
        local = rotations[:, i]
        if not parent:
            coords[name], world[name] = tracks[:, :3], local
        else:
            coords[name] = coords[parent] + world[parent] @ offset
            world[name] = world[parent] @ local
    # Scale by ankle-to-hip chain length, not the source's arbitrary file units.
    length = sum(np.linalg.norm(offset) for name, _, offset in joints if name in ("LeftLeg", "LeftFoot"))
    scale = (.415 + .440) / length
    points = {name: pos[1:, (0, 2, 1)] * scale for name, pos in coords.items()}
    sole = np.concatenate([points[s + "ToeBase"][:, 2] for s in ("Left", "Right")])
    floor = np.percentile(sole, 3) - .018
    for point in points.values():
        point[:, 2] -= floor
    return Take(1. / seconds, points, n - 1)


def trials(directory):
    return {key: decode(acquire(directory, key)) for key in TRIALS}
