# A bolt of cloth in the Mese

Stand just in front of the timber boxes outside the dyer's shop. Look along the row, then down over the knots. A join should travel around a roll onto its face. A tie should compress the cloth and the stack should still rest on a lid when the camera draws away. The second display faces the other way, in softer light. A third has taller stock wound around hollow wooden spindles.

## Compare the stalls

Use a [prepared checkout](../../DEVELOPMENT.md). The `--preview` option builds the cloth in memory and serves it only to the test's Chrome profile. It works on the previous district cache as well as a prepared one. Omit that flag to inspect the build on disk. Rebuild the browser cache with `Develop.cmd PrepareRPG -KeepCast` after pulling a change to the generator.

```powershell
Set-Location Constantinople1150\Chronicle
node --test Tests/textile.test.mjs Tests/stone.test.mjs Tests/rain-surface.test.mjs Tools/light_rig.test.mjs
python -X utf8 Tools/textile_survey.py before --preview --source --motion
python -X utf8 Tools/textile_survey.py after --preview --motion
python -X utf8 Tools/textile_survey.py after --preview --profile light --width 960
python -X utf8 Tools/textile_survey.py after --preview --profile study --weather after --hour dawn,dusk
python -X utf8 Tools/textile_survey.py speed --preview --bench Tall Dyer Indigo Twist Cloth Money Bay Spindles
```

[The survey](../Chronicle/Tools/textile_survey.py) records eye positions, PNGs, draw calls, triangle counts, visible geometry levels, luminance and optional timing in `Work/Chronicle/Textiles/<series>/<profile>`. It checks the resolved high dynamic range buffer for invalid values on High and Study. Use `Slats` for support, `Hitch` for the cord tails, `Indigo` and `Flax` for the ends and `AboveSpindles` for the second row. Put the names at the end of the command to shorten the run.

