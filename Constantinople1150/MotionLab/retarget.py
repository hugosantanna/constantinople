"""Retarget to a kinematic proxy of Regia's adult reference rig using MuJoCo and Mink."""
from pathlib import Path
import mink
import mujoco
import numpy as np
from scipy.spatial.transform import Rotation

from capture import trials
from reference import MOVES, NAMES, PHASE, LABELS, check_split, reference


def limb(side, sign, upper):
    # Joint distances in metres, rounded from District/Tools/figure.py.
    # Masses are illustrative and are used only for a soft balance target.
    if upper:
        return f"""
          <body name="shoulder_{side}" pos="{sign * .185} .012 .371">
            <joint type="ball"/>
            <geom type="capsule" size=".045" fromto="0 0 0 0 0 -.25" mass="2.2"/>
            <body name="elbow_{side}" pos="0 0 -.25">
              <joint name="bend_{side}" axis="1 0 0" range="4 154"/>
              <geom type="capsule" size=".035" fromto="0 0 0 0 0 -.323" mass="1.7"/>
              <site name="grip_{side}" pos="0 0 -.323"/>
            </body>
          </body>"""
    return f"""
        <body name="hip_{side}" pos="{sign * .11} -.01 -.01">
          <joint type="ball"/>
          <geom type="capsule" size=".068" fromto="0 0 0 0 0 -.415" mass="8"/>
          <body name="knee_{side}" pos="0 0 -.415">
            <joint name="flex_{side}" axis="-1 0 0" range="2 144"/>
            <geom type="capsule" size=".044" fromto="0 0 0 0 0 -.44" mass="3.5"/>
            <site name="ankle_{side}" pos="0 0 -.44"/>
          </body>
        </body>"""


def proxy():
    return mujoco.MjModel.from_xml_string(f"""
    <mujoco model="Resident">
      <compiler angle="degree" autolimits="true"/>
      <worldbody>
        <body name="hips" pos="0 0 .932">
          <joint type="slide" axis="1 0 0" range="-.095 .095"/>
          <joint type="slide" axis="0 1 0" range="-.12 .14"/>
          <joint type="slide" axis="0 0 1" range="-.19 -.018"/>
          <joint axis="0 0 1" range="-42 42"/>
          <geom type="box" size=".13 .08 .08" mass="13"/>
          {limb("l", 1, False)}
          {limb("r", -1, False)}
          <body name="rib" pos="0 0 .087">
            <joint axis="0 0 1" range="-43 43"/>
            <joint axis="0 1 0" range="-21 21"/>
            <joint axis="-1 0 0" range="-15 32"/>
            <geom type="capsule" size=".127" fromto="0 0 0 0 0 .37" mass="23"/>
            <geom type="sphere" size=".101" pos="0 0 .57" mass="5"/>
            {limb("l", 1, True)}
            {limb("r", -1, True)}
          </body>
        </body>
      </worldbody>
    </mujoco>""")


def pose(position, angles=(0., 0., 0.)):
    r = Rotation.from_euler("ZYX", angles, degrees=True)
    return mink.SE3.from_rotation_and_translation(mink.SO3.from_matrix(r.as_matrix()), np.asarray(position))


def get_angles(frame):
    return Rotation.from_matrix(frame.xmat.copy().reshape(3, 3)).as_euler("ZYX", degrees=True)


