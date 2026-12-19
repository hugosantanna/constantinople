# The Twelfth Loaf · character workshop

The four adults belong to a fictional dispute in the streets around Hagia Sophia, around 1150. A player approaching the counter should be able to tell who works there, whose hands have handled cloth and which man mended his right knee. The evidence should be readable at arm’s length.

## Build and inspect

Run from the repository root with the [project environment](../../DEVELOPMENT.md) ready. The first command builds every actor, motion and prop. It can run independently of the District map bake. The browser sheet uses the local Chronicle npm dependencies and an installed Chrome or Edge.

```powershell
.\.venv\Scripts\python.exe -X utf8 Constantinople1150\Chronicle\Characters\build.py
.\.venv\Scripts\python.exe -X utf8 Constantinople1150\Chronicle\Characters\check.py
.\.venv\Scripts\python.exe -X utf8 Constantinople1150\Chronicle\Characters\review.py cast heads activity attack grips tape
```

The build writes self-contained glTF 2.0 files and a manifest to `Work/Characters`. Keep these generated files and the `QA` screenshots out of Git. The browser sheet is also available at [the local review page](http://127.0.0.1:11500/Characters/review.html?plate=cast) when the Chronicle server uses the default port.

Use `review.py all` for every fixed camera. Use `--channel msedge` on an Edge workstation, or `--scale .6` for a quick silhouette check. Pass `--output Work/Characters/QA/before` to retain a baseline.

### Change one actor

Edit [cast.json](../Chronicle/Characters/cast.json) or copy it to an ignored location to compare experiments. Heights are metres. Boot and hem heights refer to the standard pattern before scaling to the wearer. Dyes and iris colours use sRGB hex. The three form weights sum to one. The named head targets belong to the existing adult shape library. The `gait` multiplier changes cadence, and `gesture` changes the amplitude of conversation.

```powershell
Copy-Item Constantinople1150\Chronicle\Characters\cast.json Work\Characters\trial.json
# Edit the copy, then rebuild just the role being reviewed.
.\.venv\Scripts\python.exe -X utf8 Constantinople1150\Chronicle\Characters\build.py --cast Work\Characters\trial.json --only irene
.\.venv\Scripts\python.exe -X utf8 Constantinople1150\Chronicle\Characters\review.py heads acting profile
```

The trial updates the local preview. Run the full standard build again to restore tracked values. Capture the same views before and after an edit. Check both the relaxed pose and the widest reach. Posture changes can expose gaps that a headshot conceals.

| ID | Role | Recognition cues |
| --- | --- | --- |
| `player` | Traveller and courier, 33 | Indigo tunic with woven bands, dark beard, madder mantle and leather satchel. |
| `anna` | Baker’s sister and keeper of accounts, 37 | Linen tied at the nape, red wool, rolled cuffs, flour on her hands and ochre apron. |
| `irene` | Weaver, 51 | Cream veil and shawl, blue trim, worn fingers, bent left index, bobbin and woven sample. |
| `leon` | Porter, 28 | Russet tunic, blue sash, stubble and a sewn patch over his right knee. |

## Using the assets

The [local server](../Chronicle/serve.py) serves `/assets/characters/manifest.json` and `/assets/characters/<id>.glb`. Each manifest entry records the content hash, sizes, rest bounds and type. Actor entries include translations for the name and trade plus per-clip seconds, loop status, contact time when defined, and gait parameters. Fit the character’s visual step to the measured world speed using `timeScale = speedInMetresPerSecond / clip.speed`.

The models face +Z with +Y up, in metres. Root motion belongs to the game. Arm, head and body meshes carry `node.userData.view` in Three.js. The `eyes` node tracks the head at the midpoint of the eyes. Attach a weapon to `grip_r` at local identity. Its long axis is +Y. The `tip` and `butt` nodes give endpoints for trails, contact checks and dropped props. A matching `grip_l` socket is available.

### First person

The same player build also writes `player_view.glb`. It contains only the arms, with a camera-relative shoulder mount and the two grip sockets. Mount it at the camera origin with its local forward aligned to the view. In Three.js, parent its root to the camera and set the root’s local Y rotation to π. Keep the camera’s world transform intact. Use a separate render layer when passing close to walls. The camera arms should not cast a second shadow over the street.

[viewmodel.py](../Chronicle/Characters/viewmodel.py) keeps the shared elbow, wrist and finger rotations through a strike, while dampening the weapon swing during locomotion. The camera clips have the same IDs, times and contact cues as the full player. An unarmed, relaxed pose normally leaves the hands below the frame. The `first` and `reach` sheets exercise the view at 67° vertical field of view and a 22 mm near plane. Check a narrower field and the game’s actual window dimensions too. Changing the near plane or FOV can crop the fingers.

### Animation cues

| Motion | Use |
| --- | --- |
| `idle`, `talk` | Looping breath, glances and gestures. The speaking motion follows a rhythm without matching recorded dialogue. |
| `interact`, `point`, `inspect` | One-shot beats with contacts at 0.79, 0.83 and 1.19 seconds. |
| `walk`, `run` | Two complete foot plants per loop with measured stride lengths. |
| `ready`, `guard`, `armed_walk`, `armed_run` | Looping poses for the traveller and Leon, with a right-handed grip. |
| `attack`, `heavy` | One-shot swings. The staff reaches the target at 0.32 of 0.72 seconds and 0.60 of 1.23 seconds respectively. |
| `dodge`, `hit`, `yield` | Evade, react and concede the exchange. Detach the weapon 0.45 seconds into `yield`. |

`staff`, `baton` and `sword` are wooden implements. The grip divides the 1.60 m staff into a 0.50 m butt and a 1.10 m striking length. The training sword has a blunted edge. The `loaf` uses the District bakery’s own recipe.

`selvedge` is 22 cm by 4 cm before fraying. Both long edges have one blue stripe. There are five short stitches and one longer stitch along a gold diagonal. `selvedge_a` is the upper half and `selvedge_b` the lower half. They share a local origin. Align the two roots to reconstruct the clue without rotating or scaling either piece. Do not recenter each torn half independently.

## Why these checks matter

* [kit.py](../Chronicle/Characters/kit.py) stages the District output root under `Work/Characters/Cache` and verifies the committed body and portrait hashes. A missing or altered Git LFS input should fail before the cast is rebuilt. Start a fresh Python process when switching between District and Chronicle generators.
* [costume.py](../Chronicle/Characters/costume.py) and [tailoring.py](../Chronicle/Characters/tailoring.py) retain the city’s body, hair, garment and portrait methods. A separate collar produced a visible ledge across the chest in profile. The revised yoke shares a 36-vertex seam with each sleeve. Both sides carry identical skin weights, so the seam stays closed as the clavicle moves. Check the `shoulders` sheet for the full overhead swing. Keep the traveller’s tunic intact under the mantle. A cutaway visible from a low camera spoiled the downswing.
* [drape.py](../Chronicle/Characters/drape.py) evaluates the moving leg envelope for each sampled pose. Eight rigid skirt levers let a knee pass through the cloth on a lunge. The revised rings share their weights with the trim and apron. They are a deterministic approximation of cloth and have no runtime collision solver.
* [performance.py](../Chronicle/Characters/performance.py) keeps the palm on the weapon while the elbow changes sides of the swing. A straight cross-palm socket forced a severe wrist bend. Canting the shaft and swivelling the elbow keeps the butt clear. A fixed ankle skated as the heel rose, so the gait tracks the forefoot during push-off and measures the actual outsole.
* [gltf.py](../Chronicle/Characters/gltf.py) changes from the District basis exactly once. The axis reflection also changes the triangle winding and quaternion vector components. It keeps the strongest four influences and rounds their weights to a sum of 255. Longer rigs use 16-bit joint indices where necessary.
* [check.py](../Chronicle/Characters/check.py) reads the exported GLBs back independently, including the inverse bind transforms and all clip samples. It checks the hierarchy, geometry, hashes, normals, loop closure, loaded foot travel, staff reach, wrist angle and exact reconstruction of the torn tape. Its staff clearance test compares the shaft to the limb centre line. Inspect the actual sleeve and fingers in the browser as well.
* [review.mjs](../Chronicle/Characters/review.mjs) samples the real Three.js animations under a shared light rig. Studio light and stock gestures cannot establish in-game readability. Test the city in sun and shade, approach each speaker from the side and release the controls mid-swing.

## Sources and uncertainty

The [project credits](../CREDITS.md) identify the CC0 MakeHuman / MPFB geometry, joints, weights, face targets and skin data. The [body manifest](../District/Art/PublicDomain/Body/source.json), [portrait hashes](../District/Art/PublicDomain/Body/Portraits.json) and [upstream terms](../District/Art/PublicDomain/Body/LICENSE.md) travel with those inputs. The character build uses those data through the project’s existing District generators. The poses, workwear adjustments and story props live here as editable recipes.

Using the [project’s evidence scale](../../PROJECT_SCOPE.md), working tunics, leg coverings and head wraps are **C** by analogy. The [Exploring Byzantium clothing essay](https://exploringbyzantium.gr/EKBMM/Page?id=42&lang=en&level=3&name=ypomeleti&sub=545) discusses garment types and occupational differences. Anna Muthesius compares short work tunics and longer dress in manuscript evidence in [Textiles and Dress in Byzantium, p. 165](https://www.austriaca.at/0xc1aa5572%200x00178c52.pdf#page=7). These references inform silhouette and coverage. The precise dyes, seams, satchel, repairs, exercise weapons, people and incident are **D**, invented for play. The tape is a story device. No source establishes that a bakery on this street used that method of distributing bread.
