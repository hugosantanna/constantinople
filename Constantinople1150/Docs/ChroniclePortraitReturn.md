# Reflected district light on the cast

Open `/?practice=staff&hour=night&weather=rain` and compare with
`/?practice=staff&hour=night&weather=rain&portraitLight=classic`.
Look at the nearer ear, the plane of Leon’s cheek, the outline of the
hair and the brightness of the wet stone between the visitors. Then
change the weather to clear and check the transition back to oil light.

Chronicle uses the district response on Light, High and Study. The
`portraitLight=classic` switch omits the shader additions for an entire
page load. No setting is written to a save. The existing **Reflected
light** and **Character detail** controls scale the response in the
district. The standalone fitting room and portrait atelier have no
district to bind. Their lighting and the separate crowd renderer stay
as before.

## Where the colour comes from

`Stage.load` binds the sky chart, local lamp volume and existing lighting
controls to the cast before the first draw. For each visible fragment
with baked sky access, `Engine/portrait-return.mjs` reconstructs its
world position from the posed view-space position. A short probe along
the geometric normal favours light in front of each surface. The two
additional texture reads share the same resources as the architecture.

* The sky chart stores openness at four heights. Daylight returns from
  the ground with a warm stone tint and favours downward-facing planes.
  Open, wet paving cools the return. The roof and fibre histories in
  [The cast in rain](ChronicleRainCast.md) still control actual wetting.
  A sheltered visitor can see a damp street while their face stays dry.
* The volume spans 18 logarithmically spaced heights. Its four channels
  carry oil, evening lamps, openings and hearths. A small, bounded
  contribution from active points lets a nearby moving source return
  local colour. Direct illumination, exposure, shadow maps and the
  number of scene lights are unchanged.
* The broad reflection uses the hemisphere and a grazing-angle response.
  The face has the strongest reflection. Eyes keep their existing small
  highlights. Cloth gets a much weaker sheen. On hair, evaluating the
  reflection separately on every fine lock produced blue sparks on
  movement. Mixing toward the overall crown normal retains the shape
  without giving every strand a sharp highlight.

This is an art-directed approximation. A broad, interpolated volume
cannot resolve individual shadow edges or precisely occlude a lamp
through a thin wall. The sky sample describes the surroundings of a
face. It does not trace a view of the paving. The effect uses project
data and requires no new assets or package rebuild.

## Reproduce the comparison

Run from `Constantinople1150/Chronicle` with a prepared cache.

```powershell
node --test Tests/portrait-return.test.mjs Tests/portraits.test.mjs Tests/rain-cast.test.mjs
python -B Tools/portrait_return.py court --practice --hour night --weather rain
python -B Tools/portrait_return.py lamp --practice --hour night
python -B Tools/portrait_return.py mobile wide --practice --profile light --hour night --weather rain --width 430 --height 818 --lang pt
python -B Tools/portrait_return.py street leon anna irene --hour day
python -B Tools/portrait_return.py market leon anna --hour day --weather overcast
python -B Tools/portrait_return.py arms duel --first --profile light --hour night --weather rain
python -B Tools/portrait_return.py cost leon duel anna --profile high --hour night --weather rain --width 1920 --height 1080 --steps 120
```

The report and images land under `Work/Chronicle/Reflections/<label>`.
The comparison borrows the same frozen camera, rig, weather and cast,
then switches material references outside the timed draw. **base**
uses the original shader. **return** adds the district. **zero**
keeps the new shader but gives it zero gain. **repeat** restores the
new lighting and checks that the same pose renders consistently.
`--classic` tests the URL bypass on a separate load.

For `--steps`, the tool also records **copy** and compares it with
**return**. The timing loop uses a matched copy on each side so both
paths sort after the same architecture. The first timing run used
copies on only one side. It left draw order as an uncontrolled variable,
so the measurements below use the paired copies.

The report records the projected eye and cheek region as a review
aid. On a profile it can include hair and some background. Its mean
and 90th-to-10th percentile spread are display-code values. Inspect
the images alongside them. Sampler counts include any vertex samplers
in an active program. Paired timings alternate order after twelve
warm-up pairs and include a synchronous one-pixel readback. Values
are the median and 95th percentile in milliseconds for this machine
and camera. Compare the two paths within a run.


## Development checks

Chrome comparisons at 1152 × 648 used the following cast positions.
The values below summarize projected eye and cheek regions in the same
frozen pose. In the practice pair the nearer face is in profile.

| View | Profile | Classic | District |
|---|---|---:|---:|
| Player, rainy staff lesson at night | High | 9.2 | 22.5 |
| Leon, same frame | High | 41.1 | 67.9 |
| Player, oil lamp at night | High | 16.0 | 24.0 |
| Leon, same frame | High | 65.6 | 84.7 |
| Anna under the bakery roof in rain | Study | 69.4 | 84.0 |
| Leon in the rain with lamplight | Study | 48.4 | 74.7 |
| Leon in daylight | High | 110.8 | 115.6 |
| Irene in daylight | High | 168.2 | 170.3 |
| Anna on an overcast day | Light | 142.6 | 149.7 |

The same-page pairs kept the same visible triangles and draw counts.
The rainy practice frame used 505 draws with both shaders. The busiest
actor program counted 11 active samplers against a fragment limit of
16. No projected eye or cheek region in the table gained a clipped
channel. In the rain Anna’s absorption, direct rain film and
splash channels were zero under cover. Leon outside had nonzero values
in all three. A stronger wet highlight washed out the near ear and
raised the cheek too far above the stones, so the peak was reduced.

The comparison initially allocated substitute materials in traversal
order. That changed opaque draw ordering around a few strands on the
hairline. Sorting the substitutes in original material order reduced
the zero-gain discrepancy. Across 13 final in-page pairs the peak
difference for zero gain and for an immediate replay was one display
value. The explicit classic launch compiled no district cast pass.
On the same character pack, the independent daylight Leon image
matched the comparison's classic pixels exactly. A second practice
check ran in Portuguese at 430 × 818 on Light. Both faces stayed in
frame and received the return, with 201 draws in each version.

The performance check used Chrome with D3D11 at 1920 × 1080,
`--hour night --weather rain`. Each row used 120 alternating pairs.

| Camera | Profile | Classic median | District median | Paired change |
|---|---|---:|---:|---:|
| Leon | Light | 6.30 ms | 6.20 ms | -0.10 ms |
| Duel | Light | 8.90 ms | 9.10 ms | +0.05 ms |
| Anna | Light | 7.10 ms | 7.15 ms | +0.00 ms |
| Leon | High | 11.70 ms | 11.70 ms | +0.10 ms |
| Duel | High | 15.00 ms | 15.10 ms | +0.10 ms |
| Anna | High | 12.70 ms | 12.60 ms | +0.00 ms |

These measurements include rendering and readback on one machine.
The last column is the median within-pair difference, which may
vary from the difference of the two medians. Treat changes near the
timer’s resolution as inconclusive. Use the raw pairs in `report.json`
to inspect the spread before testing a different GPU.
