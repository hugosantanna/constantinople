# Repairing the Mangana sea wall

Leave the postern toward the water, turn right on the upper apron and walk about 20 metres. The foot of the timber stair is at district **(433.904, −380.340, −30.982)**. From the pier reached via **M → B**, face the gate and go left once you are back on the upper paving. See [Mangana landing](Mangana.md) for directions and the historical setting.

Seventeen wooden treads lead to the first staging. Look across to the mason checking the plumb line on the tower, then turn along the curtain wall to the newly bedded brick and stone. The crew ladder and higher return around the tower are for the workers. The two blue-striped cloths mark the railings. Below, a cutter dresses stone beside the mortar trough. At dusk two hanging dishes light the hoist and stair.

## Evidence and interpretation

| Grade | What the evidence supports |
| --- | --- |
| B | The [recorded Mangana gate site](https://kulturenvanteri.com/yer/marmara-surlari-mangana-sarayi-limani-kapisi/) supplies the survey anchor. The [history and inscriptions of the Marmara walls](https://www.thebyzantinelegacy.com/sea-walls) attest repeated repairs. Tower 93 near Narlı Kapı is a separate location with an inscription from Manuel I’s reign, later than the game date. |
| C | In [Barbara Crostini’s discussion of builders, figure 15](https://differentvisions.org/gypsum-and-mortar/), the twelfth-century Palermo mosaic depicts a raised mixing trough and a basket of lime being hauled by rope. The [Monreale scaffold discussed in figure 46](https://www.les-amis-de-leoncel.com/wp-content/uploads/2016/10/alpara-1751.pdf#page=96) suggests timber uprights and horizontal supports. Both are biblical images used for comparison. |
| D | The tower and curtain are the existing in-game reconstruction. The timberwork, deck dimensions, pulley, two-part sling, mortar patches, tools, textile colours and lamps are design choices. A narrow facing sits over the old masonry. All geometry in this addition was constructed procedurally. |
| E | This particular work shift at Mangana in 1150 is fictional. The scene shows routine upkeep. There is no claim that a siege or a documented building campaign occurred here that year. |

## Integration

Call [`mangana_repairs.build()`](../District/Tools/mangana_repairs.py) after the shore is built. The three fixed meshes use the existing gate frame with local +V facing the water. `ManganaStaging` and `ManganaMasonry` supply the art. `ManganaStagingCollision` supplies the treads’ continuous slope, both decks, rails, posts, bracing, workstations and a four-sided guard around the load. The quay, landmark meshes, navigation data and shipping paths retain their original definitions.

The module exports `WORKERS`, `GROUND` and `WITNESSES`. Each tuple contains label, activity, world X, Y, heel Z in district metres and yaw in degrees. Yaw 0 faces +X, yaw 90 faces +Y. Apply the rig’s 4 mm sole correction once. The animation system owns characters and motion.

| Role | Activity | X | Y | Z | Yaw |
| --- | --- | ---: | ---: | ---: | ---: |
| Setting the tower course | strike | 436.911 | −368.657 | −25.510 | 167.2 |
| Pointing the curtain | strike | 431.968 | −377.849 | −28.250 | 167.2 |
| Taking up slack | lift | 435.945 | −371.944 | −25.510 | −12.8 |
| Testing a joint | check | 434.246 | −370.174 | −28.250 | 77.2 |
| Dressing a bedstone | strike | 437.407 | −374.484 | −30.991 | 167.2 |
| Rigging watch | check | 438.458 | −371.312 | −30.991 | −136.8 |
| Waiting for the sling | observe | 438.004 | −376.640 | −31.002 | 137.2 |
| Watching the cutters | observe | 435.902 | −381.741 | −30.991 | 111.2 |

All three strikes land **0.50 m forward, 0 lateral, 0.80 m above the heel**. Use the full-precision constants for placement. The lift worker faces the line returning from the sheave. The observer coordinates are standing marks. The character controller determines how those visitors approach and leave.

### Hoist

`HOIST` describes two movable, non-colliding actors. Use the same lift displacement `h` in metres, clamped to 0–5.36, for both transforms.

- **ManganaSling** begins at `SUSPENDED`, approximately (437.371, −372.268, −30.669). Set its world Z to the initial Z plus `100*h` centimetres. Retain its rotation and scale.
- **ManganaCable** has its origin at (437.371, −372.268, −23.198). Keep its position and rotation fixed and set its local Z scale to `6.351 - h`. The source mesh extends down by one metre. The termination remains 1.12 m above the sling origin.

The sheave, return rope and loose coil are fixed geometry. The game controls the basket and its load-side rope. Keep both actors synchronized when resetting or streaming the site.

## Inspection and verification

- **RepairWalk** and **RepairDusk** use 19 stops with a single initial placement. Walk from the gate, past the stone cutter, up to the first deck and back down to the gate.
- **RepairDetail** uses nine independent views including the upper crew deck, pulley, masonry, plumb bob and matched day and evening views from the public quay.

From `District/Tools`, run `python -B mangana_repairs.py` with the project Python environment and the current scene, MapAll and Neighbours survey available. It traces the fresh meshes in memory, excluding any saved copies. Run `python -B shorecheck.py` for the existing landing, water, personnel and cargo tests.

CPU checks on 19 December 2026 used the current city survey plus the unsaved repair meshes.

- 1,687 samples across the walk, detail stops and crew. Minimum route clearance was 0.421 m against collision and 0.437 m against visible geometry. Minimum overhead space was 2.337 m. All three strike rays reached their blocks within 1 mm.
- A separate local run of the ground survey at 0.096 m grid spacing reached all 1,201 paving samples, with zero exposed edge cells. The first deck was tested separately by tracing the stair slope and walking line.
- The nearest of 307 existing resident tracks was 7.657 m from the ground work area. The nearest of 295 cargo bounds was 9.209 m away. Across 239 route legs near the relevant elevations, the nearest approach was 5.308 m.
- At full travel the basket retained 0.837 m overhead clearance. Sampled horizontal clearance exceeded 0.21 m around its widest radius. The serialized meshes contained 45,765 visual triangles and 892 collision triangles.
- The existing shore checks passed on the baseline city, including boarding, moorings and 104 waterfront wares. An integrated engine walk is still required to verify controller behaviour, dusk lighting and synchronization with the animated crew.
