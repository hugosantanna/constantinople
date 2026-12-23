# Rosette longsword · development study

Open the [packed Blender 5.3 master](../../Art/Original/Studies/Longsword/Rosette.blend). Change **Scene** to compare the two lengths. Use the left and right arrow keys on frames 1–7 for seven camera views, **F12** to render and **Numpad 0** to leave the camera. The blade, crossguard, grip and wheel are separate solids. The lower detail collections have their own geometry. Keep them in step when editing.

| Scene | Overall length | Left hand relative to pivot | Intended use |
| --- | ---: | ---: | --- |
| Reference | 127 cm | −10.4 cm | Match the five [concept views](../../Art/Original/Studies/Longsword/Prompt.md) |
| Regia | 143.25 cm | −25.5 cm | Preserve the existing two-handed pose and reach |

The camera projections disagree slightly. The long view governs the taper, the hilt view governs the eight-petal brass relief and faceted guard, and the oblique views inform thickness. Dimensions are inferred. Both lengths are original fictional equipment, evidence grade D. The studio and the procedural finishes use no external artwork.

The grip origin is the right palm. The point is at +105.2 cm on Z. The guard spans 27.53 cm on Y and the flats face ±X. The long grip fits the palm centres from `YardPose.cpp`. The short grip needs a different trailing hand pose.

## Use the sword in Regia

In a First Hill development package open **Review-Longsword.cmd** for a paused, two-hand close-up from the Warden’s left at sample 110. **F** returns to the full figure, **C** changes angle, **Space** plays the motion and **F8** opens the weapon alone. Open **Play-Longsword.cmd** to practise in the Bell Vault. Both shortcuts use the development launchers and leave campaign equipment alone.

The existing `longsword` equipment ID selects `SM_Rosette_Regia` in combat, on the model stage and on the equipment turntable. The rig applies the 18° roll once. The mesh has no independent collision. The existing two-handed rules, attack sweep, blade trail, damage and saves remain in use. A source editor without the imported assets can still display the procedural blade. The development capture checks the native component and rejects that fallback.

`Tools/Run.ps1 Import` and `Tools/Package.ps1` call `prepare.py`. An empty checkout exports the packed master with Blender 5.3 and installs the result with Unreal Editor. Set `BLENDER` to the executable if it is outside the normal installation directories. A matching native kit needs neither step. Keep its `Checks/RosetteUE/Delivery` directory with it. Preserve any edited or incomplete kit and import into a clean workspace. The helper leaves existing files intact.

Run these commands from District. Set `$windows` to the First Hill development package's Windows directory. Use a new group for each take.

```powershell
python -B -X utf8 Tools/Longsword/prepare.py
python -B -X utf8 Tools/Longsword/check_hands.py
python -B -X utf8 Tools/Longsword/check_game_grip.py --installed
python -B -X utf8 Tools/Longsword/check_game_grip_test.py
& ./Tools/Yard.ps1 -Windows $windows -FirstHill -Group BladeHands -Shot Pose -Pose 'warden/longsword/heavy@020:hands-right34' -Clean
& ./Tools/Yard.ps1 -Windows $windows -FirstHill -Group BladeLift -Shot Pose -Pose 'warden/longsword/heavy@110:hands-left34'
& ./Tools/Yard.ps1 -Windows $windows -FirstHill -Group BladeSwap -Shot TestModels -Iron -Samples 351_355_367
& ./Tools/Yard.ps1 -Windows $windows -FirstHill -Group BladeLogic -Shot VaultSolo -VaultWeapon longsword -VaultForce -Frames 840 -LogicOnly
& ./Tools/Yard.ps1 -Windows $windows -FirstHill -Group BladeCut -Shot VaultSolo -VaultWeapon longsword -VaultForce -Frames 840 -Samples 74_75_76_104_105_106
python -B ../../.agents/skills/regia-combat-review/scripts/motion.py Checks/Yard/BladeCut/VaultSolo/run.json --frame 105 --require-grip
```

After the geometry pass, `check_game_grip.py` uses the installed Wayfarer mesh with its eight skin weights per vertex. It checks the scene digest, poses all fifteen finger joints of each hand and tests each of the three detail levels. Run it alongside the source and rendered checks.

