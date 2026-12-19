# Working on Chronicle

Read the [district instructions](../AGENTS.md) first. This directory contains the local browser game, its authoring tools and checks. Keep the native visitor walk playable. Mark work as development until it has passed the owner’s release checks.

## Before editing

1. Find the existing stop, model or person in `District/Tools` or the generated `world.json`. Choose one visitor action and one repeatable view. Record the base revision, hour, resolution, quality profile and camera or route.
2. Use the root `Develop.cmd Shell` on Windows. `Develop.cmd Doctor` shows detected tools. `PrepareRPG` generates local caches, `CheckRPG` checks them and `RPG` opens the game. Use one server and one writer per generated cache. Different ports have separate saves.
3. Assign each agent a small set of files and agree on the shared data format. One integrator reviews, stages named sources, commits and pushes on the contributor branch. Check incoming changes before integrating. Keep generated art, downloads, diagnostic logs and private settings in ignored work space.

## Where a change belongs

| Intent | Source | Check |
| --- | --- | --- |
| Costumes, joints, props, motion | `Characters`, `Engine/actors.mjs` | `Characters/check.py --all-frames`, contact sheets, game and workshop |
| Costs, inventory, combat, jobs | `Systems` | Node tests, sparring lab and a real encounter |
| Fiction, receipts and evidence | `Story` and [historical notes](../Docs/ChronicleStory.md) | Story desk, rehearsal, saved journeys in both languages |
| Position, camera, rules integration | `Engine/campaign.mjs`, `ground.mjs` and `stage.mjs` | Test a wall, the smallest doorway, the walk and a resumed bout |
| Sun, materials and finish | `Engine/lighting.mjs`, `surfaces.mjs` and `finish.mjs` | [Light survey](../Docs/ChronicleLight.md) and [moving camera](../Docs/ChronicleFilters.md) |
| Menus, HUD, input, editors | `Interface` | `Tools/playtest.py`, `Tools/workshop.py` and `Tools/journeys.py` |

Keep stable IDs for saved receipts, slots and items. Add a compatibility fixture when changing their interpretation. Validate imported recipes and drafts before changing live state. Never embed a save, workstation path, account identifier or credential in a handoff. Keep the server read-only on loopback.

## Checks that catch regressions

* Use `node --test` here and the [browser checks](../Docs/ChronicleQA.md). Run the relevant browser path in a fresh profile. Test English and Brazilian Portuguese, keyboard and pointer, a narrow viewport and a lower detail setting. Record what has actually been tried on hardware.
* Bind the same animation to campaign and workshop. Compare contact and release, including the frames on either side. Measure grip in metres against the exported triangles. Check the result at normal speed before accepting a still.
* Keep geometry in metres. District coordinates are Z-up. The browser swaps Y and Z exactly once. Character GLBs are already Y-up with the face toward +Z. Use the game’s own loader and ground sampler.
* Put new rules in the simulation and exercise them through the UI. Check success, cancellation, a failed attempt, retry, saving and reloading. A draft and a playable journey must keep separate records.
* Distinguish evidence, interpretation and fiction using the [project scale](../../PROJECT_SCOPE.md). Keep the reconstruction around 1150. Give choices consequences that the journal, dialogue or inventory can show. Use original, supplied or licensed work with a traceable source.
* Record a reproducible improvement and any approach rejected for a measurable reason. See [working notes](../Docs/ChronicleQA.md). Leave unrelated native project changes alone.
