# Glass lamps in Chronicle

Look above the well-house shutters during the letter lift, especially on the
left shoulder in a tall window. Keep an eye on the flame as it crosses a
dark diagonal beam. The glass should move with the metal ring and allow
the light through. In the nave, compare the cups on the hanging wheels
against both the windows and the dark marble.

Use `?lamp=classic` for the original material, glow and Light detail
selection. Use `?lamp=plain` for the new pass without the coating, as on
a previous asset cache. The game and studio use coated glass by default
when available. The choice applies at scene load.

## Where the light comes from

The project already provides the vessels, suspension, oil, cork, wick and
flame in [the lighting kit](../Furnishings/Lighting/Source/pieces.py).
[The district](../District/Tools/fixtures.py) keeps the glass in separate
batches. It also combines the bright wick and the glowing liquid into a
single emissive material. The UV split between the two survives that step.

Chronicle evaluates the original sRGB gradients from
[make_textures.py](../Furnishings/Lighting/Source/make_textures.py) and the
emission strength from [kit.py](../Furnishings/Lighting/Source/kit.py).
The separate [nave lamps](../District/Tools/marble.py) retain their own
finish. These are visual interpretations of the supplied artwork. The
soot level, colour through the oil and movement of the flame have no
independent historical calibration.

- The outer shell uses one front-facing transparent pass. The open top
  already has an inner wall. Group its triangles first, using the reversed
  UV winding around the rim. The original outer wall then covers it.
  Reject that reordering for unfamiliar or collapsed layouts.
- Keep depth testing on and depth writing off. The focus picker and contact
  pass see the opaque wick, ring or scene behind it. Models with mixed
  materials, shadow casters and the water in the font retain their earlier
  path. The shell reflects more near grazing incidence. This approximation
  has no refraction or per-pixel sorting across separate lamps.
- On Light the reduced fixture can omit an entire wick. Keep the original
  near mesh within a size-dependent distance of up to 5.5 m. The far
  meshes still prioritise low cost.
- Use the existing `aLined` slot with value 24 on verified lamp emission
  vertices. The top of the oil reuses its otherwise unused diffuse vertex
  colour for the vector to its own flame. Transform it with the instance,
  interpolate, and reflect the eye direction about the surface normal.
  A missing wick falls back to the oil gradient. Wind only bends the tip.
- `Tools/lamp_coating.py` runs the existing kit's `glass()` and
  [texture helpers](../SouthAisleBay/Source/texlib.py) in a temporary
  directory under Work. The original normal XY, roughness and fallback
  opacity occupy one 256 × 256 linear RGBA texture. Repeat around the
  bowl and clamp from rim to foot so soot never wraps under the vessel.
  The coating sampler only occurs in the glass program. The measured
  file was 161,306 bytes compressed. Older packs need no download.

## Reproduce the comparison

From `Constantinople1150/Chronicle` in the project environment, start with
a prepared district and cast. The survey uses the real scene and a fixed
camera with no gameplay UI. It writes to `Work/Chronicle/LampGlass`.

```powershell
node --test Tests/lamp-glass.test.mjs Tools/light_rig.test.mjs
python -B -X utf8 Tools/lamp_glass.py dawn gallery cone wick cup porch silver cross nave disc --motion
python -B -X utf8 Tools/lamp_glass.py night gallery cone wick cup porch silver cross nave disc --profile high --hour night --weather rain --contact --motion
python -B -X utf8 Tools/lamp_glass.py noon gallery wick porch nave cross --profile study --hour day --weather downpour --contact --motion
```

Each pair has a `capture` with the vessel and a `bare` image with only
the glazing hidden. Compare every depth value in millimetres between those
two renders on High and Study. Freeze the scene and lights, shift the
projection one pixel at a time, and realign the lamp region before measuring
the mean absolute change in 8-bit luma over eight steps. The gallery test
uses the 390 × 844 letter camera at 0.84 s. The other views use 896 × 560.

| View | Light dawn, original | Light dawn, glass | High rainy night, original | High rainy night, glass |
| --- | ---: | ---: | ---: | ---: |
| Gallery | 19.72 | 0.25 | 11.02 | 1.06 |
| Close cone | 41.98 | 0.25 | 25.21 | 1.01 |
| Wick from above | 40.45 | 0.24 | 22.08 | 0.76 |
| Cross | 16.44 | 0.25 | 7.79 | 0.99 |
| Nave | 26.50 | 0.24 | 10.24 | 0.88 |

Across nine High shots the new glass left every depth unchanged. High
retained identical draw and triangle counts. On Light, retaining nearby
hardware added up to two renderer calls when near and far levels both
appeared, and up to 21,706 district triangles on the disc close-up.

The first trial left the inner rim on top of the outer wall. On Chrome
with ANGLE D3D11 and multisampling this could also vary a channel by 17
levels between identical frames. Splitting the layers into two draw calls
gave no advantage over ordering the existing triangles. Repeating the
paused view can still change individual channels by one level. Keep
the deltas and inspect anything larger, including shifts after a pan.
