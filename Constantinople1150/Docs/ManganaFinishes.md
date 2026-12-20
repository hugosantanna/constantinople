# St George at Mangana

The church, garden terraces and monastery cistern form a sequence of surfaces for First Hill around 1150. Rose-coloured brick and pale banded masonry distinguish the monastery from the cool limewash of the adjacent homes. The floor of cut green stone and the bronze doors belong to the monumental entrance. The cistern carries a lower water stain and deposits left by earlier water levels.

All eight surfaces are original procedural artwork. No image, excavation plate, existing landmark texture or third-party model is copied into the materials. The [Mangana landing notes](Mangana.md) and [grove survey](ManganaGrove.md) give the larger setting.

## Evidence and interpretation

* **B/C · Site.** The [archaeological summary of St George](https://www.thebyzantinelegacy.com/georgios-mangana) describes the reconstructed vaulted substructures, connected cisterns and evidence of terracing. [Ayşe Ercan Kydonakis, chapter 12 and note 27](https://link.springer.com/chapter/10.1007/978-3-031-68869-0_12) revisits the site after later rescue excavations. The 2018 sanctuary excavation yielded a decorated marble floor and fine tesserae. The identification and appearance of individual spaces in 1150 remain uncertain.
* **B/D · The green wheel.** [Michael Psellos, Chronographia VI §§185–186](https://sourcebooks.fordham.edu/basis/psellus-chrono06.asp) describes green stones and alternating colours on floors and walls during an earlier design, followed by another change of plan. The green leaves take their cue from his description. The eight-petal wheel, corner rosettes, cuts and spacing are new designs. The first phase of the south church of the [Pantokrator monastery](https://www.thebyzantinelegacy.com/pantokrator-monastery) supplies a local twelfth-century comparison for opus sectile and revetment.
* **C/D · Marble and masonry.** The [Art of Making stone catalogue](https://aofm-os.kdl.kcl.ac.uk/explore/materials/7/) records white and grey-streaked marble from Marmara Island. This is a visual comparison. The blue cast, vein paths and panel dimensions are artistic choices. The [brick and mortar study at Üsküdar](https://pp.bme.hu/ci/article/view/8868) and [district wall notes](HistoricMasonry.md) inform the thin clay and deep lime beds. The five brick courses, four stone courses and vault bond are an interpretation of period materials at Mangana.
* **C/D · Water and gardens.** The [Haramidere cistern study](https://jag.journalagent.com/z4/vi.asp?pdir=megaron&plng=eng&un=MEGARON-45712) describes hydraulic plaster in a regional comparison. The ochre colour, state of preservation and waterlines here are invented. The garden flags, colourful inserts, moss, ordinary house finishes and weathering are likewise grade D.
* **C/D · Doors.** The [VIVE account of the 1070 gate for St Paul Outside the Walls](https://vive.cultura.gov.it/en/discovering-byzantine-door) documents two leaves, cast copper-alloy panels, silver wire decoration and work in Constantinople. Its panels are flat. Our relief, palmettes, chased rosettes, bosses, metal colours and number of plates are interpretive. There is no claim that these doors were found at Mangana.

## Material contract

Call [mangana_finishes.register(world)](../District/Tools/mangana_finishes.py) immediately after the First Hill ground materials, before building the site meshes. Registration fills both the working surface table and the campaign manifest. It changes no existing mesh or unrelated material. Use U rightward and V downward on vertical faces.

| Material | Repeat in metres, U × V | Fitting |
| --- | --- | --- |
| `FG_Cloister` | 3.60 × 3.60 | Two masonry bands per repeat. Keep courses level across piers. |
| `FG_Brick` | 2.88 × 2.88 | Rose brick vaults. Follow the curve with the wall or vault UVs. |
| `FG_Marble` | 1.80 × 3.60 | Figured pale revetment. Reflect adjacent panels to book-match where useful. |
| `FG_Sectile` | 2.40 × 2.40 | One green stone wheel per square. Centre the design at UV (0.5, 0.5). |
| `FG_Cistern` | 3.20 × 3.20 | The strongest stain lies at V 0.75. Use one vertical field on the rendered part of a wall to avoid multiple full waterlines. |
| `FG_Paving` | 3.00 × 3.00 | Clip-cornered flags for a garden walk. |
| `FG_Wash` | 3.60 × 3.60 | Subdued, unmarked limewash for nearby homes. |
| `FG_Portal` | 1.20 × 3.00 | Fit one entire leaf to UV 0–1. Reflect U on the other leaf. Put the pull mount at U 0.70833, V 0.68, or 0.96 m above the sill at full size. The ring itself belongs to the mesh. |

The bronze and marble maps are 2048² for close views. The remaining six sets are 1024². `_C` holds sRGB base colour, `_N` contains DirectX tangent normals and `_M` packs linear occlusion, roughness and metal. Only the doors contain metal. The generator works in short single-threaded strips with adjacent height samples on each edge. This limits temporary memory while preserving normals across strip boundaries.

## Inspection

Run from the project directory. The first command checks the isolated materials and writes two offline lighting studies. The second renders the close-up plate. The optional third command checks assignments after a campaign bake.

```powershell
python -X utf8 -B District/Tools/mangana_finish_check.py --proof
python -X utf8 -B District/Tools/mangana_finish_proof.py --detail
python -X utf8 -B District/Tools/mangana_finish_check.py --scene District/Checks/Campaign/Scene
```

The [surface checks](../District/Tools/mangana_finish_check.py) cover the eight material names, scales, cache, strip continuity, normal lengths, waterline, metallic mask and periodic edges. The [proof renderer](../District/Tools/mangana_finish_proof.py) writes `District/Checks/Campaign/ManganaWalls.png` and `District/Checks/Campaign/ManganaInlay.png` from the original generators. Review actual light, texture streaming, panel fit, entrance hardware and the height of the water stain in the combined Unreal build.

For the closest views, inspect `District/Checks/Campaign/ManganaDetail.png`. The rosette leaves are fluted, the pull mount stands about 22 mm proud in the normal field and narrow blue-grey veins lie under the polish of the marble. These effects depend on lighting. The normal map leaves the silhouette and collision unchanged.
