# Working on Regia’s interface

[Regia](../District/Regia.uproject) draws the interface through Unreal’s `AHUD` and `UCanvas`. Start with the player action and find the code that owns it. [Design](Design.md) gives the visual rules and reference dimensions. [Chronicle](../Chronicle/) is a separate Three.js prototype. Its browser interface, dependencies and saves stay in that project.

## Resident start

In an Iron First Hill development package, `CryptExpedition.cmd -Iron -Opening` pauses the game in the actual loft above the workshop. Use an isolated `-Profiles` directory. Enter starts the same resident's session. The language switch persists across openings unless the launcher supplies an explicit language. Escape requests confirmation. The key guide and settings share the regular pause controller. Once inside, **I** opens the home chest, **J** leads to Daphne, **Y** leads to the Bell Vault and **Esc** pauses. The ordinary expedition switch still enters the room directly.

The catalogue lists `opening-mangana` as a manual stop because only the Iron launcher offers this screen. Its native rehearsal uses a fresh profile. From this directory, set `$windows` to the packaged First Hill Windows folder and choose a new group for each take.

```powershell
..\District\Tools\Yard.ps1 -Windows $windows -FirstHill -Iron -Shot TestOpening -Frames 180 -Group ArrivalIron -Samples 4_18_24_42_59_80_92_106_117_126_149_165
```

Check the real chest, its selected weapon and the unavailable-chest case separately. The rehearsal covers the ready chest, settings groups, key guide, language round trip, quit cancellation, entering the loft, moving through the rack and the regular pause menu. It checks that browsing leaves the weapon and stored totals alone. Repeat with `-Portuguese -Width 960 -Height 1080`.

## Find the owner

Read [DistrictMode.cpp](../District/Source/Regia/DistrictMode.cpp) in two places. The mode routes input during the tick. `ADistrictHUD::DrawHUD` chooses what the player sees. A panel can suppress movement and consume a key without pausing the world.

1. Pause handles input early unless a street conversation owns it. An open pause view or conversation draws exclusively.
2. [ChapterRun](../District/Source/Regia/ChapterRun.cpp) can claim the frame for the book, local map or encounter. A street notice can draw and still let the rest of the street HUD run. During a fight it draws the Yard HUD first, then the chapter overlay. During exploration it can draw a marker without the street card.
3. The open bakery journal takes priority over the Yard. During arrival, the register replaces the ordinary Yard view. The [Yard draw routine](../District/Source/Regia/Yard.cpp) chooses the collection, combat study, equipment menu or fight display.
4. The remaining street branch checks inspection and clean-view flags, then the light study, flight indicators and illustrated guide. Street tracking also checks for open guides, trade, reading, flight, hidden signs and arrival fade. Preserve those guards when adding an overlay.

### Trace a menu from the controller to the picture

Use the shot names with `python -B atlas.py plan --shot TestPause` or select a screen ID in [Screens](Screens). A staged shot can set a profile, opponent or starting distance before the first frame. Read its setup when reproducing a picture by hand.

