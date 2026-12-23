# Galata • The working quay and market stair

**Drawing issue 2 · 21 December 2026 · approved for modelling**

Start with [the two plans](09-Comparison.png), [the walking views](10-StreetViews.png), [the new oblique drawing](06-Oblique.png) and [the free approaches](11-Circulation.png). For the geography use [01](01-Approach.png). For building set-out use [02](02-Quarter.png), [03](03-Market.png), [04](04-Elevations.png), [05](05-Ground.png), [07](07-Details.png) and [08](08-Setout.png). Every numbered file has editable SVG and 3000 × 2100 PNG versions. The stated scales apply to the SVG printed at 600 × 420 mm without fitting. The generator can also make smaller previews.

## Why the plots turn

The first harbour model revealed a row of parallel fronts on either side of the stair. This revision keeps the same use, width, depth, openings and heights of every building. Only the factor’s house M1 and the hull shed B1 keep their original centres and bearings. M1 still faces the berth and B1 still straddles the skids. The other twelve centres move independently.

| Place | New local bearing | What the angle does |
| --- | --- | --- |
| Cooper and spar store | W1 +11°, B2 −23° | The hood presents its end toward the stair. Opposite the shed a tapered yard receives the service path from the hide store. |
| West lane | W2 −14°, W3 −16°, W4 +20° | The first two shops open into the stair. The drain bends at the loft and leaves a dry ledge for the staves. The upper porch turns toward the garden route. |
| Carrier side | M2 +14°, M3 +12°, M4 +7° | Changes in setback widen the twine court and make the inn bench a recess clear of the crossing. |
| Outer work | B3 +11°, T1 −21° | The shipwright’s loft follows the garden edge. The dry store faces the footpath at the opposite end of the site from the silk. |
| Silk | S1 −18°, S2 +21° | The workroom follows the uphill shoulder and the open gallery turns back to shelter the two racks. |

The [selected harbour painting](Paintings/A-Quay.png) and [market painting](Paintings/A-MarketStair.png) guide the character. The two eye studies use paired station points at 1.65 m, looking inland along −Y. The first stands on the quay. The second stands on the landing above F1. Figures, distant planting, shadows and fine fittings are illustrative. Sheet 06 is a projected drawing. Numerical set-out comes from the tables.

## Reading the dimensions

All dimensions are metres. Origin X 0, Y 0 is the existing west fishing stage pivot. X runs approximately ten degrees north of east. Y points seaward and down the page. Z is height above the game water plane. The bank origin is U −72, V −42. Use the site rotation once.

```
U = -72 + cos(28°) X - sin(28°) Y
V = -42 + sin(28°) X + cos(28°) Y
Blender coordinates = (X, -Y, Z)
```

[Transforms.csv](Transforms.csv) is the placement authority. Each old pivot is the finished plan centre at the existing threshold. Translate that pivot to the new centre and rotate about the new centre. Positive yaw is clockwise when looking at the printed plan. The column Rz_Blender_deg already reverses this sign. Do not combine the bank yaw with the local rotation. The [transfer notes](Transfer.md) explains how to retain the existing modules.

| Data | Meaning |
| --- | --- |
| [HarbourSetout.json](HarbourSetout.json) | Revised plan and bank corners, angles, annexes, canopy, screens, racks, working reserves, boats, levels and transforms. Geometry is already placed. |
| [ModuleBasis.json](ModuleBasis.json) | Unturned dimensions shared with the first model. Use for rigid reuse only. |
| [Buildings.csv](Buildings.csv) and [RidgeLines.csv](RidgeLines.csv) | Absolute sill and ridge levels. Width follows each building’s local X. Ridge endpoints include the overhang. |
| [Openings.csv](Openings.csv), [OpeningPositions.csv](OpeningPositions.csv) and [DoorLandings.csv](DoorLandings.csv) | Reusable templates, revised jamb endpoints and approach points. The two end columns follow the local face coordinate. |
| [SurfaceLoops.json](SurfaceLoops.json), [Cheeks.csv](Cheeks.csv) and [StairLevels.csv](StairLevels.csv) | Public paving outlines with a boundary sample interval no greater than 0.20, exact cheek lengths and all 24 public risers. Height functions are in streets.py. |
| [PackSetout.csv](PackSetout.csv), [PackLane.csv](PackLane.csv) and [HorseTurn.csv](HorseTurn.csv) | Graded route at approximately 0.25 m, site overview at approximately 1.50 m and a 541-pose turn. All three are byte-identical to issue 1. |
| [BankFootprints.json](BankFootprints.json) and [WorkLimits.json](WorkLimits.json) | Bank-space outlines for the overview and the proposed limit of disturbance. Subtract interior holes in the latter. |
| [Clearances.csv](Clearances.csv), [SwingChecks.csv](SwingChecks.csv), [SeamChecks.csv](SeamChecks.csv) and [Checks.json](Checks.json) | Minimum gaps, leaf sweeps, contact levels and geometric test results. Positive fill means the floor lies above sampled terrain. |