The hand check poses the Wayfarer and Waterfront source cages using the fifteen finger rotations per hand from the game. For Waterfront it also applies the FBX axis conversion, the half turn and the exchange of left and right joints. It checks both extremes of the leather radius as the wrists roll, plus axial clearance from the guard and pommel. The negative end measures possible overlap. The positive end measures how far the nearest point of any finger could be from the leather. Inspect the final skinned hands in motion too. Subdivision and vertices shared with the forearm are outside the estimate.

Rendered Vault takes write one `grip` row per light or heavy longsword attack sample. The check reads the live mesh after the pose update. It fails if either palm, the weapon origin or the blade tip is 0.5 mm or more from its matching rig point. The `frame` value matches the `blade` row and the recording clock, even when saving only selected images.

The first rendered frame corresponds to the address in the [model viewer](../../../Docs/ModelReview.md). Use `-Frames` to advance one sample per recorded frame. The rig, material, detail count and distances from the hand sockets to the weapon are in `result.txt`. A potion or spell can deliberately free a hand. For a combat recording, use the event frames from the logic take and repeat the same action with `-Samples` and a new group.

One 4096² UV atlas serves both lengths and all three detail levels. The full, medium and distant meshes contain 14,288, 4,696 and 1,560 triangles respectively. Each export has one material slot. Only the texture for base colour uses sRGB. The packed ORM channels are ambient occlusion, roughness and metallic, in that order. Use the DirectX tangent normal in Unreal and the OpenGL normal in Blender and glTF.

## Export and import

Run from the District directory with the project's Python, NumPy, Shapely and Pillow. Set `$blender` to the Blender 5.3 executable. Pick a new output directory to protect earlier edits.

```powershell
python -B -X utf8 Tools/Longsword/build.py Checks/RosetteUE --blender $blender --probe
```

The command reads the packed master, writes two self-contained GLBs under `Delivery` and verifies the contents of `Rosette-Unreal.zip`. Follow the [Unreal instructions](Import.md) to build or check the six editor assets. The optional axis probe is outside the archive. Set `REGIA_ROSETTE_PROBE` to the full path to `AxisCheck.fbx` only for an isolated test import. Its centre should be (10, −20, 30) cm.

* Use `--master` to export an edited copy. Retain the scene names, collection order, identity transforms, material, packed 4K maps and attachment guides. Update all three detail levels.
* Use `--rebuild` in a fresh folder to make a new master from the Python geometry and procedural finishes. This additionally requires OpenCV.
* Add `--stills` for fourteen Cycles views and five camera comparisons. Add `--optix` to use a compatible GPU.
* Add `--viewer` to build `Rosette-3D.html`. Open the file in a browser with WebGL 2. Both meshes and a WebP version of the 4K atlas are embedded. The viewer uses its own studio lighting. A Cycles still appears when WebGL is unavailable.

In the viewer, switch **Reference** and **Regia** with **Hands** selected to see the two palm centres from the export. The labels track the sockets while you orbit. Drag to rotate, scroll to zoom and Shift-drag to pan. On touchscreens, pinch or pan with two fingers. With the canvas focused, use 1–6 for the cameras, arrows to orbit, + and − to zoom and Home to frame the selected view.

Check the silhouette in frame 4, edge in frame 5 and fuller transition in frame 6. Frame 3 shows the flower and frame 7 the guard shoulders. The exporter triangulates temporary copies, excludes lights, guides and studio props, and records local sockets, bounds and hashes in `Rosette.json`. The round-trip check opens all six FBX and both self-contained GLB files in empty scenes. Leave exports and generated editor assets outside version control.

After installing from `Checks/RosetteUE/Delivery` and verifying the saved assets in a new Regia editor session, run `python -B -X utf8 Tools/Longsword/pack_native.py` from District. It checks the stored source fingerprints and assembles the six native editor files alongside the portable sources in `Checks/RosetteUE/Rosette-UE5.9.zip`.

## Compare the installed meshes

With the editor closed, set `$editor` to UnrealEditor-Cmd.exe and `$project` to the absolute path of a UE 5.9 project containing the native kit. Run from District. The command uses a separate offscreen editor, transient actors in the engine's Entry map and the source folder next to the installed assets. It saves only the images. Keep the ten PNGs in a fresh folder for each revision.

