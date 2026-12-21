# Lower Galata · A · The working quay and market stair

**Drawing issue 1 · 21 December 2026 · for owner review.** This is a proposed environment for the Constantinople 1150 walking district. All dimensions are in metres. Each sheet has an editable SVG and a 3000 × 2100 PNG. Use the SVG at 600 × 420 mm for the stated print scales.

[01 Site and access](01-Approach.png) · [02 Quarter plan](02-Quarter.png) · [03 Market and turn](03-Market.png) · [04 Elevations](04-Elevations.png) · [05 Ground](05-Ground.png) · [06 Oblique study](06-Oblique.png) · [07 Construction details](07-Details.png) · [08 Building schedule](08-Setout.png)

## What came from A

The [selected approach](Paintings/A-Quay.png) and [street view](Paintings/A-MarketStair.png) establish the stair between the cooper and the yellow shade, the paired upper windows, the working hull bay on the left and a sheltered silk yard on the right. Keep these relationships visible from the landing at a nominal eye height of 1.65. The crest and capstan remain outside this new work.

The paintings compress distance. The measured proposal puts the working quay southwest of the existing west fishing stage. The fort and both fishing stages remain separate. Fourteen new roofs make up the inhabited core. The retained distant houses continue uphill. The existing grove between workshops and fishing stage frames the approach. No uphill farm buildings are part of this set.

The review of the first plan led to different gable directions, a narrower chandler, W4's recessed court, the M3 rope bench and projecting upper rooms on W3 and M2. B1 moved 0.70 m along shore to clear the mature tree at input row 36. The upper walk connects to the existing ground-colour track. The low shore spur stops on existing soil outside the protected jetty.

## Datum and set-out

Origin X 0, Y 0 is the west fishing stage pivot, bank U −72, V −42. X increases along the quay approximately ten degrees north of east. Y increases seaward. Positive Z measures height above the district water plane. Use these transforms once.

```
U = -72 + cos(28°) X - sin(28°) Y
V = -42 + sin(28°) X + cos(28°) Y
District position = galata_site.bank(U, V, Z)
```

For a right-handed Z-up art file use X, −Y, Z. Preserve the local metre pivot. Convert handedness and units once at the existing project boundary. [BankFootprints.json](BankFootprints.json) gives U,V outlines for direct map comparison. [HarbourSetout.json](HarbourSetout.json) gives the primary dimensions, schedules, wall corners in both frames, roof types, annexes, market flights, landings, frame posts, street outlines, berth, slipway and accessory positions. Use its numeric data for set-out. The drawings round labels and use symbolic line weights. Sheet 06 is an orthographic illustration.

| File | How to use it |
| --- | --- |
| [Buildings.csv](Buildings.csv) | Left X and front Y locate the finished shell. Add width toward +X and depth toward −Y. Floor and ridge Z are absolute. Eaves and upper floor are relative to finished floor. Pitch is rise per unit run. The roof edge projects past each wall by the overhang value. B1 uses its bent centreline for each end. |
| [Openings.csv](Openings.csv) | Use the assigned H, R or W kit. Front and rear offsets are signed X from the building centre, side offsets signed Y. Sill, spring and head are measured above the ground floor. The thirteen brick wedges over each M1 upper arch sit outside the 0.40 radius. The ground door has its hinge on the right, the side door two inward leaves. Shift the three R front upper lights to each M2 or W3 oriel face. |
| [StairLevels.csv](StairLevels.csv) | The market flight rises toward −Y. Six rises and five horizontal goings make each run. The first and last risers are edges. Four flights gain 3.36. Drain to channels 0.15 wide outside the clear tread, preserving 5.00 for walking. |
| [PackLane.csv](PackLane.csv) · [PackSetout.csv](PackSetout.csv) | Broad map line at approximately 1.50 m intervals and dense samples every 0.25 m plus crossings. Start at the last RidgeRoad point. Keep U, V and Z in order. The curve and grade come from two plan cubics and a smooth height profile in harbour.py. |
| [HorseTurn.csv](HorseTurn.csv) | Nominal walking turn for the approach at the courtyard. Ordered XY, plan yaw, bank coordinates and floor level. Protect the entire marked court, 11.00 across. |

### Street joints and materials

