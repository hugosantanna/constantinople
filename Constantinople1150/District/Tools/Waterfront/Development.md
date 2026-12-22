# Waterfront character playtest

This is a development build for the full Hagia Sophia district. The tested revision is `bb1cfc0ec72e381e701a62d8e861dbf1dcc1c05f`. It includes main through `b4bc79a` and the Folio gallery through `146df91`. The main launcher and campaign profiles are unchanged.

## What to try

Use the three launchers produced by [Package.ps1](Package.ps1). The [project instructions](README.md) cover Blender, Unreal import and the gallery.

| Launcher | First view | Checks |
| --- | --- | --- |
| Play-Waterfront.cmd | Mangana pier | Turn with the mouse, walk with WASD, run with Shift and switch cameras with V. |
| Waterfront-Models.cmd | Wayfarer, paused in front view | Drag to orbit, scroll to zoom, play with Space and step with comma or period. Inspect the profile and eyelids. |
| Waterfront-Yard.cmd | Bronze Yard | Inspect the iron cap and compare the player with the opponent. The head slot and its armour value still work. Only the player's helmet is hidden. |

The packaged game uses `/Game/WaterfrontDev/Resident_1150/BP_Waterfront`. The player retains the existing collision capsule and the old skeletal driver. Its joint transforms pose the visible skinned body, with the FBX basis and eight hem sectors accounted for. To compare the old body, add `-OriginalTraveller` to an isolated game run. Builds without the actor retain the previous traveller.

## Evidence

- Both Win64 targets linked and passed the layout and source checks. Each had 181 objects, 136 local types, no conflicting layouts and no stale source files. The art verification covered 620 inputs. The full cook finished with 4,055 packages, including 48 Waterfront assets. Unreal warned about its filesystem cache. Shipping SHA-256 is `c1898b81b851f8a2648923c5c7396ec5058540df089529e091473ad37e3eaa62`.
- The packed Blender 5.3 scene and Unreal installation both identify source SHA-256 `feda0500313e5b212bbaa86b0cc036137120f05e3072e90a803cd718e32ace80`. Reopening an independently extracted copy reproduced the 19 camera, 10 face control and 65 bone checks. It has 85,872 curves in eight groups. The driver test covered 145 samples with sole contact between −0.010 and +0.145 cm on the source plane.
- The six gallery tabs use 52 verified files. The standalone review includes five matched views, the costume, head and body turns, idle and walk, seven Unreal actor captures and seven in-game views. A separate 55.1 second market clip preserves 541 camera samples on the 30 Hz game clock. It is silent and repeated samples do not add motion detail.
- `WaterC` used the actual Windows package. A launch with the play flags reached the pier with the quest HUD. `TravellerStreet` passed all seven marks. `AvatarRun` covered 126.45 m in 29 stops, with 128 footfalls and no crowd contact frames. The largest route floor discrepancy was 4.65 cm. The camera shortened in tight spaces, with 28 close frames out of 1,701. The body briefly disappears at the stairs when the camera enters eye view.
- The native model test covered 600 frames. The front, three-quarter and side head views showed the same bareheaded character. The inventory run showed an equipped iron cap with no helmet on the player, then removed it. The opponent retained headgear. The vault encounter and valley run passed. The combat check verified 331 checks, 108 duels and 144 hunts.
- `WaterC` and `WaterCPT` each passed 30 ordered pause actions and a 5,400 frame campaign. Both used separate profiles. The map journey checks found all three stops, 21 controller checks and 10 guidance checks per run. The English and Portuguese tests exercised bakery verdicts 1 and 2 and returned control on frames 4,238 and 4,351 respectively. The bakery verdict is separate from the final decision.
- The repeat `WaterCityCurrent` passed all 56 CPU routes and verified unchanged game files. Its 1,276 stops covered 8,612.53 m. The two stale inputs and the first interrupted log write are documented below.

## Repeating the route checks

The generated route cache can contain two different walks named `GardenWalk`. The North suite expects the path beginning at East from `headwalk.py`. The monastery version begins at GardenWalk0. An older `WellGreetings` also left the player within earshot of Damianos at Away. These two stale inputs failed in the initial run. Rebuilding from the tested source changed only those two entries in the 56-route plan. Use a fresh folder, leaving the original cache alone. Run from District in the project PowerShell with `$windows` pointing to the Windows package.

```powershell
$routes = 'Checks/Waterfront/CurrentRoutes'
New-Item -Path $routes -ItemType Directory -ErrorAction Stop | Out-Null
$sourcePlan = & ./Tools/JointWalk.ps1 -ListOnly -Suite All
foreach ($item in $sourcePlan) {
    Copy-Item -LiteralPath "Saved/DistrictReview/$($item.route).json" -Destination $routes
}
python -B -X utf8 -c "import sys, pathlib; sys.path.insert(0, 'Tools'); import stonework, headwalk, square; stonework.TESTS=pathlib.Path(sys.argv[1]); headwalk.routes(); square.views()" $routes
if ($LASTEXITCODE) { throw 'Route generation failed' }
$checkPlan = & ./Tools/JointWalk.ps1 -ListOnly -Suite All -RouteFolder $routes
Compare-Object $sourcePlan $checkPlan -Property route,stops,plannedMetres,sha256 | Select-Object route,stops,plannedMetres,SideIndicator
"Final route count $($checkPlan.Count)"
& ./Tools/JointWalk.ps1 -Suite All -RouteFolder $routes -Windows $windows -Group WaterCityCurrent
```

Read the joint report after it closes. Reading its JSON during a write can lock the destination on Windows. Ground checks exercise the original collision and motion driver without rendering the skinned body. Use the rendered checks above for the actual replacement.

## Fitted motion development checkpoint

Tested source revision `0fc70869d25227af7b2f0ea8317157996b4b1b87` includes main through `b4bc79a`. The local Body04 Blender source SHA-256 was `f40684d95f118d1fde54be3507f71356577bd7daa3d71f31e23e1d80fa88acdf`.

- The packed Blender scene check reported 28 images and 85,872 hair curves. The four fitted FBX loops reimported with a maximum joint deviation of 0.00155 mm across 476 frames, including the closing frames.
- Shipping and Editor compiled. The shared type layout and source freshness checks passed for both targets. The project verifier checked 630 inputs.
- The in-memory Unreal import used the same scene hash and read 65 joints, 85,872 hairs and seven clips including the four street loops. No new content was saved.
- This development check leaves the previously packaged resident in place. Still to verify for this revision are a cooked package, the actual running player in the district and yard, screen captures, and the portable review archive.

## Reusing the workflow

1. Keep five neutral, consistently lit references with the source notes. For another person, refit the measured landmarks and camera positions in `form.py` and `cameras.py`. Their current values belong to this study. Save separate scene and export folders.
2. Check the outline in a plain material from both sides, then compare the front and three-quarter views before the skin bake. Review the blink, lash contact and beard from below. Test the collar, hands and boots in motion. A rest mesh change needs a fresh texture bake and groom.
3. Keep the movement skeleton and game grips stable. Verify the packed scene, FBX, textures and hair in an empty editor scene, then inspect the candidate in the actual district, equipment screen and fight. Check the profile after switching subjects to catch changes to the studio lights.

The five source portraits are synthetic. They disagree slightly about the ears, hair and jaw. The hidden surfaces, body and costume are interpretations. The Unreal beard looks denser and darker than the reference under some lights. The tribunal lawn can hide the boots on both bodies. Use the Mese paving for a direct sole comparison. Manual mouse feel and the appearance on a different GPU remain open for player review.
