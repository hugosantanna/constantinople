# Saint Thekla · Burial attendant

Keep the silhouette spare and human. The crown is bare, the nose hooks forward and the cheeks fall away under dark orbits. Keep the cold light to a pinpoint in each working eye. The split russet collar, soot at the elbows and crossed flax wraps should still read in torchlight. Put **one ring with two iron keys on the wearer’s left hip**, above the torn V over the left knee. Both appear on the viewer’s right from the front.

## Study and game mesh

`Attendant.png` is an original AI-generated study of one fictional adult, made with OpenAI’s image generator. The clothing is an artistic interpretation. On the 1,672 × 941 sheet, the front figure spans roughly rows 13–914. The rope sits about 36% of the way down from the crown. On the game mesh the knot sits lower, near the pelvis. The shoulders pitch forward, one arm searches ahead and a hinged jaw parts the lips. Vertex colours and sculpted folds simplify the study’s fine weave, pores and individual hairs.

| Unreal skin | Distinguishing features |
| --- | --- |
| `cryptdead` | Closest to the study. Oatmeal linen, dark fringe, stubble and two pale eyes. |
| `cryptdead1` | Broader build, darker flax, silver beard and a left-hand lead. |
| `cryptdead2` | Narrower build, forehead wrap, clouded left eye, shorter hem and a dragging step. |

## Rig handoff

Use centimetres, with the root between the feet, X forward, Y right and Z up. The ankle pivot is 8 cm above the sole. Thigh and shin measure 43 and 42 cm. Hip centres are 18 cm apart. Shoulder centres are 38 cm apart, 54 cm above the pelvis in torso space. Upper arm and forearm measure 32 and 28 cm.

`FCryptDead` moves 19 rigid pieces for both bystanders and combatants. For a skinned replacement, preserve these local markers from `CryptMotion.cpp`.

| Parent | Marker or pivot |
| --- | --- |
| Torso | `chest` (5, 0, 41), `head` (5, 0, 72) |
| Head | `eyes` (8.5, 0, 0.75), jaw at the origin with 0–18° opening |
| Belt | Key swing pivot (10, −13, 3) |
| Each wrist | `left` or `right` palm (0, 0, 6), fingers along local +Z |

On the striking side, `hand` follows the palm, `weapon` the wrist and `tip` the fingertip (−3.3, 0, 17). `shield` follows the opposite palm. The shove switches sides.

Weight the two hem panels independently to the thighs. Give the keys a separate swing control. Check the crouched rise, the 96 cm walking cycle, the two-handed grab and the backward fall for slipping soles, exposed joints and keys passing through linen.
