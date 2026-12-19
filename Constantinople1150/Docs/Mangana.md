# Mangana landing

For the walk from the boat into the city, see the [Mangana grove and handoff to Mota](ManganaGrove.md). The waterfront walk below runs the other way.

Development work, 19 December 2026. The outing begins beside the north wall of Hagia Sophia. Take the garden gate, climb past the orchard, turn east at the lookout and follow the sloping road to the sea. Six inclined stretches lead past the drying yard and lower well to the vaulted sea gate. Steps and cart tracks give access to a small landing with three piers. The freighter is open to visitors.

The English and Portuguese maps mark the end of the route. Press **M**, then **B** for the pier, or select its row on the map. The numerical shortcuts remain in place. After map travel, turn toward the gate and walk about 10 m along the central jetty. The loose bucket and pale jug sit beside a coil of rope on the right, about 15 m from the pier end. Look at one, press **E**, turn to the water and left-click to throw. Use **E** again to set an item down. Walking checks use only an initial placement. The shortcut has a separate test.

## What is known

The grade refers to that part of each claim only. Dimensions in game metres describe the design. They are estimates unless the cited source says otherwise.

| Subject | Basis and limits |
| --- | --- |
| Setting | **B** for the relationship between the Acropolis, Hagia Sophia and the Bosporus on the [city plan around 1100](https://www.utphistorymatters.com/wp-content/uploads/2023/03/4.1-Constantinople-c.1100.pdf). The [Mangana precinct](https://www.thebyzantinelegacy.com/mangana) contained monumental and ecclesiastical foundations long before 1150. Preserve the mapped areas of the palace, St George and the possible Hodegon. See [the upper street notes](Headland.md) for street evidence. |
| Sea gate | **B** for a recorded gate site in the project map at [Q135429330](https://www.wikidata.org/wiki/Q135429330), also [Kültür Envanteri 218770](https://kulturenvanteri.com/yer/marmara-surlari-mangana-sarayi-limani-kapisi/). The survey control converts to about (424.9, −398.9). **C** for an arched postern with stone courses, brick repairs and spolia by analogy with the [Marmara walls](https://www.thebyzantinelegacy.com/sea-walls) and [survey of the walled city](https://www.fatih.bel.tr/webfiles/userfiles/files/icerikler/2a10e8d6d0a240d4be7571b1b6229e33.pdf#page=89). **D** for dimensions, state of repair, open leaves, towers and cross relief. The 2008 photograph on the inventory is excluded from the assets. |
| Landing | **C** for the function. [Bıçak, 2013, p. 56](https://www.politesi.polimi.it/retrieve/a81cb05a-8664-616b-e053-1605fe0a889a/2013_07_Bicak.pdf#page=56) discusses a possible landing serving St George and leaves its gate uncertain. **E** for placing it at this specific postern. **D** for all pier, ramp, warehouse, market, traffic and cargo details. The later arsenal shown on maps of the former Mangana is excluded. See [The Byzantine Harbours of Constantinople](https://books.ub.uni-heidelberg.de/propylaeum/catalog/view/911/1531/96873#page=4). |
| Cistern | **B** for the [mapped Kimyahane cistern](https://kulturenvanteri.com/yer/kimyahane-sarnici/), at about (88.8, −233.3). Two fictional houses were moved off this point to the first terrace. **D** for the open garden. **E** for the surface well. Its connection to the buried structure is unproven. |
| Larger freighter | **C** for the hull proportions after the early eleventh-century [Serçe Limanı wreck](https://nauticalarch.org/projects/serce-limani-shipwreck-excavation/). The published reconstruction is 15.66 by 5.2 m. The double lateen interpretation has a [single-mast alternative](https://doi.org/10.3390/jmse12060937). **D** for the lofting, raised ends, two furled sails, steering, paint, hatch, gangplank, accessible deck and cargo. |
| Small coaster | **C** for the proportions, lateen rig and two quarter rudders of [Özsait-Kocabaş’s reconstruction of Yenikapı 12](https://journals.openedition.org/archaeonautica/pdf/2469#page=2), a ninth-century find from the Theodosian Harbour. The model uses the proposed 9.24 by 2.64 m. **D** for fittings, hull stations and the three open boats. **E** for which craft and goods were present at Mangana on any particular day. |

## Who is out on the road

The torch development branch defines 307 residents, including 147 who follow paths. The earlier waterfront preview has 248 residents and 94 paths. The 43 residents with home and work schedules are a subset of the district population. Several choose a shorter way home at dusk. The counters for home and work count visits, so the same person can contribute more than once.

The torch branch assigns 91 people to the gardens, descent and shore. Of these, 62 move and 33 remain after dusk. Daylight-only extras leave by visibility changes. Children play in groups of three by the old well (**M** then **0**), in the upper gardens and on the dry court at the top of the landing steps. The baker is at **M** then **3**. Watch the cooper and sweepers on the warehouse side of the quay. Porters and water carriers keep hold of their loads through the cycle. The jobs, costumes and routines are artistic reconstructions **D**. Specific families and work sites are speculative **E**.

On foot **T** or a click of the left stick toggles a hand torch. It defaults on after dusk and off by day, with a new default when daylight changes. It stows while both hands are occupied. **T** still lands in flight. There are 33 torch routes across the district, including 15 new watches between the gardens and the quay. Use **L** to compare the same location by day and night.

These changes require a fresh bake, import and cook. Use `WatchLight` to inspect the grip, manual switch and dawn. Use `LampRange` to view the same gate at 8–54 m with the player torch off. Check `DockShift` in daylight and dusk for handovers, hammer contact, broom strokes, carried goods and moving lights. Review `QuayFilm` with audio before accepting the new art. The earlier preview predates these changes.

Run `python Tools/shorecheck.py` after the district survey to check their paths and schedules in `Checks/Neighbours.json`. The packaged walk also records how many residents reached home or work and how many were visible at once.

## Geometry and materials

- `District/Tools/shore_plan.py` defines the route and elevations. The project uses the church floor as zero. Sea level is −34.20 m, the postern is −30.97 m and the timber surface is about −32.92 m. The museum and inventory records supply locations. The existing aerial study supplies the surrounding height field. A local cut accommodates the ramp and the landing.
- `searoad.py`, `mangana.py`, `wharf.py`, `ships.py` and `shorework.py` generate the buildings and vessels. The traffic and evening lighting build from the same metric frames. The freighter has a fixed deck for boarding. The four smaller hulls use Chaos. The eight lines between those hulls and the posts pivot at the post and follow the eye on the gunwale. The other lines, spars and nets are authored geometry.
- `strait.py` and `water_material.py` build the sea mesh, spectral normals, foam and contact field. Six directed gravity waves drive displacement. Surface gradients, pressure under the hulls and floating objects share the same wave phase. A second surface simulation handles disturbances between the piers. The [Unreal Single Layer Water model](https://dev.epicgames.com/documentation/unreal-engine/single-layer-water-shading-model-in-unreal-engine) handles attenuation, reflections and light scattered in the water column. Water color, optical coefficients, wave heights and the foreshore are **D**. The model approximates local buoyancy and drag. It does not solve three-dimensional fluid flow or reconstruct a measured historical tide.
- `Source/Regia/QuayBasin.cpp` integrates a depth-weighted height and velocity field at 60 Hz over the 80 by 60 m berth. Wave exchange across a cell face stops at masonry and pile cells. A damping belt at open edges limits reflections from the grid boundary. Thrown objects make an asymmetric depression and rim. Air stays near the impact as waves spread. Spray follows ballistic paths and each returning droplet transfers momentum to the water. Boats sample local height and vertical speed as well as the offshore waves. A transient texture sends the local height, gradients and aeration to the water material. The 20 cm grid resolves the larger ripples. Wind texture supplies finer scales. All interaction strengths and depths are **D**.
- `tidewear.py` and `foreshore.py` generate the gravel bed, coastal rock forms, shell clusters, weed, tufts and a distribution texture for wet areas, salt, dark mildew and moss. Material instances isolate that treatment from Hagia Sophia. [Mossy Rock by Rob Tuytel](https://polyhaven.com/a/mossy_rock) and [Lichen Rock by Rico Cilliers](https://polyhaven.com/a/lichen_rock) are [CC0](https://polyhaven.com/license). [Marble Rock 02 by Amal Kumar](https://polyhaven.com/a/marble_rock_02) supplies the crack pattern on the dressed stone, also CC0. The original 2K color, normal, displacement and packed material maps and provenance files are in `District/Art/PublicDomain`. Models, rigging and generated masks are original. No reference photographs or third-party game assets were imported.

## Water and cargo

The boat shapes and displacement are interpretive **D**. [Jarosz et al. on variability of the Bosporus exchange flow](https://doi.org/10.1029/2010JC006861) support a generally southerly current at the surface by modern analogy **C**. Its local strength near this landing in 1150 is unknown. The four light craft each have one convex collision hull and six buoyancy samples. `District/Source/Regia/HarbourWater.cpp` evaluates wave position, orbital speed and vertical displacement in the same units as `water_material.py`. Pressure acts at the samples on either side of the keel. A horizontal spring at each quarter keeps the vessel at its berth. The engine applies [forces at these locations](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UPrimitiveComponent/AddForceAtLocation) to a Chaos rigid body. The implementation uses a local displaced-volume approximation independent of a Water Body actor. The freighter, its passenger surface and its ramp remain fixed. The visitor stays on land, the piers or that deck. The water surface is not a floor.

`District/Tools/dockstock.py` adds 104 placements from the same 29-object library as the market and houses. Individual fish on the trestles, jugs, baskets and buckets are interactive. Goods inside the tied racks and the trays in the tubs are decoration. Wood and wicker float. Eight local samples on buoyant wares distribute force and drag about the centre of mass. The bucket uses the 30 cm staves from the prop master for its displacement envelope and excludes the overhead handle. An open clay jug fills and sinks. Density, wetting, short impact wakes, audio, the strength of the current and the rolling response are design choices. The shared actor suspends distant bodies and restores stock after the visitor leaves.

`Tools/tide_model.py` exports the design constants to `Source/Regia/TideModel.inl`. Rerun it when changing the waves, hulls, moorings or sea reference. Rebuild the native module. Run `python Tools/tide_model.py --check` and `python Tools/dockcheck.py` after generation. The latter checks stock contacts, support and clearance against walking routes and camera positions. `QuayTrade` and `QuayShoulder` use the pickup and break test at the fruit stand. `SeaDrop` aims at a bucket and a jug on the centre pier and throws them into the sea. The test compares the bottom of the settled jug with a fresh trace to the seabed. Its report includes that gap and speed, wave and foam statistics, spray counts, boat displacement, roll or pitch, drift and the largest error at the mooring ends. `SeaFilm` repeats the test recording each frame at 30 fps. Use a new output label for each rendered run. `DockGoods` gives matched eye-height views of the cargo.

## Reproduction

From `District`, use the standard Python environment documented for this project. Run `python Tools/world.py`, `python Tools/guide.py`, `python Tools/frontcheck.py`, `python Tools/headcheck.py`, `python Tools/shorecheck.py`, `python Tools/laneaudit.py` and `python ../verify.py --scene`. The map and the two native include files come from the same projection. A full first bake uses no stage cache. After changing water geometry, reuse at most the East stage. After changing the pier, hulls or contact map, reuse at most Headland.

Run the editor build and import with `Tools/Run.ps1`. Test `ManganaWalk`, `ManganaDusk`, `Moorings`, `Boarding`, `Landmarks`, `Bookmarks`, `ShoreViews`, `ShoreDusk` and `ShoreShoulder`. Use `TideWatch` and `SeaFilm` at 30 fps with a renderer and `-CaptureMix` for the moving water. From District run `python Tools/harbourfilm.py Checks/LABEL/Saved/DistrictReview Checks/LABEL/Water.mp4` to assemble both in order. Use a new output path and add `--throws` for just the uninterrupted pickup test. The encoder checks the frame count, resolution, recorded mix and duration. It requires FFmpeg and ffprobe. The paired Blender masters are `SeaRoad`, `Postern`, `Pier` and `Mangana`. They reproduce the first wave phase and approximate wet surfaces. Check moving water, foam, boats, light, collision and the player camera in Unreal. The test matrix is a reproduction plan. The development record carries actual results.

## Packaged water checks

Use a fresh distribution folder and separate review labels in the PowerShell session where you run `Tools/PackagedTest.ps1`. Set `$windows` to the distribution's Windows folder. From `District`, collect both the simulation data and a real mix.

```powershell
foreach ($rate in 24,30,60) {
    ./Tools/PackagedTest.ps1 -Folder $windows -Label "Water$rate" -Route SeaDrop -GroundOnly -Fps $rate -CheckCrowd
}
./Tools/PackagedTest.ps1 -Folder $windows -Label WaterFilm -Route SeaFilm -Fps 30 -CaptureMix -CheckCrowd
./Tools/PackagedTest.ps1 -Folder $windows -Label WaterFilm -Route TideWatch -Fps 30 -CaptureMix -CheckCrowd
python Tools/basincheck.py --matrix Checks/Water24/Saved/DistrictReview/SeaDrop Checks/Water30/Saved/DistrictReview/SeaDrop Checks/Water60/Saved/DistrictReview/SeaDrop Checks/WaterFilm/Saved/DistrictReview/SeaFilm
python Tools/harbourfilm.py Checks/WaterFilm/Saved/DistrictReview Checks/WaterFilm/Water.mp4
```

The comparison checks the substeps against elapsed simulation time, motion of the floating pail, grounding, wave travel, all four hulls and their eight line ends. For the audio test, compare the two pitched transients with the recorded waveform. The spatial range for entry sounds is 15.47 m. The handling sounds keep their short range. The quiet impact of a jug settling on submerged gravel does not play a dry impact.

For close visual inspection, use `WetDetails` at normal eye height and compare the contact bands with `ShoreViews` and `ShoreDusk`. Add `-Shoulder` to a second run of `Boarding` or `Moorings` for the moving third-person camera. In `Bookmarks`, the court visit exercises the low exterior lamp state after a save and reload. A `-LiveTiming` run of `ManganaWalk` or `ManganaDusk` reports the upper street, descent, landing, climb and return separately.

## Location titles

During an ordinary walk the small map follows the visitor. A larger title takes 1.45 seconds of uninterrupted presence to appear. It fades away within three seconds. A name can appear once in a play session, with a gap of at least 32 seconds between titles. Generic street labels stay on the small map. The overlay stays quiet during flight, reading, close inspection, trade and photography. Crossing a threshold during that quiet period never queues a delayed title.

The discovery cue is original stereo synthesis. A soft bronze strike and a quieter fifth share a short decay. It is a navigation sound, with no claim to a historical instrument or rite. Run `python Tools/places.py` and `python Tools/market_sounds.py` after a bake if rebuilding just the two name sheets and sound. Import and cook before testing `AreaRun` with `-ShowUI -Fps 30 -CaptureMix`. The route cuts between known positions to exercise short passes, a premature arrival, an old destination after the cooldown and a fresh one. A full walking test can also show these labels using `ManganaWalk -ShowUI`.

```powershell
./Tools/PackagedTest.ps1 -Folder $windows -Label AreaEN -Route AreaRun -ShowUI -Fps 30 -CaptureMix -CheckCrowd
./Tools/PackagedTest.ps1 -Folder $windows -Label AreaPT -Route AreaRun -ShowUI -Fps 30 -CaptureMix -CheckCrowd -Portuguese
python Tools/arrivalcheck.py Checks/AreaEN/Saved/DistrictReview/AreaRun Checks/AreaPT/Saved/DistrictReview/AreaRun
```

Inspect `Landing.png` and `Gardens.png` in both languages. The check compares each recorded chime with the original sound and looks for unexpected repeats in the rest of the recording.
