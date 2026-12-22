---
name: regia-character
description: Fit, refine or review an original Constantinople 1150 resident from reference portraits in Blender and the Regia Unreal district. Use for face likeness, body and costume fitting, hair, rig handoff, or playable character checks.
---

# Regia character studio

Work in the intended Constantinople worktree. In the instructions below, District means `Constantinople1150/District`. The reproducible commands are in `District/Tools/Waterfront/README.md`. The test record and route preparation are in `District/Tools/Waterfront/Development.md`. Inspect current scripts before reusing a saved label, asset path or camera.

## Identify what is approved

- Decide which identity, scale, outfit, skeleton, camera or animation must survive this change. Record the current scene digest and save the trial under a fresh name. Keep the working player and its launcher available during comparisons.
- For this resident use the five original PNGs and prompt log under `District/Art/Original/Studies/Waterfront`. The images are synthetic and disagree slightly. Prioritize the frontal eye spacing, asymmetry and hairline, both three-quarter cheek contours and both profile silhouettes. Left and right in the filenames describe the nose on screen. The small facial mark and the pouch on his anatomical right are useful checks for reflections.
- For a new person use the same five file names and 1086 × 1448 pixel frame, or update the frame definition. Retarget the paths in `form.py`, `studio.py` and `gallery.py` together. Replace the landmarks, ear control points, eye masks and hairline in the form, camera and atlas scripts. Fit individual cameras. Record source rights, prompt lineage, plausible period evidence and guesses separately. Use full-figure photos for silhouette and garment behaviour. The generated head size, inferred height, occluded anatomy and stated focal lengths are estimates. Keep the approved body scale during costume work.

## Fit, light and move

1. Save the current intermediate data before a second pass. The Waterfront tools share `Checks/Waterfront` files including the surface, camera fit, body arrays and texture maps. Use separate inputs or separate worktrees for concurrent builds.
2. Fit the rest shape and eye centres in `form.py` and `cameras.py`. A bare `--capture --views` writes surface data with no proofs. Add `Front ThreeQuarterLeft ThreeQuarterRight ProfileLeft ProfileRight` after `--views` for a visual check. Check the plain silhouette and overlay at all five angles before baking. A low fitted landmark error can still hide a bad profile. Review the opposite cheek, under the jaw, the ears and the crown in a slow orbit.
3. Capture the evaluated subdivided mesh, then regenerate the skin atlas and groom after changes to that surface. Avoid baking strong light and heavy shadow into albedo. Inspect the eyelids and lashes open, at maximum closure and on reopening. Change the viewing light and seek back to the same frame to separate a lighting problem from a geometry problem.
4. For an approved head, isolate changes below the collar. Judge the shoulders, elbow compression, belt contact, hand anatomy, boot soles and walking hem in clay before tuning colour. Check the hand against the pouch during the full swing. Use a separate linen edge and start the folds at compression points. Repeated sine ridges, a bright painted cuff and a floating belt are conspicuous at game distance.
5. Reopen the packed scene in a fresh Blender process with `check.py`. Use `Review.cmd` and the Portrait panel for the reference wipe, lights, controls and takes. Save edits as a copy. Run `handoff.py` on that exact scene and `check_driver.py` with matching body data. Verify source digests, all texture and clip hashes, and the pose range after import. Save a fresh, uniquely named Unreal pass.

## Prove it in the game

- To audition a new person safely, choose an unused `REGIA_PASS` and `REGIA_VIEW`, set `REGIA_INSTALL=1`, unset `REGIA_RELIGHT`, and run `unreal_import.py` then `unreal_view.py` in the empty Entry world. Inspect that view folder. For an audition stop there. `REGIA_PASS` controls import, while the player asset path is selected separately in `WaterfrontSkin.cpp`, `Package.ps1`, `Play-Waterfront.cmd` and `gallery.py`. Keep the approved actor available until a new package passes.
- Keep the Regia reference pose, 65 joints and eight hem controls when using this driver. FBX reverses Y. Check the 180° correction, paired limb names and hem order against the visible asymmetric landmarks. A negative component scale can appear correct at rest and fail in motion.
- Verify the saved Unreal actor in an empty scene and then in a cooked game. Confirm the runtime actor path, explicit cook directory and gallery input all select the same pass. The old body is a legitimate fallback. A successful launch or CPU walk cannot establish which body rendered. Check an editor log for the joint and groom counts, then inspect the actual package visually.
- Review the same face under studio, street and shaded light. Check the moving hands, equipment screen, meal handoff, camera contraction, the model gallery after a subject switch and a live fight. For the bareheaded player keep the helmet invisible even with head gear equipped, retaining the item effects. Confirm opponents remain unchanged. Use a paved mark for sole height. The tribunal lawn hides boots on both avatars.
- Separate generated route drift from an actor issue. If North starts at GardenWalk0, regenerate Headland routes. Refresh the well script if the Away mark fails to end dialogue. Use the tested generators and preserve the original test conditions.
- Keep development labels and isolated game profiles. Follow the project's shared-header, build and branch rules. Refresh the input manifest for source art. Hand over the exact revision, working launcher, comparison views and any limitations. Leave large generated scenes, cooked assets, caches and captures out of Git.