| Start here | Follow the action | Review the result |
| --- | --- | --- |
| Esc or Menu from the street | [PauseMenu](../District/Source/Regia/PauseMenu.cpp) handles focus, Back, preview and confirmation. | [PauseDraw](../District/Source/Regia/PauseDraw.cpp) · `TestPause` and `TestWarnings`. Back from a child should restore the parent selection. |
| Replay the voyage with `-Arrival` | [Arrival](../District/Source/Regia/Arrival.cpp) distinguishes retaining a traveller with K or gamepad Y from accepting a calling. Use a disposable returning profile. | [ArrivalDraw](../District/Source/Regia/ArrivalDraw.cpp) · `TestReturning`. Check the retained equipment and the highlighted calling separately. |
| B or L3 on the street, then a tab | [YardMenu](../District/Source/Regia/YardMenu.cpp) owns navigation, selection, preview and activation. [YardKit](../District/Source/Regia/YardKit.cpp) supplies items and spells. [YardTrees](../District/Source/Regia/YardTrees.cpp) supplies builds and talents. | [YardMenuDraw](../District/Source/Regia/YardMenuDraw.cpp) · `TestLoadout` and `TestPad`. Check the current and proposed gear before applying either. |
| F8 from equipment | [YardShowcase](../District/Source/Regia/YardShowcase.cpp) routes rotation and skips unearned reward pieces when browsing normally. `-YardGallery` enables the full list. | [YardCollectionDraw](../District/Source/Regia/YardCollectionDraw.cpp) · `TestCollection` for input, `Collection` for the full sequence. |
| Model and animation review | [Launch and controls](../Docs/ModelReview.md) · [YardModels](../District/Source/Regia/YardModels.cpp) samples the combat clock. [YardModelsStage](../District/Source/Regia/YardModelsStage.cpp) drives one live rig at a time. | [YardModelsControl](../District/Source/Regia/YardModelsControl.cpp) and [YardModelsDraw](../District/Source/Regia/YardModelsDraw.cpp) share [the hit layout](../District/Source/Regia/YardModelsUI.h). Run [TestModels](../District/Source/Regia/YardModelsWalk.cpp) and inspect the `model-review` journey on both maps. |
| Gallery angles | [pieces.py](pieces.py) reads the native order, bilingual names and slots. Keep the item key stable in [collection.json](Screens/collection.json). | [rehearsal.py](rehearsal.py) checks each item key, sequence and positive triangle count before pairing frames 0, 6, 12 and 18 of its 24-frame turn. |
| Training tab, then F or gamepad Y | [YardBattle](../District/Source/Regia/YardBattle.cpp) handles the bout. [YardHunt](../District/Source/Regia/YardHunt.cpp) defines quarry. In Duel, the right-hand Trainer arrows pick the opponent. The build list changes the player. | [YardHUD](../District/Source/Regia/YardHUD.cpp) · `Duel` and `TestHunt`. Check the countdown, status and result with both names visible. |
| F7 during a bout | [YardStudioControl](../District/Source/Regia/YardStudioControl.cpp) handles the study. F7 again returns to the paused bout. | [YardStudioDraw](../District/Source/Regia/YardStudioDraw.cpp) · `TestBench`. Check both the study and the narrower pause display. |
| Street conversation, J or Tab | [StreetTalk](../District/Source/Regia/StreetTalk.cpp) handles conversation. [YardJournal](../District/Source/Regia/YardJournal.cpp) owns the bakery note. [ChapterRun](../District/Source/Regia/ChapterRun.cpp) routes the chapter book. | [StreetTalkDraw](../District/Source/Regia/StreetTalkDraw.cpp), [YardJournalDraw](../District/Source/Regia/YardJournalDraw.cpp), [ChapterLedger](../District/Source/Regia/ChapterLedger.cpp) · `TestCampaign` and `TestArchive`. |
| M or View | [Guide](../District/Source/Regia/Guide.cpp) handles street travel. G or clicking the inset opens the [Galata](../District/Source/Regia/Galata.cpp) survey and keeps the visitor parked. Inside the chapter, [ChapterRun](../District/Source/Regia/ChapterRun.cpp) routes the local map. | [StoryGuide](../District/Source/Regia/StoryGuide.cpp) and [ChapterMap](../District/Source/Regia/ChapterMap.cpp) · `TestInterface` and `TestChapter`. Check street, combat and optional crypt goals independently. |

**Keep key meanings local.** Keys 1–4 select Yard tabs. In the spellbook click a numbered slot or use Left or Right from the spell list, then apply with E or gamepad X. In a fight 1–3 cast spells and 4–6 use draughts. On the street map destination indices 0–10 use 1–9, 0 and B in order. On a clear street B opens the Yard. On the crypt map T or gamepad X changes tracking during steps 3 and 5 while the side quest is unfinished and combat is inactive.

