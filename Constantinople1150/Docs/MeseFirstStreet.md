# The Mese as the first finished street

**Review, 22 December 2026.** Nothing in the scene has changed yet. Hugo chose the 85 m from the Milion to the end of the first arcades as the first street to finish, then paused the work. This page keeps what the review found.

The review used twelve still views from build `fffda3d272` at 1440 × 810. The Milion and street code it describes is on `codex/milion-welcome`, which is not in `main` yet.

## What works

Keep these through any later pass.

- The view back to the Milion with low sun and haze
- Stocked shop interiors with their keepers
- The mix of column stones, and brick arches meeting stone beams
- Rubble and small plants along the kerb
- The column repair yard with its cart at the west end

## What looks unfinished, and why

| Seen | Cause | Direction |
| --- | --- | --- |
| Small joints printed inside large slabs | `RegiaVia` and `RegiaSilver` in [wearing.py](../District/Tools/wearing.py) come from a scan of small pavers | Plain stone, offset and turned for each slab |
| The same marks at one height on every Milion pier | `return_wall` in [milion_arch.py](https://github.com/hugosantanna/constantinople/blob/codex/milion-welcome/Constantinople1150/District/Tools/milion_arch.py) fixes the texture to the height, and one face is about as wide as the texture | Offset each block and keep only the rain streaks in line |
| One chip shape at every height | `course` in the same file gives every edge one bite with one outline | Several outlines, some whole edges, more damage low down and at corners |
| Blue road in shade | The grey stone measures about 35% saturation in shade and some slabs 43%. Its texture is neutral, so most of the blue comes from the light. `RegiaSilver` adds a blue tint | Test with a neutral grey material first. The sky light in [install.py](../District/Tools/install.py) is a likely cause, not yet tested, and it affects every district |
| A bare green slope at the far end | `road_rise` in [roadworks.py](../District/Tools/roadworks.py) stops on open ground | Needs a design. See below |
| An empty road | Walkers carry nothing. There are no animals, carts or waste | Dress three real trades and leave a clear walking line |
| Shop pillars like clean plastic | Not traced | Duller stone, stains, rounded edges, a dark foot |
| Awnings nearly black from below | Probably cloth that passes no light. Not tested | Light through the cloth, patches, frayed edges |
| Even light at night | Not traced | Pools of lamp light at open shops, with darkness between |

## Where the street could lead

These are three directions to sketch from the `Middle` camera. Hugo has not chosen one.

1. **The column ahead.** Open the bend so the Column of Constantine closes the view. It stands about 535 m away, 13 degrees off the street's line, behind the left arcade when looking west. Its state in 1150 is uncertain. Keep the evidence note in [Landmarks](Landmarks.md) with it.
2. **The crowded bend.** The arcades turn out of sight behind dense roofs and haze.
3. **The repair works.** Build on the column yard already there, with workers, lifting gear and stone dust.

## Repeat the views

The cameras are in [MeseWalk.json](../District/Tools/MeseWalk.json). From `Constantinople1150/District`, with a First Hill package and a free GPU:

```powershell
.\Tools\PackagedTest.ps1 -Folder <package>\Windows -RouteFolder Tools -Route MeseWalk -Label Mese -QuietView -Width 1440 -Height 810
```

## Lessons for the next street

- Finish one short stretch before widening, then reuse its kit.
- Walk it. The first review used one hero photo and missed that the whole road turns blue in shade.
- Small stills blur thin marks. Compare at 4K before saying a fault is gone or its cause is proven.
- Coordinates are left-handed. Looking west along the Mese, +Y is on the left.
- A camera stop on a prop pushes the visitor aside and ends the run. Move that stop and repeat only the missing views.

**Not tested:** frame time, other hours, rain, motion, and the historical sources for each feature in view.

The [review skill](../../.agents/skills/regia-art-review/SKILL.md) holds the method, and [What studios do](../../.agents/skills/regia-art-review/references/studio-lessons.html) lists the published breakdowns behind it.
