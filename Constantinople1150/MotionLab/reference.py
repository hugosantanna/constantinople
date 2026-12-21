"""Align measured sword and overhead gestures to the contact clock in Regia.

Indices are zero-based *after* the BVH reference pose. They are indices in
the published conversion, including any interpolated rows. Playback is
phase based. In particular the CMU catalogue's 60 Hz and a converter's
120 Hz metadata must not be treated as interchangeable velocity samples.
"""
from dataclasses import dataclass
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d

# The last example of each source and gesture is reserved for validation.
# These are hand-picked hand-speed peaks, not weapon collisions. No sword
# or contact marker exists. The in-game solver determines the final bind.
@dataclass(frozen=True)
class Stroke:
    name: str
    source: str
    strikes: tuple
    offsets: tuple
    sign: int
    paired: bool = False


MOVES = (
    Stroke("Cut", "02_08", (219, 520, 821, 1144), (-72, -42, 0, 42, 70), -1),
    Stroke("Back", "02_08", (381, 666, 990), (-68, -40, 0, 38, 61), 1),
    Stroke("Sweep", "02_07", (1308, 1601, 1864), (-73, -38, 0, 37, 62), -1, True),
    Stroke("Across", "02_07", (1461, 1741, 1990), (-70, -37, 0, 34, 59), 1, True),
    Stroke("Drop", "79_01", (123, 342), (-66, -21, 0, 12, 47), -1, True),
    Stroke("Drop", "80_71", (513, 625, 730, 840, 946), (-57, -18, 0, 13, 39), -1, True),
    # These outward extensions give the lead hand a useful drive. They
    # are not spear thrusts. The game keeps the point on its own axis.
    Stroke("Drive", "02_09", (357, 595, 877), (-57, -32, 0, 30, 56), -1),
)
NAMES = tuple(dict.fromkeys(s.name for s in MOVES))
LABELS = ("side", "advance", "sink", "hip", "chest", "lean", "bank",
          "fist_x", "fist_y", "fist_z", "elbow", "shift", "brace")
PHASE = np.linspace(0., 2., 49)
KNOTS = [0., .45, 1., 1.32, 2.]
FILTER_RADIUS = 7
# Adjacent sword cuts can reuse each other's preparation. Trim only the
# review windows at the boundary. Separate their source frames including
# the full Gaussian support on both sides. The peaks stay unchanged.
REVIEW_EDGES = {
    ("02_07", 1864): (-48, 56),
    ("02_07", 1990): (-54, 59),
    ("80_71", 946): (-51, 39),
}


def knots(stroke, peak):
    offsets = np.asarray(stroke.offsets).copy()
    key = (stroke.source, peak)
    if key in REVIEW_EDGES:
        if peak != stroke.strikes[-1]:
            raise ValueError("Review trim on a training example")
        offsets[[0, -1]] = REVIEW_EDGES[key]
    if not np.all(np.diff(offsets) > 0) or offsets[2] != 0:
        raise ValueError("Bad contact clock")
    return offsets + peak


def check_split(moves=MOVES):
    spans = []
    for stroke in moves:
        for peak in stroke.strikes:
            subject = stroke.source
            clock = knots(stroke, peak)
            start, end = clock[0] - FILTER_RADIUS, clock[-1] + FILTER_RADIUS
            review = peak == stroke.strikes[-1]
            for source, a, b, held in spans:
                if source == subject and (held or review) and max(start, a) <= min(end, b):
                    raise ValueError(f"Overlapping review data in {source} at peak {peak}")
            spans.append((subject, start, end, review))


def degrees(line):
    return np.degrees(np.unwrap(np.arctan2(line[:, 1], line[:, 0])))


def reference(take, motion, peak):
    times = knots(motion, peak)
    if times[0] < FILTER_RADIUS or times[-1] + FILTER_RADIUS >= take.length:
        raise ValueError("Incomplete swing")
    frame = PchipInterpolator(KNOTS, times)(PHASE)
    p = {}
    for key, track in take.points.items():
        filtered = gaussian_filter1d(track, 1.7, axis=0, radius=FILTER_RADIUS)
        p[key] = np.array([np.interp(frame, np.arange(len(track)), x) for x in filtered.T]).T
    centre = len(PHASE) // 2
    paired = motion.paired
    drop = motion.name == "Drop"
    thrust = motion.name == "Drive"
    flip = motion.sign > 0
    side = degrees(p["LeftUpLeg"] - p["RightUpLeg"])
    rib = degrees(p["LeftArm"] - p["RightArm"])
    side -= 360. * np.round((side[centre] - rib[centre]) / 360.)
    # Neutralise the actor's compass heading. Retain the relative phase
    # of hips, shoulders and hands through the cut. The arm on reversal
    # crosses the chest without changing which hand grips the weapon.
    heading = rib[centre] if not drop else degrees(p["LeftUpLeg"] - p["RightUpLeg"])[centre]
    angle = np.radians(heading)
    c, s = np.cos(angle), np.sin(angle)
    base = (p["LeftUpLeg"] + p["RightUpLeg"]) * .5
    def local(x):
        return x @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    feet = .5 * (p["LeftFoot"] + p["RightFoot"])
    pelvis = local(base - feet)
    trunk = local(.5 * (p["LeftArm"] + p["RightArm"]) - base)
    arm = local(p["RightHand"] - base)
    other = local(p["LeftHand"] - base)
    elbow = local(p["RightForeArm"] - base)
    if paired:
        arm = .5 * (arm + other)
    # Use the travel of the hips relative to the base of support. The
    # room controller already advances the root so never bake it twice.
    bias = np.median(pelvis, axis=0)
    hips = (pelvis - bias) * [.75, .55, 1.]
    hips[:, 0] = np.clip(hips[:, 0], -.058, .058)
    hips[:, 1] = np.clip(hips[:, 1], -.048, .048)
    hips[:, 2] = np.clip(hips[:, 2] + .867, .805, .89)
    twist = np.clip((rib - heading) * (.64 if paired else .84) - (3. if flip else 11.), -51., 51.)
    pivot = np.clip((side - heading) * .53 - 3., -32., 32.)
    flex = np.clip(np.degrees(np.arctan2(trunk[:, 1], trunk[:, 2])) + 5., -8., 28.)
    bank = np.clip(np.degrees(np.arctan2(trunk[:, 0], trunk[:, 2])), -16., 16.)
    # Fit the captured travel to the resident's reach. Preserve loading
    # and carry but use game-specific centre marks for the hand and elbow.
    at = [-.09 if paired else -.18, .59 if thrust else .54, 1.23 if drop else 1.19]
    hand = (arm - arm[centre]) * [(.7 if paired else .56), .67, .86] + at
    hand[:, 0] = np.clip(hand[:, 0], -.55, .32 if paired else .24)
    hand[:, 1] = np.clip(hand[:, 1], .045, .66)
    hand[:, 2] = np.clip(hand[:, 2], .78, 1.77)
    if drop:
        # Do not track the tool into the ground. Limit wrist descent to
        # the bottom of the game rig's recovery corridor.
        hand[:, 2] = np.maximum(hand[:, 2], .86)
    brace = np.clip(other[:, 1] - other[centre, 1], -.28, .28)
    return np.column_stack((hips, pivot, twist, flex, bank, hand, elbow, brace))