## Access and tradeoffs

The 4 m by 4 m carrier corridor ties to the ridge at bank (−5, −170, +9.3954) with the incoming −9.0885% grade. Its centre runs 160.45 m to the quay. The maximum descent is 9.64% and the minimum approach radius is 18.50 m. Five lateral samples at 4,001 stations found up to 0.41 m of cut and 0.39 m of fill. A 2.60 × 1.50 m envelope including packs clears the lane and turning circle boundary by at least 0.815 m over 541 poses. The lowest outgoing plank falls 0.52 over 5.20 m to the 6.00 m level berth.

Changing the angles leaves less room in two places. The W1 roof stands 0.511 m beyond the clear 5 m stair, or 0.211 beyond its outside cheek. The M4 roof stands 0.643 m beyond the already clear pack lane. The nearest neighbouring eaves, B1 and W1, have 1.841 m between them. Extending tiles, shutters or stock into these spaces needs another check. M4 is the closest eave to the lane. The moved hitching space has a separate 0.30 m margin.

A 0.40 m radius pedestrian centre can reach all nineteen approaches, both open frames, the berth, the rear track and the carrier lane in the plan. All nineteen approach rectangles match their thresholds across the full opening. The side door of M1 has a 0.95 m apron. The other approaches are 1.20 m deep. Use a point 0.85 m right of the porter bay centre to clear the porch post. All 94 original shutters and doors were checked through their design arc in 1° increments with a 77 mm hardware allowance. Low shutter sweeps were removed from the available walking area. The nearest remaining low shutter clearance to a work pocket is 0.249 m. Upper shutters can overlap the plan footprint of low stock. The swing table reports plan gaps without vertical separation.

The first two checks identified a small mismatch beside the lane and another at the top footpath. The northern corner of the quay now follows the last metre of carrier grade. A 2.10 m level head starts the rear walk before its 8.64% incline to the old track. Thirty-four shared paving boundaries were sampled at 0.08 m or closer. The largest numerical discrepancy was 0.000017 m including tolerance at a seam endpoint. The drain and hide path reach 11.59% and 12.01% along their alignments and are for pedestrians. The 2 m game grid implies up to 0.89 m of cut behind W4 and 0.99 m of fill under S2 at the perimeter samples. Finish those edges with separate returns and provide a protected edge where there is a drop.

The scope of these tests is drawing geometry. The walking test includes the marked reserves, timber post allowances, frame screens, boat envelopes and low shutters. It does not resolve loose props outside those reserves, interaction within a module, hidden footing geometry or vertical capsule clearance through an actual game collision mesh. The artists must check these in context at the later stages. No new model, import, game test or approval is part of this issue.

## Protected site and interpretation

The fort wall is 79.27 m from the nearest new roof. The work limit clears the fort and gear by 60.34 m, the chain centreline by 115.18 m, the west stage by 6.10 m and the east by 152.31 m. It clears the preserved hillside plot hulls by 8.33 m, the closest of 21 house proxies by 4.96 m and all 105 mature tree bounds. The tightest tree margin is 0.168 m at PortPreserve row 36. Keep the 1,937 projected stage components and the entire channel clear.

[SceneryActions.csv](SceneryActions.csv) lists screening candidates for later site work. Clip only intersecting fragments of 42 garden wall components and return the cut stone ends. Review 100 shore stone components and 57 shrub envelopes. Keep all sound neighbouring pieces. Compared with issue 1, add shrub rows 149 and 393 to the local review and release rows 185 and 187. The work mask uses a 0.65 m paving margin, a 0.40 m roof margin and a local 0.10 m buffer around the hitching space. None of this scenery has been edited.

**A–B** The fort site and chain function follow the project’s [Galata evidence](../../../../../../Docs/Galata.md). The reconstructed upper works and mechanisms are inherited game interpretations. **B** The twelfth-century community and work in silk and hides have period support in [Somer, note 249](https://www.levantineheritage.com/pdf/Pera-Galata-neighbourhoods-and-churches-Somer.pdf#page=76). The account does not locate individual trades in 1150. **C** Bonded rubble, timber and clay pantiles are analogical choices. **D–E** The angles, niches, building assignments, dates, colours, dimensions and plot boundaries are design proposals on game terrain. They make no claim to an excavated street pattern. Dry hides stay separate from clean silk handling. No wet tanning or drinking-water works are introduced.

## Reproducing the issue

Run in an independent copy. The seven files in evidence contain the game elevation grid, preserved markers, landscape components and the agreed incoming road. Their hashes are in HarbourSetout.json. The drawings use Georgia, Segoe UI and Consolas. The working environment used Python with NumPy 1.26, SciPy 1.15, Shapely 2.1, contourpy 1.3, Pillow 10.3 and resvg-py 0.5. Set the Python package path as needed.

```
python -B -X utf8 draw_harbour.py
```

The script regenerates the tables, checks all numeric assertions, renders the SVGs and confirms that both PNG sizes decode. Verification.json records file hashes. The earlier plates are preserved at revision d1d7481.
