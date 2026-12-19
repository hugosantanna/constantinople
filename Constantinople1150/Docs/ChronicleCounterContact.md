# Tabletop contact

Try the [bread counter in the grading studio](http://127.0.0.1:11500/Tools/grade.html?view=Bread.Counter&hour=day).
Set **Light → Tabletop contact** to zero, pin, reset to 0.8 and compare.
In Portuguese the slider is **Luz → Contato na mesa**. In the game, enter
through **F3 → Light → Compare lighting**. Try the pale cloth, the bowls on
the outside boards and a cup in the shaded room. At full strength, check for
a muddy halo beneath the entire table.

The slider covers 0 to 1 in all detail profiles. A `chronicle.light.v4`
look stores it in `lighting.counter`. Earlier files without the field open
with zero, preserving those comparisons. Base image retains scene lighting.
The *Contact shade* diagnostic isolates the separate screen-space pass used
for larger forms such as feet and columns. See [Light & lens](ChronicleFilters.md).

## Measurements behind the shadow

- [The survey](../Chronicle/Tools/counter_contact.py) reads the existing
  District geometry in metres. At 36 points around the actual foot, trace
  down onto the planks, shelves and covered counters. Require at least 12
  near-horizontal hits on one receiver within 13 mm. Ignore animated goods
  and interpretive markers. A centre ray alone missed an entire display
  because the jugs stood astride bevelled plank edges.
- For each supported shape, shoot 112 cosine-weighted rays per texel into
  its mesh. Fade very distant hits. Share the resulting linear 96 × 96
  visibility-loss layer among all of that shape's placements. No new art or
  dependencies. These are estimates of short-range occlusion, independent
  of the sun. They neither reshape the foot nor simulate the force of gravity.
- [The renderer](../Chronicle/Engine/counter-contact.mjs) clips each footprint
  to the triangles of the currently streamed table. A flat projected quad
  cut through the wrinkles of the bakery linen and bridged gaps. Following
  the actual triangles preserves the folds. Check the reverse face only
  where an inverted board has no corresponding upward face.
- Use one indexed batch per visible receiver level. A prop must be present
  on the matching support before it contributes. Fade across 4–7 metres.
  Blend before lamps and weather, leave the depth buffer alone and release
  the batch with its table. On direct canvas output, soften the opacity to
  account for display encoding.

The measurement assumes stationary, approximately round goods aligned with
the district's up axis. The upper loaf in a stack does not get a projected
contact on the lower loaf. The existing sun and screen-space shade still
apply there. The hearth, street paving, moving wares and held items are
outside this study.

## Reproduce

Use `Develop.cmd PrepareRPG -KeepCast` after preparing the district. The pack
publishes the optional contact data before the district manifest. Existing
caches render without the new draw until rebuilt. Run from `Chronicle`.

```sh
python -B -m unittest Tests.test_counter_contact
node --test Tests/counter-contact.test.mjs Tests/bread-crust.test.mjs
python -B Tools/counter_review.py daylight --motion
python -B Tools/counter_review.py dusk --profile light --hour dusk
python -B Tools/counter_review.py storm goblet loaf clay supper --profile study --weather rain --hour night
python -B Tools/counter_review.py speed goblet Bread.Counter --frames 8
python -B Tools/filter_panel.py counter
python -B Tools/filter_panel.py counter-play --game-only
```

Compare the `source`, `table` and `max` images under `Work/Chronicle/Counter`.
Use `--crust source` in a separate run to compare [the loaf UVs](ChronicleBreadCrust.md).
The JSON report records the district and code digests, the measured extra
draws, paused repeat difference and any changed focus depths when HDR is
available. Motion shifts the projection one pixel six times and compares
the aligned change in the green channel due to this layer alone. The timing
run alternates the draw order and measures complete frames through a
synchronous one-pixel readback.

The prepared 88 pack yielded 514 placements on 15 receiver models. All
931 placement and detail-level combinations produced triangles. The 23 masks
add 76,201 compressed bytes. All resident contact geometry combined occupied
2.01 MiB of vertex and index buffers. Each tested close view added one draw.
The Milion control added zero and its image stayed identical. The paused
repeat matched in all 26 test views. No resolved depth changed in High or
Study. The High camera sweep measured at most two green levels of change at
the 95th percentile across the affected views.

At 960 × 540 on the development machine, 90 alternating pairs of full-frame
batches showed a median on-minus-off time of +0.011 ms per frame. The 10th
and 90th percentiles were −0.056 and +0.130 ms. The shift is small compared
with run-to-run noise. Each profile contributed 30 pairs across two runs,
first the goblet and bread counter, then the reverse order and clay stand.
The first run used 10 frames per batch on Light and High and 6 on Study.
The repeat used 28, 18 and 10 respectively. These timings exclude startup,
streaming and the offline bake.
