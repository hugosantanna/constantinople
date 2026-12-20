# First Hill · The climb from the harbour

The player walks or rides uphill from the postern to the family bakery. The two diagonal grades used to read as a causeway between low guard walls. The change is confined to First Hill. The source city, shore gate, riding path, monastery and imperial plots retain their coordinates.

## What to look for

- Turn uphill through the rope seller and a cooper fitting an iron hoop to a cask. Between the sailcloth and scales, take the short steps to the freight yard. Find the clerk with the ledger, weights and writing tablets. A worker carries oil between the stores.
- On the next incline, follow the carrier from the water trough up the steps to a dye court. Take the stair along the rear wall onto its drying gallery. Return to the street through the ground floor of the arched house. Cross back to the second court by the trough.
- At closing time the cloth blinds descend over the counters. The upper shutters turn in pairs. One watchman moves along the back of the cloth shops and another walks between the two climbs, carrying lights at night. Reversing the clock reopens the frontage. Check the surrounding route on foot and with the donkey.
- This is a neighbourhood study with 21 plots, eight furnished ground floors behind working doors, eight staffed counters, a cooper's work bay, three smaller houses with closed street fronts and a passage house. The upper storeys of the street houses are scenic. Only the drying gallery is accessible upstairs here. The block adds 25 local assignments. Eight have routes, with stops for visits and transfers. The underlying district, households and travelling population remain separate. No new quest state.

## Evidence and original work

**D** for an illustrative domestic block around 1150. **E** for these individual addresses, errands, occupants, palette and hours. The game needs a link between the pier and the bakery. Neither the path nor the placement of each household is an archaeological claim. The street and gate in the register are grade D design areas. All other registered buffers remain excluded, including the palace and sea walls. Check room plans and the actual fabric separately. These tests cannot establish the accuracy of a building.