```powershell
$script = (Resolve-Path Tools/Longsword/render_unreal.py).Path
$env:REGIA_ROSETTE_RENDERS = Join-Path $pwd 'Checks/RosetteUE/Unreal'
$flags = @('-RenderOffscreen', '-NoTextureStreaming', '-d3d11', '-sm5', '-unattended',
           '-NoSound', '-NoP4', '-NoSplash', '-NoLiveCoding', '-DisablePlugins=AndroidFileServer,ModelContextProtocol',
           '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry')
& $editor $project "-ExecutePythonScript=$script" @flags
```

Check the log for `ROSETTE RENDER SUCCESS`. Compare `Reference-Hilt`, `Reference-LOD1` and `Reference-LOD2` at the same size. In `Regia-Comparison` the reference mesh is above the Regia mesh. The right palms, guards and points align. The left hand moves 15.1 cm and the pommel moves 16.25 cm. These are editor views under controlled light. The in-game character and animation are separate tests.

For Regia's DirectX 12 path, change the two graphics flags to `-d3d12` and `-sm6`. To reproduce the whole review set, include `--viewer --stills --width 2880 --samples 80` in the Blender build, then render the installed assets as above. Run `python -B -X utf8 Tools/Longsword/pack_views.py Checks/RosetteUE` to assemble `Rosette-Views.zip`. Use `--unreal` or `--stills` to specify a different capture directory. Extract the archive as a unit and open `Gallery.html`. The gallery includes the five original views, the orbit viewer, seven Blender cameras for each length and the ten Unreal captures. The divider in **Detail levels** compares the two lighter meshes to the original.

**Source match** places each concept beside a fresh Cycles render at the same pixel dimensions. Drag to move the divider. The fitted cameras live in [matches.py](matches.py) and use the 127 cm sword throughout. The point, wheel, grip band and guard ends guide the projection. The camera fits preserve small disagreements between the drawings, especially the wheel diameter and the apparent shape of the guard ends in the edge view. The original frontal silhouette takes priority for dimensions. The hilt close-up takes priority for the facets and eight petals.

To regenerate just those five comparisons from a copy of the master, run this from District. The script changes cameras and lighting in memory and leaves the seven saved views in place.

```powershell
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 Art/Original/Studies/Longsword/Rosette.blend -P Tools/Longsword/render.py -- --scene Reference --match --out Checks/RosetteUE/Stills --samples 80
```

## Development checks

The development review on 21 December 2026 used the following revisions.

* **Model** — `4df153764ac320fdac3f57d478118a62c99cecb6`. Both lengths passed the shape, UV and hand position checks. An isolated tracked snapshot passed `Rebuild.ps1 -GeometryOnly`, including the final verification of 1,628 district models, 69,163 placements and 407 residents. The model and art manifest stayed unchanged through the following checks.
* **Rebuild** — `7d8bed5c88fa4bc095b4c60119e447254fc9fe78`. A fresh `--rebuild --probe --viewer --optix` run reproduced both GLBs and all four texture PNGs byte for byte. All six FBX meshes repeated the same vertices, indices, normals and UVs. High-detail tangent and bitangent components differed by at most 0.00000024. The GLB round trip checks that metallic, roughness and occlusion use the same packed image.
* **Unreal** — `6402a425d8b629d9d744512a3938fc4d6766acc0`. The Regia development editor built successfully. Unreal 5.9 reopened the six native assets, verified the stored source hashes, material connections, bounds, five sockets per mesh, all three LODs, two UV channels, section indices and normals. An isolated project using the extracted archive rendered the ten cameras on D3D11 SM5. Regia rendered the same ten on D3D12 SM6. Both material compilations passed.
* **Gallery** — `99d5da5008621b23ffae0889abd347152bed4b0e`. The delivered gallery contains fourteen 2880 × 1920 Cycles views, five comparison renders at their source dimensions and ten 2048 × 1366 Regia editor captures. The archives passed byte comparisons after extraction. The offline viewer passed grip switching, camera selection, palm markers, orbit, zoom and reset checks. `verify.py` checked 626 sources and `Develop.cmd AgentCheck` passed all 36 suites. The development layout and compiler source checks passed for 180 objects with no stale inputs.

A separate clean run at the gallery revision used `build.py` with `--probe --viewer --stills --width 672 --samples 6 --optix`, followed by `pack_views.py` against the saved Regia views. It reproduced the two GLBs, four texture files, placement data, all 19 camera outputs and the 37-file gallery structure. The small test renders were discarded after verification. The delivered renders use 80 samples.

The studio results above predate gameplay integration. The packaged development walk and hand checks are separate from the art checks.