In a prepared game, compare [the market](http://127.0.0.1:11500/Tools/views.html?inspect=1&view=MarketLight.Street&hour=day) with [the source](http://127.0.0.1:11500/Tools/views.html?inspect=1&view=MarketLight.Street&hour=day&textiles=source). Paste the same command into each console.

```js
await window.view('MarketLight.Street','day',{height:.82,yaw:-43,pitch:-10})
```

The `textiles=source` switch works during play too. The original stands and the unsplit crates return. Both versions use the same lighting, atlas and shader, so these comparisons measure the cost of the extra geometry and draws. The four new atlas layers are present in both takes.

## Evidence, authorship and scope

The markets in the browser use the project's [street frame](../District/Tools/street.py), [trestles](../District/Tools/roadworks.py), [shop counter](../District/Tools/house.py) and [palette](../District/Tools/finishes.py). The knots, seam placement, bindings, selvedges, tension and winding patterns here are **E** interpretation. The material names identify colours in the project. They make no claim for the specific dyes, fibres, trade goods or wrapping techniques used at this point in Constantinople in 1150.

The new charts use the district's existing `Linen_C` and `Linen_M`. The [rough linen scan](../District/Art/PublicDomain/rough_linen/source.json) is CC0 from Poly Haven, photographed by colormass and processed by Rico Cilliers. See the [district credits](../CREDITS.md#architecture-and-surfaces). The curves, windings, fibre variation and new geometry are generated from the recipes in this checkout.

[The packer](../Chronicle/Tools/textile_pack.py) changes only the streamed browser models and appends four layers to the district arrays. Existing indices, resident palettes, gameplay collision and the Unreal walk stay intact. The treatment applies to the 12 bound rolls and eight spindles already present on the three displays. It leaves movable wares, curtains, rugs and other boxes alone.

[The mesh generator](../Chronicle/Tools/textile_mesh.mjs) checks the crate and table transforms, stock envelope, surface assignments, face count and both rims of every roll before changing the display. A changed layout falls back to the source. When the market moves, inspect the authored layout, change `stock()` and the survey positions together, and run the tests before rebuilding. Avoid selecting anything by colour alone. A piece of clothing can share a dye with a shop.

## Details that mattered

* Early seamless cylinders had rigid silhouettes and read as wooden plugs. Give the sleeve, rings and cord one shared, slightly uneven contour. A shallower spiral on the cut end, darkened core and narrow overlapping lip made the rolled edge readable in shade.
* The end chart includes one full turn of phase around the centre. Keep that winding integral across the angle discontinuity. Sample the finished image with the existing mipmaps and anisotropic filtering. A sharp, unfiltered stripe near the frame centre can pull attention away from the scene.
* Quantising the entire frontage together moved knots by more than a yarn's width. Use one local bounding box per display. Retain the original box on the adjoining paving so its quantised positions stay exact. Both levels of the source pavement survive the round trip.
* Rounding a tight bend at full cord thickness folded triangles onto themselves. Ease the path, follow it with a local moving frame, and compress the inner bend. The mesh test checks every face after packing and decoding, including the smallest loose ends.
* Light's simplified crates could leave stock in midair. Keep the six carrying crates at their intact level. Split them from the regular instanced set so the rest retain their distance behaviour.

## Cost and motion

At the standard 512 px atlas size, the four new colour layers and their 256 px relief add about 6.7 MiB with mipmaps on High and Study. Light uses 256 px colour only, roughly 1.3 MiB with mipmaps. The WebP strip is about 470 KiB, the compressed relief about 480 KiB. There are no new shader variants or texture units.

| Display | Full triangles | Reduced triangles |
| --- | ---: | ---: |
| Linen | 11,472 | 2,352 |
| Dyes | 11,454 | 2,352 |
| Spindles | 19,680 | 5,152 |
| Adjoining paving | 53 | 46 |
| Original combined geometry | 9,845 | 1,572 |

The renderer can choose and cull each stall separately. The six support crates each use the existing 1,488 triangle model. The actual counts depend on the view and shadows.

In the December 2026 preview, the camera survey covered 22 angles at High and Light by day and 22 more on Study at each of dawn and dusk with wet streets. On High at 1280 × 720 the lens moved one pixel in eighths over a fixed scene. The table gives root mean square luma error against the two endpoints interpolated, on a 0–255 scale, over the central 72% of each axis. Lower scores indicate less sensitivity to small movements. Fine detail can raise this measure even when the weave looks steady.

| View | Original horizontal | New horizontal | Original vertical | New vertical |
| --- | ---: | ---: | ---: | ---: |
| Bay | 2.802 | 2.821 | 3.897 | 3.919 |
| Slats | 3.389 | 3.219 | 5.172 | 5.034 |
| Indigo | 2.920 | 3.121 | 4.085 | 4.287 |
| Flax | 1.012 | 1.423 | 1.688 | 2.010 |
| Hitch | 2.232 | 2.462 | 2.626 | 2.885 |
| Spindles | 2.468 | 1.449 | 2.933 | 2.166 |
| Surface | 2.607 | 1.496 | 2.700 | 1.680 |

On one RTX 3090 with Chrome and Direct3D 11, four sessions per profile followed the order source, fitted, fitted, source. Each of the eight stops in the speed command above took the median of nine synchronised batches of eight frames. Comparing the two-session means at each stop, High at 1280 × 720 changed by −0.157 to +0.089 ms per frame. Light at 960 × 540 changed by −0.032 to +0.075 ms. These small differences include measurement noise. Draws increased by 3–7 on High and 2–6 on Light. The timing covers warmed views with the same shader, sky and texture arrays. Initial downloads, a moving crowd, weaker hardware and memory pressure need separate assessment.

An additional six close views passed at dusk and night in rain. The displays are dim away from the lamps. The repeated measurements above preceded a final distance adjustment. The original stand batch had a global visibility range and could stay visible beyond the individual furniture cutoffs. The two crate displays now end at 41 m and the spindle display at 63 m. This saved one draw at `Money` on both profiles. The [distance test](../Chronicle/Tests/textile.test.mjs) checks all eight corners of each display against every supporting object's bounds, including the small-object cutoff on Light.
