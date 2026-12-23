# Portrait study · development

## Current direction

Start with the [five views of the fictional waterfront resident](../District/Art/Original/Studies/Waterfront/Review.html) at 71cc5ef. [Prompts and provenance](../District/Art/Original/Studies/Waterfront/Prompt.md) identify the inputs. These are independent of the live player. Choose the face before doing further modelling. Small variations in perspective, ears and hair make these visual references unsuitable for automatic triangulation.

## Earlier prototype, paused on 21 December 2026

At 3651a62, the playable rig is Wayfarer. Visitor is a different cast member. The character recipe is in `bakers.outfit('Wayfarer')`. Its baseline four-level mesh regenerated the same 2d783f2517ff prefix as the packaged player. The [native review controls](ModelReview.md) address repeatable face views, timing and gear. The original package passed its model walk. The new gallery still needs its own packaged walk and rendered review.

These are the commands used from District with the project Python and Blender 5.3. Choose new labels for new takes. Outputs are local under `Checks/Portraits`.

```powershell
python -B -X utf8 Tools/portrait_study.py Original --bake
python -B -X utf8 Tools/portrait_study.py Hero --fine --bake
python -B -X utf8 Tools/portrait_study.py Cloth --actor Cloth --bake
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/portrait_blender.py -- Hero --render
blender -b --factory-startup --disable-autoexec --python-exit-code 1 Checks/Portraits/Hero/Wayfarer.blend -P Tools/portrait_panel.py -P Tools/portrait_blender_check.py -- --originals
blender --factory-startup --disable-autoexec Checks/Portraits/Hero/Wayfarer.blend -P Tools/portrait_panel.py
```

In the 3D view, open the Regia sidebar with N. Compare the original at the same frame. Change the eight facial sliders and save a preset beside the scene. To check the return path, pass the specific saved JSON file as `$preset`.

```powershell
python -B -X utf8 Tools/portrait_study.py Return --fine --preset "$preset" --bake
python -B -X utf8 Tools/portrait_check.py Original Cloth Hero Return
```

The Blender background tests exercised sampled local poses, skin weights, cameras, frame controls and preset saving on Wayfarer and Cloth. The native checks passed on all four labels above. At the closest level the test preset matched within 0.00012 mm. The study retains the original 247 joints, material order and four levels. The highest detail rises from 101,470 to 128,900 vertices and from 160,560 to 171,660 triangles. Both blink occlusion and the restored ear rims passed geometric checks. Hair separation, collar fit, expression in motion and real-time cost still need review.

Only preset values return to the native generator. The expression exercise, arbitrary Blender sculpts and edited animation curves stay in Blender. Its materials approximate the game. The optional editor script `portrait_import.py` expects installed district materials and a checked label in `REGIA_PORTRAIT_STUDY`. It targets a separate study mesh and skeleton. Editor import, a fresh cook, controller interaction and a release build remain unverified. No game asset or cast assignment changed.
