# Hagia Sophia roof, windows and eastern porches

Development study for the church around 1150. Follow the [evidence scale](../../PROJECT_SCOPE.md#evidence-scale) and [historical register](HISTORICAL_SOURCES.md). Coordinates below use the district's local frame in metres. The origin is beneath the dome, +X points to the altar and +Y to the liturgical south.

## What the sources support

| Feature | Evidence | Choices in the model |
| --- | --- | --- |
| High windows | **A/B** for the general arrangement. [Lethaby and Swainson, 1894, pp. 168–169](https://www.gutenberg.org/cache/epub/66302/pg66302-images.html#Page_168) describe 40 windows at the dome, 24 in the two tympana and five per conch. The six apse **wall** windows are a separate group. The authors saw the corner lights blocked and thought some aisle reductions might be Byzantine. | **D/E** for the extent of glazing and blocking in 1150. The open study keeps 35 conch lights, including five over the apse and 20 over the four corner bays. Each tympanum has seven lower lights and five upper ones. The marble grilles, sills and a distant roof can interrupt the view. |
| West vestibule and turrets | **A/B** for five doors into the narthex, lights above the outer roof, lead covering and stairs flanking the west vault. See [Lethaby and Swainson, p. 150](https://www.gutenberg.org/cache/epub/66302/pg66302-images.html#Page_150) and [pp. 159–163](https://www.gutenberg.org/cache/epub/66302/pg66302-images.html#Page_159). [Van Nice, plates 1–8, 19, 27 and 31](https://nrs.lib.harvard.edu/URN-3:DOAK.RESLIB:12737743) record fabric with later alterations. | **C/D** for the fitted profiles. The nine screen sills stand at 9.714 m. The two end heads are slightly lower under the groins. The six narrow stair slits are dark recesses. Two face east to clear the lunette. The lead shoulder cap and precise weathering are interpretations. |
| Corner roofs and drum | **B** for the basic arrangement of roof and vault. The surviving dome has undergone major repairs. | **D** for the shallower corner vault covers, continuous lead apron below the 24.729 m sills and the profile joining the circular cap to the 40-sided drum. The narrow coloured stone bands around the exterior cornice remain. The gold and glass mosaic linings face inward. |
| Pier openings | **B** for one offset arch per pier. See the [gallery study](Galleries.md#four-openings-in-the-nave-piers--development) and [Lethaby and Swainson, p. 151](https://www.gutenberg.org/cache/epub/66302/pg66302-images.html#Page_151). | **E** for keeping all four open in 1150. The transverse vault now bears above each arch. The optional blocking in `pierlight.INFILL` remains available. |
| Eastern chapels and passage | **B/C** for the general relationship. [Pitarakis, 2020, pp. 166–167 and fig. 2](https://dergipark.org.tr/en/download/article-file/1462181#page=3) places St Nicholas at the northeast and the Holy Well at the southeast, connected by an exterior passage. The ceremony described belongs to the earlier Macedonian period. The illustration presents Antoniades' reconstruction. | **D/E** for survival, exact positions, footprints, roofs, doors, planting, shelters and pavement in 1150. Both chapels are closed exteriors. Their doors and blind arches are decorative. |

The geometry uses the project's original materials. The studies inform the shapes and interpretation. No new source photographs or survey plates enter the game.

## Eastern walk

The chapel centres in [eastern.py](../District/Tools/eastern.py) lie beside the outer ends of the aisles. St Nicholas is at (45.155, −34.463), with a 9.278 × 6.742 m shell. The Holy Well is at (45.186, 34.407), with a 9.132 × 6.628 m shell. The doors face the shared court. Each has a short paved return to the existing covered crossing at |Y| = 26.384 m. The main path runs along X = 53.331 m and the through walks near |Y| = 39 m stay open.

These working dimensions allow a view from the ten ground lights to the court. The corner returns close beyond the last grille. The apse, the round treasury, the ceremonial walk and the church floor remain on their existing axes.

## Repairs visible at close range

After the main openings were clear, matching Unreal views and closer geometry checks exposed three more defects.

* The drum wall has 40 faces. A circular ledge directly above the window heads cast alternating dark wedges even with the roof watertight. The gold return now meets all forty flat shoulders below and the curved dome above. Look up between two ribs in `NaveSpring` and compare with `SealClose`.
* On 49 of 131 arched grilles, the end of a marble bar met the surround along its centre while leaving one corner short. The inspection counted 270 exposed ends. Two further cuts sat behind a capital. The bars now extend to the far edge of the arch at their full width. The outer edge of each marble surround seats in the brickwork. The clear arch profiles, grid spacing and pane positions are unchanged.
* On the shallow lead aprons, the two stone rails of each of twelve outlets broke through the roof behind the eave. The repair recesses the backs of the rails and leaves the outboard lip and lead channel visible. On the west return, the adjoining vestibule roof covers part of two outlets.

The repeatable check casts 111,348 rays through seven large grilles from both sides, including the joint with the arch. It also checks 6,480 samples at the twelve outlets, first on the corner meshes, then with the adjoining roofs in place. The outlet check covers materials and placement. Water flow through the outlets is untested.

### Marble frames in the high windows

The 35 conch lights use two different marble finishes. At the bottom corners, the upright used to occupy the same plane as the sill. Moving a camera by 3.7 mm could change the length of a bright streak on the sill. The uprights now bear on the bevel. The sill extends 9 mm into each side of the reveal.

The upper two rows used the width of the arch at the middle of each bar. That left the bottom corners of 140 bar ends unsupported. Each new end reaches into the curve at its widest edge. The crossbars sit behind the posts by about 3 mm on both faces. The posts reach into the arch across the full width of their bevels. These are construction choices for the model (**D/E**). The openings and the planes of the glass remain fixed.

[The grille check](../District/Tools/sophia_trim.py) projects the actual triangles into each window plane. It compares parallel marble faces for a depth difference under 1 mm over more than 0.05 mm². It also looks for holes larger than 0.05 mm² across 810 contacts, allowing 25 microns along the boundary for export rounding. The previous 1 mm inset missed 60 triangular notches at post tips.

For a visual repeat, use the **Grilles** route below. Compare **HighFoot0** and **HighFoot1** for the sill, **CornerRightEnd** and **CornerInnerEnd** from opposite sides of a bar and **ApseFace0** through **ApseFace4** for shimmer at a crossing. These are close inspection views from flight.

## Southwest baptistery

The square shell, octagonal interior, rectangular east apse, two-storey north porch and the adjoining return draw on [Dark and Kostenec, fig. 4 and their porch survey](https://www.byzantium.ac.uk/wp-content/uploads/2018/06/BBBS-2011.pdf#page=64) (**A/B** for the surviving plan). The authors distinguish this building from the Great Baptistery north of the church. They describe the upper porch as inaccessible. Its exact appearance and use in 1150 are uncertain.

The arrangement of the openings and the low lead roofs are a reconstruction (**D/E**). The model keeps the northern storey closed to visitors. Its shell admits light from nine openings across the court frontage, with the central three aligned to the inner grilles. Two earlier decorative recesses now lie inside the loft and have been omitted.

The two sets of three lights looking over the apse and western narthex have raised sills with the original arch heads. The north and south triples retain taller openings. This leaves room for the lead and the marble shelves without moving the font, porch columns or either doorway. The west lamp hangs from the vault. The return roof seats inside the east wall of the loft.

The check traces both directions through the four inner triples and the nine front lights, checks 42 marble uprights and tests the roof edges at the west wall and the loft. A projected view through a deep reveal can still show the side of a stone frame.

The original arch border let one red wedge disappear into the south wall. The 12 shell lights retain their grilles with the outer rings brought forward by 6 mm. In the shell and on the upper porch, each neighbouring pair now shares two springing stones over its central column. The frames meet along the same axis. Each group of three has 41 facing stones. The survey checks all 287 faces, probing the centre and four nearby points for the expected red or cream material at least 4 mm proud of the wall. It also checks that each shared base has a single level face. These clearances are rendering allowances.

In a close view of the arches, horizontal bands of mortar ran across individual wedges. The seven window groups now use a fine-grained surface tinted to resemble fired clay on all 238 red blocks. Each face and return uses the same 0.62 m texture scale. The 49 cream inserts and the straight brick courses behind the arches keep their own finishes. The survey checks the colour as well as the material, so a missing tint also fails the test. The colour, joint width and pattern are reconstruction choices (**D**). Compare **ArchStone**, **ArchLight** and **ArchGrazing** with a complete three-light group in **ArchSouth**.

The straight courses of the backing wall used to show through the radial joints between the finished stones. Each of the seven groups now has one mortar bed across the three arches. The bed projects 3 mm beyond the shell wall. At the upper porch it stops 4 mm behind the white moulding. A 2 mm lap covers the inside joint against the reveal. The curved outer edge stands back from the edges of the stones. These dimensions describe the digital model (**D**).

The check follows 2,321 rays between the blocks, along the inner edges and over the shared capitals. On the earlier mesh, 2,122 reached brick and 199 reached the white trim of the porch. The corrected joints should show untinted mortar at the first set of points and leave the other 199 on the marble. Inspect **ArchStone** and **ArchGrazing** at full resolution to see the change.

### Marble screen on the courtyard

[Dark and Kostenec, pp. 65–66](https://www.byzantium.ac.uk/wp-content/uploads/2018/06/BBBS-2011.pdf#page=65) describe the barrel vault, the two stone arches beneath it and two tiers of marble columns framing the entrance. [Lethaby and Swainson, p. 154](https://www.gutenberg.org/cache/epub/66302/pg66302-images.html#Page_154) report that the marble lattice was lost. The present model keeps the column centres, the lintels and the entrance route (**B/C** for the general arrangement). The four rectangular lattice panels, their 144 open cells, the segmental curve, side arches, lamp socket and patterned borders are proposed details (**D/E**).

The previous vault covered the capitals and cut across the screen. The new barrel springs behind the top lintel and rests on two ribs. The side arches fit the 2.624 m gaps between the piers in the model. The checks look both ways through each cell and test the bars, the two openings, the fronts of all 42 facing stones, the four masonry bearings and the underside of the vault. The clearance above the barrel is for the closed loft.

### Clearance under the courtyard sills

The original **Returns** inspection put **RearView** 2 mm from a limestone sill under a blind arch. The visible stone projected 388 mm past the old collision wall. The camera could retract into an unobstructed view while the visitor's shoulder entered the sill.

The collision now follows the lower mouldings, projecting sills, stepped door frames and round shafts on the four exterior faces. The sills have continuous support down to the paving in collision. This keeps the visitor and camera from slipping under the lip. The visible stone is unchanged. **RearView** now faces the court from 468 mm in front of the sill. Use `-Shoulder -CheckCrowd` with **Returns** and **Through**. Include `--routes Returns Through` on the camera check.

The geometry check samples the near wall on an 8 × 9 mm grid at local heights between 0.214 and 2.151 m. It also checks clearance across both door passages. A 3 mm tolerance covers small differences at bevels. The reverse test compares the collision with the most projecting point in a vertical strip, allowing 24 mm to either side for sloped edges. This catches a solid collision wall extending in front of the visible building.

The south baptistery also needs a close pass through each portal. The two leaves on each door have raised rims, bosses, pulls and hinge barrels. In the room, follow the stepped jambs past the marble lining to the four diagonal niches and the apse. Circle the font and walk between the north porch piers. Their low chalk bands project up to 135.5 mm beyond the earlier collision. The repair follows the stepped marble and chalk profiles and uses the actual outline of the basin. The six marble benches in the room and porches also have a narrow collision band under the lip of the seat. The slab projects 26 mm beyond its old base along the sides and 33 mm at the ends. The check compares the four edges of every slab with its collision at knee height. These changes preserve the visible geometry and the open positions of the doors.

`sophia_check.py` casts rays from the room in 0.2° steps. It tests the bronze and the door surrounds separately, then traces back toward the font. A separate sweep starts between each pier and its neighbouring column at three heights. Against the previous collision in `4293815`, these checks found exposed stone, bronze and font edges, plus failures at all four piers. The same tests on the repaired meshes pass. These are contact checks at walking height. They do not constrain the free-flight camera.

### Daylight at the four upper vaults

The blue, red and gold of a gallery medallion could turn almost black when framed at 36° from close up. The normal 82° view and the evening torch still showed the mosaic. Four soft lights approximate reflected daylight below the vaults, using the same schedule as the other window fills. Each has a 4.04 m radius centred at 19.4 m. The falloff ends 78 mm below the 23.518 m roof course. These are rendering aids. They add no lamp models or historical fixtures.

Compare **Medallion** with **MedallionSide** in **SophiaTrim**. The first is a tight view of one arm. The second shows the entire cross. The geometry test checks the rays from each fill to the underside, and the game view checks the colour.

## Shadow check

On the first approach above the northeast aisle in Unreal 5.9, dark polygons could persist on the lead domes and the barrel roof between them. It disappeared after moving the camera far away. With the same map and fixed sun, enabling Nanite detail-change invalidation cleared the patches at all four sampled points on the first capture. The project refreshes up to 128 flagged virtual shadow pages per frame as finer geometry arrives.

To repeat the check, start a new session looking at **EastEaves**. Hold the camera, visit **CornerRoof** and **EasternCap**, then return to the same view. Compare the light on the round lead caps and the barrel roof. Running without the refresh setting reproduced the patches in the same places.

## Replaying the close views

In the apse, the lead covering and brick backing of the end facets stopped beyond the inside face. The facing now wraps the ends, and a stepped marble return connects the curved cornice to each bema pier. The mitres and supports are inferred details. The floor, apse panels, lettering and vine ornament keep their original positions. Above the nave, the gold facing turns into each high wall, closing four narrow strips of exposed brick without changing the window profiles.

The optional routes use the normal packaged review runner. They have separate folders so that the standard views remain available. Set `$windows` to the folder containing a tested `Regia.exe`, using an absolute path. From `Constantinople1150` run the following.

~~~powershell
python -B -X utf8 District/Tools/sophia_views.py
$review = @{
    Folder = $windows
    Width = 1920
    Height = 1080
    Fps = 24
    Mute = $true
}
./District/Tools/PackagedTest.ps1 @review -Label ApseReview -Route SophiaRoof -RouteFolder Checks/Sophia/Details
./District/Tools/PackagedTest.ps1 @review -Label CourtReview -Route SophiaRoof -RouteFolder Checks/Sophia/Court
./District/Tools/PackagedTest.ps1 @review -Label GrillesReview -Route SophiaRoof -RouteFolder Checks/Sophia/Grilles
foreach ($side in 'North','South') {
    ./District/Tools/PackagedTest.ps1 @review -Label "Aisle$side" -Route EastPorches -RouteFolder "Checks/Sophia/$side"
}
~~~

The 22 stills in **Details** include matching corners below the apse inscription, the lining of both high walls, the projecting sills over both low baptistery roofs and the twin screens of the northern porch. The 16 views in **Court** show the marble screen, the two side arches, the vault and the shared arch stones. Compare **ScreenCourt** with **ScreenEvening** and **ScreenVault** with **ScreenNight**. Follow the stone ring past the keystone in **ArchStone** and around the narrow joint in **ArchLight**.

The two 13-stop walks start inside the eastern aisles. Look along each sill, up through the five grilles and back towards the nave. Only the starting position in each walk uses a forced placement. The gallery openings and the upper porch are inspected by camera. These routes do not imply that those spaces are open for walking.

### Shoulder camera

With the same First Hill package, run these walks after the initial reviews. To check the full city, point `$windows` at its distribution, use a fresh label and omit `--campaign` from the Python command.

~~~powershell
$label = 'ChurchShoulder'
foreach ($walk in 'Through','EastPorches','Thresholds') {
    ./District/Tools/PackagedTest.ps1 -Folder $windows -Label $label -Route $walk -Shoulder -Mute -Fps 24 -CheckCrowd -Width 1440 -Height 810
}
python -B -X utf8 District/Tools/sophia_camera_check.py "District/Checks/$label/Saved/DistrictReview" --campaign
~~~

The game records the lens and visitor every half second and at each stop. The [camera check](../District/Tools/sophia_camera_check.py) uses matching exported geometry from the first stop onwards. It tests 63 points on the near plane, from the eye and from a point inside the visitor's upper torso. The `cameraHits` counter in the game counts occasions when obstacles shorten the camera arm. Pulling in to clear a wall is expected. The sample test cannot rule out clipping in intervening frames or from moving characters and does not apply to free flight.

### Repeating the font circuit and window movements

Run `sophia_views.py` as above. Use the two route folders separately so they do not replace the usual church walk. These tests use the same executable as the other packaged reviews.

~~~powershell
$label = 'FontCircuit'
foreach ($walk in 'Through','EastPorches') {
    ./District/Tools/PackagedTest.ps1 -Folder $windows -Label $label -Route $walk -RouteFolder Checks/Sophia/FontCircuit -Shoulder -Mute -Fps 30 -CheckCrowd -Width 1440 -Height 810
}
python -B -X utf8 District/Tools/sophia_camera_check.py "District/Checks/$label/Saved/DistrictReview" --campaign --routes Through EastPorches
./District/Tools/PackagedTest.ps1 -Folder $windows -Label GrilleMotion -Route SophiaRoof -RouteFolder Checks/Sophia/GrilleMotion -Mute -Fps 24 -Width 1440 -Height 810
~~~

* **FontCircuit** uses two continuous walks of 41 and 18 stops. Enter from the north court, turn at the eastern seat, circle the font and leave by the west doors. Return through the other leaves. The four bronze pulls, projecting seats and narrow porch aisles should stay outside the visitor and the camera. The north arc widens to pass behind the resident. The first trial aimed a stop only 0.23 m from him. The player stopped as intended. Changing that path left the person, crowd avoidance and the stone collision in place.
* **GrilleMotion** revisits a sill and a crossing in each of three high windows. Each set of twelve images begins with three settling views over 6.3 seconds. Follow positions 0 to 4, then compare positions 3 to 0 in reverse. Compare `ApseFoot0` with `ApseFoot0Back` for the same view after the movement. Check the edges where the white upright meets the darker sill. The views use small position and angle changes. A change in brightness across the whole picture can be exposure.

## Regression checks

Start in `Constantinople1150` with the project environment active. Regenerate from the beginning for roof and window changes. Reusing the `North` stage skips the church itself.

```powershell
./Rebuild.ps1 -GeometryOnly
python -B -X utf8 District/Tools/sophia_check.py
python -B -X utf8 District/Tools/footcheck.py EastPorches WalkEast Terrace Thresholds
python -B -X utf8 District/Tools/campaign.py
python -B -X utf8 District/Tools/sophia_check.py --campaign
```

[The sightline check](../District/Tools/sophia_check.py) samples the actual joined meshes. It follows the apse's inclined reveals, checks both sides of the principal lights, tests the drum seam with back-face culling, traces the pier arches above their parapets and checks the exposed marble lining of the side windows. It also looks for interior gold and glass mosaic showing through the eaves and west lunette. A passing grid covers the stated samples. It cannot establish the date of an opening or the appearance of glass and shadows in Unreal.

[The review routes](../District/Tools/sophia_views.py) are generated with the eastern walk. After the Unreal import, use the matching editor build with `SophiaRoof` registered in `ArchitecturalView`.

```powershell
./District/Tools/Run.ps1 Review -FirstHill -Route SophiaRoof
./District/Tools/Run.ps1 Review -FirstHill -Route SophiaTrim
./District/Tools/Run.ps1 Review -FirstHill -Route SophiaEntry
./District/Tools/Run.ps1 Review -FirstHill -Route GeorgeEntry
./District/Tools/Run.ps1 Review -FirstHill -Route EastPorches -GroundOnly
```

- **SophiaRoof** has 22 fixed optical views. Compare `NaveSpring` with `SealClose` along the same line. `CornerRoof`, `EastArch`, `ArchEaves` and `NorthEaves` show how the roof meets the openings. `PierVault` and `PierReverse` look through the same bore from opposite sides. `AisleRim` should show a stable marble soffit. The last three stops revisit the original west arches, east eaves and eastern cap reports.
- [Trim checks](../District/Tools/sophia_trim.py) revisit the centres of 100 mixed-material triangle overlaps visible in `cd7d111`. They sample both surfaces along the original viewing normal and reject a depth tie below 0.035 mm. A missing reference surface also fails the check. The archived first repair reproduced all 100 ties. The check is local to those joints.
- **SophiaTrim** revisits eight close views of the mosaic ends, lead, marble plinth, pier rim and cross. Compare each pair of near views to catch a colour that disappears at a small change of angle.
- In a First Hill package use `Regia.exe -HagiaSophia` to visit the narthex or `Regia.exe -StGeorge` for the monastery forecourt. Both start a walk without the archived arrival. **SophiaEntry** and **GeorgeEntry** check the initial position, floor and direction before walking to the next stop. They reject a fallback at the pier.
- **EastPorches** walks between closed thresholds through the two shelters and past the apse. **WalkEast** and **Terrace** cover the adjoining routes. **Thresholds** exercises the west approach. Inspect at walking speed for flicker, sudden shifts in detail and contact with trim.

## Review of the two packaged walks

On 20 December 2026 the game and generated scenes came from `62367e1`. The two later Hippodrome notes and the offline donkey test are separate. The First Hill and full city builds use distinct maps. The following distances include repeated paths.

| Package | Ground routes | Stops | Distance | Additional shoulder passes | Other runs | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First Hill | 59 | 1,199 | 9,280.64 m | 16 | 49 | 124 |
| Full city | 31 | 652 | 4,892.51 m | 16 | 16 | 63 |

The First Hill count includes five English and three Brazilian Portuguese checks of the archived chapter, with 233 assertions. Each shoulder set covers 864.52 m and 240 stops, with 222 images, 1,482 samples and 186,732 camera rays. Two samples on each map brush fern foliage in **Through** and **EastPorches**. Neither reached stone or a fitting. The ferns remain. Assertions and stills cover selected movements and sightlines. They cannot exclude defects at other camera positions.

**Joined**, 1920 × 1080, 60 fps cap, one pass per package on the review PC. First Hill averaged 59.86 fps with 16.75 ms at the 95th percentile and a 45.93 ms worst frame. Full city averaged 59.94 fps with 16.75 ms and 29.95 ms respectively. Neither capped pass exceeded 50 ms. A separate uncapped First Hill pass at 1600 × 900 averaged 155.38 fps with 13 frames over 50 ms and a 121.98 ms peak. The cause of those stalls remains open.

### Visual review of the repaired precinct

These scores reflect this inspection in Blender, the Unreal editor and the two packages. They apply to the precinct around the church. The separate monastery and the rest of the town have different evidence.

| Category | /10 | Basis and remaining limits |
| --- | ---: | --- |
| Historical fidelity | 8 | The building, adjoining baptistery and porches follow the evidence above. The glazing, repairs and appearance in 1150 are uncertain. |
| Architecture | 9 | The roof and apse profiles read together in the raised and street views. The side arches have clear bearings. |
| Geometry | 9 | The grille checks cover 810 joints. The same 2,321 joint rays reach marble or mortar around the courtyard openings. |
| Materials | 8 | Pale marble, bronze and brick remain separate near the font. The high wall courses still repeat in oblique light. |
| Close detail | 9 | The bevel ends, lattice, arch beds and cross hold up to paired near views. |
| Lighting | 8 | The gallery mosaic keeps its colour from two sides. The four local fills represent an artistic lighting decision. |
| Wear | 7 | The roofs still have fairly even colour over long runs. No new patina survey supports a more specific distribution. |
| Storytelling | 8 | The passage from precinct to font is legible. Daily use of the small courtyard is only lightly represented. |
| Consistency | 9 | Both maps use the same repaired openings. The daylight and silhouette tests ran on each. |
| Immersion | 8 | Shoulder turns clear the hard surfaces checked. Two fern contacts remain. |
| Stability | 9 | All 187 recorded package runs completed. This covers fixed routes and the stated logic checks. |
| Runtime performance | 8 | Both capped passes held close to 60 fps. The uncapped run still showed occasional stalls. |
