# I · The Bell Below / O sino sob a igreja

This is the first playable campaign in [Regia for Unreal Engine](../District/Regia.uproject). The city, the bakery, the training yard and the church use one visitor and one set of equipment.

See the [Windows development playtest](ChapterPlaytest.md) for tested revisions, outcomes and remaining hands-on checks.

## Playing through for the first time

1. In a packaged development build, open **Play-Development.cmd** beside the Windows folder. Choose **1** for the boat. Press **Space** to skip the crossing or wait for the clerk’s question. **Enter** opens the register. Browse the six callings with **Up / Down**, rotate with **Left / Right** and press **Enter** to choose. When replaying the introduction, **K** keeps existing equipment.
2. Follow the objective in the upper left. Press **M** and **Enter** to travel to the suggested stop. You can accept the linen note at the well or open **J**, press **Enter** and close with **J**. The [bakery walkthrough](TheBlueKnot.md) covers the witnesses, receipt, duel and verdict. In daylight **M** then **0** takes you to the lane by the well. Look left and use **E** to speak to a marked witness. Accept if necessary, then ask about the thread. Use **M** then **3** to visit the bakery. Look for the seller on the left under the central arch. Press **E**, choose the one-coin loaf and finish the interaction. **F** eats it when you inspect it.
3. **B** opens the [Bronze Yard](BronzeYard.md). Use **4** for training. Select a duel or defensive drill and press **F**. Win the duel or defend successfully five times. **B** returns to the street. Revisit the well, ask a witness about Leon’s seal and open **J**. Select either verdict and confirm twice. You can now equip the seal in the Neck slot.
4. Open **Tab** and choose the main campaign with **Enter**. **T** waits for dusk or dawn in the valley. Approach the church with **W** and use **E** at the door. **Enter** continues dialogue and retries a failed defence. Use **E** at evidence and grave markers. Open **M** for a local plan of the valley, nave or crypt. While the crypt map is open, **T** switches between the main objective and remaining grave markers. Close the map before waiting outside. **Shift+M** toggles the chapter sound. The side quest may be finished later.
5. In combat, **Z** or left click attacks, **C** strikes hard, **X** or right click guards, **E** bashes and **Space** dodges. Use **1–3** for spells, **4–6** for potions and **Q** to switch shoulders. After the final encounter choose with **Left / Right**, then press **Enter** to see the consequence. Finish the conversation to regain street control.

**Esc** or the controller **Menu** button pauses live play. In a book, inventory or inspection panel it first backs out where the panel has its own Back action. **Controls & settings** has mouse sensitivity from 25% to 300% in five-point steps, mouse Y inversion, separate keyboard and stick speed, master volume and field of view. Use the arrows, D-pad or drag a slider. **Key guide** shows the controls. **P** switches English and Brazilian Portuguese. **F10** toggles the clean street view.

## Saves and replays

- **2** continues in the city with the main save. **Tab** resumes at the last completed story objective. **Esc → Return to the street** keeps that checkpoint. An interrupted fight starts over.
- **7** previews just the valley route with temporary story progress. **8** starts a second campaign on a separate save and continues it on subsequent visits. The second campaign has its own settings.
- The portable menu uses `%LOCALAPPDATA%\Constantinople1150\Development` unless given a profile directory as its first argument. Keep using the same launcher for your saves. Editor sessions use their project’s Saved directory.
- The local files under `Saved/HagiaSophia` are `BronzeYard.json`, `BlueKnot.json`, `ChapterOne.json` and `Settings.json`. Keep related records together when backing up. If a checkpoint is incompatible or conflicts with the bakery verdict, the game preserves it and warns that progress will not be saved.

## Story notes for contributors

**Spoilers for both cases and endings follow.**

The baker’s boy follows a missing wheat cart to Saint Thekla’s. His father is unloading it. The boy buried him last winter.

**The baker’s boy / O ajudante do padeiro** works at the bakery. Keep his father unnamed. The **quay clerk / escrivão do cais** keeps the passenger register. The **quay steward / feitor do cais** steals wheat.

## What carries over from The Blue Knot / O nó azul

Someone paid the fare at Mangana and left the passenger’s name blank. Follow the note to the well, buy a loaf on the Mese, win a duel or complete five defences, then revisit Anna or Leontios. **Leon / Leão** took the twelfth bread sack for hungry families. **Leontios** is a witness.

Either verdict clears the baker. Journal stage 6 unlocks the chapter. Preserve `Path` and its neck seal. **The wheat is a separate shipment.**