The fragmentary evidence for housing in the capital is discussed by [Ken Dark, 2004](https://www.sciencedirect.com/science/article/pii/S0304418104000120). [Byzantine domestic architecture](https://exploringbyzantium.gr/EKBMM/Page?id=36&lang=en&level=1&name=ypomeleti&sub=530&template=accessible) provides broader analogies for shared walls, mixed masonry and timber, upper rooms and yards. The project supplies all the models, materials and people. The new walls, roofs, shops, fittings, collision and paths are generated in metres from editable project sources. No downloaded game art, photographs or scans.

Two production references informed the method. [Corentin Marquet's Mirage kit](https://mystylaise.artstation.com/projects/QXkNol) shows how a family of architectural parts supports traversal. [Michał Janiszewski on Novigrad](https://80.lv/articles/world-building-of-witcher-3) describes decisions about occupants and accessible rooms before detailed art. Here each plot has its own width, floor, opening, trade, neighbours and roof treatment. Build around the street and its pedestrian routes. Avoid repeating complete buildings.

## Using the same method on another street

For the weaver, the question was how to get a load of wool to the vats. A street-side workshop fits under the upper room, a passage under the next house provides a way in, and a stair supplies another route. The workshop has a 7.48 × 5.75 m plan. The two approaches have different levels, so the threshold and each floor use a local datum. The rear court sits at a third height. The carrier needs water from across the road. Those choices give a visitor a route to discover and a reason to return to the street.

1. Mark the protected roofs and plot limits first. Keep the public approach, sightlines and grade. Place each plot against the same kerb line as its neighbours. Check front and rear access on foot with temporary geometry before finishing it.
2. In [quay_plan.py](../District/Tools/quay_plan.py) choose the trade, width, depth, sill, number of storeys, opening and finish. [quay_houses.py](../District/Tools/quay_houses.py) builds shared wall edges, real openings, return walls, upper windows and roofs. The builder checks neighbouring heights before exposing a side window. Keep the shop, its working surfaces and the player's collision together. In [quay_trades.py](../District/Tools/quay_trades.py) the clerk needs scales and tablets, the cooper needs a cask and spare hoops, and a row of yarn belongs at the loom.
3. Put stops beside a doorway so workers can wait without trapping someone in it. [quay_life.py](../District/Tools/quay_life.py) gives both workers a round trip. The water path measures 26.9 m outbound and the wool path 13.2 m. The visitor's 40.1 m path in [quay_views.py](../District/Tools/quay_views.py) uses both entrances. These are 3D waypoint lengths. A played route varies with steering.
4. Walk it in both directions, then pass on the donkey. Check the view after dark, the opening in the morning, the frame times and the original landmarks. Save the camera list before changing the block. A wide aerial view can hide a shoulder or door blocking a narrow lane.

These routines use fixed paths, work poses and pauses. Their loads, waits and torch duty make their work legible. They do not update a simulated inventory or depend on quest progress.

## Reproduce

From the project root after the district source bake, run the following in the project Python environment.

```powershell
python -B -X utf8 District/Tools/campaign.py
python -B -X utf8 District/Tools/quay_check.py
python -B -X utf8 District/Tools/campaign_integrity.py
python -B -X utf8 District/Tools/hinged_doors_check.py --scene District/Checks/Campaign/Scene/world.json
python -B -X utf8 District/Tools/riding_check.py
```

Use the same eye, field of view, lighting and resolution in `ShoreStreet` and `ShoreDusk` on both versions. Inspect the nearer `ShopViews` and `ShopDusk` cameras. Walk `MarketWalk`, `YardWalk`, `LoftWalk`, `WinderWalk` and `CheckDoors` in the imported game. Recheck `RideHome`, `FastRide`, `WalkToBakery`, `RunToBakery` and `StableRide` with PackagedRide.ps1. Keep the day and night photographs outside version control.

Run `ShoreHours` for evening closure and morning reversal, including the actual height of each blind and position of its weighted bar. The clock exercise also checks seven mornings, dimmed late-night thresholds and house lights. Run `CheckDoors` using `PackagedTest.ps1 -GroundOnly`. It sends player input and checks the hinge sweeps and clearance at every entrance.

For an offscreen film, run `PackagedTest.ps1` with `-Route StreetFilm -Label StreetTake -CaptureMix -Width 1600 -Height 900 -Fps 30` in a fresh label. Pass the label’s `Saved/DistrictReview` folder and a new MP4 filename to `District/Tools/harbourfilm.py --street`. The film uses the game’s own cameras and recorded audio mix.

The baseline is the mounted approach at `40cceae`. At each of 629 samples from 57 to 189 m along that path, cast horizontally to both sides 3 m above the pavement. A sample is open when *neither* side hits collision within 12 m. The original has 84.0 m open. This measures gaps in the physical street. It says nothing about population, visibility through a window, traffic, frame rate or the historical population density.

## Verification · 20 December 2026

Windows First Hill package `d52faca75b73e0dc78099a56dbd0972ad3898516`. The shipping executable’s SHA-256 begins `209cccc8738c06a1`. The source and layout checks on editor and shipping passed. The cook reported a single warning about Unreal’s local filesystem cache. The full source and master scene check, the two interface catalogues, the development interface and the agent checks passed. No source city or full-map executable replacement.

* The approach measurement fell from 84.0 m to 35.1 m. The new rooftops stayed at least 0.76 m from the other registered buffers. The overlay test matched 33 existing components and found no plot encroachment. The reference and pre-cut street are both illustrative.
* The packaged checks covered 45 runs. Four camera routes gave 34 views. The 21 local checks included a day and dusk homecoming, the stable, the freight yard, the two cloth courts, monastery cells, meals, the church, the gallery, the descent and the Hippodrome. The entrance exercise operated 25 entrances with 27 leaves. `ShoreHours` passed at 24, 30 and 60 Hz. All 210 tracked shutter and screen parts returned to their original state, including eight canvas blinds and their rails.
* Nine nearby routes covered the pier loop, curfew, crypt approach, Hagia Sophia entrance, Chalke, a dusk walk on the racecourse, the market connection in both directions and the cistern. Ten saddle and foot runs included three rendered runs with the player camera, including the Portuguese track test. The final capture was `StreetFilm`, 897 frames with stereo sound.
* In the 30 Hz input tests the bakery was 249.0 m on foot in 141.8 s, 248.5 m running in 53.9 s and 240.8 m mounted in 77.3 s. The faster ride took 55.0 s. With skiff and mount included the normal arrival took 107.4 s. The mounted lap covered 894.7 m in 174.6 s. The input tests measure travel in simulated seconds. Use live timing for rendering performance.

On one RTX 5080, two offscreen 1600 × 900 runs per version of `ShoreStreet` in old, new, new, old order recorded median frame times of 5.22 and 5.38 ms respectively. Pooled p95 was 10.63 and 9.29 ms, excluding leg zero. Draw calls averaged 699 and 1,192. The runs varied considerably. Budget for the extra draws before extending the kit. This is a short, silent, stationary-camera test on one machine. It cannot establish a general performance gain.

This pass covers the two uphill blocks. The saddle camera still sees an open slope on the last turn beside Vines Lane. Check that approach separately. Continuous household schedules and a traversable roof network remain open design questions.
