# The upper palace and the passage under Daphne

For Mota’s procedural dungeon work, see [the asset guide and proposed first run](DaphneExpeditions.md) and the [12-room reference](Daphne1150.json).

The Windows shortcuts in **UpperPalace/Play East Gardens** launch the packaged game. **UpperPalace/Walk East Gardens** is the heavier local editor edition with an optional private portrait. Both sets start on foot in the fruit garden, the Tribunal, the old Daphne wing or the imperial harbour. Each has a separate temporary profile. The [loading bar](../District/Tools/PalaceLoading/README.md) appears only at launch. In packaged visits it briefly checks the initial view and releases on player input. The older three bookmarks under **UpperPalace/Play** still use **F9** on foot with the map closed.

The [First Hill visit](EastVisit.md) has four starts. **2 - Great Palace** puts you on the Tribunal facing the high stoa. To approach on foot from Hagia Sophia, walk south through the Chalke into the guard court. Cross the little gate at the garden end of its west wall, then turn into the Tribunal. Listen for the fountain. The desks face a busy court during the day. At dusk the clerks leave, two lights move along the portico and office steps, and the garden patrol remains.

From the high stoa, take the curved arcade of the Onopous to the lower terrace. Enter the [Hall of the Nineteen Couches](EastBanquet.md) from the north or through the service door on the western lane. You can also reach Daphne around either side of the hall. The two oratories, short portico and font lead to the Augusteus. Step on the western seal to raise the grille on the way back. The timber gallery gives a second view of this route. The other stair descends into the service chambers.

## Evidence and choices

