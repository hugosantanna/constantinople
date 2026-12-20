# Mangana · From the landing to the First Hill

The compact opening walk begins on the **Mangana pier**, passes through the sea gate, turns at the dyers and reaches a fictional burial ground. The market stairs lead back uphill towards Hagia Sophia. Keep the far side of the city available for flight and later work. The opening has no objective in Upper Lykos.

## Play the district

Open the **Mangana Grove** folder shortcut in Explorer. Choose **1** for the pier, **2** for the houses in daylight or **3** for the crypt at night. **Map and guide** opens `Guide/index.html` with maps, a draggable view of the same house before and after dusk, and an English or Brazilian Portuguese version. A direct launch of `Regia.exe` without options keeps the Mese walk. The new entry points all use the same city map.

| Start | Launch option | What to look for |
| --- | --- | --- |
| Pier | `-ManganaPier` | Walk along the jetty, turn onto the ramp and climb through the sea gate. Follow the blue dots inland on the map. At the dyers, take the purple path between the walls. |
| Crypt approach | `-ManganaGrove` | Start on the lane in daylight. Walk back through the cypresses to see the houses. |
| Night patrol | `-GroveNight` | Begin outside the crypt after the doors have shut. Go down both flights or walk out through the ward. |

* **M** opens the map. **Y** visits the grove on foot. Press **Y** again to return. When starting at the grove, the return destination is the pier. **R** returns to the selected start. A new map destination replaces the previous return point.
* **L** cycles through evening, late night and morning. **Shift + L** pauses the sky clock. **U** cycles the clock speed. **T** toggles the torch on foot. **P** switches English and Brazilian Portuguese.
* In daylight, people move between an outdoor task and a view down the lane. To see the transition using shortcut **2**, turn away from the crypt, walk to the houses and press **L** once. After dusk, residents walk through their own doors. Press **R** to return to the crypt without changing the hour. Six figures climb the entrance stairs. Others appear on separate lanes as the ward darkens. Allow about 23 seconds for the full patrol. At dawn the figures fade, the doors open and residents come out.
* The exercise yard and public debate are separate daytime visits. Use **M**, then **6** for the Augustaion. The city walk has no crypt quest, damage, inventory reward or ending.

## Position and scale

These are **game coordinates** in metres with the dome axis at the origin. Unreal uses centimetres. Distances accumulate along the authored walking path and exclude the optional visit underground. The last mark is on the north approach to Hagia Sophia.

| Route mark | X | Y | Metres from the pier |
| --- | ---: | ---: | ---: |
| Pier | 460.98 | −427.45 | 0 |
| Sea gate | 424.87 | −398.90 | 58 |
| Dyers’ fork | 224.38 | −307.00 | 291 |
| Cypress lane | 227.05 | −173.00 | 426 |
| Crypt threshold | 224.00 | −123.76 | 477 |
| Upper market | 99.50 | −203.55 | 670 |
| North approach | 14.26 | −39.65 | 917 |

The ward occupies a 120 × 156 m rectangle with the crypt doorway at (224, −123, −12.42). The lower burial floor is 6.48 m below it. The optional walk descends 36 steps, circles the chambers and returns by the same stair. The surrounding 1150 city study remains schematic.

On the stairs the corner map switches from **Mangana Grove** to **The crypt**. The small turquoise arrow at the top points to the exit. [The floor plan](../District/Tools/grove_map.py) uses the collision surface at 41.2 cm above the burial floor, with the two flights added from the stair dimensions. The guide includes a full-size copy. The daytime and night routes check that the marker changes floor inside the crypt and stays on the surface on the other walks.

Look for the watch on the way up from the dyers. Three guards and a torch carrier cover the approach at night. A porter and a water carrier work here during the day. The guard rounds and the new planting are artistic choices.

## Handoff to Mota

The **city branch** supplies the district, route, local clock response, portraits, patrols, sound and map. **Mota owns the story.** The pier is the handoff point after disembarkation. This build starts there without running the boat sequence.

At `9f6a32d` on `maulmota/unreal-bronze-yard`, `FArrivalVoyage::Landing()` uses `Shore(19.84, 41.54, −32.92)`. The city uses the same world position and snaps the visitor to collision. The survey samples 12 mm below the nominal deck. The story branch also contains its own Upper Lykos chapter, chapel, underground scene, combat and saves. Those remain separate. The existing campaign uses the well, the bakery and two training centres near the square. Preserve them when choosing the first district boundary. Moving the Upper Lykos chapter needs a separate decision from Mota.

| Integration point | City source | Boundary |
| --- | --- | --- |
| Arrival | [Grove.cpp](../District/Source/Regia/Grove.cpp) and [grove_access.py](../District/Tools/grove_access.py) | A campaign should use the voyage landing directly. The city shortcuts are for independent review. |
| Ward | [grove_site.py](../District/Tools/grove_site.py) and [grove_crypt.py](../District/Tools/grove_crypt.py) | The slope, street, cemetery, stairs and crypt already exist in the city map. Keep the separate chapel terrain and chapter geometry out of this footprint. |
| Cast | [city_cast.py](../District/Tools/city_cast.py) and [StreetScenes.inl](../District/Source/Regia/StreetScenes.inl) | The local residents and patrols run off the day/night clock. Patrols are ambient. A combat encounter needs a single owner for its actors and its time state. |
| Input | [Guide.cpp](../District/Source/Regia/Guide.cpp) and [DistrictMode.cpp](../District/Source/Regia/DistrictMode.cpp) | The city uses **Y** outside other modes. Preserve the chapter’s photo key **F10**, yard inputs, save slots, menu focus and restrictions on travel during scenes. |