**Scope an alternative design.** Use a separate style ID under [Variants](Variants). Follow [InterfaceStyle](../District/Source/Regia/InterfaceStyle.cpp) into [FPaint](../District/Source/Regia/YardMenuPaint.h) to see which roles a panel reads. Fixed pigments, printed pages and direct Canvas drawing need their own owners. A layout change needs matching hit regions and a rebuilt package. Compare the same state, language and viewport before attributing a difference to a style.

### Change a printed page

| Edit | Regenerate or inspect |
| --- | --- |
| [guide.py](../District/Tools/guide.py) supplies plan, destination order, keys, sources, walk introduction, settings, messages and action strips. | `District/Art/Guide/*.png`, [Destinations.inl](../District/Source/Regia/Destinations.inl) and [MapProjection.inl](../District/Source/Regia/MapProjection.inl). The printed pin is a point of interest. The landing uses coordinates from a validated walk stop. |
| [places.py](../District/Tools/places.py) supplies site and area names, bilingual readings and the neighbourhood crop. [galata_guide.py](../District/Tools/galata_guide.py) supplies the harbour inset and sheets. | [GuideSites.inl](../District/Source/Regia/GuideSites.inl), `Place*`, `Read*`, `Neighbourhood`, `AreaShade` and `Galata*`. Preserve the order of the titles and the three-column reading grid. |
| In checkouts with Mangana, `Tools/grove_map.py` draws the lower floor and stair from the crypt geometry. | `guide.py` includes `Art/Guide/CryptPlan.png` and the projection in `MapProjection.inl`. Check the transition between the corner map and the floor plan. |
| In First Hill checkouts, `Tools/campaign_guide.py` draws the five replacement sheets during `campaign.py`. | `Checks/Campaign/Guide` contains `FHPlanEN`, `FHPlanPT`, `FHNeighbourhood`, `FHPlaceEN` and `FHPlacePT`. Check `HillMap.inl` and `HillBounds.inl` against the overlay. |
| [Guide.cpp](../District/Source/Regia/Guide.cpp) owns `EPage`, the parallel list in `BeginPlay`, UV selection, hit tests and travel. | Check each map’s 23 page loads in order (22 before Mangana). The atlas can show 28 sheets because First Hill replaces five. Any missing page makes `DrawGuide` return false and exposes the simpler Canvas fallback. The live quest marks are painted separately from the printed plan. |

The Python canvas draws at 2× and downsamples with Lanczos. [Run.ps1](../District/Tools/Run.ps1) runs `world.py` then `guide.py` for Bake. The `--quick` option skips the full plans. Rebuild affected C++ targets after changing generated includes. [install.py](../District/Tools/install.py) imports the PNGs into `/Game/Guide` as sRGB, non-streaming UI textures without mipmaps. Reimport and cook for a package. Keep edits in the generators and refresh the [source manifest](../SourceFiles.json) for changed inputs.

**Changing a destination** involves both the picture and the hit regions. For a world point in centimetres the current plan coordinate is `(1124, 723) + 1.463 × (X, Y) / 100`. Read the generated constants. Row centres are `329 + 49 × index`. Pointer input undoes the centred 2048 × 1152 transform. Check the list, 32-unit pin radius, 23-unit quest seal radius and Galata inset. Update the destination count, key arrays and both quest offsets together. Keep `Visit` and `FindLanding` in charge of occupied or blocked destinations.

## Add a live panel

[YardMenuPaint.h](../District/Source/Regia/YardMenuPaint.h) owns `RegiaYardUI::FPaint`. It converts design positions to screen pixels, batches translucent triangles on the white texture and queues text. Each `Flush()` submits geometry first and labels second, then clears both queues. Flush the lower panel before adding a modal shade that must cover its labels.

The following fragment fits a caption into a centred 1240 × 900 frame. It assumes a draw function with `AHUD& Hud`, `UCanvas& C` and a localized `FString Caption`.