| Grade | What guided the work | What the player sees |
| --- | --- | --- |
| B | [Paul Magdalino, *Court and Capital in Byzantium*, pp. 139–140](https://brill.com/display/book/9789004206236/9789004206236_webready_content_text.pdf#page=148) describes the older palace's continuing administrative role despite the imperial household's move toward Blachernae. | A staffed precinct. The exact location of the desks, who works there and their shifts are design choices. |
| B | [Maria Parani, *Mediating presence*, pp. 8 and 13–14](https://doi.org/10.1017/byz.2017.33) discusses the use of curtains and thresholds on earlier ceremonial routes. | Curtains, paired columns and changes of direction separate public and guarded spaces. The textile designs are original. |
| C | [Jan Kostenec, *Observations on the Great Palace at Constantinople*, figs. 4–6](https://centaur.reading.ac.uk/84544/) proposes connections between the Tribunal, banquet hall and curved court. Other reconstructions exist. | The Hall of the Nineteen Couches stands west of the curved court in this model. Its use in 1150 is uncertain. The entrances and preparations for a meal are interpretations. The Augusteus is a different hall from both the Magnaura and the open Augustaion beside Hagia Sophia. |
| D | The placement follows the project's surveyed landmarks and interpretive palace plans. | The new gate, garden planting, damaged eastern gallery, repair bench, finishes, residents and terrace heights are proposals. The damage is confined to one part of the old complex. |
| E | The dungeon is an original game space. The [donjon d20 generator](https://donjon.bin.sh/d20/dungeon/) with seed 1150 suggested the iron coffin with its guardians, mineral veins, a ruined hearth and scraps of leather on a hexagonal floor. The dial and winch are our additions. | Twelve chambers with original passages and vertical connections. No external dungeon file or text is needed at runtime. |

The lower sanctuary of Apollo, its reuse for Hekate during Julian's reign and the curse belong to the game's fiction. No archaeological claim is made for this location, an ancient dedication here or the condition of this particular wing. The [Met's Roman Hekate statuette, 61.18](https://www.metmuseum.org/art/collection/search/255108) informed the three figures around the pillar. The bull and two stars on the grille draw on a [bronze coin of Julian struck in Constantinople in 361–363](https://www.cngcoins.com/Lot.aspx?LOT_ID=213545). The monumental scale, bronze plate, inlays, poses and mechanism are inventions.

## Two levels below the court

At the bottom of the first stairs the raised path through the reservoir branches. Follow the bridge towards the break in the wall to reach the overlook. The long stair leads to three bowls at the base of the triple figure. Each pedestal bears a different number of bands.

Stand on the floor facing a bowl, within two metres, with empty hands. Press **E** or the **bottom face button**. Play low, middle, high. A flame appears for each correct note. A wrong note clears the phrase, and a fresh low note can start it again immediately. The answering kithara starts after 0.43 seconds. The gate starts moving 1.24 seconds into the chord and takes 2.45 seconds to rise. The release works with sound muted.

Cross to the west stair to return to the dial room. The entry stair remains usable throughout. Each release lasts for the current visit to the map. The Daphne puzzle adds no save fields and advances no quests. An **F5** bookmark also remembers the [lunar day](LunarSky.md) in this visit’s profile. Mota owns the campaign and its dialogue.

| Anchor | District X, Y, Z in metres |
| --- | --- |
| New gate from the guard court | 20.492, 241.54, −0.343 |
| Western entrance from the Hippodrome side | −94, 222, −0.34 |
| Onopous centre | −31, 292, 0.20 |
| East approach to Daphne | 3, 342, −0.76 |
| Augusteus seal | −37.45, 341, −0.76 |
| Down stair beside the timber gallery | −4, 352.9, −0.76 |
| Reservoir crossing | −28, 332, −9.40 |
| Triple figure | 23, 314, −17.86 |
| West grille | −2.18, 314, −17.86 |

## Checking a change

Keep the full-city scene and its published package unchanged. In an isolated First Hill checkout with the district inputs available, run the normal geometry bake. The campaign generator adds the palace after street construction. It writes the First Hill scene and the four fixed-pitch cues. Only the recipes belong in Git.

From `Constantinople1150/District`, with the project Python environment and the existing `sight` dependencies available, run the checks below after the campaign bake.

```powershell
python -B Tools/campaign_integrity.py
python -B Tools/palace_finish_check.py --scene Checks/Campaign/Scene
python -B Tools/palace_check.py
```

The last check reads the assembled campaign, activity list, generated walks and tagged actors. It checks the terrain against a reconstruction with exactly two stair cuts. It also checks floor support, headroom, lateral clearance, the buried roof, torch visibility and local light ranges. The light test measures distance to the source, so exposure and shadows still need an engine review. Both grilles are set to their raised positions in the test copy. The report is in `Checks/Campaign/PalaceChecks.json`. For a standalone timing test, compile `Tools/DaphneSequenceTest.cpp` as C++17 with assertions enabled and run it outside the game module.

After an actual editor import and development package, use `Tools/PackagedTest.ps1` with the tested folder and one `-Route` per run. Record the revision, label, native result and relevant frames. Each walk places the visitor at the start only.

| Walk | What to verify |
| --- | --- |
| `TribunalWalk`, `TribunalDusk` | Pass from the existing court into the new wing. Check the site of the fountain, daytime errands and smaller watch after dark. |
| `TribunalOffices`, `BanquetLane` | Enter from the Hippodrome side, pass the desks, go around the hall and return past the Octagon. |
| `BanquetThreshold`, `BanquetPublic`, `BanquetService` | Take the two entrances in turn, walk the central aisle and reach the high table. |
| `DaphneCircuit`, `DaphneDusk` | Check both gates initially block a pawn. Walk onto the seal, wait for the gallery gate to lift, then cross, return and cross again. |
| `DaphneGallery`, `DaphneVaults`, `DaphneStores` | Check changes of level, the second return and the narrow passages. Look for snagging, light leaks or a view beneath the paving. |
| `ApolloCourt`, `ApolloReturn` | Approach the closed lower gate from each side without pressing a bowl. |
| `ApolloAnswer` | Check both closed gates, all four sound assets and three unlit fires. Strike through the normal use action. Hold the camera on each responding flame and test the lower gate in both directions before walking up to the west landing. |

Also try a wrong note, a silent playthrough, an interruption by a menu, a normal save and restore, and manual control with keyboard and pad. Check the English and Brazilian Portuguese hints. Verify that vault sounds fade into the stairs and that the occupied court remains audible outside. A geometry pass alone leaves these checks open.

## Development evidence

The offline assembly used the installed Fig Court geometry at `e19a7de150` with the First Hill overlay, the two new stair cuts, the service gate and the new palace meshes. The scene included the surrounding campaign placements in the test bounds. The checks used placeholder material values for the new sculpture. They generated no replacement game package.

* Ten distinct walks, two dusk repeats and 27 resident posts or routes. Six residents remain at night. Twelve have walking assignments.
* 51,115 floor and clearance samples on visible geometry and the same number on collision geometry. The lower passage also passed 60,480 upward ray tests with the outdoor ground excluded.
* All 30 views of the torch signals passed, including walking tolerance at the overlook. All 14,862 sampled foot and eye positions fell within the computed range of a local light.
* The two palace wall meshes matched the original with only the specified gate opening. The terrain matched the district outline and two stair cuts after the regular mesh cleanup.

These figures describe the earlier Fig Court assembly. For the new [Windows visit](EastVisit.md) we rebuilt First Hill, compiled the editor and shipping targets, imported the scene and tested the packaged surface and stair into the service wing. The lower adventure has separate tests and a separate owner. Keep the four direct starts distinct from the old F9 bookmarks.