def fit(model, sequence):
    """Fit one example. Feet are hard priorities, recorded hands are soft targets."""
    start = model.qpos0.copy()
    start[2] = -.068
    for side in ("l", "r"):
        for joint, angle in (("bend", 85), ("flex", 40)):
            start[model.joint(f"{joint}_{side}").qposadr[0]] = np.radians(angle)
    config = mink.Configuration(model, q=start)
    rest = mink.PostureTask(model, cost=.028)
    rest.set_target(start)
    balance = mink.ComTask(cost=[3., 3., 0.])
    tasks = [rest, balance]
    def mark(key, frame, pos, rot=0.):
        goal = mink.FrameTask(key, frame, position_cost=pos, orientation_cost=rot, lm_damping=.05)
        tasks.append(goal)
        return goal
    hips = mark("hips", "body", 15., 1.9)
    chest = mark("rib", "body", 0., 3.1)
    palm = mark("grip_r", "site", 12.)
    elbow = mark("elbow_r", "body", .65)
    guard = mark("grip_l", "site", 2.2)
    anchors = {}
    for name, sign in (("l", 1.), ("r", -1.)):
        anchors[name] = np.array([sign * .165, sign * .158, .082])
        mark(f"ankle_{name}", "site", 80.).set_target(pose(anchors[name]))
        mark(f"knee_{name}", "body", 1.1).set_target(pose([sign * .172, sign * .14 + .14, .49]))
    limits = [mink.ConfigurationLimit(model)]
    outputs, metrics = [], []
    for j, row in enumerate(sequence):
        hip, twist, bend, lean = row[3:7]
        hips.set_target(pose(row[:3], (hip, 0., 0.)))
        chest.set_target(pose([0, 0, 0], (twist, lean, -bend)))
        palm.set_target(pose(row[7:10]))
        elbow.set_target(pose(row[10:13] + row[:3]))
        guard.set_target(pose([.32, .29 + row[13] * .30, 1.11]))
        balance.set_target(np.array([.48 * row[0], .45 * row[1] + .02, .97]))
        for _ in range(10 if j == 0 else 3):
            velocity = mink.solve_ik(config, tasks, .01, "daqp", damping=2.e-5, limits=limits, safety_break=True)
            config.integrate_inplace(velocity, .01)
        d = config.data
        mujoco.mj_forward(model, d)
        hip = d.body("hips")
        wrist = d.site("grip_r").xpos
        elbow_z = d.body("elbow_r").xpos[2]
        torso, tilt, pitch = get_angles(d.body("rib"))
        # Values exported in centimetres and degrees, as used by FStroke.
        sample = np.r_[100 * (hip.xpos - [0., 0., .932]), get_angles(hip)[0],
                       torso, -pitch, tilt, 100 * wrist, 100 * (elbow_z - hip.xpos[2]),
                       100 * d.subtree_com[0, 0], 100 * (d.site("grip_l").xpos[1] - .29)]
        outputs.append(sample)
        metrics.append([
            max(np.linalg.norm(d.site("ankle_" + k).xpos - ankle) for k, ankle in anchors.items()),
            np.linalg.norm(wrist - row[7:10]), np.linalg.norm(d.subtree_com[0, :2]),
        ])
    return np.array(outputs), 100. * np.array(metrics)


def retarget(data, dest):
    check_split()
    takes = trials(data)
    model = proxy()
    features, motion, holdout, metrics, ids = [], [], [], [], []
    for stroke in MOVES:
        for peak in stroke.strikes:
            samples, quality = fit(model, reference(takes[stroke.source], stroke, peak))
            features.append(samples)
            metrics.append(quality)
            motion.append(NAMES.index(stroke.name))
            holdout.append(peak == stroke.strikes[-1])
            ids.append(f"{stroke.source}@{peak}")
        print(stroke.name, stroke.source, "examples", len(stroke.strikes), flush=True)
    y = np.stack(features)
    errors = np.concatenate(metrics)
    if not np.isfinite(y).all() or not np.isfinite(errors).all():
        raise ValueError("Retarget returned a non-finite joint")
    print("Ankle, grip, centre distance (cm), p50/p95/max")
    print(np.round(np.percentile(errors, [50, 95, 100], axis=0), 3))
    if (errors[:, 0].max() > .1 or np.percentile(errors[:, 1], 95) > 3.
            or errors[:, 1].max() > 6. or errors[:, 2].max() > 13.):
        raise ValueError("Review the retarget before training")
    Path(dest).parent.mkdir(parents=True, exist_ok=True)
    np.savez(dest, samples=y, classes=motion, held=holdout, ids=ids, names=NAMES,
             labels=LABELS, phase=PHASE, errors=metrics)
