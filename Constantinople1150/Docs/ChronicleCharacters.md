# The Twelfth Loaf and The Overturned Table · character workshop

Six adults belong to a fictional dispute in the streets around Hagia Sophia, around 1150. Three more join them in the exchange story. A player approaching the counter should be able to tell who works there, whose hands have handled cloth and which man mended his right knee. The evidence should be readable at arm’s length.

## Build and inspect

Run from the repository root with the [project environment](../../DEVELOPMENT.md) ready. The first command builds the six original actors with their motions and props. Add `--exchange` to include [the later cast](#at-the-exchange) or `--courier` for both the exchange and [the private letter](#the-private-letter). The build runs independently of the District map bake. The browser sheet uses the local Chronicle npm dependencies and an installed Chrome or Edge.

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

The trial updates the local preview. Run the full standard build again to restore tracked values. The generator still reads an earlier four-role trial and fills in the two later actors from the stock recipes. Capture the same views before and after an edit. Check both the relaxed pose and the widest reach. Posture changes can expose gaps that a headshot conceals.

| ID | Role | Recognition cues |
| --- | --- | --- |
| `player` | Traveller and courier, 33 | Indigo tunic with woven bands, dark beard, madder mantle and leather satchel. |
| `anna` | Baker’s sister and keeper of accounts, 37 | Linen tied at the nape, red wool, rolled cuffs, flour on her hands and ochre apron. |
| `irene` | Weaver, 51 | Cream veil and shawl, blue trim, worn fingers, bent left index, bobbin and woven sample. |
| `leon` | Porter, 28 | Russet tunic, blue sash, stubble and a sewn patch over his right knee. |
| `zoe` | Winds thread for Irene, 30 | Gathered linen behind her left ear, ochre wool and narrow blue cuffs. Leans on the gallery rail. |
| `stranger` | A voice in the crowd, 45 | Brown mantle tied over one shoulder, muted red tunic, greying beard and a swollen knuckle. Turns only briefly toward the listener. |
| `petros` | Guard in Menas’s pay, 36 | Rolled cap, auburn beard, layered sleeves, blue tunic fastened at the chest. Raises a flat hand before rushing. |
| `changer` | Menas the money changer, 59 | Pointed silver beard, dark green over a brick-red robe, lozenges sewn down each facing. Rubs the edge of a coin. |
| `maria` | Collects the washhouse wages, 35 | A banded linen wrap, plum wool and a narrow pale stripe on her sleeve. Catches the purse as it drops. |

### Portraits and hair

Use a copy of the library to compare a change under the same lights. These five sheets show the brow line in speech, an idle blink from open to shut, the scalp in profile, the mouth and jaw from below, and all six actors at 1.6 m under daylight, a strong rim and a low lamp.

```powershell
$characters = "Constantinople1150\Chronicle\Characters"
$trial = "Work\Characters\Versions\PortraitStudy"
.\.venv\Scripts\python.exe -X utf8 "$characters\build.py" --output $trial
.\.venv\Scripts\python.exe -X utf8 "$characters\check.py" --folder $trial --all-frames
.\.venv\Scripts\python.exe -X utf8 "$characters\review.py" brows eyelids hairline whiskers midshot --library $trial --output "$trial\QA"
```

* Start with the six rows in [groom.py](../Chronicle/Characters/groom.py). Arch, tail, density, left-right lift, grey fraction and lash length work together. The hair roots use the final triangle positions, skin weights and texture coordinates. Short strokes alone looked like saw teeth. Soft pigment baked into the skin under the roots helps the arch read from a distance.
* [scalp.py](../Chronicle/Characters/scalp.py) measures the skull along rays from inside the head. Adjust the hairline by angle in `LINES`, then inspect both temples, the crown and the gap beneath the head covering. Short upright hairs emphasized the edge of the cap. Curved locks that turn back over the edge break it up. [whiskers.py](../Chronicle/Characters/whiskers.py) follows the same idea around the jaw. Check the turn under the chin and leave a bare strip on either side of the lip opening when changing the stubble.
* Preserve the separate random seeds. Calling the District guides before replacing their meshes keeps the sleeve folds and weave variation stable. The measured root positions and the cheek, jaw and lid weights come from the final dressed head.
* Both rotation and translation matter for a blink. The upper lid advances up to 1.32 mm at standard height to pass over the reflected highlight. The checker welds UV duplicates to catch missing outer ear faces. With `--all-frames`, it also casts through both eyes at the open and closed phases of idle from the front and ±25°. A 0.18 mm sampling grid tests the exported eyeballs against the skin, ignoring lashes. At closure no more than 0.5% of the open area may be visible. Check the rendered lower lid and any sparkle in motion as well.

### Sculpting a face

Open the [face editor](../Chronicle/Characters/face.html) with `Develop.cmd Faces` and see the [editor guide](ChronicleFaces.md). A portrait consists of the existing adult body recipe plus fourteen small shape controls in [faces.json](../Chronicle/Characters/faces.json). Change one role at a time and keep a front, three-quarter and profile reference. Test speech in the light where that character first appears.

The controls run from −1 to 1. Zero recovers the original dressed surface. The listed ranges are brush strengths in millimetres on a 1.731 m pattern or percentages for mouth and nostril breadth. Overlapping contours and falloff mean a measured point can travel less or more than one control's nominal range. Directions use the actor’s own left. The cast ages and these individual choices are fictional. For the older adults, the cheek below the lower lid, the turn of the brow, the groove beside the nose and the upper lip were considered together. The [anatomical review of facial ageing](https://pmc.ncbi.nlm.nih.gov/articles/PMC8438644/) informed those observations. The control weights are artistic choices.

Keep an editor download under `Work/Characters`. To inspect a single role in two clean libraries, run the following from the repository root. Use `--only anna` after the first build to repeat a change on a complete library.

```powershell
$cast = "Constantinople1150/Chronicle/Characters"
$stock = "Work/Characters/Versions/OriginalHead"
$edit = "Work/Characters/Versions/ReshapedHead"
$recipe = "Work/Characters/my-faces.json"
.\.venv\Scripts\python.exe "$cast/build.py" --courier --neutral-faces --output $stock
.\.venv\Scripts\python.exe "$cast/build.py" --courier --faces $recipe --output $edit
.\.venv\Scripts\python.exe "$cast/check_faces.py" --folder $edit --faces $recipe --baseline $stock --stress
.\.venv\Scripts\python.exe "$cast/check.py" --folder $edit --all-frames
```

The optional `--faces` file overrides only the included roles. The control definitions and version must match the generator. If omitted, the stock profiles apply. `--neutral-faces` keeps each character’s existing age, proportions and expression rig but sets all fourteen offsets to zero. Both modes preserve the traveller's equipment fit and the first-person arms. The independent `face` block in the actor manifest and GLB records the origin, scale, anchors and actual profile used for that head.

[face_shape.py](../Chronicle/Characters/face_shape.py) works on neutral positions in the glTF axes. The displacement field moves the head skin, hair and the inside of the mouth consistently. Moving the skin alone let a tooth emerge through Leon’s lip at one syllable. Field 2 keeps a wider band of skin against the eyeballs through a blink. At the lip seam, two short edges meet one longer edge. An affine map across this narrow strip keeps the midpoint on the opposite segment as the corners change slope. Extending the strip back into the mouth caused some teeth to intersect the skin at the limits of the controls. A finite-difference Jacobian transforms authored normals across UV seams.

The [shape check](../Chronicle/Characters/check_faces.py) reverses the displacement, checks triangle orientation and compares joint weights, motion samples and untouched geometry against the specified baseline. Use identical body recipes and clips for both runs. With `--stress`, each role also goes through two extreme eye settings and four mouth settings using the existing blink and speech animations. These are regression poses. Still inspect your chosen recipe under the intended game lighting, including a closed mouth, full blink and open vowel.

### Comparing a conversation

[conversation.py](../Chronicle/Characters/conversation.py) sets each adult's resting aperture, glances, stronger side and two blinks per listening and speaking loop. Read `clips.talk.blinks` in seconds before the delivery tempo is applied. Both eyes meet on the same beat. The upper lids start and reopen a few milliseconds apart. The dialogue player can retarget the eyes to the listener and articulate the mouth in either language over the baked brow, cheek and lip corners.

Actors with `gaze.version` 1 use [gaze.py](../Chronicle/Characters/gaze.py). The default listening distance is 2.20 m. Each eye turns in by the angle determined by half the actual spacing between the globes. When reading a letter or weighing a purse, use `aim_at` with the real position of the held object. A shared yaw offset on both eyes made a near object look distant. Reversing the signed offsets sent the pupils apart. As the sightline dips, the upper lid rolls down over the eye. It rises more slowly on an upward glance and stops following the gaze once the lids meet.

[complexion.py](../Chronicle/Characters/complexion.py) estimates the centre of the visible opening from each fitted pair of eyelids. The iris and two unequal catchlights rotate together on the existing globe. The limbus blends into the whites over the next rings of the mesh. Keep both reflection details subtle enough for the moving light in the scene to be visible. The same module samples the district's wrinkle chart over each vertex's projected area. A single sample on a broad cheek triangle had turned tiny freckles into long, red marks.

Capture a reference before changing the recipe. After the rebuild, compare identical story times in a local viewer. Each capture needs the complete character library, the district and a local Chrome installation.

```powershell
$cast = "Constantinople1150/Chronicle/Characters"
$qa = "Work/Characters/QA"
.\.venv\Scripts\python.exe "$cast/speaker_review.py" --output "$qa/first" --motion 2.16 anna leon
# Rebuild the trial library in a separate folder, then compare.
.\.venv\Scripts\python.exe "$cast/speaker_review.py" --library Work/Characters/Versions/trial --output "$qa/second" --reference "$qa/first" --motion 2.16 --gaze anna leon
.\.venv\Scripts\python.exe "$cast/check_gaze.py" --folder Work/Characters/Versions/trial
Invoke-Item "$qa/second/index.html"
```

Use **street** to check the framing that players see. **Portrait** brings the same performance to 68 cm. **Motion** captures the opening English line at 25 fps by default. Step through the eyelid closing, contact and return. The two lines use the dawn bakery and evening exchange. The Portuguese object scenes check facial delivery while the hands hold the loaf and the torn tape. Each report saves the lines, clip IDs, facial samples, actor hashes and timestamps locally. Compare only runs with matching lines, resolution, profile and timing.

`--gaze` samples the final skinned face from the game camera, including the live listener or object tracking. Read the actor’s left eye first. **Opening** measures the tallest visible part of the eye. The two **overlap** values show how far the upper and lower lids cover the iris near the pupil centre. A negative number means a strip of white is visible there. **Iris share** gives the fraction of the opening covered by iris and pupil. The mesh is sampled in pattern millimetres at 0.2 mm intervals. Missing readings during closure are expected. The separate [gaze check](../Chronicle/Characters/check_gaze.py) tests the exported poses. Supply `--baseline` with an otherwise identical library to compare the motion of every other bone and socket.

Anna, Irene and Leon turn through the chest and raise a shoulder before presenting an open palm. A narrow stance looked relaxed in a headshot but put fingertips inside the hip bag and through Leon's sash. Bringing the forearm forward as the hand settles keeps the lower arm close. For a point, curl each finger relative to its preceding joint. Interpolating the total bend as a single wrist rotation can reverse the little finger midway through the movement.

```powershell
.\.venv\Scripts\python.exe "$cast/review.py" debate indicate remark --library Work/Characters/Versions/trial --output "$qa/second"
.\.venv\Scripts\python.exe "$cast/check_conversation.py" --folder Work/Characters/Versions/trial --all-frames
```

The latter tests the exported forearms and hands against torso panels and accessories in both directions for `idle`, `talk` and `point`. It also checks the pointing hand against itself, excluding shared webs between digits. The full pass samples each key and midpoint. The main `check.py --all-frames` tests both eyes at all four blink markers in the new clips. Earlier libraries retain the original idle check.

### Fitting a shawl to a moving sleeve

Irene’s outer wrap used to have separate front and back panels. In the raised-hand view of the torn tape, one edge turned out and showed a dark triangle. Moving it up left the cloth floating over the shoulder. [tailoring.py](../Chronicle/Characters/tailoring.py) now cuts one continuous ring. It samples the finished tunic and sleeve caps, eases the hem over each shoulder and transfers skin weights from the triangles beneath the cloth. The two long veil ends tuck inside the lighter band at the collar.

After changing the tunic or the shoulder fit, test the wrap against all of Irene’s motions in a complete trial pack.

```powershell
.\.venv\Scripts\python.exe -X utf8 "$characters\check_shawl.py" --folder $trial --all-frames
.\.venv\Scripts\python.exe -X utf8 "$characters\review.py" shawl --library $trial --output "$trial\QA"
```

The check traces finite edges of the woven wrap and its lower binding against the tunic, sleeves and hands, then repeats in the reverse direction. The longer run includes each authored key and the midpoint between keys. It does not test the inner layers against each other. Look at both side views and the back for floating corners or a loose strip below the binding. The optional check expects the new one-piece wrap.

### Speaking mouths

The cast can speak with the stock `talk` loop or with timed runtime cues. The loop has two phrase groups and several short closures. It suggests phrasing without claiming lip sync to a recording. Use `review.py vowels voice_profile` to compare the seal, a quiet syllable, a rounded vowel and the broadest opening. The second sheet looks up into the open mouth and catches exposed crowns in profile.

[mouth.py](../Chronicle/Characters/mouth.py) walks fourteen loops of the same CC0 body used for the skin. The upper path has three extra points on either side. Matching those points to the opposite segment midpoints lets the lips meet even when the corners turn. Matching by vertex height alone dragged the upper lip down with the chin. Moving rigid tooth blocks into curved guides left overlaps around the canines. The current crowns bend along the upper and lower MPFB dental guides. The existing tongue helper gets its own control and a shallow central furrow. These parts share the `Mouth` material and a single additional draw.

All three new controls rest at their parent's origin. The numbers below are local translations in glTF axis order. Multiply them by `0.001 * height / 1.731` for metres. Use a jaw value `j` near 0.14 at rest and up to 1 for a full vowel. Define `a = clamp((j - .22) / .78, 0, 1)`. Let `r` vary from −0.26 to +0.88 for spread and rounding, easing to zero below 0.27 jaw. Let `t` vary from 0 to 1 for tongue lift.

| Joint | Parent | X | Y | Z |
| --- | --- | --- | --- | --- |
| `chin` | `head` | 0 | −3.9 j | −1.3 j |
| `lip_upper` | `head` | 0 | 3.85 a | 2.83 r |
| `lip_lower` | `chin` | 0 | 3.9 j − 4.97 a | 1.3 j + 2.63 r |
| `tongue` | `chin` | 0 | 1.72 t | .41 t |

The lower control cancels jaw travel until the lips begin to part. For rounded vowels, add `[-4.42, -.43, 1.85] * r` to the left crease, reversing X for the right crease. Apply the same unit conversion to this addition. Leave the smile and brow controls intact.

[speech_check.py](../Chronicle/Characters/speech_check.py) decodes the GLB skin and joints independently. It measures interior visibility from three angles at rest, checks the widest opening and tests edges of the teeth and tongue against the actual skin. Use `check.py --all-frames` to sample every key of the conversation clip. Segment tests can find intersections missed in a front portrait. They cannot certify every point in a continuous blend between clips. Older libraries without these controls retain their original checks.

## Using the assets

The [local server](../Chronicle/serve.py) serves `/assets/characters/manifest.json` and `/assets/characters/<id>.glb`. Each manifest entry records the content hash, sizes, rest bounds and type. Actor entries include translations for the name and trade plus per-clip seconds, loop status, contact time when defined, and gait parameters. Fit the character’s visual step to the measured world speed using `timeScale = speedInMetresPerSecond / clip.speed`.

The models face +Z with +Y up, in metres. Root motion belongs to the game. Arm, head and body meshes carry `node.userData.view` in Three.js. The `eyes` node tracks the head at the midpoint of the eyes. Attach a weapon to `grip_r` at local identity. Its long axis is +Y. The `tip` and `butt` nodes give endpoints for trails, contact checks and dropped props. A matching `grip_l` socket is available.

### Fitting the traveller

Keep the indigo tunic as the base outfit. The five files in the table share the rest skeleton of their wearer. They have no clips of their own. The vest, sling, bundle and wrappings are game inventions, evidence grade **D**.

| Equipped item | Third person | First person |
| --- | --- | --- |
| Linen | Original tunic | Original sleeves |
| Quilted | `quilted.glb` | Original sleeves |
| Carrying sash | `sash.glb` over linen or `sash_quilted.glb` over padding | Out of frame |
| Hand wraps | `wraps.glb` | `wraps_view.glb` |

Call `equip(actor, equipment)` from [fittings.mjs](../Chronicle/Characters/fittings.mjs) on the world and camera actors. It shares geometry and materials, attaches selected parts to the current skeleton and returns the loaded IDs. It skips absent layers in older libraries. Keep the original bind matrix when equipping under animation. Computing a new bind pose from a raised arm makes the next stroke tear away from the wrist.

The [patterns](../Chronicle/Characters/fittings.json) let an artist vary the cloth, binding and thread, channel count, padding in metres, sash width and number of wrist turns. [The cutter](../Chronicle/Characters/fittings.py) uses the actual shirt, hand, shoulder and bag meshes. Carry the extra cut for the padded sash so the diagonal clears its toggles. The loose end bends over a keeper close to the buckle. Hanging it farther out put the staff butt through it during recovery.

Rebuilding `player` also rebuilds both views and all five pieces. Each actor and its camera model carry the seven `swatches` used to make the active build, even when a trial palette differs from the source. The `appearance` digest binds the patterns to that exact wearer. Use an alternate library to compare a trial without changing the live game.

```powershell
$characters = "Constantinople1150\Chronicle\Characters"
$trial = "Work\Characters\Versions\ochre"
Copy-Item "$characters\fittings.json" Work\Characters\ochre.json
# Edit the copy before building.
.\.venv\Scripts\python.exe -X utf8 "$characters\build.py" --fittings Work\Characters\ochre.json --output $trial
.\.venv\Scripts\python.exe -X utf8 "$characters\check.py" --folder $trial --all-frames
.\.venv\Scripts\python.exe -X utf8 "$characters\review.py" gear layers arms wrapped_view travel --library $trial --output "$trial\QA"
node --test "$characters\fittings.test.mjs"
```

The checker compares joint order and inverse bind matrices, garment and body digests, wrap topology and weighted vertices in both views. Its long pass measures shaft clearance at every paired frame and midpoint up to release. Inspect the shoulder straps in `layers` and `travel` after a body change. The clothing is skinned and may touch the mantle as the shoulder rolls. The checker cannot detect every cloth collision.

### Send a dressed model to Blender or another engine

[export_kit.py](../Chronicle/Characters/export_kit.py) copies the original selected parts into a separate folder and prepares a dressed `player.glb` and `player_view.glb`. Each dressed character has a single armature. Choose `--armor linen` or `quilted` and `--accessory none`, `sash` or `wraps`. For a trial, pass its `--library`, `--cast` and a separate `--output` under `Work/Characters/Kits`.

```powershell
$characters = "Constantinople1150\Chronicle\Characters"
$kit = "Work\Characters\Kits\quilted-sash"
.\.venv\Scripts\python.exe -X utf8 "$characters\export_kit.py" --armor quilted --accessory sash
.\.venv\Scripts\python.exe -X utf8 "$characters\check.py" --folder $kit --all-frames
.\.venv\Scripts\python.exe -X utf8 "$characters\review.py" kit --library $kit --output "$kit\QA"
& "blender" --background --factory-startup --disable-autoexec --threads 2 --python-exit-code 1 --python "$characters\check_blender.py" -- $kit
```

Use the full path to Blender if the executable is outside your shell’s search path. Import `player.glb` in a clean scene and choose the `staff_attack` action. The separate weapons attach at `grip_r`. The [Blender check](../Chronicle/Characters/check_blender.py) imports each view in a fresh background scene and poses it at 0, 0.32 and 0.55 seconds. It verifies armature modifiers and motion on every mesh. The evaluated coordinates must agree with the original bounds and vertex centroid to 1.5 mm. The test does not write a Blender file.

Keep `KIT.md`, the manifests, the source records and `Parts` with the kit. The export compares every mesh attribute, triangle, material, embedded image and animation with its originals. `Traveller.json` is included only when its appearance digest matches the built character. The [MakeHuman core assets](https://static.makehumancommunity.org/about/license.html) and [system skin sources](https://static.makehumancommunity.org/assets/assetpacks.html) are CC0. The exporter grants no new licence for the project’s own character designs, materials, garments, motion or weapons.

### First person

The same player build also writes `player_view.glb`. It contains only the arms, with a camera-relative shoulder mount and the two grip sockets. Mount it at the camera origin with its local forward aligned to the view. In Three.js, parent its root to the camera and set the root’s local Y rotation to π. Keep the camera’s world transform intact. Use a separate render layer when passing close to walls. The camera arms should not cast a second shadow over the street.

[viewmodel.py](../Chronicle/Characters/viewmodel.py) keeps the shared elbow, wrist and finger rotations through a strike, while dampening the weapon swing during locomotion. The camera clips have the same IDs, times and contact cues as the full player. An unarmed, relaxed pose normally leaves the hands below the frame. The `first` and `reach` sheets exercise the view at 67° vertical field of view and a 22 mm near plane. Check a narrower field and the game’s actual window dimensions too. Changing the near plane or FOV can crop the fingers.

### Animation cues

| Motion | Use |
| --- | --- |
| `idle`, `talk` | Looping breath, glances and gestures. The speaking motion follows a rhythm without matching recorded dialogue. |
| `interact`, `point`, `inspect` | One-shot beats with contacts at 0.79, 0.83 and 1.19 seconds. |
| `show_loaf`, `show_tape`, `show_tablet`, `show_board` | Two-handed presentation. The `hold` cue marks the clearest view from the speaking camera. |
| `cough`, `lower_tablet` | Zoe covers her mouth at 0.93 s or sends a tablet down on a line, reaching the street at 4.25 s. |
| `walk`, `run` | Two complete foot plants per loop with measured stride lengths. |
| `ready`, `guard`, `armed_walk`, `armed_run` | Looping poses for the traveller and Leon, with a right-handed grip. |
| `attack`, `heavy` | One-shot swings. The staff reaches the target at 0.32 of 0.72 seconds and 0.60 of 1.23 seconds respectively. |
| `dodge`, `hit`, `yield` | Evade, react and concede the exchange. Detach the weapon 0.45 seconds into `yield`. |
| `staff_ready`, `staff_guard`, `staff_armed_walk`, `staff_armed_run` | Two-handed stances and locomotion. Use the prefixed clip whenever the walking staff is equipped. |
| `staff_attack`, `staff_heavy`, `staff_dodge`, `staff_hit`, `staff_yield` | Two-handed actions with the same timings as the one-handed equivalents. The secondary palm releases at 0.45 s in `staff_yield`. |
| `carry`, `carry_walk`, `carry_run` | Basket hanging from the traveller’s right hand. The steps use the ordinary walk and run stride. |
| `carry_pick`, `carry_pass` | Lift from the counter at 0.80 s or pass the basket toward the gallery at 1.32 s. Both actions have a short, stationary grip at the transfer. |

`staff`, `baton` and `sword` are wooden implements. The grip divides the 1.60 m staff into a 0.50 m butt and a 1.10 m striking length. The training sword has a blunted edge. The `loaf` uses the District bakery’s own recipe.

`selvedge` is 22 cm by 4 cm before fraying. Both long edges have one blue stripe. There are five short stitches and one longer stitch along a gold diagonal. `selvedge_a` is the upper half and `selvedge_b` the lower half. They share a local origin. Align the two roots to reconstruct the clue without rotating or scaling either piece. Do not recenter each torn half independently.

### Hand pressure and fitted wraps

[handles.py](../Chronicle/Characters/handles.py) fits the traveller and Leon when the roster is baked. It compresses the visible hand weights to the same four influences used by the glTF export and solves one grasp on the right. The mirrored hand uses the same solution. It adjusts the socket centre, the direction of each finger joint and the thumb roll. It keeps finger lengths intact. The 16.94 mm fitting radius allows for the leather winding over the wood and the chords between skin vertices. The basket uses this grip too.

The first method measured a line through both fists. The line was accurate to a millimetre, yet the index finger entered the wood by nearly 11 mm. Measuring the moving skin showed where to open the grip. Looking across the palm showed a second problem. The thumb and middle finger met inside one another and the winding left a narrow gap below the little finger. Turning the thumb pad and widening the last strip of linen restored the folds.

To update a full courier trial and inspect both grips, run the following.

```powershell
.\.venv\Scripts\python.exe -X utf8 "$characters\build.py" --courier --only player leon --output $trial
.\.venv\Scripts\python.exe -X utf8 "$characters\check_handles.py" --folder $trial
.\.venv\Scripts\python.exe -X utf8 "$characters\review.py" handles grips basket_grip first --library $trial --output "$trial\QA"
```

[check_handles.py](../Chronicle/Characters/check_handles.py) samples the three practice weapons on both bodies and the traveller’s camera arms. It includes triangle centres and edges, checks individual finger contact in the ready pose and rejects a thumb crossing another finger. Negative distances indicate sampled overlap. In the fitted cast the closest skin samples ran from −0.33 to +0.58 mm over six poses, with up to 0.62 mm compression of the linen. Inspect close views after changing body or grip dimensions. The test does not simulate tissue pressure.

### Two-handed staff

Mount one staff at `grip_r`. Its second winding passes through `grip_l`, 255 mm toward the butt. [staff.py](../Chronicle/Characters/staff.py) describes a single rigid shaft, the stance underneath it, and each elbow’s path while the two grips remain attached. The spacing stays at 255 mm for both actors. The camera arms share a single change of basis during these takes. Independent offsets at the two shoulders would pull the hands apart.

Use `review.py staff paired staff_arc staff_view` to inspect the guard, hands, sweep and camera arms. Include `check.py --all-frames` after changing reach, belt pouches or release timing. It checks the rear grip at keys and between keys. It also compares the staff axis against the skinned front of the tunic, belt and pouches. The first draft cleared both elbows but struck the belt on the return stroke. Moving the hands forward earlier cured that collision. Doubling the sampling rate for the fastest two strokes kept the rear hand on the shaft between keyframes.

### A paired lesson at the exchange

[drill.py](../Chronicle/Characters/drill.py) adds ten takes to the traveller, Leon and the camera arms. This is original practice choreography for the story. It makes no claim about the instruction available to a Constantinopolitan porter. Both actors keep one rigid staff with the same 255 mm between palms. They face each other along their local +Z on level ground, separated by `mark` (1.54 m). Leave root motion to the host.

| Purpose | Clip | How to play it |
| --- | --- | --- |
| Present the outer upper sleeve | `staff_open` | Rest loop, 3.20 s. Also the start and end of each strike. |
| Enter measure | `staff_close` | Begin 1.94 m apart. Play 0.44 s while moving one root forward by `advance.distance` (0.40 m) times `u*u*(3-2*u)`, where `u` is the elapsed fraction. Reverse both for withdrawal. |
| Close the line | `staff_raise`, then `staff_cover` | Take 0.12 s to raise from open. Hold the cover with its 1.80 s loop. Play the raise backwards to open again. |
| Quick | `staff_check` to wood or `staff_touch` to sleeve | 0.72 s. Choose the branch at `decision` (0.20 s). Contact at 0.32 s. |
| Committed | `staff_press` to wood or `staff_drive` to sleeve | 1.23 s. Choose at 0.46 s. Contact at 0.60 s. |
| Yield under pressure | `staff_answer` or `staff_tagged` | On contact, start the other actor at frame zero. Each take lasts 0.54 s. The first finishes on cover and the second on open. |

Keep the same animation time when choosing a branch. Through the decision the two motions coincide. At contact, `impact.local` is a glTF position relative to the attacker's root, with `impact.receiver` and `impact.response` naming the waiting pose and recoil. Keep the camera arms attached to the camera with `eye` from the take. For a miss from 1.94 m, keep the wider spacing, finish the stroke and skip both the impact cue and response. Those motions, distances and camera offsets are specific to the training pair. Free movement in the district needs its own contact test.

The lower guard first touched the other staff exactly on cue yet the attacking shaft crossed a raised elbow several frames earlier. Raising the contact and dropping the elbow on the return made the crossing visible to both players. Even when the first static sleeve sample cleared, a single long triangle still spanned the shaft and breathing moved its edge through the wood. Check the triangle edges and all phases of the weight shift after changing sleeve cuts or arm length.

```powershell
.\.venv\Scripts\python.exe -X utf8 "$characters\build.py" --courier --only player leon --output $trial
.\.venv\Scripts\python.exe -X utf8 "$characters\check.py" --folder $trial --all-frames
.\.venv\Scripts\python.exe -X utf8 "$characters\review.py" drill drill_contact drill_reverse drill_view drill_guard drill_miss drill_step --library $trial --output "$trial\QA"
```

Use a complete trial library for those commands. [drill_check.py](../Chronicle/Characters/drill_check.py) compares both attack branches before the decision. It checks foot support during the moving step, camera edges, the two skinned upper sleeves, the ash and the ferrule. Its denser sweep covers 150 ms before to 240 ms after contact in 5 ms increments. The reported gap is a surface sample from a nearby vertex. Edge crossings are tested independently. See the review sheets from both sides after changing anatomy.

### Carrying a load

[carry.py](../Chronicle/Characters/carry.py) positions the player’s right shoulder before reaching the grip. The hand traces a smaller arc than the free hand. Swivelling the elbow back under the moving shoulder keeps the upper arm close to the ribs without swinging the load into the satchel. A separate camera mount shows the hand and the edge of the basket without tilting the loaves toward the lens. It preserves the relative elbow, wrist and finger angles.

The basket hangs from `grip_r`. The grip’s local +Y points along the handle toward the index finger. Align the basket’s +Z to this axis, keeping its +Y as close to upright as the handle allows. [BasketCarry](../Chronicle/Engine/basket-carry.mjs) adds the small pendulum motion during travel. Use the basket’s own meshes, loaves and bindings when evaluating the grip.

* For `carry_pick`, start with the basket on a 72 cm counter. The clip’s `basket.point` and `basket.axis` give its grip and bearing in **world actor local coordinates** in metres, +Y up and +Z forward. Attach at `contact`. The pickup finishes in `carry`. Reverse for unloading and detach when playback crosses the same cue.
* For `carry_pass`, begin in `carry`, pause at `hold` if needed, then detach at `contact`. The fingers open before the hand withdraws. Both files use the same timing and metadata. To place a held item in first person, sample the camera arm’s actual socket.

Use `review.py carry passing_basket basket_grip basket_view` for body, handoffs, fingers and first person. [load_check.py](../Chronicle/Characters/load_check.py) samples the decoded clothing against the bowl and checks the coiled foot as it passes the edge of the counter. Use `check.py --all-frames` for the full walk, sprint and handoffs including interpolated half steps. This is a vertex test against an approximate shell. Inspect the weave, fingers and sleeves separately. For an in-game walk, run `Tools/basket.py --only public --captures` under Chronicle, using `--library` and `--output` for a separate test cast and captures.

### At the exchange

The six original roles build by default. Add [the exchange cast](../Chronicle/Characters/exchange.json) to a separate library for rehearsals. This includes Petros, an adult guard paid by the money changer. The game can load his GLB as the player approaches the exchange. Keep the traveller and Leon resident across the encounter. The guard has no dependency on a weapon model.

```powershell
$actors = 'Constantinople1150\Chronicle\Characters'
$trial = 'Work\Characters\Versions\GuardStudy'
.\.venv\Scripts\python.exe -X utf8 "$actors\build.py" --exchange --output $trial
.\.venv\Scripts\python.exe -X utf8 "$actors\check.py" --folder $trial --all-frames
.\.venv\Scripts\python.exe -X utf8 "$actors\review.py" petros guard_face guard_detail warning rush shove shove_contact shove_pair guard_exit --library $trial --output Work\Characters\QA\GuardStudy
```

Use `build.py --only petros --output $trial` to update a complete trial. Rebuild the entire library after changing shared body or animation code. A partial build preserves other manifest entries and cannot update those files. The short belted tunic, lower leg coverings and outdoor cap draw on the [Exploring Byzantium overview of dress](https://exploringbyzantium.gr/EKBMM/Page?id=42&lang=en&level=3&name=ypomeleti&sub=545). His rolled cap, three fastenings, punched belt, auburn beard and healed nose are our character design. Petros has no official uniform. Use manuscript images with care. The [Madrid Skylitzes](https://www.sussex.ac.uk/byzantine/research/skylitzes) was made in twelfth-century Sicily and illustrates earlier events.

[charge.py](../Chronicle/Characters/charge.py) poses both hands and feet relative to a stationary root. The host controls travel and the recipient’s reaction. Read the exact seconds and positions from the GLB’s manifest entry, especially after editing height.

* Begin with `ready`. In `warning` the left palm rises to a stop at `hold` (0.49 s). Lock direction at `lock` (0.743 s), finish the 1.05 s warning, then loop `rush`. At normal playback Petros travels 2.628 m per 0.646 s cycle. Scale playback with horizontal speed.
* Start `shove` with actors facing one another about 0.94 m apart on level ground. Keep their roots within 3 cm of that separation until `contact` (0.34 s). The `palm_l` and `palm_r` sockets mark the pads. Local +Z is the pressure direction and +Y points toward the fingertips. The `impact` block gives the radius and left and right centres in actor space. The current hands reach 0.795 and 0.803 m forward, 1.286 and 1.326 m above the ground. The remaining gap to the other root allows for the depth of a clothed chest. Check the actual paired pose in `shove_pair` before changing spacing.
* On a parry, cut at contact into `stagger` (1 s). Otherwise finish the 0.78 s shove and play `recover` (0.8 s). Both return to `ready`. Use `distracted` for a glance down toward Leon’s bowl, or `stand_down` (1.75 s) to lower both hands and restore the conversational stance.

[charge_check.py](../Chronicle/Characters/charge_check.py) decodes the exported skin, measures pressure markers against palm triangles, and checks the lowest boot on planted poses through transitions. Rehearse bent and straight fingers separately. A correct palm target can still put a thumb through the receiver. When replacing the arms of a running pose, clear the old upper-body solve first. Keeping stale translations stretched the thumbs while the wrist path looked correct.

### Holding the line

The traveller uses [six empty-handed clips](../Chronicle/Characters/defence.py) on both the full body and the camera arms. Hide the weapon. Keep the traveller facing Petros while crossing the lane.

* `sidestep_l` covers 0.68 m along the actor’s +X axis in 0.515 s. `sidestep_r` covers the same distance along −X. Read the direction from `lateral` and advance the loop by the distance actually covered divided by `stride`. The trailing boot closes the stance before the leading foot opens it.
* Loop `brace` while holding the line. At the 0.34 s cue in Petros’s shove, begin `deflect` with his `stagger`, `absorbed` if he finishes the shove against raised hands, or `unbraced` for a blow to the chest. These reactions start at contact. Both raised-hand takes return to the start of the brace.
* The host moves the player backwards by 0.085, 0.245 or 0.53 m respectively. For elapsed seconds `t`, use `u = clamp(t / recoil.seconds, 0, 1)` then `recoil.distance * (1 - (1 - u) ** 3)` from the original position. The boot placements already compensate for this motion.
* To align both pairs of hands in first person, read the `eye` block from `brace`. Use local position `[lateral, height, -back]` relative to the player’s root, facing forward with `pitch` radians above the horizon. The value here is negative. Ease into that camera before contact, then hold the same pivot throughout the breathing loop. The same mount applies to the start of `deflect` and `absorbed`. Keep the world and arms cameras at the same vertical field of view, normally 67°.

Use `review.py brace sidestep defence defence_view holding_line parry pushed` with the exchange library. The first four sheets also work with the original roles. [defence_check.py](../Chronicle/Characters/defence_check.py) measures foot drift after applying the travel curves, the open sleeve edges in camera space and alignment of the hands between views. With both actors present at their authored heights it samples the opposed skin and fabric surfaces at the 0.94 m mark. On an early take, fitting the wrists left fingers passing through one another. Reducing the curl, moving the pads toward the chest and briefly extending both arms into the reaction let the hands spring apart. Rehearse a different height or a bulky overgarment in the street before changing the gameplay radius.

### Two purses, one knot

[The exchange recipes](../Chronicle/Characters/exchange.json) extend the six primary roles without overwriting a trial cast. To append all three exchange actors and both purses to a complete base library in `$trial`, run the following. To make a new library from scratch, use the full `--exchange` build above.

```powershell
.\.venv\Scripts\python.exe -X utf8 "$actors\build.py" --only petros changer maria purse_light purse_heavy --output $trial
.\.venv\Scripts\python.exe -X utf8 "$actors\check.py" --folder $trial --all-frames
.\.venv\Scripts\python.exe -X utf8 "$actors\review.py" changer changer_face maria maria_face purses catch_purse purse_hands payback coin_gesture --library $trial --output Work\Characters\QA\Exchange
```

The original cast and objects use 24 assets. The exchange brings the total to 29. A client can defer `petros`, `changer` and `purse_light` until approaching the stalls. Begin loading `maria` and `purse_heavy` when Menas sends the player down the alley. Keep the earlier `coin`, Leon and the traveller during the handoff. To tune a particular later actor, merge their entry from `exchange.json` into a copy of `cast.json` and add `--cast path/to/copy.json`. The remaining exchange actors use the tracked recipes during a full `--exchange` build.

[market_cloth.py](../Chronicle/Characters/market_cloth.py) wraps the lighter inner robe in an evergreen opening. Each line of embroidery follows the weights of the underlying folds. Maria wears a plum sleeve with a thin pale band. Her linen turns into a knot behind one ear, high enough to leave her shoulders free when lifting a load. A loose hood over a second shawl left a sharp open seam when she leaned forward. Check the fit against the moving skull and from the side whenever changing her proportions.

[purses.py](../Chronicle/Characters/purses.py) makes both purses with the same flax knot, cut ends and soft leather. The full one bulges below the string. Compare both files from the same angle and distance. The geometry is rigid during handling. The base rests at `base` on the local Y axis, and `tie` gives the grip point on the bight in glTF coordinates. These are invented story props, grade **D**. They do not establish any historical wage, purse construction or number of coins.

| Speaker | Clip | Object at `item` | Cue |
| --- | --- | --- | --- |
| Menas | `show_purse` | `purse_light` | He lifts it by the loop and takes its weight at `catch`. |
| Menas | `rub_coin` | `coin` | The index finger keeps the coin steady as the thumb moves across its edge. |
| Maria | `show_purse` | `purse_heavy` | The purse swings under the knot, the free hand catches it and both wrists drop. |
| Maria | `return_purse` | `purse_heavy` | The pinching hand opens. Pause on `hold` or take the purse from the other palm at `contact`. |

[weigh_check.py](../Chronicle/Characters/weigh_check.py) compares the upper folds and ties vertex by vertex. It checks the pressure of the supporting palm separately from the pinch. Requiring both hands to touch at all times would prevent the short drop onto Maria’s palm. Check finger clearance between hands too. A convincing coin pinch in the first take still put a knuckle through the other hand.

### Saving the bowl

Leon carries a [dented eating bowl](../Chronicle/Characters/bowl.py) on his left palm. It has a folded rim with two nicks near the flattened section. The seven small coins use our own dies. This prop and its story are inventions, grade **D**. For scale, a [Byzantine ceramic bowl in the Met](https://www.metmuseum.org/art/collection/search/463404) measures 23 cm across and 9.9 cm high. [Metalwork from Sardis, pp. 88–89](https://omphale.arthistory.wisc.edu/pdf/Sardis_M8.pdf#page=116) describes earlier hammered vessels and folded rims, especially nos. 490 and 496–497. Neither source establishes what a porter owned in Constantinople in 1150.

* Attach `coin_bowl` at Leon’s `item` socket. Loop `hold_bowl` until he needs to speak or recover. In `point_bowl` he turns toward the opening on his right. Read the index finger’s actor-local `direction` at `hold` (1.30 s).
* If Petros reaches him, keep the two roots 0.959 m apart until contact. Begin `save_bowl` at the contact cue of Petros’s shove. Apply the same backward travel as `unbraced` above. The `itemPath` entries give sampled positions and quaternions in glTF actor space before travel. The pose returns to `hold_bowl` after 1.12 s.
* Call [`toss(dish, clip, seconds)`](../Chronicle/Characters/dish.mjs) on the held instance with the active clip metadata. Two coins rise after the `release` cue at 0.08 s and rattle back into place. Call `toss(dish, null, 0)` when detaching. The function supports repeated seeks and reverse playback. No coins change hands.
* On a table the base sits at Y = 0. To cover the smaller purse, rotate it −90° about X and lift by the negative of its lowest local Z. Hide the bowl’s `contents` group, turn the bowl 180° about X and lift it by `rim`. Each coin can also move separately via the node names in `coins`.

Update an older library with `build.py --only leon coin_bowl`. Run `review.py bowl bowl_point bowl_hands save_bowl bowl_toss` and add `bowl_contact` if Petros is present. Run `node --test Constantinople1150/Chronicle/Characters/dish.test.mjs` from the repository root. In [bowl_check.py](../Chronicle/Characters/bowl_check.py) the underside and rim get separate tests. Nearest-surface distance alone missed a finger through both sides of the thin wall. Moving Leon’s wrist outward also stopped the oncoming sleeve from striking the rim before the hands met his chest.

### The private letter

Build a standalone rehearsal or use `--courier --only irene zoe stranger player letter decoy` to add the letter to a completed exchange pack. The player also builds the camera arms and five matching fittings. Subsequent partial builds keep the courier motions when the target library already contains the packets.

```powershell
$actors = 'Constantinople1150\Chronicle\Characters'
$trial = 'Work\Characters\Versions\Courier'
.\.venv\Scripts\python.exe -X utf8 "$actors\build.py" --courier --output $trial
.\.venv\Scripts\python.exe -X utf8 "$actors\check.py" --folder $trial --all-frames
.\.venv\Scripts\python.exe -X utf8 "$actors\review.py" packets readers packet_pair packet_hands packet_view packet_drop --library $trial --output 'Work\Characters\QA\Courier'
```

[packet.py](../Chronicle/Characters/packet.py) makes the two slips about 100 × 65 mm. One carries an offcut of the blue-bordered tape. Five gold stitches remain on the diagonal. Two punctures and an indentation mark the sixth. The short yellow tie holds the folds through a separate pair of holes. The substitute is a folded rag bound in undyed cord. The folds, marks, texture and ties are generated locally. Use an identity attachment at `item`. The traveller’s socket follows `hand_r` without adding a joint to either the body or the camera skeleton.

| Clip | Length | Staging |
| --- | --- | --- |
| `show_letter` | 2.40 s | Irene and the Stranger receive the note at 0.20 s. All three readers hold it up at 1.40 s. Zoe starts with both hands above the gallery rail. |
| `check_letter` | 2.00 s | The traveller looks at the stitching at 1.00 s. For first person, use the matching camera clip. |
| `pass_letter` | 1.88 s | At 1.00 s the packet crosses hands. Keep both roots facing one another at `spacing` (1.10 m), on level ground. |
| `drop_decoy` | 1.08 s | Use `decoy`. Detach at `release` (0.42 s), then integrate from `launch` without following the retreating wrist. |

For a physical handoff begin the receiver’s take at `pass_letter.contact − show_letter.receive` (0.80 s). At contact, reparent one copy of the packet from the traveller to the recipient with no local transform. Use the body models for this shot. Keep the gallery scene separate. For a thrown decoy, transform `launch.position` and `launch.rotation` by the traveller’s world transform at release. Rotate the velocity into the same frame and apply gravity along world −Y. `viewLaunch` gives the marker in the camera rig for a first-person transition. The studio’s flight uses 9.81 m/s² with no wind or impacts.

In [post_check.py](../Chronicle/Characters/post_check.py), inspect the outer faces from both sides of the packet. Averaging finger positions against a single plane missed the difference between the two folds. Checking only the exact transfer frame missed a finger entering the approaching letter. The receiving finger now opens before contact, and the test follows both hands across the transfer. The first camera pass made the clue difficult to read. Move both arms closer to the camera as one assembly by adjusting the camera mount in [post.py](../Chronicle/Characters/post.py). Independent shoulder offsets can split a two-handed hold.

For historical context see the [letter notes](ChronicleKnock.md) and the Museum of Byzantine Culture’s [guide to seals, p. 13](https://www.mbp.gr/wp-content/uploads/2022/11/Sfragides_BookEngl-1.pdf#page=13). Folding and fastening a document provide a **C** comparison. The private note, size, ties, absence of an official seal and the match to the earlier clue are **D**.

### Raising the letter to Zoe

The letter takes the reverse journey to the tablet. The high gallery and the paving beneath it are 3.301 m apart vertically. Start `lift_letter` and the traveller’s existing `pass_letter` on the same tick. Place the traveller using the position and rotation in `lift_letter.source`, relative to Zoe’s root. For the original WellHouse this gives district coordinates (−172.3479065, 164.6315819, −0.482) and a heading of 1.28277165 radians. Retain the position of the actor on the upper deck.

| Time | Motion and prop ownership |
| --- | --- |
| 0.00 s | Parent one `letter` to the traveller’s `item`. The waiting line ends where the packet will reach it. |
| 1.00 s | At `receive`, attach the packet to Zoe’s `item` with an identity transform. Draw a 1.35 mm radius line from `rope` to `letter.cord`, updating both endpoints after the mixer. |
| 1.125–4.35 s | Zoe hauls the packet up in eight pulls. The clip animates the top of the line and the packet separately. The `pulls` cues mark the changing grip. |
| 4.65 s | At `release`, remove the line. Zoe now holds the packet by the edge and turns it upright. Keep it attached. |
| 5.45 s | At `hold`, switch to `show_letter` at zero. The reading pose, packet and line socket match. |

[haul.py](../Chronicle/Characters/haul.py) integrates the horizontal swing and the rotation as the packet settles beneath the off-centre knot. The grip holding the line changes on each stroke. Leaving the top socket fixed to the original hand would pull the line across the other fingers. An animation channel on the existing `rope` node allows the guide to pass from hand to hand without changing the skeleton. The simplified straight line omits the loose tail. The first movement study put the lower sleeve 6.4 mm into the rail. Swinging the elbow outward as the next hand reaches down cleared the beam while preserving the incoming grip.

To extend an existing letter build, run the following from the repository root. The earlier `--courier` commands already include this take.

```powershell
.\.venv\Scripts\python.exe -X utf8 "$actors\build.py" --courier --only zoe letter --output $trial
.\.venv\Scripts\python.exe -X utf8 "$actors\check.py" --folder $trial --all-frames
.\.venv\Scripts\python.exe -X utf8 "$actors\review.py" haul haul_transfer haul_grip haul_read --library $trial --output 'Work\Characters\QA\Gallery'
```

[haul_check.py](../Chronicle/Characters/haul_check.py) checks the traveller’s release against the rising packet, the knot position in the yellow thread, line tension, grip changes and the transition to reading. Compare all four sheets before moving the gallery, either actor or the tie. The high delivery and cord are **D** story inventions.

### The three lookouts

The buyer hires three private lookouts. Their occupations, clothes and actions are **D** reconstruction for the story. These adults have no official uniforms. The gate lookout wears a rust-coloured tunic, braided wool over his belt and a cropped grey beard. On the lane, look for an indigo mantle, linen wrap and a hand raised near the toggle. The younger runner at the port wears a pale tunic with rolled sleeves and a faded blue headband. [courier.json](../Chronicle/Characters/courier.json) holds their measurements and dyes. [lookouts.py](../Chronicle/Characters/lookouts.py) makes their clothing, hair and weathered skin.

A complete `--courier` library has 34 assets. To extend a pack that already has the letter and the exchange, keep the same `$actors` and `$trial` as above and run the following commands.

```powershell
.\.venv\Scripts\python.exe -X utf8 "$actors\build.py" --courier --only watch_gate watch_lane watch_port --output $trial
.\.venv\Scripts\python.exe -X utf8 "$actors\check.py" --folder $trial --all-frames
.\.venv\Scripts\python.exe -X utf8 "$actors\review.py" watch watch_face watch_cloth watch_gait watch_signal watch_search watch_contact watch_pair watch_reach watch_stagger --library $trial --output 'Work\Characters\QA\Patrol'
```

| Clip | Direction for staging |
| --- | --- |
| `brisk` | Walk at 1.780, 1.914 or 2.094 m/s for gate, lane or port respectively. Sample the loop by distance travelled divided by `stride`. |
| `signal` | Raise an open hand. The palm is up at 0.55 s and lowers by 1.10 s. |
| `search` | The eyes lead a head turn to either side, with pauses near 0.56 s and 1.86 s. The person on the lane looks the other way first. Loop every 2.60 s. |
| `reach` | Begin 0.820 m apart, face to face on level ground. Hold the traveller on `brace` at frame zero. The palm meets the near forearm at 0.42 s. Leave the roots still. If the traveller misses the deflection, release at 0.50 s and finish at 0.90 s. |
| `stagger` | Cut at `reach.contact` to the first frame. Both hands, the head, hips and feet match. The lookout takes a step back and recovers over 1.00 s. Keep the root in place. |

The `impact` record contains the contact point and palm normal in the lookout’s local frame. The two older lookouts press near the base of the little finger. The runner uses the base of the thumb. If changing their height or the traveller’s sleeves, retune `FITTED` in [watch_motion.py](../Chronicle/Characters/watch_motion.py). The first three numbers give the palm target in metres, ordered as lateral distance, forward distance and height. The final offset is in millimetres in the hand frame. A spot check on the wrists missed thumb overlap. [watch_check.py](../Chronicle/Characters/watch_check.py) reads the exported pressure sockets, then samples the approaching hands and cuffs against the posed traveller, including equipped wrist wraps and quilted armour when present. With `--all-frames` it includes halfway poses and the withdrawal on a deflection. Check `watch_contact` from both sides as the ray samples cannot rule out every triangle intersection.

Two close views helped make the poses readable. The lane lookout first looked alarmed even when still. Her visible eye opening was 8.8 mm high, so [performance.py](../Chronicle/Characters/performance.py) lowers her upper lids toward 7.4 mm while preserving full closure on a blink. Under the raised arm a bright patch appeared where skinning rotated the underside of a sleeve toward the rim light. The `fit_sleeve` step uses the surface of the raised sleeve to correct the shading across the stretched fold. It leaves the sewn edge and skin weights intact. Compare `watch_cloth` against `watch_signal` in a full-length shot.

### Defending the letter

Use [catch_player.py](../Chronicle/Characters/catch_player.py) for the courier and keep the Table reactions for Petros. At a lookout’s 0.42 s `reach.contact`, start the corresponding player or camera clip on its first frame. Both roots stay at the same marks, 0.820 m apart. Hold the `brace` camera mount in `eye` throughout. The traveller can move off after 0.48 s of reaction time. When still, let the take finish.

| Result | Traveller | Lookout at contact | Rear step | Feet reset | Duration |
| --- | --- | --- | --- | --- | --- |
| Turned | `catch_deflect` | Cut directly to `stagger` | 58 mm | 0.45 s | 0.70 s |
| Blocked | `catch_absorbed` | Finish `reach` | 114 mm | 0.45 s | 0.75 s |
| Broken | `catch_unbraced` | Finish `reach` | 173 mm | 0.73 s | 0.90 s |

The values come from `step`, `recover` and `seconds`. The step belongs to the rear foot. Applying it to the actor moves the planted foot along the street. The first two reactions finish in `brace`. In a broken defence, the traveller starts with both hands up and lowers them as the coat settles.

The Table motions assume that the game moves the player’s root backwards. With stationary roots the earlier unbraced version moved the upper spine about 160 mm **towards** the lookout after 0.18 s and the hands jumped on contact. The courier clips begin on the same brace, bend the struck elbow and draw the left shoulder back before the rear foot moves. At 0.18 s the upper spine has moved about 54, 94 and 127 mm away in the respective takes.

To update a complete courier trial and compare all three responses, run the following.

```powershell
.\.venv\Scripts\python.exe -X utf8 "$actors\build.py" --courier --only player --output $trial
.\.venv\Scripts\python.exe -X utf8 "$actors\check.py" --folder $trial --all-frames
.\.venv\Scripts\python.exe -X utf8 "$actors\review.py" catch_contact catch_camera catch_turn catch_block catch_drop catch_wraps --library $trial --output 'Work\Characters\QA\Defence'
```

[catch_check.py](../Chronicle/Characters/catch_check.py) samples both exported skeletons on one clock. With `--all-frames` it tests 61 instants across each of nine pairings, including the fitted sleeves when available. The closest sampled contact in the initial courier trial was 0.13 mm. This is a clearance estimate at sampled vertices. Inspect the thumb and palm from the opposite side as well. [defence_check.py](../Chronicle/Characters/defence_check.py) compares the mounted first-person arms with the full rig at each key and bounds interpolated differences to half a millimetre.

### Presenting a clue

Read `socket`, `props` and `hold` from the selected clip in the actor’s manifest entry. Each take begins with the object already in the hands below chest height, lifts it toward the listener, then lowers it. Attach a fresh copy of a compatible prop at the `item` socket with zero translation, identity rotation and unit scale. Keep it hidden while fading in from another motion. Pause at `hold` in seconds, resume on player input and detach before the next gesture. Mixing two different grips can let an otherwise constrained hand pass through the article.

| Resident | Compatible take and article | Hold |
| --- | --- | --- |
| Anna | `show_loaf` with `loaf` | 1.20 s |
| Anna, Irene, Leon, Stranger | `show_tape` with either half or the joined `selvedge` | 1.10 s |
| Irene, Zoe | `show_tablet` with `tablet` | 1.30 s |
| Irene, Zoe | `show_board` with `board` | 1.40 s |
| Irene, Zoe, Stranger | `show_letter` with `letter` on courier builds | 1.40 s |

Use `review.py presentation passing pinch` for the listener’s view from 1.6 metres, a side view while lifting and close-ups of the fingers. A joint marker reaching the right position can still leave a visible gap between the thumb pad and a prop. [contact.py](../Chronicle/Characters/contact.py) skins the exported hand vertices, moves them into the article’s frame and casts short rays against its actual triangles. By default the verifier checks both endpoints and the held pose. Use `check.py --all-frames` to test every exported presentation sample after changing a grip or the shape of the hands. Neither check covers interpolated poses or blends between clips.

### Zoe’s gallery and the game on the table

The two late voices have their own performances in [residents.py](../Chronicle/Characters/residents.py). `well` in the story uses `zoe`. `milion` uses `stranger` only after the tablet comes down, while the player can still answer him. Run `review.py witnesses gallery milion` to inspect both people, including the new shoulder cloth in [occupations.py](../Chronicle/Characters/occupations.py). Let the Stranger turn through his own clips. Spinning the root to face the listener undermines the guarded glance.

Stand Zoe at local `(0, 1.355, H)` in the [Well House frame](../District/Tools/domestic.py) facing out along local +Y. In District metres this gives `(−172.1635655, 165.7266257, 2.819)` at a heading of 4.4243643 radians. Keep that heading fixed. In actor space the [cedar rail](../District/Tools/neighbours.py) is 350 mm forward, 163 mm deep and 999 mm high. Raising the hand bones by the rail height left the palm inside the beam. The current reach takes account of the thickness of the skin and the rolled sleeve. Compare the actual exported hand and sleeve vertices with the rail using `check.py --all-frames`.

For the delivery, use `lower_tablet` with a `tablet` at the `item` socket. Draw a cylinder between the actor’s `rope` socket and the tablet’s `cord` node, taking both world positions after updating animation. The clip’s `line` metadata gives these names and a 2 mm radius. [descent.py](../Chronicle/Characters/descent.py) integrates a damped pendulum as the line pays out. Hold at 4.25 s with the tablet hinge approximately 2.05 m below the actor’s feet. Remove the line and item when the listener accepts them. The camera may follow the item without simulating the line again. Check `review.py lowering feeding` for the vertical travel and finger contact.

Use `review.py tablet coin board dice figs` to inspect the portable pieces. Each prop has an `inspect` suggestion in the manifest. `size` gives the vertical span in metres at the pivot, `yaw` and `pitch` are degrees from a camera on +Z. Enlarge the span to fit the horizontal bounds in a narrow window. A `displayNormal` of +Z presents the face to the viewer. The figs and loaf stand on a horizontal surface and are easiest to read looking down toward their +Y side.

* `tablet` pivots on the hinge, with a `cord` attachment at the loop above the leaves. Two copper pieces hang below. The question cut in the wax asks what the emperor threw. The separate `coin` is a hand-drawn impression with an uneven rim, a monogram and an offset reverse die.
* `board` faces the camera. Rotate it −90° about X to put it on the table in Three.js, with its pivot 30 mm above the surface. It follows [the District’s WellHouse game](../District/Tools/domestic.py#L335). The manifest lists each of the fourteen occupied points under `stacks`. Each stack has a node such as `stack_light_06` whose children can move as individual pieces. Call `board.attach(piece)` to reparent a checker while preserving its world pose. The thirty checkers use two shared meshes.
* `die_1`, `die_2` and `die_3` rotate about their centres. They show 2, 6 and 5. The manifest’s `faces` maps die-local directions to the numbers. The test counts the separate dark pips facing up after all node transforms. This catches an incorrect orientation even if the manifest still describes the intended throw.
* `figs` puts five dried figs on a shallow dish. Approach the cut fruit from above to see the seeds.

## Why these checks matter

* [kit.py](../Chronicle/Characters/kit.py) stages the District output root under `Work/Characters/Cache` and verifies the committed body and portrait hashes. A missing or altered Git LFS input should fail before the cast is rebuilt. Start a fresh Python process when switching between District and Chronicle generators.
* [costume.py](../Chronicle/Characters/costume.py) and [tailoring.py](../Chronicle/Characters/tailoring.py) retain the city’s body, hair, garment and portrait methods. A separate collar produced a visible ledge across the chest in profile. The revised yoke shares a 36-vertex seam with each sleeve. Both sides carry identical skin weights, so the seam stays closed as the clavicle moves. Check the `shoulders` sheet for the full overhead swing. Keep the traveller’s tunic intact under the mantle. A cutaway visible from a low camera spoiled the downswing.
* The `apron` sheet catches distracting highlights in Anna’s workwear. Raised chalk marks looked like slits in the linen. The flour now fades into the fabric as part of its colour.
* The gallery take exposed a false contact report. A grazing ray through the open end of the stylus hit an inside face although the testing finger lay outside its bounds. The signed gap now checks the bounding box of the specific mesh hit by the ray. The same test keeps real contact checks on the leaves and fingers.
* [drape.py](../Chronicle/Characters/drape.py) evaluates the moving leg envelope for each sampled pose. Eight rigid skirt levers let a knee pass through the cloth on a lunge. The revised rings share their weights with the trim and apron. They are a deterministic approximation of cloth and have no runtime collision solver.
* [performance.py](../Chronicle/Characters/performance.py) keeps the palm on the weapon while the elbow changes sides of the swing. A straight cross-palm socket forced a severe wrist bend. Canting the shaft and swivelling the elbow keeps the butt clear. A fixed ankle skated as the heel rose, so the gait tracks the forefoot during push-off and measures the actual outsole.
* [forearm.py](../Chronicle/Characters/forearm.py) spreads palm rotation across two additional controls per arm. Twisting the hand alone collapsed the skin near the cuff during a strike. Check `review.py impact grips first` from both camera positions. The light swing now sweeps from the outside, while the heavy swing loads above the shoulder. Both bring the elbow below the shoulder at contact.
* [gltf.py](../Chronicle/Characters/gltf.py) changes from the District basis exactly once. The axis reflection also changes the triangle winding and quaternion vector components. It keeps the strongest four influences and rounds their weights to a sum of 255. Longer rigs use 16-bit joint indices where necessary.
* [check.py](../Chronicle/Characters/check.py) reads the exported GLBs back independently, including the inverse bind transforms and all clip samples. It checks the hierarchy, geometry, hashes, normals, loop closure, loaded foot travel, staff reach, wrist angle and exact reconstruction of the torn tape. Its staff clearance test compares the shaft to the limb centre line. Inspect the actual sleeve and fingers in the browser as well.
* [review.mjs](../Chronicle/Characters/review.mjs) samples the real Three.js animations under a shared light rig. Studio light and stock gestures cannot establish in-game readability. Test the city in sun and shade, approach each speaker from the side and release the controls mid-swing.

## Sources and uncertainty

The [project credits](../CREDITS.md) identify the CC0 MakeHuman / MPFB geometry, joints, weights, face targets and skin data. The [body manifest](../District/Art/PublicDomain/Body/source.json), [portrait hashes](../District/Art/PublicDomain/Body/Portraits.json) and [upstream terms](../District/Art/PublicDomain/Body/LICENSE.md) travel with those inputs. The character build uses those data through the project’s existing District generators. The poses, workwear adjustments and story props live here as editable recipes.

Using the [project’s evidence scale](../../PROJECT_SCOPE.md), working tunics, leg coverings and head wraps are **C** by analogy. The [Exploring Byzantium clothing essay](https://exploringbyzantium.gr/EKBMM/Page?id=42&lang=en&level=3&name=ypomeleti&sub=545) discusses garment types and occupational differences. Anna Muthesius compares short work tunics and longer dress in manuscript evidence in [Textiles and Dress in Byzantium, p. 165](https://www.austriaca.at/0xc1aa5572%200x00178c52.pdf#page=7). These references inform silhouette and coverage. The precise dyes, seams, satchel, repairs, exercise weapons, people and incident are **D**, invented for play. The tape is a story device. No source establishes that a bakery on this street used that method of distributing bread.

The [Ashmolean’s HCR53211](https://hcr.ashmus.ox.ac.uk/coin/hcr53211) is **A** for a 16 mm copper tetarteron with a monogram and imperial regalia. The catalogue places its mint at Thessalonike and gives a tentative date of 1143–1152. The game’s simplified die designs, wear, two coins on the cord and the value attached to them in this story are **D**. No mint location or transaction on this street can be inferred from that specimen.

[The Met’s Coptic writing tablets](https://www.metmuseum.org/art/collection/search/473393) are an earlier comparison from 500–700. The recessed wooden leaves, wax and stylus inform our prop by analogy, **C**. Its lacing, lettering and message are **D**. The board follows the District team’s interpretation of Agathias, *Greek Anthology* 9.482. Its materials, points, game state and presence on this table are conjectural, **D**. [objects.py](../Chronicle/Characters/objects.py) generates the geometry, lettering, textures and coin relief locally.
