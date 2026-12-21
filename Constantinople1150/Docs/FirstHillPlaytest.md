# Playtest First Hill on Windows

## Start at the Milion

The portable visitor edition has **Visit the Milion.txt** beside **Regia.exe**. Double-click the executable or start an ordinary First Hill package with `-Milion`. You appear on the Mese facing the arch. A short strip at the bottom introduces **WASD** to walk, **Shift** to run, **E** to interact, **G** for free flight, **M** for the map and **H** for help. You can move immediately. It fades out after seven seconds and stays gone on your return with **R**.

Press **H** for the controls in your current view or **Esc** and select **Key guide** to compare walking and flying. In flight, **T** lands at a suitable spot and **G** returns to takeoff. On the open map **G** goes to the Hippodrome.

To verify the portable start, run `Tools/PackagedTest.ps1` with the portable Windows folder, `-RouteFolder Tools -Route MilionEntry -ShowUI -Mute` and a fresh label. Inspect the strip at the Mese and the unobstructed view at the Augustaion. Repeat with `-ShowHelp` and `-ShowKeyGuide` separately. The latter renders the native pause guide once the opening strip expires. The interface atlas records the welcome on the Mese and the key guide at the Augustaion. Check English and `-Portuguese` at wide and narrow sizes.

### Packaged check on 21 December

The local Windows development package `DistrictBuildDevWelcome` used source `fffda3d27287c41ab87658f68f2f5ef96daa105c`. The shipping executable had SHA-256 `09f7e0d39799c1ea28c50076ada0f324dc1ebdef2f66b5421dad76473b999bb0`. The public walk at `fc6eefbb` remains a separate build.

- The Milion route reached the Augustaion. The opening keys were visible from the Mese in English at 1920 × 1080 and Portuguese at 960 × 864. At the plaque the read prompt had priority. The help pages, map and pause guide were checked offscreen in both languages. The interface atlas verified all four Milion samples at 1600 × 900. The first English view also caught coarse temporary geometry in the arch. Review the cold start before a public update. Physical keyboard, pointer and controller comfort still need a player.
- At `Stars0910` all 29 catalogue positions were detected under the same 72° lens in both builds. Median peak minus local sky on a 0–255 scale rose from 137 to 158 under the opening Moon and from 180 to 211 with the Moon down. At the same hour the next evening the rendered disc moved about 12.4° against the repeating star field. `SkyCycle` and `SkyEclipse` passed. See [lunar light](LunarSky.md).
- The ten required package checks passed. A separate long return from the Hippodrome through the palace stopped near the end. Both one-way walks passed. Keep the full return in the next acceptance run.

## Start on foot

Double-click **Windows/Regia.exe** in a First Hill package. The resident starts above a bakery on [Vines Lane](ManganaHome.md). Walk down to the shop, leave through the front doors and turn left. Two homes face the lane before the bend to [St George](StGeorge.md#getting-there). Try **E** or gamepad **A** at the doors. **R** brings you home during free exploration.

For a shorter visit, use one of these command-line options with the same executable.

| Option | Where you start |
| --- | --- |
| `-HagiaSophia` | Inside the west entrance hall of [Hagia Sophia](Sophia.md). Walk straight ahead to enter the nave. |
| `-StGeorge` | In the monastery forecourt, facing the west doors. |
| `-ManganaHome -HauntedLane` | At home at dusk, with the optional haunting near the monastery. |
| `-Basilica` | At the entrance to the [Basilica Cistern](BasilicaCistern.md). |

With menus closed, press **G** for flight. Use **Space** and **Ctrl** to change height. **Shift** speeds up flight and the wheel adjusts the base speed. **C** toggles a probe against the walking geometry. **G** returns to the spot where you took off. **F12** records the view and camera. See the [roof and window checks](Sophia.md#regression-checks) for the fixed review angles.

## Archived boat case and tours

Open **Play-Development.cmd** next to the packaged **Windows** folder. Keep **FirstHillMenu.ps1** there too. The menu checks the package level and the shipping executable against `Windows/RegiaBuild.json`. It shows the short Git revision so the two developers can compare builds before a walk. A development package can contain changes that are still under test.

Choose **1** to approach Mangana by boat on a fresh save. **2** lists previous cases if you have any. Enter accepts the default, which continues the highest numbered saved case when one exists. A new case always gets a new number. **P** changes language. In the game, **Esc** opens the pause menu once you have closed any active panel.

| Key | What to try |
| --- | --- |
| 1 | Wait for the clerk or skip the crossing with Space. Press Enter to open the register. Choose a calling, then follow the gold marker. |
| 2 | Reopen a case by its number. Check your equipment, the current lead and the selected language. |
| 3 | Walk from the pier. Press M, then 0 for the well or 3 for the bakery. Return to the pier with M then B. |
| 4 | Visit the Mangana burial grove at night. Look for the lights and the stairs. L changes the hour. |
| 5 | Walk the Hippodrome. Compare the track bend and the visitor arrow with the First Hill plan. |
| 6 | Enter the [Basilica Cistern](BasilicaCistern.md) with E. Turn both winches, cross the bridge and examine the stone bases. R returns to the landing. Press E there to leave. |
| 7 | Read the short guide in English or Brazilian Portuguese. |
| 8 | Practice in the Bronze Yard with temporary equipment. |
| 9 | Inspect weapons, clothing and other pieces in the gallery. |

## Finish the bakery case

On a numbered case, press **J** or **Tab** and accept the investigation. **M** then **Enter** goes to the suggested stop. Talk to Anna or Leontios at the well in daylight. If it is dark, close the map before using **L** to advance time. At the bakery, walk through the middle arch and look left for the seller. Buy one loaf. Check the receipt in the journal.

Press **B** from the street and **4** for training. Choose **Duel** or **Drill**. Start with **F**. Win a duel or complete the defence drill, then return to the street. Ask the witness about the seal and confirm a verdict in the journal. Look for the reward in the neck slot. The [full city](BellBelow.md) continues to Upper Lykos. The smaller map keeps the local case, free exploration and the separate cistern visit.

## Saves and reports

The default profile folder is `%LOCALAPPDATA%\Constantinople1150\Development\FirstHill`. A numbered case uses `Case-0001` or another free number. The sightseeing, training and gallery entries share separate **Survey** preferences with temporary quest and equipment changes. Never send personal saves in a bug report.

Record the menu revision, case or tour, last working action, expected next action, input device and language. For a visual issue use [the interface review](../Interface/README.md) and include the screen ID and marked region. A profile path, Windows account name or personal message is unnecessary.

## For builders

The [packaging script](../District/Tools/Package.ps1) installs the menu on stamped First Hill development packages labelled `FirstHillDevelopment` or starting with `DistrictBuildDev`. Keep release launchers separate. The following commands run from a package folder in PowerShell.

```powershell
.\Play-Development.cmd -DryRun -Mode New
.\Play-Development.cmd -DryRun -Mode Basilica -Language PT
.\Play-Development.cmd -Mode Continue -CaseNumber 2
```

`-DryRun` reports the executable, digest, selected profile and launch arguments without starting the game or creating a save. For a separate local test, pass the same `-Profiles` directory each time. The `first-hill-menu` suite in `Develop.cmd AgentCheck` uses only temporary inert files. Verify the real process, controller focus and the return trip on a packaged build.
