# The sky over the strait

The visitor starts in the low morning light used for the original walk. Clouds cross the water above moving shadows. Walk west for the setting sun, then turn east on the opening night to find the Moon above the Bosporus. Its rising time changes each day. Watch the roof tiles and white stone of the terraces change colour as sunlight gives way to moonlight. On the third evening, look towards the water for the [lunar eclipse](LunarSky.md).

## Visitor controls

| Key | Action |
| --- | --- |
| L | Jump from daytime to evening, then to late night and back to morning. |
| Shift + L | Hold or resume the moving sky at any point. A jump still works while held. |
| U | Cycle between normal speed, 6× and 30×. One day lasts 20 minutes, 3 minutes 20 seconds or 40 seconds respectively. People keep walking at normal speed. |
| F5 and F9 | Save and return to a view while on foot. The view includes its place in the sky cycle. Older marks keep their three broad times. |
| F12 | Capture a picture with its view coordinates, lunar day and sky time. Reproduce the light using the saved `lunarDay` and `skySeconds` values, as in `-LunarDay=2 -SkySeconds=786 -HoldSky`. |
| F3 | Open the existing lighting desk and its fixed reference presets. Closing it resumes the same part of the cycle unless the time was changed at the desk. |

The daylight clock stops in menus, during photographs and while the application is in the background. The torch follows the change at dusk and dawn. A visitor can still use T on foot to override it. Flight and the Galata gallery use their existing T actions. Use `-FixedSky` at launch to retain the former clock and sky.

## Interpretation and implementation

The bright-star reference and eclipse use 8 September 1150 in the Julian calendar. [The lunar study](LunarSky.md) explains the event and the repeating game calendar. The enlarged discs, weather, colours, exposure, fainter stars and apparent speed are Grade D art direction. The low clouds use the existing engine volume. Wind in that independent cloud layer and on the water continues while the celestial clock is held.

