# The Basilica Cistern on First Hill

The Basilica Cistern is an optional underground visit near the Milion. First Hill keeps the street above it safe. The reservoir, the fictional drainage galleries and the Mangana burial vault are separate places. There is no sewage connection, undead encounter or new campaign dialogue in the cistern.

## Walk

From the First Hill street map, use **C**, the teal C pin, the Basilica Cistern button or the left shoulder button. This puts the player outside the entrance. On foot, cross the Milion court from the Mese bakery, pass through the arch and turn left for the two ring pulls. Press **E** or gamepad **A** at the door. During loading, Backspace or gamepad B cancels. Press **V** to change view or **T** for the torch.

One winch on each side lowers one half of the span. A lit diamond corresponds to a turned winch. Examine the two stones at the far end. Walk back or press **R** or gamepad **View** to return to the head of the stair, then **E** or gamepad **A** to leave. The outside torch preference is restored. Falling into the pool recovers the last stable footing. The wheels remember their position for this play session. Neither a saved street view nor the chapter save is written by the puzzle.

## Evidence

* **B for the site and arrangement.** The [official museum](https://yerebatansarnici.gov.tr/en/about-us/) attributes the cistern to Justinian I, reports an approximate 140 × 65 m extent, twelve rows of twenty-eight marble columns about nine metres high and a spacing of roughly 4.8 m. It describes water supplied to the Great Palace, brickwork and waterproof mortar.
* **B for architectural features, C for distribution.** [The Byzantine Legacy](https://www.thebyzantinelegacy.com/basilica-cistern) locates the reservoir beneath the Stoa Basilica west of Hagia Sophia, northwest of the Milion. The square brick vault courses, bevelled corners, 98 Corinthian capitals, simpler imposts and a shaft with eye-shaped ornaments guide the model. Capital and stone variants are placed by a repeatable rule. The two Gorgon bases show one head sideways and one inverted. Their origins and the reason for their placement remain uncertain.
* **C for the alignment.** The generator checks the centre against the project's Q216511 register point at (−150.21, 89.95) metres. The −15 degree axis and the entrance position are approximate. With uniform 4.8 m bays the clear model measures 139.2 × 62.4 m. The extra edge bays bring the number of vaults to 377. The full-city register still describes the surface reservation. Only First Hill has the detailed streamed reconstruction.
* **D for access.** A low water level, plank routes, two winches and bridge leaves, light sources, internal stairs and the street portal are original design choices for play. The water level and working arrangements in 1150 are unknown. The modern museum walkway and display lighting are excluded. The optional puzzle and readable stone supply no campaign outcome. Mota retains the script.

The geometry, reliefs and controls are original to the project. Existing Regia materials and sounds retain their source credits. No web photographs or museum assets are imported.

## Development evidence

The editor build passed 118 linked object checks. The First Hill test bake produced a distinct 24-model interior with 1,135 placements. The two route traces sampled 8,832 points with at least 80 cm centreline clearance. A clean rebuild of the inherited city at `36705b2` passed geometry and source verification. After the import, `CisternReturn` verified two entries, two unloaded instances and one water recovery. `CisternWalk` covered 324.04 m and `CisternDusk` covered 324.03 m in reverse winch order. Each passed 31 stops, with 0.65 cm maximum floor error. These checks ran headlessly in Unreal. Check the packaged edition independently.

## Developer checks

* Run `python -B District/Tools/basilica_site.py --headers` after an anchor change. Build the editor, then run `District/Tools/Run.ps1 Import -FirstHill`. Both maps and the route anchors must agree. The primary city scene and map should retain their hashes.
* Run `python -B District/Tools/basilica_check.py` and `python -B District/Tools/campaign_integrity.py`. Check columns, moving parts, isolated lights, physical floors, visual clearance and the absence of rooms from the permanent city mesh set.
* Use `District/Tools/Run.ps1 Review -FirstHill -GroundOnly -CheckCrowd -Route CisternReturn`. This forces a fall and two round trips. `CisternWalk` and `CisternDusk` follow the full route in opposite winch order. Test the approach separately with `BasilicaApproach`. For sightlines run `CisternViews` without `-GroundOnly` and use `-ShowUI` for controls. `-Basilica` on the First Hill game command line starts at the street entrance.
* The street owns the player, gear, clock and quest state. `FHillInterior` requests `/Game/OldCity/FH_Basilica` only when entering. After a safe return it hides and removes that streaming instance. The Windows cook includes the sublevel explicitly. Unloading the level releases the instance. Memory used by shared materials and Unreal caches may remain allocated.
