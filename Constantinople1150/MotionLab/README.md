# Motion Lab for the Bell Vault

A resident should load a strike from the feet, put the blade where the player aimed, then carry that weight into the next decision. Six small motion curves help [the Unreal pose solver](../District/Source/Regia/YardSwing.inl) do that. The [playtest](../Docs/BellVault.md) and the shipped game need only the checked-in [curve table](../District/Source/Regia/DelveMotionSet.inl). Training is an optional, offline authoring step.

## Reproduce the controller

Use 64-bit CPython 3.10 in this directory. Set `$lab` to private scratch storage outside the checkout. This example prepares a Windows GPU run. The lab uses the graphics driver already on the machine. On a CPU-only host replace `cu128` with `cpu` and select `--device cpu`. Different accelerators or math libraries can change rounding. Keep a new candidate private until the comparison passes.

```powershell
$lab = Join-Path $HOME 'RegiaMotion'
py -3.10 -m venv "$lab/py310"
$py = "$lab/py310/Scripts/python.exe"
& $py -m pip install --index-url https://download.pytorch.org/whl/cu128 torch==2.10.0
& $py -m pip install -r requirements.txt
& $py -B -m unittest -v test_motion
& $py -B lab.py fetch --lab $lab
& $py -B lab.py fit --lab $lab --run first --device cuda
& $py -B lab.py check --lab $lab --run first
```

Only `fetch` accesses the motion archive. It checks the five recorded digests and leaves existing files intact. For an offline machine put the original BVHs under `data` in the lab directory. Each `fit` needs a fresh run name. It saves the retarget, learned weights, exported text and a receipt under `experiments/<run>`. The checker verifies input and output hashes, recomputes validation error and compares the regenerated table byte for byte with the game. A deliberate retrain that changes the values will flag the final comparison. Inspect the new result before promoting it. Keep raw captures, checkpoints and generated reports outside Git.

## Where the movement comes from

| Gesture | Recorded examples | Resident use |
| --- | --- | --- |
| Cut and Back | [02_08](https://mocap.cs.cmu.edu/search.php?subjectnumber=2) | Opening diagonal and returning cut with one hand |
| Sweep and Across | [02_07](https://mocap.cs.cmu.edu/search.php?subjectnumber=2) | Two hands on a long blade or staff |
| Drop | [79_01](https://mocap.cs.cmu.edu/search.php?subjectnumber=79) and [80_71](https://mocap.cs.cmu.edu/search.php?subjectnumber=80) | Overhead work strokes supply weight transfer for finishers and heavy blows |
| Drive | [02_09](https://mocap.cs.cmu.edu/search.php?subjectnumber=2) | Lead-hand extension. The spear point follows an authored thrust |

The [CMU Graphics Lab Motion Capture Database](https://mocap.cs.cmu.edu/) was funded by NSF EIA-0196217. CMU permits inclusion in commercial projects and prohibits direct resale of its motion data, including converted copies. See [the conversion mirror](https://github.com/una-dinosauria/cmu-mocap/tree/09a07f54f3bbb58797325f009282d0b2048a2871) for Bruce Hahne's cgspeed BVH conversion and [the pinned manifest](sources.json) for precise file identities. No raw clip or third-party game asset is bundled.

1. [capture.py](capture.py) removes the reference pose, runs forward kinematics with the source axes and scales to the resident leg length. [reference.py](reference.py) pairs five source frame indices with phases 0, 0.45, 1, 1.32 and 2. Those mark start, load, estimated hand-speed peak, follow-through and recovery. The recordings have no collision event or weapon marker. The estimated peak is a proxy. BVH indices include interpolated rows, so we avoid inferring real sword speed from them.
2. [retarget.py](retarget.py) solves a reference adult in [MuJoCo](https://github.com/google-deepmind/mujoco) with [Mink](https://github.com/kevinzakka/mink) and DAQP. Soft targets guide centre of mass, ankles, elbows, hands, pelvis and ribs. This is kinematic retargeting. Proxy masses are illustrative. It cannot prove dynamic balance or boot clearance on the finished mesh.
3. [train.py](train.py) fits a small [PyTorch](https://github.com/pytorch/pytorch) network to gesture and phase. Six action labels share two 64-unit layers. The loss favours motion near contact and also follows differences between adjacent poses. It penalises rapid changes in those differences. Run 1,200 optimiser steps with seed 1150. Sample 21 knots for each gesture, round to hundredths and test the cubic interpolation used by [DelveGesture.h](../District/Source/Regia/DelveGesture.h).
4. Unreal combines the learned channels with authored weapon arcs, accepted travel, target height, guard result and the resident's two-hand solve. Pelvis and wrist positions, elbow height relative to the pelvis, lateral balance shift and off-hand brace are centimetres. Hip and chest rotation, forward lean and bank are degrees. The combat clock owns the hit. Player input, damage, movement and opponent selection never wait for inference.

## Evidence and limits

In the Windows CUDA run, 16 examples fitted the controller and seven were reserved for validation. The split checks complete source-frame spans including the smoothing filter. The same actors and recordings appear in both sets. We used these examples while tuning. They give a regression check, with no claim of generalisation to other performers. The proxy's 95th percentile grip error was 1.76 cm. The worst grip error was 2.68 cm.

| Validation measure | Three keys | Mean of aligned examples | Fitted table |
| --- | ---: | ---: | ---: |
| Mean absolute error scaled by typical channel range | 0.4266 | 0.3468 | 0.3472 |
| Average norm of the scaled second difference | | 0.0502 | 0.0301 |
| Largest norm of the scaled second difference | | 0.3326 | 0.1112 |

The fitted table gives up a small amount of point accuracy against the mean for smoother changes of direction. The second difference measures the curves at 49 uniform phase samples. It cannot predict every change of direction at game speed. A first fit using a robust pose loss lost more accuracy. We kept the squared loss with motion and curvature terms. Increasing wrist tracking weight also reduced visible reach errors on the proxy.

For a new gesture keep a complete validation window separate from the fitting examples, then update the curve order and native reader together. Verify the table and source manifest with `python -B ../verify.py`. Compare a single enemy and a crowd, a low hound, a guard, an interrupted cut and a turn back toward the camera using [the motion review](../Docs/BellVaultReview.md). Preserve attack and impact event times. Reject a smoother numerical result if a hit now reads late, an elbow snaps or a planted foot drifts.