| Path | Cost and reward | The boy’s lead |
| --- | --- | --- |
| 1 · Leon | Two weeks’ pay and his bread-watch post. Balance seal / Selo da balança. | Leon checks carts on his own. The boy follows one. |
| 2 · Anna | Neighbours contribute coins and work. Knot seal / Selo do nó. | Anna counts contributions. The boy counts carts and finds one missing. |

## The crossing and the descent

**Saint Thekla’s / Santa Tecla** stands in the **Upper Lykos Valley / alto vale do Lico**. At dusk the stolen bell rings under the church. The dead emerge into the valley. Neighbours run home and bolt their doors. At dawn the dead retreat and neighbours come out. The boy saw his father descend three mornings running. Defeating the keeper ends this call before the token choice.

The campaign book takes the visitor to the approach. The last stretch to the church is on foot. The dusk and dawn rule applies to the valley alone. The rest of the city follows its usual schedule. The dead on the approach are a moving crowd. The player fights inside the church and crypt.

- Open **Campaign / Campanha** with **Tab** or **RB + View**. Browse with arrows or the D-pad. Use **Enter / A** to begin, continue dialogue or retry a fight.
- On the approach **T / Y** waits for dusk or dawn. Use **E / A** at the gate and nearby evidence. **P** switches language in the ledger or encounter.

| Step | English / Português | Action and discovery |
| --- | --- | --- |
| 1 | The missing cart / A carroça sumida | Reach the church and hear the boy. |
| 2 | Under the floor / Sob o piso | Defend the nave against two risen dead. |
| 3 | The broken seal / O selo partido | Find a grain of wheat in the crypt’s broken red wax seal. It bears a pomegranate. |
| 4 | Three cut cords / Três cordões cortados | Clear five attendants from the aisle. Someone cut the cords on three shrouds. |
| 5 | Wheat among the dead / Trigo entre os mortos | Inspect the bronze vespers bell. Its pomegranate matches the seal. Blue stitching identifies the bakery’s torn sack. |
| 6 | The bell keeper / O sineiro | The quay steward copied names onto the bell rope to compel unpaid labour. The keeper begs to be stopped. Face him alone. |
| 7 | A token for wheat / Uma ficha de trigo | The blue cord snaps. A paper claim for wheat wraps a baker’s token. The steward forged Petros’s signature on the paper. Decide the fate of the evidence. |
| 8 | Yesterday’s fare / A passagem de ontem | Hear the boy’s epilogue and return to the city. |

## Three stolen names / Três nomes roubados

Track with **T / X** on the optional ledger page. Return the wooden tags to their shrouds in any order from step 3, including a revisit after the ending. Each counts once. Restoring originals honours the dead. The bell works through copies.

| Name in both languages | Inscription | Mark | Saved bit |
| --- | --- | --- | --- |
| Zoe | ΖΩΗ | Spindle and whorl | 1 |
| Petros | ΠΕΤΡΟΣ | Fish | 2 |
| Myron | ΜΥΡΩΝ | Two-handled jug | 4 |

## One token, two outcomes

Select left or right at step 7 and confirm with **Enter / A**. `Choice` is independent of `Path`. Neither ending grants another seal.

- **1 · Redeem the token for wheat / Trocar a ficha por trigo.** The queue eats. The steward gets the evidence. On the steps the boy saves a piece of Anna’s bread for his father out of habit.
- **2 · Give the token to the watch / Entregar a ficha à guarda.** The watch takes the steward away. The queue goes hungry that night. Doors stay open at dusk.

The Mangana clerk shows the boy who paid the fare. **“It was Father. Yesterday.” / “Foi meu pai. Ontem.”** Keep these last two sentences separate for the epilogue. The passenger’s blank entry leaves room for a named payer. Any link between Father and the keeper remains open.

## Two leads for later chapters

- Investigate the fare. Find a quay witness after redemption or trace the seized papers after surrender.
- Have a family identify a mark on a restored tag or guide the player back to recover it.

## Sources and evidence

Under `District/Source/Regia`, read `ArrivalDraw.cpp` and `YardJournalText.cpp` for continuity, `ChapterStory.cpp` for both scripts, `ChapterState.cpp` for progression and `ChapterRun.cpp` for encounters. Match `ChapterLedger.cpp` and `CryptHUD.cpp` to the script. Check props in `CryptEvidence.cpp`.

**Grade E** covers the imagined parish, its crypt, people, crimes, burial tags and supernatural rules. **Grade D** covers the visual motifs and staging. These choices establish no historical location, rite or trade practice for 1150.

## Testing in Unreal

Use **Develop.cmd Shell** from the repository root. Change the Windows path to the package under review. Use a fresh group for each run. The scripts refuse to replace an existing take and keep player profiles separate.

