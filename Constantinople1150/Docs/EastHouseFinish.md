# East gardens household finishes

**First Hill, circa 1150 · Street material study**

At the herb seller, look above the striped awning for small red fruit hanging under painted arches. The wall behind it has lost part of its last coat of lime. The next house carries the same colours down to a pair of brick courses and a rubbed timber sill. Follow the timberwork into the covered studio, where the fruit pattern gives way to the much finer vine in the mosaic samples.

## Scope and evidence

The [East Gardens brief](EastGardens.md) calls for warm limewash, worn timber and the working side of a palace garden. The [housing study](Quarters.md) and [household evidence](EastHouseholds.md#evidence-and-limits) distinguish documented building materials from the invented addresses. The European Centre for Byzantine and Post-Byzantine Monuments describes [domestic construction and household arrangements](https://exploringbyzantium.gr/EKBMM/Page?id=36&lang=en&level=1&name=ypomeleti&sub=530&template=accessible).

* **Grades B–C** cover the material families and comparisons used for domestic construction. The evidence cannot assign a surviving paint sample to a particular house here.
* **Grade D** covers all the visible recipes, including the crowned fruit, colour combinations, stone sizes, thickness of mortar, tool marks and degree of wear. The little fruit is a wayfinding detail inspired by the orchard. It carries no claim about a historical neighbourhood emblem.
* **Grade E** covers the individual businesses, their locations and their connection to court supplies. *East gardens* is a production name.

## Two paths through the campaign

The first pass used the Cypress Close palette on the inherited houses. The open workshops subsequently added to the hill were built in a separate set of meshes. Both now use the [same three procedural finishes](../District/Tools/east_house_finish.py).

| Surface | Repeat in metres | Texture size | Treatment |
| --- | ---: | ---: | --- |
| Shell lime | 4.50 × 3.30 | 1,024² | Warm cream over faded pink, swept float marks, damp and a hand-painted border |
| Mixed masonry | 3.84 × 3.08 | 1,024² | Uneven lengths of pale stone, a pair of short brick courses, recessed joints and remnants of lime |
| Painted timber | 0.48 × 1.81 | 512² | Long grain, small knots and exposed wood through four restrained pigment mixtures |

The [house pass](../District/Tools/house_surfaces.py) finds each prototype by its surveyed pivot. All 66 private dwellings and 51 separate sets of joinery use the Gardens group. Broad ground-storey panels, including the older brick wall type, carry the new stonework. Small brick arches, iron straps and dressed jambs keep their existing details. Shared doors, tiled roofs and screens retain the [domestic craft library](HouseFinishes.md).

The [workshop pass](../District/Tools/east_house_finish_work.py) resolves each plaster triangle back to its own house within a shared batch. The fronts of 19 workrooms and 11 counters use the local finishes. Nine selected lower fronts get the fruit border aligned to the sill. The remaining washes stay quiet. The two low stone returns in each of the ten planted courts and timber in the five open work areas carry the same materials. The new slots in these pieces reuse exactly the same nine map files as the private houses.

The survey, actor poses, movable leaves, shutters, shop blinds, lighting, paths and appointments stay unchanged. Architectural decoration outside the household set uses its existing assignments. The full-city study keeps its own material table.

## Verification

Run in `District` after a fresh campaign bake.

```powershell
python -B Tools/house_check.py
python -B Tools/east_house_finish_check.py
```

The [general check](../District/Tools/house_check.py) verifies the housing prototypes, their unchanged geometry and the colour, normal and packed surface maps. The [East check](../District/Tools/east_house_finish_check.py) looks for material leakage, altered signatures, collapsed texture coordinates and missing garden returns. It then tests the first static surface along short rays aimed at all four sides of every building. Each side has 17 positions and three heights above the local sill, at 1.20, 1.61 and 2.02 metres. These samples include untreated trim, goods and pottery. They exclude moving leaves, people and scenery beyond the local house kit.

The isolated campaign study found the new finishes on 17,107 of 19,584 samples, including 3,249 of 4,896 facing the street fronts. All 96 buildings had visible local finishes. Both rear walls were present in all ten planted courts. The figures measure surface assignment within that test, without estimating how much of the player's screen a building will occupy.

Inspect `HerbSteps`, `Measures`, `Loaves`, `HerbWell` and `Studio` on the `EastHomes` route. The `EastHours` route checks the same district during trading hours, closing and reopening. Engine lighting and live movement require a game review.
