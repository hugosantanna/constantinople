# Above the Bosporus

Development work, 19 December 2026. This checkpoint starts at the north walk of Hagia Sophia. Follow the garden wall past its last tree, turn through the small arch, then climb beside the orchard. Two lanes join again by the lookout. The blue trail on the English and Portuguese maps shows the circuit. The first lookout is inland. The owner has since extended the goal to the waterfront.

## What is supported

- **B for relative positions, C for the approach.** The [University of Toronto Press plan around 1100](https://www.utphistorymatters.com/wp-content/uploads/2023/03/4.1-Constantinople-c.1100.pdf) and [Elam's discussion of the street network](https://istanbultarihi.ist/218-konstantinopoliste-ulasim) inform the relationship of the churches, Acropolis and Mangana shore. Earlier reconstructions of streets F and G are hypotheses. We keep [Hagia Eirene](https://www.thebyzantinelegacy.com/hagia-eirene) and the nearby Sampson site outside the housing blocks. Coordinates, grades, turnings and lot lines are D, in game metres from the dome. No measurement of a street in 1150 is implied.
- **C for use, D for appearance, E for address.** A cultivated fruit court draws on accounts of [gardens](https://studylib.net/doc/8236561/gardens-and-parks-in-constantinople) and the [Mangana foundation](https://www.thebyzantinelegacy.com/mangana). The grave covers and little oratory are speculative, informed by the association of worship with burial at the [twelfth-century Pantokrator](https://mcid.mcah.columbia.edu/istanbul-documentation-project/zeyrek-kilise-camii-pantokrator-monastery). No person, dedication or excavated grave is attributed to this court. The wine shop uses an earlier analogy in [the regulations of the eparch](https://uplopen.com/en/books/11745/files/177aa8aa-5322-44c1-bc1b-422f0e3249c7.pdf#page=36). The lodging is a conjectural court with rooms. There is no evidence assigning a brothel to one of these houses.
- **D for street life.** [Housefront rules](Housefronts.md) operate on the same private, address-based seed as the rest of the household system. Entries under `background` in [households.json](../District/Tools/households.json) let a group of homes reuse doors and windows without extra character rigs. Plot overrides can request `occupied`, `vacant` or `vacant-open`. A survey must confirm the front door before an empty room can open. Vacancy rates and lamp usage are choices for the game.
- Text and maps are evidence only. No scans, photographs, map tiles or outside game assets are used. All new forms are constructed from project geometry and materials.

## Day and night

Free exploration cycles through 12 minutes of day, five of evening and three of late night. Press **L** to advance or **Shift + L** to pause and resume the clock. The controller uses the top face button, with the left shoulder to hold the hour. Evening lights occupied windows. At night the rooms go dark and the little exterior lamps drop to 19% output. Morning extinguishes them. The church lamps follow their own lighting settings.

## Reproduction

From the district directory, bake the complete scene with `Tools/world.py` and `Tools/guide.py`. Run `Tools/passingcheck.py`, `Tools/laneaudit.py`, `Tools/frontcheck.py`, `Tools/headcheck.py` and `../verify.py --scene` with the project Python. The ground map surveys a single floor at each XY. The inn gallery requires an Unreal stair test.

Build and import through `Tools/Run.ps1`. Review `HeadlandWalk`, `HeadlandDusk`, `HeadlandTurn`, `InnWalk`, `WineWalk`, `GardenWalk`, `ChapelYard`, `WalkVacant`, `WalkHouses`, `HeadlandShoulder`, `HeadlandViews` and `HouseHours`. Only the first stop in each continuous walk uses placement. A fixed camera comparison is separate from a walk. Blender study areas include `NorthGate`, `UpperLane`, `Lookout` and `Headland`. Development checkpoints require packaged verification before release.
