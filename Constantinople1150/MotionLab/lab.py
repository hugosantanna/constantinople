"""Train the six gesture envelopes and export the native Bell Vault controller."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from capture import HERE, TRIALS, acquire
from train import evaluate, export, fit

TABLE = HERE.parent / "District/Source/Regia/DelveMotionSet.inl"


def identities(run):
    # Include inputs and outputs. The unit tests and review prose are
    # deliberately separate from reproducibility of a trained result.
    files = [HERE / f for f in ("capture.py", "reference.py", "retarget.py", "train.py",
                                "lab.py", "sources.json", "requirements.txt")]
    files += [run / f for f in ("poses.npz", "controller.npz", TABLE.name)]
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def check_reference(path, table):
    expected = path.read_bytes()
    candidate = export(table).encode("ascii")
    if candidate != expected:
        raise ValueError(f"Different motion table from {path}. Review the exported candidate before replacing it.")
    print(f"Table matched {hashlib.sha256(candidate).hexdigest()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("fetch", "fit", "check"))
    parser.add_argument("--lab", type=Path, required=True, help="External training directory for reference data and runs")
    parser.add_argument("--run", default="trial", help="New output folder name for fit, existing name for check")
    parser.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    args = parser.parse_args()
    lab = args.lab.resolve()
    if not args.run.isidentifier() or lab.is_relative_to(HERE.parent.parent):
        parser.error("Use a simple run name and put the training directory outside the game")
    data = lab / "data"
    run = lab / "experiments" / args.run
    if not run.resolve().is_relative_to(lab) or not data.resolve().is_relative_to(lab):
        parser.error("Data and experiments must stay inside the training directory")
    if args.action == "fetch":
        for trial in TRIALS:
            acquire(data, trial, allow_network=True)
            print(f"Verified {trial}")
        return
    targets, controller = run / "poses.npz", run / "controller.npz"
    if args.action == "fit":
        from retarget import retarget
        for name in TRIALS:
            acquire(data, name)
        run.mkdir(parents=True, exist_ok=False)
        retarget(data, targets)
        table = fit(targets, device=args.device, output=controller)
        score, linear = evaluate(targets, table)
        out = run / TABLE.name
        out.write_bytes(export(table).encode("ascii"))
        # Only record file names and identities. No machine paths.
        receipt = {"controller_mae": score, "three_key_mae": linear, "device": args.device,
                   "sha256": identities(run)}
        (run / "summary.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf8")
        print(f"Review {out}")
    else:
        receipt = json.loads((run / "summary.json").read_text(encoding="utf8"))
        for name, digest in identities(run).items():
            if receipt["sha256"].get(name) != digest:
                raise ValueError("Source or generated output changed since training " + name)
        with np.load(controller, allow_pickle=False) as saved:
            table = saved["motion"]
        scores = evaluate(targets, table)
        if not np.allclose(scores, [receipt["controller_mae"], receipt["three_key_mae"]]):
            raise ValueError("Review scores differ")
        check_reference(run / TABLE.name, table)
        check_reference(TABLE, table)


if __name__ == "__main__":
    main()
