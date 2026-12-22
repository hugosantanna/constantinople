# Spring lane · transfer notes · issue 2

These drawings set the approved placement and access. Keep the issue 1 build recoverable. The controlling schedule is [Dimensions.json](Dimensions.json), with geometry in local metres.

## Coordinate frame

The protected clearing is exactly 32 × 29. Local X points right, Y runs uphill, Z points up. The centre lands at bank (217, −703). For any local point use bank (201 + X, −688.5 − Y) and model sea height 57.47 + Z. Hold terrain boundary samples, the woods, approach, fork, trough, plane trunk, villa and byre fixed. The foot lane meets the upper boundary at (8.832459, 29). The field lane meets it at (15, 29).

## House transforms

Rotate counterclockwise for positive angles viewed from above. Start with each issue 1 wall rectangle and its floor level. Rotate about that floor centre, then move the centre by the listed delta. Apply no scale.

| House | Old pivot XYZ | New pivot XYZ | Delta XYZ | Yaw |
| --- | --- | --- | --- | --- |
| C1 | 2.55, 11.25, 0.19 | 3.86, 10.17, 0.21 | +1.31, −1.08, +0.02 | −16° |
| C2 | 2.80, 19.50, 0.04 | 4.33, 18.28, 0.10 | +1.53, −1.22, +0.06 | −57° |
| C3 | 4.25, 26.35, −0.02 | 4.73, 25.45, 0.02 | +0.48, −0.90, +0.04 | +14° |

`new_point = new_pivot + Rz(yaw) × (old_point − old_pivot)`

- Each cottage record preserves `source_xyxy` and `source_base_Z` for the original builder. Reuse the old opening centres from `source_XY` and the source face. The schedule keeps all 32 openings in their original order. The current `XY` values already include the turn.
- Transform the complete assembly once. Include wall shells, roofs, loft vents, shades, hinges, shutter pivots, furniture, hearths, floors and collision shapes. The original boxes and axis-aligned envelopes are unsuitable for cutting turned foundations or placing vegetation. Use the wall polygons and local coordinates.
- Keep the 0.36 overhang with at most 0.08 extra tile tip variation. Minimum plot-edge spares after this allowance are 0.106, 0.263 and 0.265. Opposing tile envelopes remain 0.588 and 0.533 apart. At the byre hold the existing drip within X 32.
- Raise the two C1 shade stays to start 2.25 above its floor so the underside stays above 2.20 on the path. Keep the rose with C1 and refit its roots. Replace the exterior prop positions with the schedule. Move the fourth small **interior** orchard tree to (1.16, 15.18). Keep its low crown within radius 0.90. The exterior woodland remains untouched.

## Contact and drainage

Source grid heights range from −0.4668 to +0.1697. The project team's baked surface check gave 57.014–57.653 above model sea with a 0.044 maximum sampled discrepancy. The wall perimeter check uses bilinear grid samples at intervals of at most 0.01. Keep 0.52 of wall below each cottage floor. Allowing for the mesh difference leaves at least 0.250, 0.165 and 0.192 of embed. Refit stone and fill locally at the sills.

The 1.20-wide links in `circulation.threshold_links` rise 0.083, 0.024 and 0.069 from the lane. Keep the 0.98 × 2.01 door clear and level at each sill. Shape the C2 apron around its dogleg, with no furniture in the 4.20 m² working area. The western outlets for C2 fall 0.237 and 0.284 over their measured runs. Use flush stone channels 0.12 wide and 0.03 deep. Reset their inverts to keep positive falls after ground fitting. Leave both little herb beds soft and low.

## Movement checks

- Preserve 4.00 × 3.60 on horseback, the 3.60 branch width and the 9.00 diameter turn at (24.90, 11.40). The nearest terrace and fence margins remain 0.30 and 0.70. Keep the existing dismount. Lead the horse into the left bay at X 27.80.
- Retain the 1.60 foot path, 2.20 headroom and 1.00 spring spur. The tightest wall margin is 0.153 at C1. The basin margin is 0.161. Keep the cup at (11.64, 8.60, 1.68), 0.62 left of the rider's centreline.
- From the ramp at Y 17.45 step left by 0.105 in height at X 27 onto the terrace. Keep the 0.92 strip along Y 17.45 between the bench and vine posts open for the arch and service door. The 0.20 return by the stair is too narrow. Use the existing 18 rises to the gallery. Keep the separate uphill link to the cool store.
- Check the actual assembled sightlines, flagstone step, leaf swings, cup reach, turning horse and plant clearances later. The scheduled sightlines trace rays against nominal roofs and the trunk. Foliage and the outer foreground can still interrupt these views.

## Reproduce the drawings

Use Node and Python with Playwright and Chrome or Chromium. From the issue folder run the following commands. They regenerate the six SVG sheets, dimension schedule and 3200 × 2320 PNGs.

```
node Source/Farm.cjs
python Source/render.py
```

[Farm.cjs](Source/Farm.cjs) authors the vectors, calculations and proof checks. [Setout.json](Source/Setout.json) contains the editable bearings, path, garden and camera parameters. [Baseline.json](Source/Baseline.json) preserves the first schedule. [Ground.csv](Ground.csv) holds the source elevations. [render.py](Source/render.py) checks SVG references, lettering bounds, overlaps and image size. Use Arial and Georgia to match the review plates. Narrative labels and hand-placed annotations need visual review after parameter changes.
