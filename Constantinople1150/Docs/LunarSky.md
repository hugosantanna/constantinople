# Watch the eclipse over Constantinople

On the third evening of a fresh game, look east-southeast from an open street or the water. The Moon rises in Earth's faint outer shadow. A dark, curved edge crosses the disc, then the copper colour gives way to pale moonlight. At normal speed, totality lasts about **85 seconds**. The full event spans about 289 seconds, including the time below the horizon.

Press **U** to see the current phase and change speed. The phase also appears in flight. **Shift + L** holds the clock. Sleeping upstairs and advancing from late night to morning with **L** both move the lunar date forward. For the first eclipse, sleep twice after starting a new visit, then press **L** from morning to watch totality. Let time run through sunset to see first contact with the visible Moon.

## Which light reaches the quay

The Moon rises at a different hour each day. Its lit face follows the direction of the Sun. The same apparent angle sets direct lunar light on roofs, streets and water. At a quarter Moon, the default directional light is about one eighth of the full value when high in the dark sky. The first and last slivers taper away at conjunction. The eclipse has its own shadow and reduces direct moonlight to 4.5% during totality. The ambient sky light dims by up to 18% on dark nights. Lamps keep their normal hours.

These examples use the default night preset. The values are calculated at the light source. Weather, materials, terrain and exposure affect the picture. Use `-LunarDay=N -SkySeconds=T -HoldSky` to revisit a sample with the live sky.

| Sample | Day N | Second T | Pitch | Game yaw | Direct lux |
| --- | ---: | ---: | ---: | ---: | ---: |
| First evening | 0 | 758 | 21.12° | 11.88° | 0.387 |
| Shadow advancing | 2 | 724 | 8.31° | −20.64° | 0.134 |
| Greatest eclipse | 2 | 786 | 21.89° | −7.13° | 0.019 |
| Shadow retreating | 2 | 852 | 34.78° | 11.09° | 0.174 |
| Moonlight restored | 2 | 990 | 45.59° | 67.94° | 0.426 |
| Last quarter | 9 | 1140 | 62.41° | −15.13° | 0.048 |
| New Moon below the horizon | 17 | 820 | −31.15° | −182.27° | 0.000 |
| First quarter | 24 | 810 | 8.52° | 95.69° | 0.056 |
| Full Moon without eclipse | 61 | 786 | 26.12° | −8.78° | 0.425 |

**F5** stores the optional `lunarDay` next to the weekday and time in the saved view. **F9** restores it after finding a safe landing. Loading an older view keeps the current lunar date. F12 notes include `lunarDay`, `moonLit` and `eclipse`. The first number selects the night, the second gives the fraction facing the Sun, and the third runs from 1 to 2 during an eclipse with 0 between events. The existing lighting desk and historical comparison routes retain their fixed reference lighting.

## Evidence and interpretation

* **Grade B, historical sky reference.** [NASA's eclipse catalogue, event 07593](https://eclipse.gsfc.nasa.gov/LEcat5/LE1101-1200.html) dates the total lunar eclipse to 8 September 1150 in the Julian calendar. The model subtracts the catalogue's estimated 887 seconds of ΔT from 18:30:27 dynamical time, giving 18:15:40 UT. The penumbral, partial-through-total and total durations are 346.9, 223.3 and 102.1 minutes respectively. These are numerical reconstructions with uncertainty in the historical rotation of the Earth.
* **Grade B, sightline.** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) in mixed-calendar mode, target 301, observer 28.977° E, 41.008° N and 40 metres above sea level, returns a centre altitude of 21.888° and azimuth 116.355° at that instant, without refraction. In the district frame subtract 123.5° for yaw. The [orbit model](../District/Source/Regia/SkyOrbit.h) fits this one sightline using the geocentric Moon and Sun at the same instant and approximate lunar parallax. It keeps the original morning Sun for the walk.
* **Grade D, game calendar and appearance.** [NASA gives a mean synodic month of 29.53059 days](https://eclipse.gsfc.nasa.gov/SEhelp/moonorbit.html). The game uses 29½ days and repeats its eclipse every six lunar cycles, with two opposite crossings over 354 days. The daily 20-minute clock, compressed orbit, fixed season, light curve, weather, disc size and copper tones are design choices. Actual visibility on a particular medieval street depends on cloud, haze and the skyline. The schedule makes no claim that observers saw an eclipse every six months.

## Verification

From the Constantinople1150 directory, `python -B District/Tools/lunar_check.py` compiles the same calendar and orbit headers used in play. It checks 424,800 one-second positions across both eclipses, all eight phase transitions per month, calendar rollovers and direct light. It needs a C++17 compiler.

After rebuilding the [live sky](SkyCycle.md) and importing the material, run both `./District/Tools/Run.ps1 -Task Review -Route SkyCycle -FirstHill` and `./District/Tools/Run.ps1 -Task Review -Route SkyEclipse -FirstHill`. The second route selects lunar day 2 automatically. Leave `-LunarDay` unset for these reference cameras. Use `python -B District/Tools/sky_check.py --capture District/Saved/DistrictReview/SkyEclipse --images` and repeat for SkyCycle. Check the phase, ground shadows and water from the same angle, then test saved views in both languages.

The flight and transient time captions share the existing `city-hill-flight-help` and `city-sky-speed` layouts. The save check belongs to `city-hill-bookmark`. SkyFilm starts just before the selected dawn. The Sun completes one orbit while the Moon moves roughly 12° against the stars. The film check verifies consecutive positions and the single dawn crossing.
