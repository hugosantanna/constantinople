# Working quay · transfer from the first study

The first model has fourteen building modules. The second keeps all openings and sizes. The [comparison](09-Comparison.png) records how the plots changed around the stair. The [views](10-StreetViews.png) use the same pair of stations on both layouts.

## Axes and pivots

Drawing X runs along the quay. Y runs seaward. Z is height above the game sea plane. Use (X, −Y, Z) in Blender metres. For a point in a module from the first issue, convert its old pivot and new pivot to that frame. Subtract the old pivot, rotate around Z by `Rz_Blender_deg` in [Transforms.csv](Transforms.csv), then add the new pivot. Apply the transform once. This includes roof fittings, cargo fixed inside a house, hinged leaves, hinge guides, rest yaw and collision. Check independent meshes as well as parented ones.

[ModuleBasis.json](ModuleBasis.json) contains the original modules. [HarbourSetout.json](HarbourSetout.json) already contains the turned corners in drawing space. The 28° rotation into the bank grid belongs at the outer placement only. M1 and B1 stay fixed.

## Ground and entrances

Triangulate the separate graded surfaces in [SurfaceLoops.json](SurfaceLoops.json) using [streets.py](streets.py). Match the visible and collision edges. Follow the eight individual lengths in [Cheeks.csv](Cheeks.csv) on the two sides of the stair so the kerbs finish before the tapered lanes. Keep each cross street level through the stair and match the road along the last 1.40 m. Check the 23 mm adjustment near M1. Return the rubble bases against the back of W4 and beneath S2. Preserve the grove, both fishing stages, the fort, chain and existing skyline.

Use the new pockets for the W3 staves, M4 bench and B3 work blocks. The hitch rail stands at X −48.25 beside the lane. Keep its 0.30 m buffer. Leave the opening beside the porch support clear for the carrier. Check the 19 landings and 94 swings again with the dressed meshes. The [drawing checks](Checks.json) use the plan alone.

## Matched views

Look inland along drawing −Y with verticals parallel in a 1110 × 554 gate. Both eyes stand 1.65 m above the paving.

| Station | Eye in drawing metres | Focal length in gate units | Horizon from the top |
| --- | --- | --- | --- |
| Quay | −61.50, +0.80, +3.49 | 748 | 65.1% |
| First landing | −61.50, −21.40, +4.33 | 520 | 63.7% |

Compare the roof breaks to sheet 06 and the street openings to sheet 10. Repeat from a saddle through the curve to the turning court. Keep the staging sea, light rigs and backdrop out of the world export.
