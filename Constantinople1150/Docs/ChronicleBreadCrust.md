# Crust detail at the bakery

Chronicle uses the existing authored `HotCrust` colour and relief from
[the bread study](../District/Tools/bread.py). District geometry, placements,
vertex colour, stamps, raw dough and held props remain as authored. No external
art, extra texture, draw call or rebuild is required.

Compare `/Tools/views.html?view=Bread.Counter&profile=high&hour=day` with
the same URL plus `&crust=source`. Check `Bread.Sale` as well. A close view
should keep the baked grain similar in both directions around the shoulders.
Look inside the ring and under the raised lips. Check the seeds, central seal
and pale crumbs on the surrounding linen.

## Why only these meshes

The four `BreadBatch0` through `BreadBatch3` models use the same metre-scale
origin at the foot. In [bread-crust.mjs](../Chronicle/Engine/bread-crust.mjs),
the load step unwraps those four matching models once per loaded geometry,
before the first upload. Filtering on material alone would also catch crumbs
baked into the shop counter. `HeldHotCrust` and `Ware_Bread` have separate
frames and are outside this adjustment.

The source projection preserves the crown but stretches vertically on the
sides. A spherical projection helps the outer edge and stretches the inner
wall of a ring. Unrolling the outer shoulder by angle works on full loaves.
On the ring, matching radial and circumferential texture scale along a round
tube avoids the inner pinch. The projection returns to the original underside
in the last few millimetres. Deep incisions still distort locally.

## Verification

Run `node --test Tests/bread-crust.test.mjs` from `Chronicle` with a prepared
district. The geometry check compares the singular values of the UV mapping
on near-vertical triangles 16–82 mm above the base. One is isotropic. The
prepared 88 and isolated 89 packs gave the following ranges across the four
models and both detail levels.

| Ratio of longest to shortest stretch | Source | Adjusted |
| --- | ---: | ---: |
| Median | 3.41–4.89 | 1.11–1.29 |
| 90th percentile | 10.68–32.99 | 1.33–1.79 |

Both caches contained the same 50 batch placements. Daylight comparisons
included the ring, front and side of the counter, shelves, two bakery views,
a pottery display and two tavern views. The tavern matched exactly. The clay
stand and bottles matched too, with only the tiny bakery loaves visible
across the street changing in that shot. These tests concern the browser
renderer. No native Unreal assets changed.
