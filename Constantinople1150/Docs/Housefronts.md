# Houses along a street

Use [the household rules](../District/Tools/households.json) to give a row of houses different plans, incomes, occupations, fittings and routines. The plot address determines the random draws. A new neighbour cannot change a weaver into a potter. Architecture outside the household, including roof shape, still comes from the parcel survey.

## Street parts

[Housefronts](../District/Tools/housefronts.py) fits pieces in the coordinate frame of an actual doorway. [Frontwork](../District/Tools/frontwork.py) builds the original meshes in metres. Each part is generated once on demand, then placed as an instance. The meshes share the district's existing material library.

| Seat | Alternatives | Constraints |
| --- | --- | --- |
| Door cover | Uncovered, boarded, tiled, tied reeds, natural linen, madder or indigo cloth | Clear width for the existing jambs, approach depth and storey height |
| Support | Pegged knee, forked strut or stepped console | Only under a cover. The modest profile omits carved consoles. |
| Fascia | Pegs, lozenges or stepped apron | Only on a stiff tiled or boarded edge |
| Window | Clear, reeds, cloth or slats | One rectangular high opening separated from the gate. Preserve arches, shutters and existing veils. |
| Work | Jugs, nested bowls, grain, baskets, braids, dyed skeins, pale wool or coils | Fit on blank wall. Which goods appear depends on the household's trade. Shipping remains restricted to profiles with a landing. |

A multiply-all-the-columns count would include impossible houses. Use the baked list in `Art/Scene/world.json` under `parcels[].frontage` to count what was placed. A missing slot means the wall stayed clear. Doors keep their collision, leaf swing, furniture, work stations and route anchors.

## Author a house

Read its key in the parcel's `household`. In the `plots` dictionary set a `frontage` object under that key. For example, `"SouthLane_-15219_14989":{"frontage":{"cover":"indigo"}}` specifies the weaver's dyed awning while leaving the remaining rolls alone. Unknown slots, infeasible parts and a fascia without its supporting roof fail the bake. Use the existing numeric `variant` only to re-roll the entire unlocked household. Keep the project seed for a repeatable street.

## Acceptance

1. Bake the district from source. Run `python Tools/frontcheck.py` and `python Tools/laneaudit.py` from `District`. Compare the placed models against the recipe and inspect the collision survey.
2. Compare both potters' houses (plots 028 and 029 in the original South Lane) and the two weavers. Inspect the underside in a slow walking view, the reverse view from the doorway and the long view after dark. Check for floating pegs, empty shelves, clipping and repeated bands of identical colour.
3. Test the door crossings in Unreal with `Tools/Run.ps1 Review -Route WalkHouses -GroundOnly -CheckCrowd`. Recheck the lane with the camera near the fascia and window blinds. Keep captures and generated masters outside Git.

## Dating, evidence and rights

These are game designs for the broader 1150 setting. **C** for domestic workshops, variable resources and regional building practice. See [Middle Byzantine secular architecture](https://smarthistory.org/middle-byzantine-secular-architecture/), [Byzantine houses](https://exploringbyzantium.gr/EKBMM/Page?id=42&lang=en&level=3&name=ypomeleti&sub=538), [household equipment](https://exploringbyzantium.gr/EKBMM/Page?id=43&lang=en&level=1&name=ypomeleti&sub=548&template=accessible) and [domestic weaving](https://exploringbyzantium.gr/EKBMM/Page?id=42&lang=en&level=3&name=ypomeleti&sub=545). The Metropolitan Museum's [incised bowl](https://www.metmuseum.org/art/collection/search/812957) is a 10th–13th century comparison for glazed earthenware. **D** for all dimensions, supports, hems, combinations, pigments, vessel profiles and display choices. **E** for assignment to particular lots. No plate, model or museum photograph is included. See [the district sources](HISTORICAL_SOURCES.md).