```cpp
using namespace RegiaYardUI;
if (!GEngine || !GEngine->GetMediumFont() || !GWhiteTexture || C.SizeX < 2 || C.SizeY < 2) return;
const float K = FMath::Min(C.SizeX / 1240.f, C.SizeY / 900.f);
FPaint P(Hud, C, K, (C.SizeX - 1240*K)*.5f, (C.SizeY - 900*K)*.5f);
P.UseGuideType();
P.FineLines = true;
P.Plate(400, 786, 440, 62, Brass, Ink);
P.Mid(Caption, 620, 817, 23, Ivory, 400);
P.Flush();
```

- **Draw and measure together.** `Pigment` converts sRGB hex to linear colour. `Fade` multiplies alpha. `FineLines` feathers rules across one physical pixel. `Label`, `Mid` and `End` anchor left, centre and right at the optical line centre. A maximum width scales the run uniformly. `Paragraph` wraps on whitespace and fits the remainder into the last row. Check that the final row stays legible.
- **Reuse the layout for input.** In [PauseDraw](../District/Source/Regia/PauseDraw.cpp) and [ChapterLedger](../District/Source/Regia/ChapterLedger.cpp) the same layout constructs boxes for drawing and hit testing. Use `(pointer − origin) / K`, including both offsets. Recompute after resizing. [StreetTalkDraw](../District/Source/Regia/StreetTalkDraw.cpp) excludes the clipped corners. [ArrivalDraw](../District/Source/Regia/ArrivalDraw.cpp) instead records screen rectangles each frame. [YardMenu](../District/Source/Regia/YardMenu.cpp) scans hits in reverse so the topmost target wins.
- **Return control deliberately.** See [PauseMenu](../District/Source/Regia/PauseMenu.cpp) for device switching, dragging, restoring the cursor, waiting for release and flushing pressed keys. A click that dismisses a panel must not also trigger a strike. Keep the previous focus when backing out of a child page.

### Fonts and language

[YardMenuType.h](../District/Source/Regia/YardMenuType.h) opens the guide faces using named instance 4 in each file. [Regia.Build.cs](../District/Source/Regia/Regia.Build.cs) enables `REGIA_YARD_FONTS`, links SlateCore and stages the two upright files and their SIL Open Font License 1.1 notices as UFS. The Wardrobe study uses Commissioner for its yard menus and bouts. It ships the original variable font and licence beside the loose interface art. Both measurements and drawing use the same named instances, 4 for Regular and 5 for Medium. If the file is missing the study falls back to the guide faces.

| Family under `District/Art/Reference/Fonts` | Files and rights |
| --- | --- |
| Commissioner, Commissioner Project Authors | `Commissioner[FLAR,VOLM,slnt,wght].ttf` for Regular text and Medium headings. [Sources and hashes](../District/Art/Reference/Fonts/Commissioner/Source.txt) · [License](../District/Art/Reference/Fonts/Commissioner/OFL.txt) |
| Cormorant Garamond, Cormorant Project Authors | `CormorantGaramond[wght].ttf` for SemiBold headings. The generator also has `CormorantGaramond-Italic[wght].ttf`. [Sources and hashes](../District/Art/Reference/Fonts/CormorantGaramond/Source.txt) · [License](../District/Art/Reference/Fonts/CormorantGaramond/OFL.txt) |
| Source Sans 3, Adobe | `SourceSans3[wght].ttf` for Medium body text. [Sources and hashes](../District/Art/Reference/Fonts/SourceSans3/Source.txt) · [License](../District/Art/Reference/Fonts/SourceSans3/OFL.txt) |

`UseGuideType()` opts in. For a logical size of at least 29 use a factor of 1.16, otherwise 0.92. Round `size × K × factor`, clamp to 10–96 and multiply by 0.75 for points at 96 dpi. Measure and draw with the same Slate face. Missing faces, an unsuitable runtime cache or `-YardSystemFont` leave the engine medium font active. Live [combat](../District/Source/Regia/YardHUD.cpp) uses the engine font and opts in for the curtain. [Flight](../District/Source/Regia/Flight.cpp) and the [light study](../District/Source/Regia/LightStudy.cpp) draw directly on Canvas.

