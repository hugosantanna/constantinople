# The cast in rain

Start Chronicle with `?weather=downpour`. Visit Leon and Irene, then step
under a shop roof. Compare the tops of the shoulders with the chest,
the edge of a leather boot with a wet hem, and the hood with the face
under it. Try `?weather=after` at dusk. The garments should retain damp
patches while the forehead has lost its film.

The look uses the project's existing cast, skinned clothing charts and
[roof survey](ChronicleWeather.md). It adds no third-party assets. The
absorptivity, drying times and small beads are art direction for play.
They do not document a Byzantine textile treatment.

## Where water goes

`Stage.paint` calls `PortraitLight.weather` after positioning the actors and
advancing rain. `Engine/rain-cast.mjs` reads nine roof cells for each
visible wearer and the player. The chart is in district coordinates,
with height last. Each height is tested before applying a quadratic
B-spline to the resulting exposures. Filtering roof heights directly
puts a false slope between a canopy and the road. A small upstream
offset follows the direction of the rain.

Each wearer has one vector shared by the body, sleeves and fitted pieces.

| Channel | Meaning |
| --- | --- |
| x | Water in the fibres. Time constants of 1.5 seconds to take up water and 19 seconds to drain. |
| y | Falling water reaching the wearer. Fresh skin sheen ends on entering full cover. |
| z | Water splashed up from the paving. Time constants of 0.7 and 13 seconds. |
| w | Wind strength for the direction of fresh wetting. |

The first-person arm rig starts at the head. The difference between the
two rest shoulder heights restores the height above the soles for the
wrists. Using the camera-relative vertices directly soaked both cuffs as
if they were boots. The player position comes from the campaign even
while the third-person body is hidden. Borrowed watcher rigs from older
caches receive separate material uniforms while keeping the shared
geometry, texture and program.

Each weather clock gets its own history. A normal walk preserves the
water in the fibres. A new still, a large teleport, a backward seek or
a long gap starts at local equilibrium. Returning to clear or overcast
zeros the water. This visual state is local to the renderer. It is
absent from the campaign save. A single shoulder footprint approximates
partial cover, so one arm under a distant awning cannot be modelled
independently. Background crowd figures use their own renderer.

## Material choices

`Engine/rain-cast-light.mjs` extends the [portrait material](ChroniclePortraits.md)
on first exposure to wet weather. A dry start keeps the existing program
keys. Changes to water levels then use uniforms. An additional two-component
varying carries rest height and slope. No new texture, vertex attribute,
pass or draw is required.

- Use the rest garment for absorption and the moving normal for new
  rain. The cloth's existing neutral map at a broader mip breaks up
  wet patches without patterns sliding over animated folds. Keep
  coloured trim independent of that estimate.
- Reduce fibre lift as wool mats down. Use a stronger reflected sky
  on leather and cap grazing highlights on wet skin. The overcast
  reflection comes from the existing hemisphere light.
- Large regular discs on the nose read as spots. The smaller beads
  gather, slip and fade within the face chart. Exclude the eye sockets
  and lips, and fade beads as their footprint becomes unresolved.
  Their timing repeats over the weather cycle. The eyes, metal fittings,
  teeth and carried props keep their original materials.

## Repeat the checks

From `Constantinople1150/Chronicle` with the prepared district, character
cache and project environment, run the following commands.

```powershell
node --test Tests/rain-cast.test.mjs Tests/portraits.test.mjs Tests/rain-surface.test.mjs Tests/weather.test.mjs
python -B -X utf8 Tools/rain_cast.py --profile light --weather downpour --motion --label control
python -B -X utf8 Tools/rain_cast.py --profile high --label day
python -B -X utf8 Tools/rain_cast.py leon irene --profile light --range .52 --hour dawn --size 820 --label close
python -B -X utf8 Tools/rain_cast.py anna leon irene vest boots --profile study --hour night --weather rain --size 680 --label night
python -B -X utf8 Tools/rain_cast.py leon irene anna hands --profile high --weather after --hour dusk --motion --label after
```

The images and `report.json` go to `Work/Chronicle/RainCast/<label>`.
Each comparison freezes the lighting, drops, pose and camera and changes
only one wearer's vector. The `zero` control compares the original
program with the activated program at zero moisture under the same
light. The motion check advances only the cast's wet material clock in
30 steps, then seeks back to the first frame. `over` counts pixels
changing by more than three code values in any RGB channel.

On the development Chrome run all five zero controls returned identical
RGB values. All 29 garment pairs retained their draw and triangle
counts. The renderer reported at most nine active sampler slots
including vertex textures, and eight active attributes. At 760 pixels
square, the Light close-up changed 8–46 pixels per step above the
threshold. Seeking back restored every pixel. The after-rain take showed
zero changes over the same interval. Frame rate depends on the scene and device.
