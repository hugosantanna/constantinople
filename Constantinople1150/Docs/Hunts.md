# The fare across the water

Six opponents hold the pieces of a fictional dockside tale about a girl stranded on the far bank. Each victory reveals a fragment that stays in the bestiary. The fights take place in the two training courts. Residents, historical monuments and the baker’s case continue as before outside the yard.

## Face a creature

From the project root, use `Develop.cmd Compile` after changing C++, then `Develop.cmd Hunt` on an imported district. A Windows development package can open directly with `Regia.exe -BronzeYard -YardHunt`. To enter from the street, close the map and press **B**, **4**, **H**. If the bestiary is already visible, skip **H**.

- Use the bestiary arrows or the two bracket keys to cycle. Drag or use **A/D** to turn the model. Zoom with the wheel or **W/S**. Choose a fighting class on the left to preview that loadout. Select the creature again to return to its portrait.
- Choose a difficulty, ground and number of rounds. **F** starts the fight. **Q** changes shoulders, **T** changes the light and **B** returns to the street. See [the full controls](BronzeYard.md#controls) for spells, shields and controller play.
- On a controller, use the bumpers to enter Training, select Hunt, use the arrows and press **Y** to fight. Choose Duel, Drill or Target to switch back to human training.
- After a win, the purse receives the normal match prize. Each first victory also earns a hunting seal and up to twelve extra coins, subject to the purse limit. Seals track discoveries in this save. They cannot be equipped or spent. With the six story opponents defeated, look in the neck slot for the **Fare seal**. It adds eight percentage points of elemental resistance. A timed parry restores up to ten mana. Holding a block grants no mana. The seal is bound to the collection. Only a duel or drill counts for Leon in [The Blue Knot](TheBlueKnot.md).

| Opponent | What to watch for | What to try | Resists |
| --- | --- | --- | --- |
| [Drowned Ferryman](../District/Source/Regia/YardFerryman.cpp) | A two-handed boat hook draws you into the next swing and chills you. | Step across the shaft. Burn the bindings with Firebrand or an ember blade. | Frost |
| [Hollow Sentinel](../District/Source/Regia/YardSentinel.cpp) | An empty harness calls up a ward. Its heavy mace can weaken armour. | Bash the shield, then use Spark. | Cutting damage |
| [Mosaic Gryphon](../District/Source/Regia/YardGryphon.cpp) | Thunderhead strikes a fixed patch of ground. A diving claw takes stamina. | Leave the circle. Use a spear or bow against the wing joints. | Shock |
| [Cistern Basilisk](../District/Source/Regia/YardBasilisk.cpp) | Watch the jaws open. A clean heavy bite starts a burn. | Guard the bite, then chill its approach with Hoarfrost. | Fire |
| [Ash Archer](../District/Source/Regia/YardArcher.cpp) | A fully drawn arrow slows stamina recovery. Rushing the archer can force an early shot. | Close behind a shield and strike with a mace. | Shock |
| [Kiln Hound](../District/Source/Regia/YardHound.cpp) | Its pounce steals up to 14 mana to fuel its fire. | Guard the leap. Cut between the plates. | Fire |
| [Bell Keeper](../District/Source/Regia/YardKeeper.cpp) | Leave the storm circle. A clean heavy bell strike silences your spells for two seconds. | Guard the bell or cast a ward. Strike with fire. | Shock |
| [Porphyry Lion](../District/Source/Regia/YardLion.cpp) | A heavy paw freezes all flasks for 3.5 seconds. | Step off the charge line or guard the paw. Crush the stone with a mace. | Frost |

Vulnerability multiplies the resolved damage type by 1.35. Resistance multiplies it by 0.64. A successful guard or active ward stops the bonus from a heavy melee hit. A broken guard leaves you exposed. Damage, penetration, stamina, mana, armour and the 120 Hz clock use the same systems as the other matches.

## The Last Crossing

The last two opponents are guardians. Both are available on a fresh profile. Use `Develop.cmd Crossing` or `Regia.exe -BronzeYard -YardCrossing` to open a paired challenge with the Bell Keeper first. To set it up in the yard, press the left bracket once from the Ferryman to meet the Lion or twice for the Keeper. **C** switches between one guardian and both. The portrait shows who goes first. The controller uses the same Solo and Both guards buttons. Returning to a story opponent restores the previous best-of selection.

On the first victory, recover a quarter of maximum health up to the cap and all stamina. Keep the remaining mana, flasks and cooldown timers for the next fight. Active status effects clear. Lose either fight and the crossing ends without a prize. A win pays for two fights, plus twelve coins per newly discovered guardian and twenty for completing the pair together for the first time. The two guardian trophies are separate from the six stories. They neither grant the Fare seal nor change the original finish line.

The diamond in the health bar marks the midpoint. It fills once, on a surviving transition. Burning damage can trigger the change. A finishing blow cannot. The Keeper unfolds her rays, recovers enough mana for another storm and can silence spells for three seconds. The Lion’s mane opens, leaving 55% of its initial armour. Movement speeds up by 16% and attacks by 12%. A crushing paw now freezes flasks for five seconds. These attacks never shorten a longer cooldown.

## Inspect a strike

Press **F7** with the desired quarry selected. The study starts with a guard against the creature’s heavy attack. The response control cycles through still, light, signature spell, heavy and live AI. **Space** pauses. Comma and period step one tick. Compare changes with **Tab**, save with **S** and load with **L**. The sliders replay against the current equipment and opponent. The study cannot grant a seal or change the live match.

All eight models are original procedural geometry. [The pose contract](../District/Source/Regia/YardCreature.h) uses local centimetres, forward X, right Y and up Z. Give each rigid part a stable name. Mesh creation runs once for each part and pose updates change its transform. Build from the contact fraction of the real action, including when weapon speed changes. The gap between roots can shrink on a lunge. Put the tip, hands, head and chest sockets on the visible model so arrows, spells, impacts and trails remain attached.

The warm-up, impact and recovery are separate. A turn or change in speed should preserve foot phase. Roll a fresh capture after changing the pose or the court. Inspect silhouettes against both the arcade and sky, a full defeat pose, overhead clearance and the weapon tip at the first damage frame. Measure contact and floor crossings with the mesh. The gameplay sweep still uses the combat simulation’s reach checks and projectile capsule.

## Run the checks

Use `Develop.cmd HuntBalance -Name Field01` to inspect durations, attacks and outcomes after the `Check` run. Add `-Before` with the name of a previous group to compare. Comparisons to a four-creature run use the common encounters and report roster changes separately. To save a standalone review, run `python -B Constantinople1150/District/Tools/yard_hunt_balance.py --group Field01 --html Field01.html`. See [The Hunt](HuntFilm.md) for recording, in-game portraits and camera cuts.

From the root in PowerShell, set `$engine` to the local Unreal 5.9 installation. For a packaged run replace `-Engine $engine` with `-Windows` and the path containing `Regia.exe`. Use a fresh group for each take of a shot.

```powershell
$yard = '.\Constantinople1150\District\Tools\Yard.ps1'
$engine = 'C:\Program Files\Epic Games\UE_5.9'
& $yard -Engine $engine -Group Field01 -Shot Check
& $yard -Engine $engine -Group Field01 -Shot TestHunt -Frames 666 -Step 6
& $yard -Engine $engine -Group FieldPT -Shot TestHunt -Frames 666 -Step 6 -Portuguese
& $yard -Engine $engine -Group Field01 -Shot Gryphon -Frames 240 -Step 1 -View Ringside -Clean -Mix
& $yard -Engine $engine -Group Field01 -Shot Fare -Frames 120 -Step 3
& $yard -Engine $engine -Group Field01 -Shot Keeper -Frames 360 -Step 1 -View Ringside -Clean -Mix
& $yard -Engine $engine -Group Field01 -Shot Lion -Frames 360 -Step 1 -View Ringside -Clean -Mix
& .\Constantinople1150\District\Tools\YardEvidenceTest.ps1
```

`Check` covers 108 human duels and 144 individual creature encounters across six builds and three difficulty levels. The visitor uses a repeatable light-attack script. The encounter clock includes the ready and finish intervals. Wins are useful for comparing revisions and detecting stalled AI. Human win rates need a playtest. `TestHunt` verifies 23 actions. It drives the real input path from the walk, changes portraits, returns to a human, starts a hunt, checks the first fire cast and verifies the journal on return. The eight creature shots use a scripted Warden against the live decision system. `Fare` stages the completed collection and checks that the seal can be inspected and worn. `Check` tests earning the reward in combat and carrying it through a save. The capture scripts isolate those visitors from personal saves.

`BronzeYard.json` stores the active quarry, the hunt and relay settings, earned seals and first crossing completion. Pre-hunt saves open with no seals. The older version-one reader sees a duel when a hunt is selected. Writing with an older build can drop the new fields. Back up the profile before comparing branches. Malformed or duplicate seal data leaves the file read-only.
