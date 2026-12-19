# Pottery and the waterline

[The Second Handle](ChronicleWater.md) uses three original vessels and the same action clock in the street and at the study desk. A sound, caption, falling bead and impact in the basin refer to the same moment. A caption remains available with the audio muted.

## Work at the well

Run `Develop.cmd Water` in a prepared checkout. Press **E** to hear Zoe or **F4** while walking to open a study without advancing the errand. The rehearsal has no save slot. Use **F4** or **Resume** to restore the street, camera and time of day.

| View | What to compare |
| --- | --- |
| [Lift on the left](http://127.0.0.1:11500/?practice=water&desk=1&at=lift&hour=day&cue=left) | Compare the joint at rest, at 1.38 seconds and after the jar settles. |
| [Lift on the right](http://127.0.0.1:11500/?practice=water&desk=1&at=lift&hour=day&cue=right) | Same amount of water, same joint on the jar and the opposite tilt. |
| [Listen at the cords](http://127.0.0.1:11500/?practice=water&desk=1&at=lift&hour=night&cue=tap) | Audition a ring and a dull knock, then use Inspect to check below the cord. |
| [Fill the cup](http://127.0.0.1:11500/?practice=water&desk=1&at=lift&hour=dawn&cue=pour) | Watch the fresh supply from the bronze spout. The basin catches the test water. |
| [Look below the foot](http://127.0.0.1:11500/?practice=water&desk=1&at=lift&hour=day&cue=fish&lang=pt) | Turn around the blue fish. The story lets the buyer discover the same mark. |

**Play** starts a take from its first sound. **Key moment** and the arrows seek silently. One step is 10 ms. Use **Turn**, **Height** and **Lens** for a closer look. **Share view** records the light, pose, time, language and camera in a URL. Both contributors need to be running the same local game. **Story & sound** opens the bilingual writing and audio rehearsal.

**GLB** exports the jar during an investigation or the cup during Fill and Underside. **Basin GLB** exports the catch basin. All three files use metres, Y up and a pivot on the foot. The handle meshes and packed textures travel with the body. The scenery, animated water and character rigs stay in the game. **Measurements** writes a JSON sheet with seconds, tilt in radians, normalized lift, liquid volumes in mL, vertical clearance in mm at the crack, caption and impact envelope. The still study has one sample.

## Construction and limitations

* [Sections and handles](../Chronicle/Engine/water-vessels.mjs) keep their profiles in millimetres. The two handle ribbons have a shallow flute, a broader join and a slight twist. Each throw has coherent low ridges and a pressed rim. At the poles use the neighbouring ring as a tangent reference. Two copies of the rear UV seam share a shading frame.
* [Slip](../Chronicle/Engine/water-slip.mjs) builds the drawn leaves, irregular runs of glaze, ash, rim wear, fired colour and fine relief in a local worker. The fish is an original drawing. A mirror in the vertical texture direction can survive a successful file validation. Bake row zero in the worker, reuse the packed occlusion, roughness and zero-metal map and compare texels after re-import. A shadow under the cup must darken the board even at night.
* [Water](../Chronicle/Engine/water-level.mjs) integrates a rotational approximation to the inner wall in 0.25 mm slices. Each tilted slice contributes a circular segment. Solve by bisection for the horizontal surface enclosing the current volume. The mesh follows the sloping wall in object space. The sub-millimetre meniscus, ripples, material thickness and variations in the throwing axis are visual approximations.
* The marked jar contains about 9 L. At rest the surface sits 5.2 mm below the cracked joint. At peak lift it rises about 6.7 mm above the joint on one side and stays about 16.7 mm below on the other. The neck loses about 0.49 mL across three visible drops of radius 3.4 mm. The short test reveals a leak. The amount lost on the way to Martha is part of the story.
* [Staging](../Chronicle/Engine/water-stand.mjs) uses the [shared cue](../Chronicle/Story/water-motion.mjs) for the tilt, taps, fresh draw and three impacts. The test is a directed performance with a hydrostatic approximation. The visible drops do not measure the flow rate of an actual fracture.

## Comparisons and invention

The [Met’s Bowl with Fish](https://www.metmuseum.org/art/collection/search/473100) and the [Byzantine and Christian Museum’s domestic ceramics](https://www.byzantinemuseum.gr/en/exhibitions/48/permanent-exhibition/the-byzantine-world/29/aspects-of-public-and-private-life) inform the use of a legible incised figure and contrasting glaze by analogy, **C** on the project evidence scale. [Katarzyna de Lellis-Danys on later amphorae](https://publikace.nm.cz/file/14234ccb2ddc2b341f65a86d8a3c36e8/56810/annals_47_1_Danys.pdf#page=2) offers a later comparison for the profile of two handles. All measurements, clay recipes, ornament, blue fish under the foot, hanging gear, outlet and use in this household are inventions, **D**. No museum photograph or tracing is in the texture maps. No excavated object is assigned to this street or household.

## Recheck after edits

From `Constantinople1150/Chronicle` with the prepared tools on the path run

```powershell
node --test Tests/water-level.test.mjs
python -B Tools/water_study.py
```

The browser check downloads all three GLBs, re-imports them in a fresh loader, compares positions, normals, UVs, tangents and sampled texels, then tests the clock, both languages, four light settings and return to the street. Review the images and models in `Work/Chronicle/Water/Study`. Run `--lang pt --skip-files` for a quicker layout check. The test captures a copy action in the temporary page and leaves the system clipboard alone. Check a new GLB in a second renderer and run Khronos glTF Validator before distributing it. See [the street playthroughs](ChronicleWater.md) for the payment and delivery checks.
