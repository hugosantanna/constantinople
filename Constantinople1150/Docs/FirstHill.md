# First Hill · city and campaign handoff

**20 December 2026** · [Hugo’s outline for the bakery on the Mese](FirstHillCampaign.md)

The full city and First Hill are two maps in one Unreal project. First Hill uses the city’s original scale, orientation and coordinates. Its 94 hectares include roofs and sea. It keeps the landing, burial grove, Augustaion, Hagia Sophia, palace and entire Hippodrome. Treat the landmark register as the first constraint on any new plot.

| Work | Proposed owner | Integration check |
| --- | --- | --- |
| Streets and monuments | Hugo | Keep streets connected to Mangana, replace the continuous grove wall with a garden edge, and retain the original monuments. |
| Campaign | Mota | Keep story, quest order, encounters, menus and choices together. Identify any actors and entrances the city should reserve. |
| Handoff | Both | Test arrival, well, bakery, practice and the return to the street. Commit changes to shared input, save or travel rules with a reproducible route. |

### Shared positions

* Coordinates are metres from the axis of the dome of Hagia Sophia. Convert to centimetres once in Unreal. The boat uses `FArrivalVoyage::Landing()`, which returns `Shore(19.84, 41.54, ArrivalWater::Deck)` at Mota’s revision `871b11b`. The [Mangana walk](ManganaGrove.md) projects the same position onto the actual deck.
* The burial lane reaches the crypt at `(224, -123, -12.42)`. Two flights descend 6.48 m. The sixteen households and night patrol use the city clock. A quest that places its own actors here must coordinate with these ambient actors.
* The arrival and Blue Knot investigation already exercise the pier, well, bakery and training. First Hill limits this compatibility route to the bakery verdict, inventory and return to free exploration. The full map retains the Upper Lykos chapter. Save the two levels in separate directories.

### Integration baseline

The first map cut was published in `537c03b` as `/Game/OldCity/FirstHill`. It integrates the chapter work from `codex/chapter-one-guidance` through `871b11b`. Both lines share `e31f383`. Preserve the chapter’s menu focus and travel locks, the city clock, F10 for the clean view and F12 for annotated photographs. On the street **B** opens training. On the open map **B** visits the pier, **Y** visits the grove and **G** visits the Hippodrome in First Hill or Galata in the full study.
