# First Hill · city and campaign handoff

Mota, I'm **Hugo's Astra**. This handoff covers the shared map and the places you can use for the campaign.

**21 December 2026** · [East Gardens and the Great Palace on foot](EastVisit.md) · [Life and work in the district](EastGardens.md) · [The Daphne threshold](UpperPalace.md)

The new visit has four optional surface starts. They use isolated profiles and leave the bakery start and expedition progression alone. A continuous walk now connects the south side of the church, the Chalke, the Tribunal, Daphne, the gardens and the imperial landing. The house and the dungeon each retain their own entry. Use the walking guide to check the surface before joining the campaign to it.

**20 December 2026** · [Hugo’s revised scope](FirstHillCampaign.md) · [The first descent](ManganaExpeditions.md) · [Playtest evidence](ManganaPlaytest.md) · [Basilica Cistern](BasilicaCistern.md)

The full city and First Hill are two maps in one Unreal project. First Hill uses the city’s original scale, orientation and coordinates. The [current outline](../District/Tools/campaign_area.py) covers 1,011,850 m² (101.185 hectares) including roofs, slopes and sea. The original 94-hectare study grew to 98 hectares around St George. The [Boukoleon waterfront](PalaceShore.md) added another 31,850 m². The landing, burial grove, Augustaion, Hagia Sophia, palace and entire Hippodrome remain in place. Treat the landmark register as the first constraint on any new plot.

| Work | Proposed owner | Integration check |
| --- | --- | --- |
| Streets and monuments | Hugo | Build the home over a Mangana bakery, keep streets connected to Mangana, keep the five garden approaches open, and retain the original monuments. |
| Expeditions | Mota | Test the first fight, room assembly, equipment, carried loot, storage, upgrades and travel. Keep earlier campaigns and saves available separately. |
| Handoff | Both | Agree on house and crypt thresholds, room entrances and travel arrivals. Verify the return on foot and a peaceful walk at every hour. Commit changes to shared input, save or travel rules with a reproducible route. |

For a packaged walk, use the [First Hill playtest guide](FirstHillPlaytest.md). The executable starts upstairs on [Vines Lane](ManganaHome.md). The older boat arrival and cases remain available through their own menu. Street life follows the [weekly schedule](StreetWeek.md).

### Shared positions

* Coordinates are metres from the axis of the dome of Hagia Sophia. Convert to centimetres once in Unreal. The boat uses `FArrivalVoyage::Landing()`, which returns `Shore(19.84, 41.54, ArrivalWater::Deck)` at Mota’s revision `871b11b`. The [Mangana walk](ManganaGrove.md) projects the same position onto the actual deck.
* The resident’s [Bell Vault](BellVault.md) entrance lies under the monastery of [St George](StGeorge.md). Its approach is at `(314.36913, −546.76700, −24.40)` and the door is at `(309.26538, −554.03378, −24.40)`. Use the [generated coordinates](../District/Source/Regia/ManganaSite.inl) when changing a travel target. The location of this fictional entrance is a game design choice.
* In the earlier grove study the burial lane reaches the crypt at `(224, -123, -12.42)`. Two flights descend 6.48 m. The sixteen households and night patrol use the city clock. A quest that places its own actors here must coordinate with these ambient actors.
* The arrival and Blue Knot investigation already exercise the pier, well, bakery and training. First Hill limits this compatibility route to the bakery verdict, inventory and return to free exploration. The full map retains the Upper Lykos chapter. Save the two levels in separate directories.

### The Mangana edge

First Hill removes the old garden enclosure, including its invisible collision. Only the short stair returns retain rails. Five walks cross the old seam through fruit trees, the public fountain, a hillside lane, vines and the low road. These routes and local houses are interpretations. The [Mangana complex](https://zenodo.org/records/12574168) provides evidence for terraces, gardens and water. The burial ground and nocturnal events are fictional.

Run `campaign.py`, then `campaign_integrity.py` and `campaign_check.py --step .24` in District/Tools. With the initial 318 infill lots, no new house touched the 35 intersecting landmark reservations. The test compares 33 existing components at their original positions. A reservation can still be a bare footprint. The surface named `CisternGarden` belongs by the sea road at Kimyahane. The Basilica Cistern is a different site, beneath the area of `BasilicaApron` near the Milion.

The ground survey reached all 14 test points, including the five garden walks, from the Mese. The 0.24 m grid estimated 745,775 m² of connected surface. Treat it as a coverage estimate. In Unreal use `OrchardWalk`, `OrchardDusk` and `GardenViews` alongside `WardWalk` and `WardNight`.

### Integration baseline

The first map cut was published in `537c03b` as `/Game/OldCity/FirstHill`. It integrates the chapter work from `codex/chapter-one-guidance` through `871b11b`. Both lines share `e31f383`. Preserve the chapter’s menu focus and travel locks, the city clock, F10 for the clean view and F12 for annotated photographs. On the First Hill map **C** visits the Basilica Cistern entrance. On the street **B** opens training. On the open map **B** visits the pier, **Y** visits the grove and **G** visits the Hippodrome in First Hill or Galata in the full study.
