# Domestic finishes on First Hill

20 December 2026 · Development art for the [First Hill campaign](FirstHill.md).

## Design

Walking inland from the landing, look up at the line underneath the eaves. A painted wave appears on some porters’ homes. A few alleys farther on, the dyers use lozenges. In Cypress Close, green plaster and leaf borders sit above the darker stone walls. Most houses keep plain walls. Different widths, wear and original shop pigments break up successive façades.

The broader [housing study](Quarters.md) records the evidence for materials and forms. The motifs, colour choices, wear patterns, allocation of trades and boundaries here are **grade D artistic interpretation**. These textures supply no new evidence for the exact decoration of an individual building in 1150. All artwork comes from original procedural code using the project’s own mortar, lime and float-stroke functions.

| Area used for art | Homes | Eave treatment on selected walls |
| --- | ---: | --- |
| Porters’ Courts | 125 | A double wave with a pearl against a pale blue-green wash |
| Dyers’ Steps | 149 | Nested indigo and madder lozenges |
| Cypress Close | 213 | A leaf stem on soft green plaster |
| Upper market | 246 | Linked circles and rosettes |
| Mese | 49 | A two-tone braid on cooler lime, with the shop row’s original pigments |

The five groups include nearby older housing as well as the named courts. The count covers 318 new homes, 436 older slope homes, 16 burial lane façades and 12 Mese shops. It describes exterior treatments. The façades do not imply accessible interiors or new residents.

## Build

The [surface assignment](../District/Tools/house_surfaces.py) runs after the campaign merges its newly generated objects into the scene. The master city retains its original materials. Each eligible campaign prototype is shared within a ward. The full city, bakery, churches, palace, cistern and tomb have no material assignments in this pass. The guide and survey accept both the original and the campaign names for the same house positions.

The [generator](../District/Tools/house_craft.py) creates 14 sets of sRGB colour, tangent normal and packed occlusion, roughness and metal maps. Thirteen are 1024 pixels square. A 2048-pixel field covers 12 channels of clay roof tiles across 4.2 metres. Each material uses the existing Unreal recipe and allows mip streaming. Only the generated campaign models reference the new textures. Source inputs and the full-city manifest stay unchanged.

* Wall height sets the border just below the eave. Gables and horizontal window sills use separate projections. Exposed lime, undercoat and mortar share the same relief under raking light.
* The lower storeys mix paired brick courses, salvaged stone with patches of old lime and dressed limestone with interrupted tool strikes. The five areas vary the proportions and the colour of the stone. The existing floor beams and eaves carry the grain along their length.
* The iron nail heads and the rubbed handhold respond differently to light. Door rings, straps and hinges retain their existing geometry. Only 202 of 754 flat door leaves have incised rosettes.
* Four recessed screen treatments replace solid dark patches on 9,422 existing window panels. These are texture details. The campaign’s 160 moving shutters still rotate on their original hinges.
* The woven border follows the fold over each of 333 shop awnings. The existing merchant row keeps its own shop colours, measured from the master material settings.

## Reproduce and inspect

After the base district bake, run the following in the `Constantinople1150` folder of the integrated campaign checkout.

```powershell
python -B -X utf8 District/Tools/campaign.py
python -B -X utf8 District/Tools/house_check.py
python -B -X utf8 District/Tools/house_proof.py
```

The [check](../District/Tools/house_check.py) compares vertex positions, normals, detail coordinates and triangle indices against each original model. It checks all new material coordinates for collapsed triangles, beam grain direction, signatures against the exported bytes, all twelve shop tints against the master and the 42 map channels. The [lighting proof](../District/Tools/house_proof.py) writes `District/Checks/Campaign/HouseProof.png` under a common side light. The proof omits atmospheric lighting and the world-space weather shader.

For the game review, import First Hill, then run `District/Tools/Run.ps1 Review -FirstHill -Route HouseViews`. Inspect the threshold, timber grain, frieze position, cloth fold and window edges. Compare `Cypress` with `CypressDark` and `Mese` with `MeseDark`. Check the roofs at distance and the original groves from `WardViews` and `GardenViews`.

**Development review** · The first nine Unreal `HouseViews` frames showed grain running vertically on the long beams and the same paired brick rows in several foreground views. A follow-up isolated bake checked all 4,016 beam faces, 325 models, 1,626 affected placements, 23,503 textured prototype triangles and 42 maps. The housing counts and areas above describe this bake. Inspect the revised beam and wall treatments again in the combined Unreal campaign before release.
