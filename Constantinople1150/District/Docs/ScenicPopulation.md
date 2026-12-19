# Scenic population

The quarter streets and four outer markets are scenic. Every walker has a
fixed route, costume, build, speed, day or night schedule and animation
phase. The simulation clock determines where someone reappears after the
camera leaves. Freezing the city holds the animation and position while
the camera moves.

These figures have no collisions, dialogue, tasks or gameplay navigation.
The regular roster and its schedules are separate. When opening a quarter
to playable movement, trim its scenic roads, build its own collision and
tasks, then check the courses again before enabling access.

## Generation and installation

1. Build the quarter geometry and its `Checks/Quarters.json` survey. When
   the four forum meshes are present, build `Checks/ForumSquares.json` in
   the same pass. Rebuild the matching geometry before reusing a milestone
   if the survey has changed.
2. In `Tools/world.py`, call `scenic_population.build(cast,mesh_records)`
   after the ordinary cast and pass the result in `scenicPopulation` when
   publishing. The generator writes `Art/Scene/Scenic.regiapath` and
   `Checks/ScenicPopulation.json`. It leaves `Visits.regiapath` and the
   regular population count untouched.
3. Run `python Tools/scenic_check.py` from the District folder. This verifies
   the published hash and input surveys, decodes the course bytes, checks
   the swept paths against lots, yard furniture, steps, forum bands, gameplay
   paths and the reachability mask, samples moving separations, and casts
   rays at saved paving and overhead geometry at most 20 cm apart.
4. Rebuild the editor module before importing the level. `Tools/install.py`
   checks the digest and asks `APassers::CastScenic` to validate and store
   the compact stream on the level's existing Inhabitants actor. Runtime
   needs no loose files. Older levels without a stream remain valid.

The street centres are clipped to their gravel footprints with clearance
for shoulders and turns. Paving is 27 mm above the rendered terrain. The
rig reference point shares the existing 4 mm inset. Routes exclude stairs
and steep slopes. Each marked forum circuit has opposing paths. Visitors
at the marked stalls face their counters, with daytime idle or conversation
animation. Garments, group sizes, speeds and night proportions are staging
choices. The counts do not estimate a historical population.

## Runtime and review

`ScenicCrowd.inl` is included once by `Passers.cpp`. Selection happens
after the gameplay roster. It culls route bounds before evaluating the
nearby residents. It uses a padded camera frustum, distance, the lens,
the size of the regular crowd and retention of people already in view.
At most 64 bodies can be submitted in flight or 36 at street level. At
most four components can be created or rebound per frame. Reusing the
same costume avoids a mesh change. The pool uses existing resident
skeletal assets and clips with distance-based detail, animation rate,
movement updates and near shadows.

Use `QuarterFlight` and the forum inspection cameras by day and night.
Compare the same camera with `-NoScenicCrowd` to isolate this layer. With
`-CheckCrowd`, the motion report includes recent-render counts and time
inside `TickScenic` on the game thread. That time excludes renderer and GPU
work. `scenicPeak`, `scenicNightPeak` and the four named forum peaks
count bodies submitted to the renderer. Occlusion may reduce what the
camera actually sees. `scenicTravelM` sums movement while submitted and
excludes repositioning on entry. `scenicEntries`, `scenicRebinds`,
`scenicQueries` and `scenicPoses` track streaming work. The normal crowd
trace and gameplay interaction metrics still describe the original roster.

## Lykos

Registering all four Lykos costumes enables the district replacement.
Loading a scene without any of them keeps the original street stream. A
partial registration fails the bake. The extended stream stores the crypt
origin and maximum spread distance in centimetres. Its day and night
counts describe separate schedules, with the total stored identities
listed in the checks report.

The daytime routes end at surveyed house thresholds. Homecoming begins
56 seconds before the regular 720-second day ends. The shells have no
playable interiors, so each resident leaves the visible population at the
door. Both folded and closed door leaves are included in the clearance
checks. The regular returns finish before the leaves swing at second 716.
A jump directly to night removes all of them immediately. Only the
night cast uses the district’s through roads after that point. Roads
crossing the boundary have separate circuits on each side. The harbour,
protected sites, commercial squares and playable crypt compound are
excluded from the wave.

The district mode supplies `LykosSpread` from 0 to 1 after the first
group leaves the source. Exposure is delayed by distance and a small
individual offset. Only the five dedicated creature finishes use custom
primitive float 0 as a screen-door dissolve. The default value of zero
leaves the source actors solid. The same clock reverses the wave at dawn.

`LykosStreets` compares eight paired views at 1.65 seconds per stop.
The aerial inspection settles the wave immediately. Use an ordinary sky
transition to inspect the spread itself. Check `lykosWrongHour=0` and
positive `lykosDayPeak` and `lykosDeadPeak`. The arrival counter only
includes returns witnessed by a camera during a continuous dusk.
