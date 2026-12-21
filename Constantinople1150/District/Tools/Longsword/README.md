# Rosette longsword · development study

Open the [packed Blender 5.3 master](../../Art/Original/Studies/Longsword/Rosette.blend). Change **Scene** to compare the two lengths. Use the left and right arrow keys on frames 1–7 for seven camera views, **F12** to render and **Numpad 0** to leave the camera. The blade, crossguard, grip and wheel are separate solids. The lower detail collections have their own geometry. Keep them in step when editing.

| Scene | Overall length | Left hand relative to pivot | Intended use |
| --- | ---: | ---: | --- |
| Reference | 127 cm | −10.4 cm | Match the five [concept views](../../Art/Original/Studies/Longsword/Prompt.md) |
| Regia | 143.25 cm | −25.5 cm | Preserve the existing two-handed pose and reach |

The camera projections disagree slightly. The long view governs the taper, the hilt view governs the eight-petal brass relief and faceted guard, and the oblique views inform thickness. Dimensions are inferred. Both lengths are original fictional equipment, evidence grade D. The studio and the procedural finishes use no external artwork.

The grip origin is the right palm. The point is at +105.2 cm on Z. The guard spans 27.53 cm on Y and the flats face ±X. Apply the existing game roll only at runtime. The long grip fits the palm centres from `YardPose.cpp`. The short grip needs a different trailing hand pose. Neither scene changes the live weapon built in `YardForge.cpp`.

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

The master at `4df153764ac320fdac3f57d478118a62c99cecb6` passed the shape checks and Blender 5.3 round trip. Unreal 5.9 loaded the six assets in Regia. A new editor process verified the material inputs, original texture and mesh hashes stored at import, both bounds, five sockets per variant, the three LODs, two UV channels, section indices and normals. The development editor build and both source and object layout checks passed. This checks the art handoff. A gameplay change still needs hand pose, inventory, combat trail and packaged tests.