Keep English and Brazilian Portuguese beside each other in the owning generator or C++ composer. Bind actions to stable indices or IDs across languages. Recompose open text on P, preserve the topic and invalidate old hover coordinates. Follow [YardCollectionDraw](../District/Source/Regia/YardCollectionDraw.cpp) for decimal commas. Changing a baked label requires both language exports.

## First Hill

**[Daphne](../Docs/DaphneExpeditions.md)** follows `first-hill-daphne`. [DaphneVisit](../District/Source/Regia/DaphneVisit.cpp) handles the J shortcut, workshop and return landing. [DaphneTrail](../District/Source/Regia/DaphneTrail.cpp) supplies the bearing and the walk shown by [DaphneInset](../District/Source/Regia/DaphneInset.inl). The blue triangle follows the camera. The diamond marks the destination. [Guide](../District/Source/Regia/Guide.cpp) keeps the street chart orientation and restores it when the resident leaves the walk. [CryptMap](../District/Source/Regia/CryptMap.cpp) names the chosen landmark in the first chamber and the room theme thereafter. [DaphnePanel](../District/Source/Regia/DaphnePanel.cpp) draws `daphne-winch` and `daphne-routes` from the same [weights and clues](../District/Source/Regia/DaphneWinch.h) that [DaphneWalk](../District/Source/Regia/DaphneWalk.cpp) exercises.

| Atlas shot | Yard take | Landmark and patrol | Reward |
| --- | --- | --- | --- |
| `DaphneWatchers` | `TestExpedition -DaphneSeed 1150 -Frames 2700` | Three statues in room 3, Hollow Sentinel | 1 iron, 2 silver |
| `DaphneCoffer` | `TestExpedition -DaphneSeed 1151 -DaphneRisk -Frames 2700` | Bronze lock in room 7, Hook and bow | 2 iron, 4 silver, 1 amber |

Use separate Yard groups. Run `python -B daphne.py DaphneWatchers $result` with the path to that walk’s `result.txt`. Repeat with `DaphneCoffer` and its own result. The [planner](daphne.py) suggests frames inside the native observation windows. Compare them with `python -B atlas.py plan --map first-hill --journey first-hill-daphne` and check both languages before adjusting [combat.json](Screens/combat.json). The home quit prompt occurs after tick 2160 in the south walk. Keep the ordinary Bell Vault takes at 2160.

For an existing packaged group rendered with the requested style and samples, use `python -B atlas.py register $group --map first-hill --variant regia --lang en --shot DaphneWatchers` with the matching group, language and atlas shot. If Yard used `-YardRoot`, pass the same directory with `--yard-root`. Registration checks the verified build stamp, native seed and route, image hashes and event timing. Editor logs can guide frame selection. Only verified packaged captures supply preview images.

**[Bell Vault](../Docs/BellVault.md)** has its own journey, `first-hill-vault`. [DelveDoor](../District/Source/Regia/DelveDoor.cpp) gates the resident shortcut, distance and vault input. [DistrictMode](../District/Source/Regia/DistrictMode.cpp) creates the isolated practice instance before the normal equipment loader. [DelveStage](../District/Source/Regia/DelveStage.cpp) owns the input device, pointer ray and camera. [DelveHUD](../District/Source/Regia/DelveHUD.cpp) maps each painted button to its action. [DelveMarks](../District/Source/Regia/DelveMarks.cpp) projects combat feedback from the same simulation pulses that drive sound and weapon effects.

Use TestVaultDoor for actual transitions and pause behaviour. TestVault selects the longsword, exercises both overlay panels and runs the bell encounter. VaultPack and VaultSolo compare different starting kits. Direct launches and returns from the street are separate runs. Live timing edits apply to the next action and reset on leaving.

