# Blachernai · Raising the last course

At the bend between the first three towers, a mason dresses a block while a second worker checks a new bed of brick. Two falls run through the hands of a hauler. Below him, the person on the loading stage can see the pallet go up. The worn path leads back to a little postern. From the city side, the same stretch of wall is a sheltered arcade with a long climbing stair.

**The 1150 shift is an invention.** The historical basis is work on the land defences in Manuel I’s reign. The scene shows neither a breach nor a known assault in 1150. The exact sequence, the people directing this stretch of work, the tools and the crew are conjectural.

## What can be defended

| Question | Evidence and decision |
| --- | --- |
| Why show recent work here? | Paul Stephenson connects repairs in the northern land defences to preparations for the arrival of the Second Crusade in 1147. His account of the masonry informs the mixed ashlar, reused stone and triple courses of flat red brick. He also identifies the adjacent surviving Tekfur complex as later. [Byzantium’s Balkan Frontier, pp. 219–221, especially p. 221](https://www.cristoraul.org/BYZANTIUM/Byzantine-Balkan-Frontier.pdf#page=236) |
| Who built this line? | Neslihan Asutay-Effenberger relates Choniates’ account of works protecting the Blachernai palace to Manuel’s curved line. She places its likely construction around 1147 and notes the lack of a dedicatory inscription to him. The older line and the connection to the palace remain difficult to reconstruct. [The Blachernai Palace and Its Defence, p. 268](https://www.academia.edu/37636522/The_Blachernai_Palace_and_its_Defence) and [Istanbul City Walls, The Walls of Manuel Komnenos](https://istanbulcitywalls.ku.edu.tr/en/essay/53/blachernai-walls) |
| Can we copy today’s towers back into 1150? | **No.** Asutay-Effenberger proposes reconstruction of the first nine towers after the **1162 earthquake**. Koç University’s inventory assigns the surviving examples here to approximately 1162. Their shapes are analogies for the earlier phase. No earthquake rubble, later repairs, modern blocking, late palace or imaginary foundation inscription appears. [Istanbul City Walls, southern section and note 5](https://istanbulcitywalls.ku.edu.tr/en/essay/53/blachernai-walls) |
| What survives? | The inventory gives U-shaped [BT 01](https://istanbulcitywalls.ku.edu.tr/en/tower/48/bt-01), polygonal [BT 02](https://istanbulcitywalls.ku.edu.tr/en/tower/47/bt-02) and U-shaped [BT 03](https://istanbulcitywalls.ku.edu.tr/en/tower/46/bt-03). BT 01 has three surviving loops. BT 03 includes reused columns. The individual records for [BW 01](https://istanbulcitywalls.ku.edu.tr/en/wall/80/bw01) and [BW 02](https://istanbulcitywalls.ku.edu.tr/en/wall/79/bw02) describe irregular stone and brickwork. |
| Which architectural details belong to this sector? | The southern line has tall city-side niches about 2.30 m wide, blind lower chambers, narrow upper loopholes and platforms with merlons. A 2.40 m postern survives in BW 02. The inventory photographs informed the bend, shaft ends, brick bands, slit spacing and the moulding over the gate. [Asutay-Effenberger, figures 3, 5, 6 and 10](https://istanbulcitywalls.ku.edu.tr/en/essay/53/blachernai-walls) |
| Why no moat? | Van Millingen describes this forward line on a slope without a moat, arches closed on the outer side, alternating tower forms and the drip above the second postern. He also describes earlier defences further inside. His older estimate for total summit thickness is 15 ft. The modern study gives about 3 m for the curtain. The model uses a 3 m body and extends the walk over the arcade to about 4.4 m overall. That reconciliation is a design choice. [Byzantine Constantinople, chapter IX, pp. 122–125](https://www.gutenberg.org/files/61475/old/61475-h/61475-h.htm#chap09) |

**Location C. Interpretation D.** The archaeological analogies inform the scene. The visible elevations, courses, number and spacing of merlons, stair, closed timber leaves, hoist, awning, footpath and entire episode have grade D. The curtains span 21.2 m each between the towers. The model represents the exteriors. The tower chambers are closed, the loopholes are recessed and the hatches imply access. The decreasing masonry lifts at the ends mark where this scenic stretch stops. They do not establish historic gaps in the line.

## Siting

[The city study](../City/Source/geography.py) supplies the projection and [CC0 place data](../City/Research/sites-wikidata.json). The axes follow the church frame used by [the landmark registry](../District/Tools/landmark_sites.py). All placed footprints are within `blachernae-wall`. The 35 m corridor overlaps `land-wall` at their shared T99 junction. Only the first tower and the short southern return enter that shared planning margin. No new reservation was cut or moved.

The project anchors and the Koç inventory pins indicate different points on the same structures. The three model centres use a common straight setting-out line rounded between the references. Both reference positions fall inside each corresponding tower. Elevations are from the shared rendered surface, with a descending walk from 19.10 m on BW 01 to 17.00 m on BW 02. These are project heights relative to the church floor.

| Tower | Project identifier | Approximate centre X, Y in church metres | Parapet platform Z |
| --- | --- | --- | --- |
| BT 01 | [Q135035209](https://www.wikidata.org/wiki/Q135035209) | −4440, −562 | 24.05 |
| BT 02 | [Q135035211](https://www.wikidata.org/wiki/Q135035211) | −4474, −562 | 23.85 |
| BT 03 | [Q135035213](https://www.wikidata.org/wiki/Q135035213) | −4508, −562 | 21.85 |

The [wall](../District/Tools/blachernai_wall.py) and [yard](../District/Tools/blachernai_yard.py) are original procedural meshes. They use the registered district materials. The reference photographs and documents are research sources only. No photographic pixels, models or drawings from those publications are bundled.

## Integration and inspection

Call [`blachernai_works.build()`](../District/Tools/blachernai_works.py) after landmarks and before ordinary quarters. The vignette emits 13 static art meshes and two independently placed movable meshes. It adds no gameplay collision or navigation. The `WallFlight` route has ten inspection stops, including four views of the work positions. The site requires flight for inspection. The shared cast and runtime supply the workers and drive the lift.

| Activity | X, Y, Z at the heels in church metres | Heading | Mark |
| --- | --- | --- | --- |
| Strike | −4459.87, −563.225, 19.08 | −90° | Stone surface 0.50 m forward and 0.80 m up |
| Check | −4456.69, −564.47, 19.08 | −90° | The last bed of brick |
| Lift | −4464.55, −563.00, 19.08 | 90° | Two ropes 0.42 m forward and 0.11 m either side |
| Observe | −4462.12, −558.33, 11.62 | −154° | Loading stage facing the load |

`WORKERS` supplies the coordinates without a sole adjustment. `HOIST` follows the Mangana convention. The movable `BlachernaiSling` begins at (−4464.55, −558.745, 11.960) with its yoke 1.681 m higher. `BlachernaiCable` pivots at Z 22.688. Its two falls occupy local Z from −1 to 0. For rise h from 0 to 7.31 m, the sling moves up by h and the cable’s Z scale is 9.047 − h. The fixed sheaves, free ends and deck tackle remain on the staging.

## CPU preflight

Run `python -B -X utf8 blachernai_check.py` in `District/Tools` after the district material and planning ledgers exist. [The check](../District/Tools/blachernai_check.py) intercepts the writer, decodes the generated meshes and uses an isolated temporary directory for the already compiled join checker. The following results are from the 19 December 2026 workspace.

- Fifteen placements, 163,176 triangles, ten stops and no qualifying coplanar overlaps in the isolated assembly.
- Minimum footprint clearance of 17.627 m inside the reservation. The land-wall centreline is 19.883 m away and the next tower anchor is 13.255 m away. The city study’s water bridge is over 2 km away.
- Nearest housing envelope 58.154 m, street footprint 141.065 m and reserved forum square over 2 km away.
- Fifty-four sampled bearing points extend below actual terrain. Each crew member’s six heel probes hit the deck within 1 mm. Minimum sampled radial body clearance is 0.301 m. Strike surface, hand ropes and upper-body sightlines pass.
- At rest the sling clears the platform by 0.320 m. The tested swept volume covers the entire 7.31 m lift. The closest upward vertex ray from the resting sling meets static scenery after 10.267 m.

These tests use generated geometry and the current planning ledgers. They cannot confirm packaged rendering, character animation or runtime motion. Verify those in the integrated city build.