```powershell
$tools = './Constantinople1150/District/Tools'
$windows = './Constantinople1150/DistrictBuildDevChapterOneUI/Windows'
$group = 'Chapter' + (Get-Date -Format yyyyMMddHHmmss)
python -B -X utf8 "$tools/check_regia_layout.py" --target both
& "$tools/Yard.ps1" -Windows $windows -Group $group -Shot Check
& "$tools/Yard.ps1" -Windows $windows -Group $group -Shot TestPause -Step 6
& "$tools/Yard.ps1" -Windows $windows -Group "${group}PT" -Shot TestPause -Step 6 -Portuguese
& "$tools/Yard.ps1" -Windows $windows -Group $group -Shot TestCampaign -Step 120
& "$tools/Yard.ps1" -Windows $windows -Group "${group}PT" -Shot TestCampaign -Step 120 -Portuguese
python -B -X utf8 "$tools/campaign_board.py" $group --route map --output "./Work/Reviews/$group"
python -B -X utf8 "$tools/campaign_board.py" "${group}PT" --route map --output "./Work/Reviews/$group"
& "$tools/Yard.ps1" -Windows $windows -Group $group -Shot Valley -Step 30
& "$tools/JointWalk.ps1" -Windows $windows -Group $group -Suite All
```

Read the result and sampled images in `District/Checks/Yard/<group>/<shot>`. **TestCampaign** takes the duelist from the skiff through the real journal, bread transaction, five parries, seal, church, optional names and epilogue in one world. The driver uses **M 0**, **M 3** and **M 0** to fast travel, then walks each approach, including the bakery door. The board checks the three stops, walking speeds and interactions. It exports a twelve-frame journey, a contact sheet and JSON evidence. Earlier captures used survey placements. Use `--route survey` to review those separately. The language switch in this test also selects the other story branches. Human players choose independently of language.

**TestPause** covers keyboard and controller input, saved look settings, timer suspension, confirmation defaults, a return to the street and opening equipment during training. **TestPause**, **Valley** and **TestChapter** also accept `-LogicOnly` with a Windows package. On a rendered run inspect mouse hover, slider endpoints and the weapon chosen for the next bout. Manually verify physical controls on a live build before release.

For uninterrupted chapter footage use `-Shot TheBell -Step 1 -Mix`. Run `python -B -X utf8 "$tools/chapter_audit.py" $group` on that take to check the recorded stems and scene timing. A standalone valley preview or movie skips the bakery prerequisite and cannot substitute for the continuous test.

### Reviewing controls and encounters

Recheck a saved controls run with `& "$tools/YardEvidence.ps1" -Shot TestPause -Group $group`. The reader compares the action sequence to the native test, checks the stopped clocks and computes camera movement independently from both input samples. The rendered test also stages a different weapon in the equipment screen.

Use `chapter_balance.py` with **Check** from a build that includes the expanded encounter test. A defeat ends the current wave. All three rooms start fresh. Only the two extra Keeper attempts allow a red flask below 51% health. The last attempt also uses the first equipped attack spell. Measure the spells actually released. Counting every mana cost would include elemental weapon strikes.

```powershell
python -B -X utf8 "$tools/chapter_balance.py" --group $group --output "./Work/Reviews/$group/Encounters.html"
```

For a bilingual guide, capture both **TestPause** and **TestCampaign** in each group as above. Use Python with Pillow and ReportLab. Supply the revision that produced the packaged game. The guide takes five views from each campaign and one settings screen from each controls run. It omits the endings.

```powershell
python -B -X utf8 "$tools/chapter_guide.py" $group "${group}PT" $buildRevision "./Work/Reviews/$group/FirstJourney.pdf"
```

### Recording controls and the night watch

Add `-ThroughLauncher` to a Windows check to test the same packaged `Regia.exe` that the development menu starts. **TestArrival** and **TestCampaign** use the boat option. **TestPause** uses the city option. Each still uses an isolated review profile.

Record every frame for a video. Give the clips a fresh group if the sampled controls and valley checks already exist. The controls copy plays at half speed without sound for easier reading. The valley film plays at normal speed with the exterior game audio and starts after the bakery decision.

```powershell
$clips = $group + 'Clips'
& "$tools/Yard.ps1" -Windows $windows -ThroughLauncher -Group $clips -Shot TestPause -Step 1 -Width 1600 -Height 900
& "$tools/Yard.ps1" -Windows $windows -Group $clips -Shot Valley -Step 1 -Mix
python -B -X utf8 "$tools/chapter_clips.py" TestPause $clips "./Work/Reviews/$clips/Controls.mp4"
python -B -X utf8 "$tools/chapter_clips.py" Valley $clips "./Work/Reviews/$clips/Daybreak.mp4"
```