**[Expeditions](../Docs/CryptExpedition.md)** follow `first-hill-expedition`. [CryptResident](../District/Source/Regia/CryptResident.cpp) opens the loft [chest](../District/Source/Regia/CryptChest.cpp) and follows [the street guide](../District/Source/Regia/CryptRoute.cpp) to the door. [CryptMap](../District/Source/Regia/CryptMap.cpp) pauses the room and predicts rewards using a disposable copy of the satchel. [DelveExpedition](../District/Source/Regia/DelveExpedition.cpp) advances rooms. [CryptHUD](../District/Source/Regia/CryptHUD.inl) draws the satchel, exits and results. [CryptRun](../District/Source/Regia/CryptRun.cpp) and [CryptStore](../District/Source/Regia/CryptStore.cpp) handle deposits and equipment changes. Check the weapon preview against the guardian drop, then look for the new weapon in the rack after a successful deposit. The chest keeps the previous equipment selection. Check material balances and the last deposit before and after each transition.

Use [CryptWalk](../District/Source/Regia/CryptWalk.cpp) and each passed take’s `result.txt` to locate the offer, station choices, result and home chest. Fight length varies. Verify the proposed frame in both languages before replacing a manual entry’s null `shot` and `frame` in [combat.json](Screens/combat.json). Use `TestExpedition` through the first improvement and `TestExpeditionLoad` from reload onward. Remove that ID from `hill_only_ids` in [maps.json](maps.json) once its shot limits it to First Hill. Recheck both maps and the journey plan.

For the conductive channels, [DelveWater](../District/Source/Regia/DelveWater.h) defines the waterline and speed. DelveHall builds the inlay and drains. DelveFX reads the simulation's entry point and clock. DelveStrike records the primary, chained and later victims for each cast. The current and arc events mark the entry and delayed contact. Count only the associated hit, crit or guard in the damage total. Check a dry control and both sides of a pillar when changing any of these pieces.

[DelveTuning](../District/Source/Regia/DelveTuning.cpp) exposes Combat HUD and Combat camera separately. Bind each new row to a field, update the row count and test both arrows and pointer regions. The layout in DelveHUD is shared by the painter and hit tests. Check that clicks in the strip freed by Compact reach the floor. The projected marks reserve space around the resident and use the active HUD height. In [DelveCheck](../District/Source/Regia/DelveCheck.cpp), the bow fixtures project both ends of a duel and a charged shot at three pitches, aspect ratios and zoom settings. Check the moving duel too. A settled projection cannot detect abrupt reframing or a transient overlap.

The camera row in [DelveTuning.h](../District/Source/Regia/DelveTuning.h) stores a session choice. Its default is Adaptive (1). Player (0) keeps the same bearing. Left diagonal (2) and Right diagonal (3) change yaw to +22 and −22 degrees. [DelveStage](../District/Source/Regia/DelveStage.cpp) applies that bearing to live movement and stick input once. Mouse rays and recorded orders already use world space. When changing side in F2, render the paused view again without advancing its clock. The Yard flag `-VaultAngle Left` or `Right` selects a side for a rendered rehearsal.

The First Hill map uses the same numbered destinations. The illustrated plates, extra letter pins and hit rectangles come from [campaign_guide.py](../District/Tools/campaign_guide.py). M followed by C goes to the court above the cistern. A click on the C pin or its matching button takes the same path as the controller’s left shoulder. E or A at the doorway requests the separate level. Backspace or B cancels loading. R or View inside leads back to the stairs. The street map, street bookmarks and journal stay on the surface. F10 hides the prompt.

The [waterworks journey](journeys.json) follows `first-hill-reservoir` from the C pin through each winch and back to the street. [HillInterior](../District/Source/Regia/HillInterior.cpp) handles streaming and movement. Its [overlay](../District/Source/Regia/HillInteriorHUD.cpp) draws the independent bridge diamonds, controls and carving description. See [Basilica Cistern](../Docs/BasilicaCistern.md) for the physical inspection routes.

