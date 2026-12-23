# Working on Constantinople

Follow [Hugo’s artwork workflow](../AGENTS.md#new-3d-artwork--owner-direction-21-december-2026). An artist subagent draws the schematics and angles. Claude Opus 5.6 models with the Blender CLI. Astra critiques and requests revisions until the design and model pass, then imports the result into Unreal. A separate final Claude Opus 5.6 agent blends it into the Unreal world. Astra verifies the integrated result in play.

**Blender CLI is required.** Run Blender from the command line in background mode (`--background` or `-b`) with versioned, reproducible scripts for modelling, revisions, inspection, rendering and export. Hand off the editable `.blend`, its dependencies and the exact portable commands to rebuild it and reopen it for verification. Keep the desktop and cursor free. Apply this rule to every contributor, including the environment artist when using Blender.

## Start with the city

Read [the scope](../PROJECT_SCOPE.md) and the [build notes](README.md). Find the existing street, visit, resident or workshop before adding a second version. The present reference date is around 1150. The main walk starts on the Mese. The wider city study is schematic.

* [Production plan](Docs/MASTER_PLAN.md) and [art direction](Docs/ART_DIRECTION.md) set the scale and style.
* [Historical sources](Docs/HISTORICAL_SOURCES.md) and [credits](CREDITS.md) separate reconstruction, modern data and invention. Record sources, dates, rights and uncertainty per feature. For new fiction, label the person or incident as invented. Use the A–E evidence scale in the scope.
* [Quality control](Docs/QUALITY_CONTROL.md) defines the release checks. [Contributor notes](Docs/CONTRIBUTING.md) map the build, system boundaries and troubleshooting steps.

## Choose the smallest useful change

1. Inspect the current branch and working tree. Fetch the base when connected. Work on a topic branch and coordinate overlapping changes. Preserve unrelated local work. Use explicit file paths to stage a coherent change. Review the staged diff, file sizes and Git LFS pointers. Publish only when authorized. Keep shared history intact.
2. Write down the location, intended experience and observable success condition. Choose a repeatable camera or route before changing art. Record the starting state so the comparison is meaningful.
3. Change an editable source or generator. Keep generated editor content, baked meshes, local environments, profiling captures and private references out of commits. An intentional new source export belongs with its recipe, provenance, LFS rule and updated manifest. Never rewrite a checksum simply to silence a failing check.
4. Treat the visitor and everyday workers as people with places to go. Check hands, tools, load, foot plants, turns, cloth, sightlines, collision and nearby paths. Keep English and Brazilian Portuguese visitor text together. Give interactive actions clear start, cancel, failure and return states.
5. Test the affected layer, then the connecting layer. Report exact commands, results, unresolved defects and checks that could not run. Save large or machine-specific evidence under ignored `Work/`, `Logs/` or the existing checks folders. Update shared notes when a reproducible finding changes how the next person should work.

## Source boundaries

* For any interface change, including C++ in the district, read [the interface contract](Interface/AGENTS.md). Use [the review guide](Interface/README.md) to compare designs with the same inputs. Locate the drawing code, commands, save owners and generator together in [Implementation](Interface/Implementation.md).

* City terrain and fabric live in `Constantinople1150/City/Source`. District assembly starts in `District/Tools/world.py`. Units are metres, +Z up, with the dome axis at the origin. In Unreal, convert distances to centimetres once. Read `stonework.py` before changing winding, UVs or coordinate conversions.
* The Unreal game is `District/Regia.uproject`. Code is under `District/Source/Regia`. `District/Tools/install.py` imports the generated world. A fresh checkout needs a bake, editor module build and import before the map exists.
* Keep the original visitor walk usable when testing action RPG changes. Separate story data, game rules, art generation, rendering and editor state. Use the same rules in tests and play. Test loading old saves and interactions after closing a menu mid-action.
* For parallel work, agree on file ownership, data contracts and a single integrator. Only one process should write the district bake or import at a time. Check active editors before expensive work. Never end another contributor's process or replace a hand-edited master.

## Evidence before handoff

From the repository root on Windows with the project environment active, run `python -X utf8 Constantinople1150/verify.py`. For geometry changes run `.\Constantinople1150\Rebuild.ps1 -GeometryOnly`, adding `-CheckCloth` for rig, garment or movement work. Run editor and packaged tests for game changes when available. A mesh check cannot establish that a visitor can finish a quest. Separate observed results from planned tests.
