# Rosette longsword · development study

Open the [packed Blender 5.3 master](../../Art/Original/Studies/Longsword/Rosette.blend). Change **Scene** to compare the two lengths. Use the left and right arrow keys on frames 1–7 for seven camera views, **F12** to render and **Numpad 0** to leave the camera. The blade, crossguard, grip and wheel are separate solids. The lower detail collections have their own geometry. Keep them in step when editing.

| Scene | Overall length | Left hand relative to pivot | Intended use |
| --- | ---: | ---: | --- |
| Reference | 127 cm | −10.4 cm | Match the five [concept views](../../Art/Original/Studies/Longsword/Prompt.md) |
| Regia | 143.25 cm | −25.5 cm | Preserve the existing two-handed pose and reach |

The camera projections disagree slightly. The long view governs the taper, the hilt view governs the eight-petal brass relief and faceted guard, and the oblique views inform thickness. Dimensions are inferred. Both lengths are original fictional equipment, evidence grade D. The studio and the procedural finishes use no external artwork.

The grip origin is the right palm. The point is at +105.2 cm on Z. The guard spans 27.53 cm on Y and the flats face ±X. Apply the existing game roll only at runtime. The long grip fits the palm centres from `YardPose.cpp`. The short grip needs a different trailing hand pose. Neither scene changes the live weapon built in `YardForge.cpp`.

One 4096² UV atlas serves both lengths and all three detail levels. The full, medium and distant meshes contain 14,288, 4,696 and 1,560 triangles respectively. Each export has one material slot. Only the texture for base colour uses sRGB. The packed ORM channels are ambient occlusion, roughness and metallic, in that order. Use the DirectX tangent normal in Unreal and the OpenGL normal in Blender and glTF.

## Regeneration

Run from the District directory. Use the project's Python with NumPy, OpenCV, Pillow and Shapely. Set `$blender` to the Blender 5.3 executable. Pick a new output directory to preserve hand edits.

```powershell
$dir = 'Checks/RosetteBuild'
python -B -X utf8 Tools/Longsword/check_shape.py
python -B -X utf8 Tools/Longsword/surface.py "$dir/Textures"
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/Longsword/studio.py -- $dir
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 "$dir/Rosette.blend" -P Tools/Longsword/export.py -- "$dir/Delivery"
Copy-Item "$dir/Textures/T_Rosette_NormalDX.png" "$dir/Delivery/Textures"
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/Longsword/check_delivery.py -- "$dir/Delivery"
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 "$dir/Rosette.blend" -P Tools/Longsword/render.py -- --scene Regia --out "$dir/Stills"
```

Check the silhouette in frame 4, edge in frame 5 and fuller transition in frame 6. Frame 3 shows the flower and frame 7 the guard shoulders. The exporter triangulates temporary copies, excludes lights, guides and studio props, and records local sockets, bounds and hashes in `Rosette.json`. The round-trip check opens all six FBX and both self-contained GLB files in empty scenes. Leave exports and generated editor assets outside version control.
