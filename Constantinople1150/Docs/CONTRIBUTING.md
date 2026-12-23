# A contributor's first walk

Start with a named action. For a change to a shop, stand under the portico, find the door, walk to the counter, interact, step away and come back. Pick a fixed view in daylight and one in lamplight. Keep the camera, field of view and time of day with the evidence.

## Where a change starts

Paths below are relative to `Constantinople1150`.

| Goal | Editable sources | A useful check |
| --- | --- | --- |
| Move a street or threshold | `District/Tools/street.py`, `lanes.py`, `plots.py`, `dwellings.py` | Walk through from both sides. Compare the map, threshold contact and next turn. |
| Build a household or workshop | `domestic.py`, `weaving.py`, `bakehouse.py`, `workshops.py` in `District/Tools` | Follow a worker through a complete cycle. Check what a passing visitor can see. |
| Change an inhabitant | `District/Tools/wardrobe.py`, `bakers.py`, `footwork.py`, `visitor.py`, `assembly.py` | Check wrist and tool contact, both feet, action timing and the transition back to idle. |
| Change interaction or camera | `District/Source/Regia/Visitor.cpp`, `DistrictMode.cpp`, `Bakehouse.cpp`, `Flight.cpp` | Approach, turn away, cancel, re-enter and switch camera. Try the same action with a controller. |
| Tune skills, talents, creatures or rewards | `District/Source/Regia`, at the line shown in [Balance](../Balance/README.md) | Rebuild the balance page. Read which other values moved, then play the fight. |
| Change navigation or signs | `District/Tools/places.py`, `guide.py`, `District/Source/Regia/Guide.cpp` | Regenerate both languages. Check map pins and nearest walkable position. |
| Develop a reusable object | `Library/`, `Furnishings/Lighting/Source/`, `District/Art/Shared/` | Inspect scale, pivot, UV channels, names, collision, LOD, materials, dependencies and credits in a clean import. |
| Change the city silhouette | `City/Source/relief.py`, `districts.py`, `churches.py`, `walls.py` | Rebuild the study. Compare `overview`, `imperial` and `gate` from `City/Source/render.py`. |

## Keeping a two-person branch in sync

Begin a topic on the latest shared base. Choose a descriptive name such as `yourname/weaver-door`. Fetch again before publication and compare `git log --left-right --oneline HEAD...origin/main`. If the shared base moved, bring it into the topic, resolve overlaps with the other author and repeat the relevant tests. Use ordinary pushes and avoid rewriting a branch someone else has pulled.

Stage named sources. Review `git diff --cached --stat`, `git diff --cached --check` and `git lfs status`. For an intended new binary, check its attributes with `git check-attr filter -- path` and its staged pointer before you publish. A changed export needs a reproducible recipe and an explicit rights record. Keep experiments out of the main walk until both contributors can reproduce the benefit.

## What we learned on the build 88 sources

* A clone can finish with pointer files. Run `git lfs pull`, then `git lfs fsck` and `python -X utf8 verify.py` in the project folder. The reference commit `9c7d554` checked 473 source files. Use the manifest in the current checkout for the authoritative list.
* Line endings matter. The nine vegetation glTF documents have byte-level checksums. Generated include files use LF. Preserve the exceptions in the root attributes file. A checksum mismatch deserves investigation before importing.
* Python 3.10.11 x64 with the pinned wheel set built the city. Opening `Open City.html` explores the early sketch. Rebuild the later terrain with `python -X utf8 City/Source/assemble.py --all`. Its test page expects a call to `frame` from the renderer. Use `python -X utf8 City/Source/render.py overview imperial gate` to render three offline views in installed Chrome.
* The two join helpers compiled under LLVM-MinGW using the C++17 path in `District/Tools/joins.py`. The Unreal editor module has a separate Windows compiler and SDK requirement. See [Epic's version matrix](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine).
* A developer's machine may have several Git, Python or Blender installations. Verify the executables in the same terminal that will run the build. Pass the actual Blender executable to `District/Tools/Masters.ps1 -Blender`. Use a fresh master name to keep personal edits safe.
* The frame time of a fixed-step inspection film cannot measure interactive performance. Use live timing for performance and the fixed route for like-for-like visual comparison.

## A reproducible change note

Record the base commit, place, date, visitor action, source and evidence grade. Name which inputs changed, their rights records and which derived files to regenerate. Attach the smallest before/after comparison that shows the effect. Include hardware, settings, test commands, failures and what remains untested. A proposed historical reading and the lines an invented character speaks belong in separate fields.

For shared craft, keep a stable object ID, metres and pivot convention, author, asset and source URLs, license text, alteration history, dependencies and an export recipe. Preserve original source credits when reusing parts. The repository contains multiple sets of rights. Confirm the scope for each object before moving it into a different game.
