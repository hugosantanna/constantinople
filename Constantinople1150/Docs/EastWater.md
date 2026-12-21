# The gardener’s sluice

**First Hill · East Gardens · 21 December 2026**

Follow the sound of the water to the small bronze wheel on the side of the raised tank. A gardener steps onto the wooden treadle. The wheel turns, the gate rises and a sheet of water splits over two low arches. Follow either end of the channel to a little fall. The two clay runnels feed different beds, one of low greens and one of blue and white flowers.

## Evidence and authorship

[East Gardens](EastGardens.md) and the [comparative evidence for planted courts](Quarters.md) give the design context. The dressed stone, brick, wood and planted beds are an interpretation at grade D. The exact site, pressurised supply, treadle, gear, planting, gardener and daily round are inventions at grade E. No excavated device, pipeline, botanical identification or documented palace work schedule is claimed here.

The station, plants and mechanism are original procedural geometry in [east_water.py](../District/Tools/east_water.py). They use existing project surfaces and the existing Gardener rig under the [project credits](../CREDITS.md). No outside mesh or texture was added.

## Try it on foot

The station origin is **(176.50, 386.00, −13.60)** in the city metre grid. Stand at **(174.90, 385.18, −13.60)**, feet on the terrace, and turn towards the wheel at yaw 62°. The worker can stand beside you at **(174.76, 386.10, −13.60)**. Use the existing **E / A** action.

| Situation | English | Português brasileiro |
| --- | --- | --- |
| Ready during the day | Water the beds | Regar os canteiros |
| Flowing | Close the sluice | Fechar a comporta |
| Night | Sluice closed until dawn | Comporta fechada até o amanhecer |

A second press closes the gate early. A hand opening lasts ten seconds, with the worker able to hold the treadle during a visit. If you close while the worker stands there, the gate stays closed for that visit unless you open it again. At night the gate closes, the lower channels drain and the treadle is unavailable. The upper tank retains water. There is no story state, reward, inventory change or save data.

## The daily round

The standard daylight route covers 45.72 m. The gardener waits 14 seconds on the board, inspects the flowering bed for 5.6 seconds, the greens for 7.3 seconds and the supply pipe for 4.1 seconds. Traffic can delay a return. The route follows the ordinary crowd clock, so the worker may be partway through the circuit when you arrive.

[EastWater.cpp](../District/Source/Regia/EastWater.cpp) locates the worker by the first stop on the board after the roster is packed. The gate responds to an actual footfall within 32 cm, starting after 0.34 seconds and releasing before the turn away. No separate clock or hand animation is required. The worker uses the shared standing and walking poses. The mechanism has one fixed collision mesh. The moving parts have no collision, leaving the treadle safe to cross.

The wheel moves through 93° and raises the gate 22.08 cm. The incoming water reaches the fork before the two falls begin. The water level sinks into the beds when the gate closes. One lift cue, one latch cue and a local water loop use the [East Gardens sound system](../District/Source/Regia/EastSounds.cpp).

## Checks for integration

After assembling First Hill, run the following command from the District directory.

```powershell
python -B -X utf8 Tools/east_water_check.py
```

An optional argument selects another campaign Scene folder. The check reads the baked meshes, material records, pivots, fixed collision and packed resident. It checks only this station’s collision boxes. The surrounding terrain and neighbours need the combined map.

The isolated bake passed with 11 actors, eight movable pieces and 28,584 triangles including 96 collision triangles. The original treadle left 50.3 cm to the spindle. The combined district checks require more than 52 cm. Moving the treadle 3 cm west and extending the iron tab by the same distance keeps its contact with the plunger. The new clearance measures 53.3 cm, leaving 4.3 cm beyond the 31 cm body radius and 18 cm sidestep. A separate sweep of 187 positions of the baked teeth found 1.96 to 3.66 mm clearance. Both lower runnels connected to the inlet in plan. A timing model at 30, 60 and 120 frames per second put the first water into the beds at about 1.65 seconds and full reach at about 2.8 seconds.

The isolated checks used `python -B -X utf8 check.py`, `python -B -X utf8 stroke.py` and `python -B -X utf8 timing.py` in the private work folder `Campaign94/UpperPalace/Marmara/Irrigation`. The contact views there are software checks of the mesh on sample paving.

In a packaged First Hill visit, use `PackagedTest.ps1 -Folder <Windows> -Label WaterEN -Route SluiceWalk -Direct -ShowUI`. Repeat with `-Label WaterPT -Portuguese` and retain a clean photographic pass without `-ShowUI`. Review the five stops at the footboard, handwheel, running water, drained bed and night latch. The action changes as the water runs and stops. Read the label against the visible water and blade. The ordinary inspection hides the guide and cannot confirm a prompt. At `cd49eea7fa` all five actions and transform checks passed, but the inspection hid the guide even when asked to show it.

1. Approach from each side and follow the worker around a full circuit. Look for shoe or sleeve clipping, unplanned stops and gaps under the planters.
2. Watch from **(178.77, 393.74, −11.42)** looking at **(176.50, 387.87, −12.87)** with a 79° field of view. Check that both falls begin downstream of the lift and the latch and water loop fade on closure.
3. Try both controls in both languages. When the keeper stands at the wheel there should be just one offer for **E / A**. Face the wheel to tend the beds. Step to one side to talk to the keeper. An answer already on screen stays until it finishes. Close during a footfall, leave and return for the next visit. Repeat while alone and let the ten-second opening expire.
4. Change to night during flow, try the closed wheel and return at dawn. Check a nearby menu, camera flight, reloading an older save and the ordinary street prompts.
