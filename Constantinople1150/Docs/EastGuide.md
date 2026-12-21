# The palace on the First Hill visitor map

Open the surface map with **M** or **View**. From the Augustaion, follow the green line beyond the Chalke. The western walk reaches Daphne, the mosaic court and the lower gate, passes through the Chrysotriklinos and descends to the marble landing at Boukoleon. The eastern walk connects the kitchens, Magnaura, the orchards and the Nea. Fine sand-coloured paths show side streets.

The same green routes appear on the corner map. Diamonds mark places to find on foot. The round travel keys and the three shortcut cards keep their original destinations. The lower gate has an open diamond so the passage stays visible. The surface sheet omits underground passages.

| English | Português do Brasil |
| --- | --- |
| Palace, gardens and harbour | Palácio, jardins e porto |
| Lower gate | Porta inferior |
| Chrysotriklinos | Salão Dourado |
| East Gardens | Jardins do Leste |
| Boukoleon harbour | Porto de Bucoleão |

## How the plan is drawn

[East Gardens](EastGardens.md) names a district of the game. The plan describes the playable reconstruction. For the limits of the historical evidence see the notes on [Magnaura](EastMagnaura.md), [the Nea](EastNea.md), [the lower palace](EastGold.md) and [the harbour](PalaceShore.md).

[The campaign guide](../District/Tools/campaign_guide.py) uses [the palace survey](../District/Tools/east_guide.py) once for both scales. It projects exterior surfaces from the current First Hill meshes in district metres, retaining actor translation, rotation and scale. Roofs, terraces, water and planted beds have separate colours. It adds the 19 rooms and 11 shop counters replaced by the [household build](EastHouseholds.md). The original survey supplies the other 66 homes. At Boukoleon the plan applies the same terrain cut as the harbour model before drawing the quay and breakwaters.

Two small profiles keep their measured shapes on the printed plan. When moving either structure, update these coordinates too.

| Feature | District measurements in metres |
| --- | --- |
| Lower enclosure | Y 525.38 from X −21.62 to 118.63. The two passages at X 8 and 90 each span 5.70 metres before the door fittings. |
| Porphyra | A square 10.84 metres on each side, centred on X 32.30, Y 694.10 with yaw −32.5°. |

## Rebuild and review

The standard First Hill bake writes the scene and the household and palace reports before drawing the guide. The route records in `District/Saved/DistrictReview` must come from that same bake. The survey checks the waypoint count and three-dimensional length against `UpperPalace.json` and rejects a relocation after the first point.

Review `FHPlanEN`, `FHPlanPT`, `FHResidentEN`, `FHResidentPT` and `FHNeighbourhood` under `District/Checks/Campaign/Guide`. In the native game inspect `city-first-hill-plan`, `city-hill-minimap` and `city-track-bend-plan` in both languages. The court leader passes between keys **3** and **8**. Follow the lower gate route in both directions, check that the harbour mouth is open, then switch languages and verify that the area figure clears the title. On the resident sheet **Y** should point at São Jorge.