## Evidence and artistic choices · 19 December 2026

* **B for context.** The [Database of Religious History entry on the Monastery of Mangana, p. 10](https://zenodo.org/records/12574168/files/The%20Monastery%20of%20Mangana.pdf#page=10) records imperial burials including Konstantinos Monomachos and Skleraina. That supports a local association with burial. It gives no site for the in-game crypt.
* **B at the excavated site, C as a comparison here.** Andreas Külzer describes a vaulted twelfth-century hypogeum with four chambers at the [Harbour of Theodosius, note 112](https://books.ub.uni-heidelberg.de/propylaeum/catalog/view/911/1531/96875#page=11). That harbour was elsewhere. [Silivrikapı](https://www.thebyzantinelegacy.com/silivrikapi-hypogeum) is an earlier funerary comparison. The [landing survey](Mangana.md) describes the sea gate and waterfront separately.
* **D for the design.** The cypress group, grave markers, paving, colours, timber, houses, burial architecture, district boundary, connections and sightlines are original interpretations. The player does not enter a documented imperial tomb. Hagia Sophia and the monastery remain separate from the fictional complex.
* **E for events.** The nighttime activity, household responses and individual people are invented. The two speakers and their audience in the Augustaion are also fictional. The subjects draw on [Luigi D'Amelia’s study of the leavened bread controversy](https://cris.unibo.it/handle/11585/1006786) and [John Chrysostom’s Homily 50 on Matthew](https://www.newadvent.org/fathers/200150.htm). The conversation is original. [Credits](../CREDITS.md) identify the speech and other sound sources.

## Reproducible checks

Run from `Constantinople1150` in the project Python environment. Only one writer may build the district or import its assets. The first command regenerates the city. The other geometry checks read the baked data or test the crypt separately.

```powershell
./Rebuild.ps1 -GeometryOnly -CheckCloth
python -B -X utf8 District/Tools/grove_crypt_check.py --patrols
python -B -X utf8 District/Tools/civiccheck.py
python -B -X utf8 District/Tools/city_audit.py
g++ -std=c++17 -O2 -static District/Tools/testporch.cpp -o District/Checks/testporch.exe
python -B -X utf8 District/Tools/grove_check.py --porch-test District/Checks/testporch.exe
./District/Tools/Run.ps1 -Task Build
./District/Tools/Run.ps1 -Task Import
foreach ($route in 'GroveLoop','GroveDusk','CryptWalk','CryptNight','GroveHours') {
    ./District/Tools/Run.ps1 -Task Review -Route $route -GroundOnly -CheckCrowd -Fps 24
}
python -B -X utf8 District/Tools/grove_check.py --review District/Saved/DistrictReview
./District/Tools/Run.ps1 -Task Review -Route GroveFlight -Width 1440 -Height 810 -Fps 24 -Mute -CheckCrowd
./District/Tools/Run.ps1 -Task Review -Route GroveHours -Width 1440 -Height 810 -Fps 24 -Mute -CheckCrowd
```

Use `-CheckCrowd` on both outdoor walks so the audit can verify the watch and the workers along the route. `GroveLoop` and `GroveDusk` test the pier, a visit and return, then every segment on foot. `CryptWalk` and `CryptNight` cover the interior and exit. `GroveHours` counts actual open and shut door transforms and scheduled residents, lane figures and vault figures, in that order. The sequence at the three checkpoints is `16,0,16,0,0` → `0,16,0,20,6` → `16,0,16,0,0`. These counts include simulated people beyond the camera’s draw distance. Review the images separately for lit surfaces, occlusion and facial detail.

### Windows build and local guide

Start with a clean, imported project and an unused development label. The example assumes the standard output beside `District`. If the workstation redirects builds through `LocalBuildPath.txt`, set `$output` to the resulting build directory. The launcher generator creates native Windows shortcuts for that machine. Use the executable options above if the folder moves.

```powershell
$label = 'DistrictBuildMangana'
$output = Join-Path $PWD $label
./District/Tools/Package.ps1 -Label $label -SkipEditor -Offline
$game = Join-Path $output 'Windows'
$records = 'District/Checks/Mangana/Saved/DistrictReview'
foreach ($route in 'GroveLoop','GroveDusk','CryptWalk','CryptNight','GroveHours') {
    ./District/Tools/PackagedTest.ps1 -Folder $game -Label Mangana -Route $route -GroundOnly -CheckCrowd -Fps 24
}
python -B -X utf8 District/Tools/grove_check.py --review $records
foreach ($route in 'GroveHours','GroveFlight') {
    ./District/Tools/PackagedTest.ps1 -Folder $game -Label Mangana -Route $route -Width 1440 -Height 810 -Fps 24 -Mute -CheckCrowd
}
python -B -X utf8 District/Tools/grove_locator.py --review $records --output "$game/Guide"
python -B -X utf8 District/Tools/credits.py "$output/Mosaics"
./District/Tools/ManganaLaunch.ps1 -Folder $game -DesktopFolder
```

For the illustrated visits around the square and an optional silent time-lapse, run the following additional checks. Use a fresh film path. The original guide also works without these extras.

```powershell
foreach ($route in 'CityLife','PalaceFlight','GalataChain','SkyCycle') {
    ./District/Tools/PackagedTest.ps1 -Folder $game -Label Mangana -Route $route -Width 1440 -Height 810 -Fps 24 -Mute -CheckCrowd
}
python -B -X utf8 District/Tools/sky_check.py --capture "$records/SkyCycle" --images
./District/Tools/PackagedTest.ps1 -Folder $game -Label Mangana -Route SkyFilm -Width 1920 -Height 1080 -Fps 30 -Mute -CheckCrowd
python -B -X utf8 District/Tools/sky_film.py --capture "$records/SkyFilm" --images --movie "$output/Milion.mp4"
python -B -X utf8 District/Tools/grove_locator.py --review $records --output "$game/Guide" --visits --sky "$output/Milion.mp4"
```

For a standalone map after the bake, run `python -B -X utf8 District/Tools/grove_locator.py`. It draws the walking survey and the wider city outline at separate scales. The two languages use the same route coordinates. The full guide copies the corresponding Unreal renders without retouching. Launchers, generated maps, logs, screenshots and Unreal assets stay outside version control.

## Full-city development check · 19 December 2026

The Windows package uses game code from `ab25189` with the integrated 587-input scene. All three starts open `/Game/OldCity/HagiaSophia`. The pier start does not exclude the rest of the city from the package. This is the full exploration map with a compact itinerary. The smaller campaign map is under discussion.

| Packaged check | Observation |
| --- | --- |
| GroveLoop and GroveDusk | Each reached 100 stops. The walking pawn covered 909.90 m along the 916.79 m survey, with 3.15 cm maximum floor error. Both visit-and-return checks passed. |
| CryptWalk and CryptNight | Each completed 20 stops and 119.31 m with 2.22 cm maximum floor error. The lower map appeared on the underground circuits and stayed off on both surface walks. |
| Four walking tests | Zero recorded airborne time, crowd contact frames or portrait gaps. These counters check the selected routes and the actor footprints. They cannot rule out every possible overlap with clothing or a weapon. |
| GroveHours | The dusk checkpoint recorded 16 shut doors and zero outdoor householders. The separate porch timing test checked that residents cleared the door swings. The night count reached 20 lane figures and six in the vaults. The doors reopened at dawn and all 16 residents returned. |
| CityLife and GalataChain | The five square and court views counted four dialogue cues and four practice contacts. The eight harbour views exercised lifting, lowering, reversal and return. |
| SkyCycle and SkyFilm | The 20-stop sky inspection and the 600-frame time-lapse passed. The game’s hand torch is visible in the dark part of the film. |

With the game running at a fixed 24 Hz, the crowd trace found another submitted actor within 24 m at 713 of 762 daytime samples and 696 of 762 evening samples. The longest sampled gap by distance was approximately 12 s on each walk. The separate line-of-sight estimates were 644 and 634 samples with at least one unobstructed actor point in frame. Vegetation, lighting and fog still affect what the player can see. Reproduce with the corresponding export and the ground-only records.

```powershell
foreach ($route in 'GroveLoop','GroveDusk') {
    python -B -X utf8 District/Tools/city_audit_life.py --trace "$records/$route/crowd.csv"
}
foreach ($route in 'Enclosure','Embassy','Chalke','Senate','GardenWalk','WellWalk','BreadTrade','ManganaWalk','ManganaDusk') {
    ./District/Tools/PackagedTest.ps1 -Folder $game -Label Mangana -Route $route -GroundOnly -CheckCrowd -Fps 30
}
```

All nine additional ground checks completed. The Bosporus route returned to the upper streets, and the separate palace walks covered the Senate, gate and courts. Aerial comparisons still show abrupt edges and bare ground beyond the detailed neighbourhood. The full-city study needs more distant scenery at those edges. No campaign progression or quest save was tested on this city branch.

A separate real-time run used the shoulder camera and a 60 fps cap at 1920 × 1080. It completed the same 100 stops with zero contact frames, airborne time or portrait gaps. On a Core i5-12400F and RTX 5080 the measured interval averaged 59.99 fps. The 95th percentile was 16.72 ms, the slowest measured frame 21.74 ms. The run was silent and offscreen. It measures the existing city walk on this machine. The proposed campaign area has no separate performance result.

```powershell
./District/Tools/PackagedTest.ps1 -Folder $game -Label ManganaTiming -Route GroveLoop -LiveTiming -Cap -Shoulder -Mute -Width 1920 -Height 1080 -CheckCrowd
```