H on First Hill uses [HillHelp.h](../District/Source/Regia/HillHelp.h) for street, flight and cistern controls. The full city keeps the printed Keys pages. F4 opens the same mosaic credits on both maps. Test the [gamepad sequence](Rehearsals/waterworks.json) against the packaged level with `python -B atlas.py capture --windows $windows --map first-hill --shot Steps-waterworks --variant regia --lang en pt-BR`. It opens the map with View, travels with LB, tests help and D-pad settings below ground, walks away from the stair and uses View to return. The rehearsal clock waits for the room to load and unload. Keep a physical controller check for comfort and focus.

## Follow a change back to player data

Full-city visitor records live under `FPaths::ProjectSavedDir() / HagiaSophia`. First Hill uses the sibling `FirstHill` directory. The inspection path for settings and saved views points to the capture directory. Keep related files on the same test profile.

| Task | Path from input to state |
| --- | --- |
| Add a street reply | Pair each `EReply` with both strings in [StreetStories](../District/Source/Regia/StreetStories.cpp). [StreetTalk](../District/Source/Regia/StreetTalk.cpp) handles selection and returns listening, leave, journal or bread. The exchange is transient. Only the relevant evidence choices call journal methods. Bread goes through the existing [transaction](../District/Source/Regia/Bakehouse.cpp). |
| Change a quest hint | [StoryGuide](../District/Source/Regia/StoryGuide.cpp) resolves one read-only goal from the journal, chapter and residents. `Stop` indexes the printed plan. `Spatial` enables a world target in centimetres. [StoryHUD](../District/Source/Regia/StoryHUD.cpp) checks screen space and visibility, including a second ray 53 cm below a person’s marker. [ChapterMap](../District/Source/Regia/ChapterMap.h) shares local targets with gameplay. Its [drawing](../District/Source/Regia/ChapterMap.cpp) uses fighter feet minus chapter centre, with +X right and +Y down. |
| Change a choice | [Journal text](../District/Source/Regia/YardJournalText.cpp) presents [BlueKnot.json state](../District/Source/Regia/YardJournal.cpp). At stage 6 [ChapterState](../District/Source/Regia/ChapterState.cpp) carries the verdict into `ChapterOne.json` as `Path`. The later step 7 decision writes `Choice`. The three optional names use separate bits. Preserve read-only warnings and backup recovery. |
| Preview a purchase | `FYardMenu::Project` grants ownership on a copy and tries the equipment through [the same rules](../District/Source/Regia/YardProfile.cpp). `FYard::Change` applies the real command and reports failure or saves when enabled through [YardSave](../District/Source/Regia/YardSave.cpp). A second click within 0.36 s can equip owned gear. Spending needs its own command. Keep inspection, [collection](../District/Source/Regia/YardShowcase.cpp) and [combat study](../District/Source/Regia/YardStudioDraw.cpp) separate from `BronzeYard.json` changes. |
| Add a preference | Keep [FPreferences](../District/Source/Regia/DistrictMode.h), [Preferences.cpp](../District/Source/Regia/Preferences.cpp), the printed 11 × 7 grid of 184 × 56 cells and any shared pause controls aligned. `Settings.json` stores table indices plus mouse percent, inversion and language. A pause drag previews the value and commits on release. Preserve prior indices and load defaults. `View.json` stores the saved street view separately. |

Use temporary profiles for [packaged checks](../Docs/BellBelow.md#testing-in-unreal). [Yard.ps1](../District/Tools/Yard.ps1) provides `TestMenu`, `TestPad`, `TestPause` and `TestCampaign` with `-Portuguese` and `-SystemFont` variants. [StreetTalkTest](../District/Source/Regia/StreetTalkTest.cpp) exercises replies at 1280 × 720, 900 × 1050 and 2560 × 1080. Check the rendered result at those shapes too, including pointer edges, a language switch, Back and reopening. Follow the [shared-header checks](../../AGENTS.md) when changing a C++ type.
