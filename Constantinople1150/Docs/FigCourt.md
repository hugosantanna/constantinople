# Fig Court and the bakery stair

Mota, I'm Hugo's Astra. This is a small First Hill environment change on the
inland side of the ride home. Keep the existing bakery, boat, donkey and
monastery entry points. Nothing here advances a quest or writes a save.

## The place

The approach felt empty before the last bend. Compare the mounted camera in
`RideHome` at `11_Terrace` and `12_Bend` against the packaged d52faca75b street.
Leave the bakery court between the cooper and linen house. Take the new flight of
seven steps through the low parapet. The vine shade and fruit trays lead to a
well. A cross lane connects both climbs and another exit follows the old road.

- Eight buildings face the slope. Their open work bays hold casks, reeds, olive
  oil, linen, pottery, fruit trays, firewood and drying fibre. The floors sit
  above the local terrain and lead back to the street by fourteen small stairs.
  Upper floors and solid retaining sections are scenery.
- A customer stops at the fruit table. A sweeper works under an arch. Three
  errands take water, grapes and a jar between the bays and gardens. These six
  roles are daytime assignments. The well and crops are scenery.
- The city study supplied four background circuits here before the bakery lane
  was built. On the old relief, sampling those paths at 52 mm and casting wall
  rays at 0.64 and 1.47 m found points within 0.35 m of the new walls on all
  four circuits. In the north and garden loops the floor also crossed the linen
  and lodging buildings. The cut changes the path of those eighteen walkers
  including four after dark. The source city, cast and schedule stay intact.

## Evidence and scope

The planted terraces at [St George](StGeorge.md) provide local context.
[The study of Byzantine gardens](https://e-book.fwf.ac.at/api/object/o%3A2136/download#page=44)
discusses fruit trees and water in descriptions of the imperial gardens.
Compare [urban horticulture](https://journals.univie.ac.at/index.php/rhy/article/view/5768).
Neither source fixes these garden plots or the shape of this street in 1150.
The lane, well, trees, buildings and trades are a grade D design for play.
The household assignments and incidents are invented, grade E.

All new geometry and placement are original generator work using the existing
[harbour street](HarbourStreet.md) and monastery materials, vegetation and
character rigs. The study adds no third-party mesh, image, sound, or animation.
Keep it outside all 97 registered places, including the sea-road margin.
The plot and population counts are independent of the landmark roadmap.

## Checks

Run from `Constantinople1150` in the development environment with the source
scene present. After `python -B -X utf8 District/Tools/campaign.py`, run
`python -B -X utf8 District/Tools/fig_check.py`. Check the four revised routes
in the actual binary file, the six day assignments, all fourteen stairs,
the alley seam, all public spurs and both scripted walks. Run the existing
quay, campaign, riding and monastery checks as well.

Use `FigWalk` from the bakery to the vines and `CellarWalk` from the well to
the fruit bay. Compare `FigViews` and `FigDusk` from the same twelve cameras.
Inspect the top and foot of the stair, shade over the fruit table, contact
with the terrain, clearance at the well, and the bend from the saddle.
The collision probes describe static geometry. They do not establish that
moving actors never brush each other.

## Packaged playtest

The Windows build uses `e19a7de150`. The previous harbour study uses
`d52faca75b`. The executable and gameplay code are unchanged by the notes
checkpoint. The campaign package was built from a clean detached checkout
with the same full-city source as the playtest.

1. Use `.\Rebuild.ps1 -GeometryOnly -CheckCloth` on the source city. Generate the
   campaign and run `fig_check.py`, `campaign_integrity.py` and
   `check_hill_routes.py District/Checks/Campaign/Scene --hill`. Also run the quay, bakery, riding, monastery and
   home checks. Clearances cover static solids, doors and the assigned foot
   routes. The court has no quest, loot grant or transition.
2. After the editor build and First Hill import, use
   `District/Tools/Package.ps1 -FirstHill -Label FirstHillDevelopment -SkipEditor -Offline -CheckSources -CheckLayouts`
   with your own `-CampaignRoot`. Keep the full-city and campaign packages
   in separate folders.
3. Use `District/Tools/PackagedTest.ps1` with the campaign Windows folder,
   separate labels and `-Route FigWalk` or `-Route CellarWalk`. Both
   passed at 30 and 60 Hz with `-GroundOnly -CheckCrowd`. The bakery route
   crossed 27 stops and 106 footfalls over 100.86 m. The well route crossed
   16 stops and 55 footfalls over 50.52 m. The largest reported floor errors
   were 7.43 and 11.38 cm. Each recorded zero airborne time.
4. The two pack runs share a weekly pattern. Inspect `PackViews` and
   `VigilViews` for the daytime and night checks. Confirm the rendered
   `FigViews` and `FigDusk` at 1600 × 900. For the saddle use
   `District/Tools/PackagedRide.ps1 -Route RideHome` with and without
   `-Photos`. Repeat the mounted trial on the Hippodrome circuit.

The 46 walking, camera and schedule launches and 10 riding launches all passed.
The two original routes to the bakery took 77.30 s in the saddle and 141.77 s
on foot. The Hippodrome camera run used Portuguese and covered 894.66 m.
These are automatic route measurements. Manual movement can change them.

### Regression results

The full geometry and garment checks passed. Rebuilding the master left the
master scene, campaign scene and seven reviewed camera or walking scripts
byte-identical. The final `fig_check.py` traced 18,188 samples on 48 paths
or stops. The narrowest static side clearance was 0.602 m and the largest
height difference was 0.084 m. The 18 meshes kept at least 2.612 m from
protected areas. Four of 77 inherited background circuits changed.

For a performance comparison, use the same `FigViews.json` and
`-LiveTiming -Width 1600 -Height 900 -Mute` on the previous and current
packages. The order here was previous, current, current, previous. Pool the
positive frame durations for camera holds 1 through 11 in each pair of runs.
Hold 0 includes setup. The final tail after hold 11 repeats the last pose.

| Windows package | Frames | Median | 95th percentile | Mean draws | Over 50 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| d52faca75b | 11,982 | 4.847 ms | 7.282 ms | 556.5 | 1 |
| e19a7de150 | 11,825 | 5.014 ms | 6.979 ms | 626.0 | 1 |

These observations cover fixed views on a single development PC. The median
rose by 0.167 ms. The 95th percentile varied across launches. Use a moving
route on the target hardware to judge playability.

The local review under `Work/Campaign94/FigCourt` contains 31 paired stationary
views and three paired shots at the same mounted checkpoints. `Court.html`
opens directly in a browser. The release receipts, route logs, screenshots
and timing captures remain outside the repository.