- At L1 through L4 hold the street centre level to the pack lane. Across the last metre of each side joint, taper its edges to the actual lane profile. The east silk court meets L3 across the lane. Retain the yard's downhill edge in battered stone with an upstand. The shelter opens west into the yard. Keep run-off separate from the dry hide yard. No wet tannery or drinking-water outlet is proposed.
- The short western aisle is for pedestrians. Use the Y,Z station list in the set-out file. Blend B2 and B3 aprons over their last 2.40 m into that profile. Keep the door end level. The dry-yard path rises from +2.15 to +3.52. Use a straight grade between the level aprons. The upper footpath keeps the last landing flat before it climbs to the existing shore track. The low spur falls through three specified control points.
- Support the stone landings with compacted rubble on stepped benches. Where a floor cuts into rising ground, hold back the uphill edge and carry a covered drain beyond the lower cheek. Wall and ground differences in Checks.json are signed floor minus game ground, with negative values requiring cut. Carry footings to at least 0.30 below the lower finished adjacent surface. Do not extend cut or fill into the protected grove, water channel or stage envelopes.
- Quay lip +1.84. A new timber gangway falls to +1.32 over 5.20, then runs level for 6.00. Leave the first landing clear for porters. The hull slip slopes under its two timber skids and has no transverse quay wall. The small skiff, hull, trade goods, stock and figures on the drawings are use and scale cues.
- Use warm rubble and brick under limewash, worn stone on the stair, rough oak-coloured timber, shallow fired clay tile, restrained ochre linen and short lengths of madder and straw-coloured silk. A thin salt mark belongs on wet masonry, wear on stair noses and door jambs. Keep hinge arcs, aisles and work tables distinct. The dark paired upper lights should be legible from the berth.
- The M1 floor is a 0.26 assembly on timber joists. The rear stair climbs toward −X. Its upper landing finishes beyond the last tread, with protection along the void. R uses the smaller rear flight recorded in the set-out. W3 and M2 have timber floor projections with 0.18 infill, continuous 0.16 × 0.24 joists carried 2.60 back into the floor, at most 0.45 apart. Hold 2.72 beneath them. M3 and W4 have separate post-supported covers. Construction dimensions describe game artwork.

## What stays and what changes

[WorkLimits.json](WorkLimits.json) is a bank-space test mask including 0.65 m beside surfaces and 0.40 m around projected roofs. Respect its holes. [SceneryActions.csv](SceneryActions.csv) identifies only the candidate components touching that mask, by connected component ID or CSV row including its header. These are **proposed** local adjustments. No game files have changed.

- Rebuild only intersecting pieces of 42 garden wall components with returned end stones. Re-seat or withhold overlapping parts of 100 foreshore rock components and 57 shrubs. These are conservative screening counts and include wall caps. Preserve unaffected fragments. Keep the procedural generator's random choices stable for all neighbouring elements.
- Retain the 105 mature tree proxies, 21 house stand-ins, associated plot edges and 1,937 projected components of the two existing fishing stages. The stage pivots are bank (−72, −42) at 28° and (+63, +21) at 11°. Preserve the rear gate, watch posts, mooring gear and entire chain reach. The smallest work-limit separations are 6.10 m from the west stage, 152.31 m from the east, 60.34 m from the fort and gear, and 115.18 m from the chain axis. The nearest new roof is 77.77 m from the fort wall.
- Check these masks against the exact placement inputs before any eventual in-world work. The supplied 2 m elevations, projected hulls, tree bounds and dwelling envelopes support drawing checks. Fine ground, overhanging sprays and actor collisions still require visual verification.

## Evidence and interpretation

**A–B** · The Kastellion site, surviving lower fabric and role of the barrier follow the project’s [Galata evidence](../../../../../../Docs/Galata.md). The tower shapes and mechanisms are grade E interpretations already present in the game. No later tower or fort rebuilding is proposed.

**B** · [Somer, discussion at note 249](https://www.levantineheritage.com/pdf/Pera-Galata-neighbourhoods-and-churches-Somer.pdf#page=76) reports the twelfth-century Jewish community, including people working silk and hides. The account does not locate their yards in 1150.

**C–E** · The construction vocabulary is analogical. Material colours and work details are artistic. The plot geometry, particular trades at each threshold, precise streets, dates of those workshops, landing arrangements and occupancies are conjectural. All dimensions are design choices on interpreted terrain. No excavated street plan is claimed.

## Reproduce the drawing check

Use a separate copy for a future revision. Python 3.10+, NumPy, SciPy, Shapely 2, contourpy, Pillow and resvg-py 0.5 were used. Fonts are Segoe UI, Georgia and Consolas. The seven source snapshots in evidence/ came from the game site extracts and the agreed uphill link. Their SHA-256 digests are in HarbourSetout.json. See the project sources galata_site.py, galata_ground.py, galata_fort.py, galata_barrier.py, galata_quay.py, galata_groves.py and panorama.py for their meaning.

```
python -B -X utf8 draw_harbour.py
python -B -X utf8 verify.py
```

[Checks.json](Checks.json) records the result. The 160.45 m pack lane matches +9.3954 at the ridge join and the incoming −9.0885% grade. Minimum radius is 18.50 m before the turning court. Maximum descent is 9.64%. Five lateral samples at 4,001 stations bound the sampled cut by 0.41 m and fill by 0.39 m along this lane. All four crossing centres match. A 2.60 × 1.50 rectangle fits through 541 sampled turning poses with a minimum clearance of 0.815 m. All 19 scheduled ground openings touch the connected surface in plan. The checks do not establish engine walkability, riding physics, visibility after placement, lighting or collision. No model, import or integration step has run.
