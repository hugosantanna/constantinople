# Portraits at the bakery and the well

The original district models are complete on their own. Two roles can use separately installed, consented character work on the local machine. This is a casting feature, with evidence grade E for both invented lives, the conversations and the modern glasses. Leontios buys cloth from Anna. His conversation mentions family in Alexandria and hymns in Coptic. The grey-green tunic belongs to the seller at the bread counter.

## A visit

Enter the bakery with the oven on the right. Approach the counter, wait until the previous customer moves away, then use the purchase prompt. Cancel once and try again. Watch the seller's eyes as he takes the payment, reaches into his basket, and offers the loaf. The wrist, food, guest hand and coin still use the shared sale clock. The facial clip cannot change the cost or move a prop. In daylight, greet Leontios twice beside Anna near the orchard wall. Leave the square and return. Check that a turn of the head or a change to evening does not leave a separate pair of glasses in the street.

## Local installation

Keep fitted meshes, DNA, face tracks, scans, capture files, names, studio images and local settings outside the shared checkout. Work from a separate development copy. The optional blueprint needs an assembled face mesh ending in `_FaceMesh`, the rig's `head` joint, and a working post process rig. The standard project enables RigLogic, Live Link and HairStrands so that the cooked classes referenced by the blueprint can load. Playback reads a local animation sequence. It requires no camera or live connection.

The optional section `[District.Portraits]` in the local game configuration accepts the keys below. Set values to long package paths below `/Game/`, without extensions, object suffixes or the generated class suffix.

| Key stem | Role |
| --- | --- |
| Seller | Counter worker with the sale loaf |
| ClothBuyer | The one clerk with square voice 6 |

Append `Class` for the blueprint package, `Motion` for a seven-second facial performance, and `Frames` for the shared package prefix of three optional frame meshes ending in Acetate, Hardware and Optical. Include these local assets and their dependencies in the local cook. The shared project configuration contains no private paths. Missing packages or the command line option `-SimpleCrowd` keep the generated characters.

The fitted skin instances live in `/Game/Bakehouse/Finishes/<stem>/`. Each must match the original face material name for its LOD. These are character-specific fits. Verify head socket offsets, neutral pose dimensions, near and far hair, spectacles and neckline for any new casting. The material accepts FaceOrigin and FaceX/Y/Z for the head frame, Seam and ClothX/Y/Z for the tunic frame. The lower neck blends to the seam, leaving the cheeks and jaw free to animate. Only an actor with its matching finishes may hide the generated face, hair and eyes. Hands and sleeves always stay on the district skeleton.

## Reproducing checks

After baking, compiling and importing from the district folder, use PowerShell to run the same routes with a fresh checkout and the optional local set.

```powershell
./Tools/Run.ps1 Review -Route Portrayal -CheckCrowd -Fps 24
./Tools/Run.ps1 Review -Route BreadTrade -CheckCrowd -Fps 30
./Tools/Run.ps1 Review -Route WellGreetings -CheckCrowd -Fps 24
./Tools/Run.ps1 Review -Route ResidentDetail -CheckCrowd -Fps 24
./Tools/Run.ps1 Review -Route BreadTrade -SimpleCrowd -Portuguese -ShowUI -CheckCrowd -Fps 60
./Tools/Run.ps1 Review -Route WalkFilm -StreamPortraits -CheckCrowd -Fps 30
```

Review the stills as well as the result files. A passing interaction route alone cannot prove that a locally configured face loaded. The local log should say `REGIA portrait seller fitted` and `REGIA portrait cloth buyer fitted` for their respective routes. Check the first close view after loading, daylight and lamplight, both sides of the handoff and the second approach. A fresh checkout should have the full generated faces without a missing package warning. The headless route exercises movement and trades only.

In normal play the first nearby approach queues the optional assets asynchronously. The character adopts the fitted head when it is ready and the camera is close. On departure the character sheds the added components while the shared asset request stays available for a return visit. By default a review route requests the assets synchronously on the first nearby approach. Use `-StreamPortraits` to see live loading during a walk or `-SimpleCrowd` to check the original residents with a local installation present. `ResidentDetail` visits the well, checks three angles at the bakery counter and returns to the well. Use `BreadTrade` to check the greeting, the change of view toward the hands and the smooth withdrawal on cancellation. Compare `maxEngageStepCm` at the same frame rate.

## Close view

Use the greeting in `BreadTrade` to see the neck settle as the seller raises his head. Inspect the gold neckline in the next two pictures as well. The partial turn uses the neck and head joints only. The fixed poses in `Portrayal` show different stages of the exchange without the visitor tracking.

If a dark arc appears below the eyelid on the locally fitted seller, compare the matching high detail skin instance with the unmodified material on the same head. In the local collar shader, enabling the `Normal LOD Baked` switch with a flat detail normal on the nearest skin instance resolved that arc. Keep the original detailed colour, normal, scatter and surface textures. Lower levels have their own normal corrections. Hiding the eyelashes, tear line or eyewear had no effect in this test. Verify newly assembled faces individually.

For later adjustments, keep a known working copy of the parent material and compare the same animation frame on the same mesh at 4K. Test a single instance parameter at a time. Changing the parent while tuning the beard brought the eyelid defect back in a later cook. Restoring the working parent and adjusting only the beard shadow on the face instances cleared the arc in the Windows build. Compare the eyelashes, cheek and lid in daylight and under the shop lamps before changing distance levels.

## First close view on Windows

A loaded face asset can still be waiting for its graphics pipeline. On a cold first visit the original head was being suppressed a few frames before the replacement and its hair could draw. Keep the generated head visible and the whole fitted actor hidden during this interval. The head, hair and glasses switch together after component precaching. If the face disappears, return to the generated head.

To repeat a long wait on a warm machine, use a locally fitted Windows package in the district folder.

```powershell
./Tools/PackagedTest.ps1 -Folder ../DistrictBuild/Windows -Label DelayedVisit -Route Portrayal -Fps 30 -CheckCrowd -PortraitDelayFrames 301
./Tools/PackagedTest.ps1 -Folder ../DistrictBuild/Windows -Label NormalVisit -Route ResidentDetail -Fps 30 -CheckCrowd -StreamPortraits
```

The delay applies only to inspection runs. At 30 Hz the Welcome and Palm frames should show the complete generated seller. Check Till, Gather and Meet for the fitted seller. Expect `portraitWaits` of at least 301, one `counterShows` and zero `portraitGaps`. The normal return route should show the buyer twice and the seller once. Look at the actual frames. A gap counts a missing render proxy after the swap. It cannot detect bad lighting, an incorrect facial expression, visible seams or a bad skin material. With `-SimpleCrowd` or with the base checkout both show counts should remain zero.
