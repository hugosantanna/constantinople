# Rubric

Go in this order. Early faults matter more, and fixing a surface cannot repair a weak shape.

## The ten questions

| Key | Ask | Look at | Common faults |
| --- | --- | --- | --- |
| `composition` | Where does the eye land, and is that the subject? | Squint, three values | No focal point, subject dead centre, everything equally busy |
| `light` | Does the shade still have shape, bounce and colour? | Grey, shade crops | Flat or strongly blue shade, crushed black, light that hides a fault |
| `depth` | Do near, middle and far separate? Does the view end somewhere? | Three values, far crops | Far city as sharp as near, bare hill at the end of a street |
| `geometry` | Could a mason or carpenter have built it? | Edges, joints, roof line | Razor edges, paper-thin roofs and awnings, no gutter or support, floating parts |
| `materials` | Can you name each material with colour removed? | Native crops, grey | One noise at one scale, painted-on cracks, same roughness everywhere |
| `variety` | What do you notice twice? | Crops side by side | Repeated chips, props or people. Same roof, window and spacing |
| `ground` | Does everything sit on the ground? | Wall bases, kerbs | Clean seam at the wall, even paving grid, no drain, dirt or loose stone |
| `wear` | What caused this mark? | Bases, edges, sills, paths | Evenly spread cracks, chips where nothing hits, clean paths |
| `life` | Who works here, and what did they just do? | Player-height view | Empty street, one lonely pot, stalls without goods, identical clothes |
| `period` | Does anything say another century or a modern city? | Whole frame | Lane markings, modern spacing, undated detail on the church |

Look at four distances: skyline beyond 100 m, buildings at 10 to 100 m, human scale at 1 to 10 m, and touch at under 1 m. A view can pass at one and fail at another. Name the distance.

## Scores

| Score | Meaning |
| --- | --- |
| 9 to 10 | Holds beside a finished big-budget game at full size. Nothing pulls the eye out |
| 7 to 8 | Convincing. A specialist finds faults, a player does not |
| 5 to 6 | Good idea, visibly unfinished in places |
| 3 to 4 | Placeholder quality in a main part of the view |
| 0 to 2 | Missing or broken |
| `null` | Not visible or not tested here |

Compare against the last accepted view of the same place before using a number. “Better, same or worse than before” is more reliable than an isolated score.

## Severity

- **blocker**: broken, missing, unsafe to walk, or contradicts an approved drawing or dated evidence.
- **high**: a player notices it from a normal route, or it repeats across the city.
- **medium**: visible when you stop and look.
- **low**: polish.

## Send it to the right owner

| What is wrong | Owner |
| --- | --- |
| The design, proportion or evidence | `drawings` |
| Shape, edges, joints, UVs, or baked colour in the asset | `model` |
| Scale, placement, material setup, collision or missing light response in Unreal | `import` |
| Ground, neighbours, props, planting, people, local light or haze | `world` |

Never hide a design or modelling fault with scenery.

## Writing a finding

Weak: “The stone looks fake.”

Useful: “The same V-shaped chip sits on nearly every joint, at even spacing. Remove two thirds of them. Keep chips at the corners and below hand height, in at least five shapes. Retest with crop B1 of the same view.”

## Numbers worth checking

`study.py` prints them. They point to a place to look and prove nothing alone.

- **Near black**: more than a few percent in daylight means lost detail. Open those crops.
- **Shade hue and saturation**: compare with the light. Shade that is far more saturated than the lit side usually reads as tinted.
- **Base colour**, set in the material: Epic's measured examples run from about 0.02 for charcoal to 0.81 for fresh snow, with bare soil near 0.13 and fresh concrete near 0.51. Metals use `Metallic` 1, except where rust, dust or corrosion covers them.
