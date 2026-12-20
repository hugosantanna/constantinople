# Playtest First Hill on Windows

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
