# The lion and bull at Boukoleon

A bull falls to one knee on the western quay. From the water, a lion’s head appears against the bull’s raised throat. Walk out of the service gate and the opposite side reveals its paw hooked over the far horn. The two reclining lions remain at the imperial stair.

## What the sources establish

- **A for the subject and action.** In her account of the accession of Alexios I, [Anna Komnene, *Alexiad* III.1.5](https://sourcebooks.web.fordham.edu/basis/AnnaComnena-Alexiad03.asp) locates the group at the palace harbour. She describes how the lion draws back the bull’s head by a horn and seizes its throat. Her reference to local stone and marble describes the harbour. She also explains the name Boukoleon through the sculpture. [Dominik Heher, *The Harbour of the Bukoleon Palace*, pp. 109–111](https://doi.org/10.11588/propylaeum.911.c12068) reviews competing explanations for that name.
- **B for a group present around 1150.** Heher identifies the sculpture in several twelfth-century accounts and in a much later report. William of Tyre also mentions lions at the imperial stairs. These passages support displaying the fighting pair separately. The date of installation is unknown. There is evidence for survival into the sixteenth century. The sources cited here do not establish a date of destruction or any surviving fragment. See [Heher, pp. 119–120, notes 65 and 68–73](https://books.ub.uni-heidelberg.de/propylaeum/catalog/view/911/1531/96877#page=12) and [The Byzantine Legacy’s survey](https://www.thebyzantinelegacy.com/boukoleon).
- **A for the later report, E for transferring its details to 1150.** [Pietro Zen, reporting in 1532, transcribed in Heher, p. 119, note 68](https://books.ub.uni-heidelberg.de/propylaeum/catalog/view/911/1531/96877#page=11), describes two columns supporting a marble slab close to the shore, oversized figures in fine stone and a lion astride the fallen bull. He recalls that the heads had faced Asia before an earthquake. Here the animals face along the quay towards the east. The story of their change of direction gives no measured bearing.
- **E for the precise site.** [Heher, figures 2 and 5](https://doi.org/10.11588/propylaeum.911.c12068) records the identification proposed for structure *n* and labels a western placement on tall columns hypothetical. The model uses the existing western quay crest close to the small gate. No new tower, gate, breakwater or foundation in the water follows from this choice.
- **D for the carving.** The compact composition, proportions, undercuts, curls, hoof positions, pale veining, shaft profiles and weathering are original decisions. Zen specifies marble for the slab. There is no secure attribution of the animals to a particular quarry. No inscription or graphic wound is added.

## Geometry and review

`east_lion.build(world)` adds one `FH_EastHarbourGroup` and a separate collision proxy after the harbour is generated. The centre between the supports is `(-69.85, 7.89, 1.40)` m in the harbour frame. Its world position is `(-3.00210, 789.46592, -32.80000)` m with a yaw of −32.5°. The slab spans 4.46 × 2.124 m. Its underside clears the paving by 2.265 m. The tail rises to 4.933 m above the quay.

`east_lion_forms.py` defines both bodies, horns, articulated paws, eyelids, mane and tails. `east_lion_cut.py` shapes the large volumes on a distance field and sweeps finer cuts along curves. Separate closed shells overlap to read as a continuous carving. A common projection carries the vein through the cuts. Short-range occlusion darkens recesses. The existing PalatineVein, Proconnesian and MarbleCut surfaces supply the stone. There are no imported models, new texture maps or runtime generators.

| View | Eye in harbour metres | Aim | Horizontal field |
| --- | --- | --- | --- |
| HarbourLion | −66.3, 16.8, 3.62 | −69.67, 7.83, 5.026 | 35° |
| Two supports | −65.913, 18.74, 3.829 | −69.85, 7.89, 3.85 | 51° |
| At the gate | −66, 1.03, 3.05 | −69.85, 7.89, 3.94 | 72° |
| Western approach | −75.22, 2.81, 3.07 | −69.85, 7.89, 3.89 | 77° |

After baking First Hill, run `python east_lion_check.py` from `District/Tools` with the project Python. Pass `--scene` to select a different baked campaign scene. The check verifies exported signatures and actor counts, winding and closure of each animal shell, jaw and horn proximity, column contact with the actual quay and proxy clearance across both named walking routes. It tests 64,400 segments from the WestGate camera to the portal, isolating any occlusion introduced by this sculpture. The check does not exercise character movement in Unreal.