* `District/Source/Regia/SkyOrbit.h` uses the project's east-south frame rotated −33.5° and a latitude of 41.008°. The sun's declination is chosen to reproduce the opening elevation of 23° and incoming rays at 155°. Both disks follow spherical arcs. A sinusoidal time correction keeps angular motion continuous through the 720, 300 and 180 second household periods.
* `LivingSky.cpp` uses the original SkyAtmosphere, sky capture, sun, fog and household clock. A separate lunar light occupies atmosphere slot 1. The daylight desk and all older inspection routes retain the original fixtures. The church and its fixed fittings use their existing settings.
* [The star chart](../District/Tools/sky_1150.py) provides 525 bright directions and colours at the local reference meridian. The [stellar index](../District/Tools/stellar_chart.py) divides two overlapping equal-area hemispheres into cells and stores all nearby stars, including close pairs. A 128 × 128 lookup holds the directions at 16 bits per axis, as well as brightness and tint. The shader draws a round light profile from each direction, keeping the core small as the camera zooms. Fainter procedural points and dust lanes turn with the chart around the celestial pole. A separate 1024 × 1024 tile supplies high cirrus and two fields of dust detail.
* [The lunar surface](../District/Tools/lunar_surface.py) is an original 4096 × 4096 near-side albedo. [NASA’s description of the near side](https://science.nasa.gov/photojournal/nearside-of-earths-moon-as-seen-by-the-clementine-spacecraft/) guides the contrast between plains, highlands and the rays around Tycho and Copernicus. Approximate basin shapes, small craters and ejecta are generated numerically. The shader calculates the terminator from the solar direction, adds faint earthshine, and carries a curved shadow across the disc during totality.
* [The celestial material](../District/Tools/living_sky.py) gives the Moon an apparent diameter around 4.1° high in the sky and 4.8° near the horizon. It scales the Sun's visible diameter by 1.28, retaining the original light source angle for shadows. The Moon uses trilinear mipmaps, zero texture bias, streaming and a maximum dimension of 4096. The shot's field of view and screen resolution determine how much of that detail is visible. The 64 KiB stellar index stays resident with exact, unfiltered byte values. The sky mesh has no collision, shadows or distance-field lighting.
* [The First Hill horizon](FirstHillHorizon.md) carries land and water beyond the walking area. A low layer of sea mist keeps the outer shoreline softer than the quay. The lighting desk restores its original fog settings.
* `SkyReview.cpp` samples 24,000 steps around a complete orbit, then exercises the real light components, time jumps, pause, speed, lighting desk and torch transitions. It writes sky.csv alongside the review results.

## Earlier fixture checks

A local Unreal 5.9 editor compile and two 1280 × 720 passes on a neutral test skyline exercised the new rig. Both SkyCycle runs passed 24,011 checks and all 20 stops. A three-image control using the original fixed light also passed. The second version softened the line where the virtual planet met the lower edge of the sky. The comparison included sunrise, the approved morning direction, midday, sunset, moonrise, night, stars and a magnified view of the lunar surface. These runs establish the behaviour of the light and sky components in isolation. Full city sightlines, scene exposure, household lamps, performance and packaging require independent checks in the combined build.

## A day over the Augustaion

The optional `SkyFilm` route makes a silent, 20-second time-lapse facing Hagia Sophia from the west side of the Augustaion near the Milion. The camera is elevated to 14 m in the local church frame. It is an observation point for the reconstruction, with no claim about a medieval terrace there. The orbit slows near dawn and sunset so the change in colour and the first lamps remain visible. Only the sky clock is accelerated. Cloud volume wind and street activity retain their ordinary animation speed.

1. After the combined bake, use `python -X utf8 District/Tools/sky_film.py --sight` to sample the local camera cone against the visible geometry. It checks for a near obstruction and for rays hitting the GreatDome mesh. This geometric test omits distant silhouettes.
2. After import run `./District/Tools/Run.ps1 -Task Review -Route SkyFilm -Fps 30 -Width 1920 -Height 1080`. Use `-GroundOnly` first if desired. A 30 fps render writes 600 frames named Milion_0000.png through Milion_0599.png. It also records a sky.csv with the exact clock position and the two incoming light values per frame.
3. Run `python -X utf8 District/Tools/sky_film.py --capture District/Saved/DistrictReview/SkyFilm --images --movie District/Checks/Milion.mp4`. The optional movie step uses ffmpeg. Choose an unused path. The checker accepts a packaged run's corresponding folder as well and checks the complete orbit, the end-to-start step, the street-hour switches and the frame sequence.

The initial camera test on the 19 December combined bake used a 480 × 270 ray grid at 69° horizontal field of view. It included 45,326,565 triangles from 5,132 local placements. The closest forward intersection was 24.81 m away, 66.3% of rays were open within this local test and 1,706 rays hit GreatDome. An earlier camera at the centre of the Milion was inside its upper structure and was rejected. The selected viewpoint is above the square.

On the neutral skyline, a 30 fps run passed all 600 clock samples. A rendered 24 fps take produced 480 verified frames at 800 × 450 and encoded to exactly 20 seconds. The steepest exposure change was on the masonry just after twilight at frames 341–342, a 10-point shift in mean luma on a 0–255 scale. Review that transition on the combined map. An earlier fixture block crossed the camera, which the centre-contrast check now rejects. The camera stayed fixed while the temporary test block was removed.

## Reproduction

From the Constantinople1150 directory with its Python environment active, run the normal bake, native build and import before launch. The guide step writes three sky textures and the SkyCycle, SkyEclipse and SkyFilm routes. When reusing a cached district bake, run `python -B -X utf8 District/Tools/sky_charts.py`, then `python -B -X utf8 District/Tools/sky_check.py` before importing. The checker regenerates the Moon in different strips, probes fine detail and verifies all 525 stellar projections at the centre and margins of their cells. Reimport after changes to any texture or material. Keep the generated PNGs, camera JSON and Unreal assets in the build workspace.

For Unreal, run `./District/Tools/Run.ps1 -Task Review -Route SkyCycle -FirstHill -GroundOnly` and repeat without `-GroundOnly`. After the rendered run use `python -B -X utf8 District/Tools/sky_check.py --capture District/Saved/DistrictReview/SkyCycle --images`. Repeat both steps with `SkyEclipse` for the third evening. Inspect the eastern skyline series, the west at 719 and 721 seconds, the gate seen from the pier, and the Moon and stars under zoom. The two dusk captures straddle the change in household activity. Compare each pair for a sudden brightness step or an implausible shadow reversal. Check existing HouseHours, LightDesk, WatchLight, LampRange, Flight and Bookmarks separately on the full map. Measure frame time under live conditions before making performance claims.
