"""Distil motion examples into a small phase controller. No ML runtime ships in Regia."""
import os

import numpy as np
from reference import LABELS, NAMES, PHASE

# Typical meaningful deviations in cm and degrees in the order of LABELS.
SCALE = np.array([4., 4., 4., 23., 38., 18., 10., 28., 22., 30., 18., 5., 8.])
STEPS = 20
SEED = 1150


def load_data(path):
    with np.load(path, allow_pickle=False) as data:
        if tuple(data["names"]) != NAMES or tuple(data["labels"]) != LABELS:
            raise ValueError("Incompatible controller layout")
        if not np.array_equal(data["phase"], PHASE):
            raise ValueError("Incompatible sampling clock")
        y, actions, reserved = data["samples"], data["classes"], data["held"]
        if (actions.ndim != 1 or actions.dtype.kind not in "iu"
                or reserved.shape != actions.shape or reserved.dtype.kind != "b"
                or data["ids"].shape != actions.shape):
            raise ValueError("Invalid training split")
        if not np.isfinite(y).all() or y.shape != (len(actions), len(PHASE), len(LABELS)):
            raise ValueError("Invalid retarget data")
        if not set(actions[reserved]) == set(actions[~reserved]) == set(range(len(NAMES))):
            raise ValueError("Every gesture needs fitting and validation examples")
        if set(data["ids"][reserved]) & set(data["ids"][~reserved]):
            raise ValueError("Example appears in training and validation")
    return y, actions, reserved


def fit(path, device="cuda", epochs=1200, output=None):
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    import torch
    from torch import nn
    from torch.nn import functional as f

    y, actions, reserved = load_data(path)
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(SEED)
    if device == "cuda":
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA unavailable. Specify --device cpu to train on the CPU.")
        torch.backends.cuda.matmul.allow_tf32 = False
        print("Training on", torch.cuda.get_device_name(0))
    centre = y[~reserved].mean(axis=(0, 1))
    target = torch.tensor((y[~reserved] - centre) / SCALE, device=device, dtype=torch.float32)
    classes = torch.tensor(actions[~reserved], device=device).long()

    def features(phase):
        p = torch.tensor(phase - 1., dtype=torch.float32, device=device)
        w = p[:, None] * torch.tensor([1.57, 3.14, 6.28], device=device)
        clock = torch.cat([p[:, None], w.sin(), w.cos()], dim=1)
        tags = torch.eye(len(NAMES), device=device)
        return torch.cat([tags[:, None].expand(-1, len(phase), -1),
                          clock[None].expand(len(NAMES), -1, -1)], dim=-1)

    net = nn.Sequential(nn.Linear(len(NAMES) + 7, 64), nn.Tanh(),
                        nn.Linear(64, 64), nn.Tanh(), nn.Linear(64, len(LABELS))).to(device)
    opt = torch.optim.AdamW(net.parameters(), lr=.007, weight_decay=.0008)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs, eta_min=.00025)
    x = features(PHASE)
    # Track the poses and their motion through the bind. A large
    # instantaneous acceleration penalty would flatten the release.
    speed = target.diff(dim=1)
    important = torch.tensor(1. + .9 * np.exp(-((PHASE - 1.) / .21)**2),
                             dtype=torch.float32, device=device)[None, :, None]
    print(f"{(~reserved).sum()} example windows, {reserved.sum()} excluded from gradients")
    for epoch in range(epochs):
        opt.zero_grad(set_to_none=True)
        prediction = net(x)
        # A one-hot assignment avoids the atomic scatter of repeated CUDA indices.
        approx = (f.one_hot(classes, len(NAMES)).float() @ prediction.flatten(1)).view_as(target)
        match = ((approx - target).square() * important).mean()
        travel = (approx.diff(dim=1) - speed).square().mean()
        smooth = prediction.diff(n=2, dim=1).square().mean()
        loss = match + 1.8 * travel + 8. * smooth
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 2.)
        opt.step()
        scheduler.step()
        if epoch in (0, epochs // 2, epochs - 1):
            print(f"epoch {epoch + 1:4d}  loss {loss.item():.6f}", flush=True)
    with torch.inference_mode():
        phase = np.linspace(0., 2., STEPS + 1)
        table = net(features(phase)).cpu().numpy().astype(np.float64) * SCALE + centre
        table = np.round(table, 2)
    if output:
        np.savez(output, **{k: v.detach().cpu().numpy() for k, v in net.state_dict().items()},
                 centre=centre, scale=SCALE, motion=table)
    return table


def evaluate(path, table):
    """Score the quantised controller against trials excluded from gradients."""
    y, actions, reserved = load_data(path)
    if table.shape != (len(NAMES), STEPS + 1, len(LABELS)) or not np.isfinite(table).all():
        raise ValueError("Invalid controller output")
    track = sample(table, PHASE)
    held = y[reserved]
    raw = np.stack([y[(actions == i) & ~reserved].mean(axis=0) for i in range(len(NAMES))])
    line = np.stack([np.stack([np.interp(PHASE, [0, 1, 2], seq[::len(PHASE)//2, j])
                               for j in range(y.shape[2])], axis=1) for seq in raw])
    def measure(seq):
        error = (held - seq[actions[reserved]]) / SCALE
        accel = np.linalg.norm(np.diff(seq / SCALE, n=2, axis=1), axis=-1)
        return np.abs(error).mean(), accel.mean(), accel.max()
    baseline, _, _ = measure(line)
    avg, rough, peak = measure(raw)
    score, fitted, spike = measure(track)
    err = held - track[actions[reserved]]
    print(f"Normalised MAE   three points {baseline:.4f}   mean track {avg:.4f}   learned {score:.4f}")
    print(f"Second difference, average/peak   mean track {rough:.4f}/{peak:.4f}   learned {fitted:.4f}/{spike:.4f}")
    print("Absolute deviations", dict(zip(LABELS, np.abs(err).mean(axis=(0, 1)).round(2).tolist())))
    if score >= baseline or spike >= peak or np.max(np.abs(track[:, :, 4])) > 65.:
        raise ValueError("Check the learned envelope")
    return float(score), float(baseline)


def sample(table, times):
    # Same clamped cubic as the C++ reader.
    s = np.clip(times, 0., 2.) * (STEPS / 2)
    k = np.minimum(np.floor(s).astype(int), STEPS - 1)
    u = (s - k)[None, :, None]
    a, b, c, d = [table[:, np.clip(k + j, 0, STEPS)] for j in (-1, 0, 1, 2)]
    return b + .5 * u * (c - a + u * (2*a - 5*b + 4*c - d + u * (3*(b-c) + d-a)))


def export(table):
    """Emit compact text so the game is deterministic and requires no Python or model files."""
    lines = ["// Regenerate with MotionLab/lab.py. CMU sources and units are in MotionLab/README.md.",
             "// " + ", ".join(LABELS)]
    for name, row in zip(NAMES, table):
        lines.append("    { // " + name)
        for t in row:
            lines.append("        {" + ",".join(f"{v:.2f}" for v in t) + "},")
        lines.append("    },")
    return "\n".join(lines) + "\n"
