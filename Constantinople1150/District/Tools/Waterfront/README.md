# Waterfront portrait · development

A new fictional adult for Regia, based on the five original [1150 portrait studies](../../Art/Original/Studies/Waterfront/Prompt.md). The source photographs are synthetic. The face and clothing are artistic choices (grade D). No scan or actor data is required. The source of the quad cage, body morphs, joint locations and weights is the MakeHuman Community's [CC0 MPFB dataset](../../Art/PublicDomain/Body/source.json) pinned in this checkout.

Run these commands in District using the project Python environment and Blender 5.3. The intermediate files are local to `Checks/Waterfront`. Use a new label for each edited scene and keep saved edits outside the generated texture directory.

```powershell
python -B Tools/Waterfront/form.py
python -B Tools/Waterfront/cameras.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/Waterfront/studio.py -- Cage --capture --views
python -B Tools/Waterfront/atlas.py
python -B Tools/Waterfront/groom.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/Waterfront/studio.py -- Portrait01 --skin --groom --size 1448 --samples 64 --save
```

Use `--device CPU` for machines without OptiX. Run one build at a time per checkout. The form has a single rest shape in metres. Camera fitting uses millimetres and a separate projection for each image. Reference angles, scale, hidden jaw, scalp and back of the head are estimates. They are unconstrained by calibrated measurements. The profile angles deviate from exact side views and the sources disagree on small details. Errors printed by the fit are medians for its input landmarks, in source pixels. They are diagnostics and do not measure the quality of an unseen view.

The first Blender pass captures the subdivided surface for the UV bake. The subsequent ray test uses the evaluated positions, smooth normals, texture coordinates and camera poses to recover the visible skin. Each photograph contributes to a single atlas, with reduced broad illumination and separate height and roughness estimates. Local shadow and some hair colour remain in the texture. The final scene uses no camera-facing geometry or runtime reference projection. Curves are generated from surface samples in object space. Regenerate the atlas and groom after any change to the rest face.
