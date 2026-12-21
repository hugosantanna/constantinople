# Justinian in the Augustaion

First Hill uses **version C, the coin helmet**, selected on 21 December 2026. Claude (Fable) modelled a round helmet, low plume, pearl diadem and hanging pearls at the temples. The face stays open. The right forearm rises slightly, palm down, with the index finger lifted. The change is confined to the First Hill overlay. The full city keeps its original statue.

## Evidence and interpretation

[Procopius, *Buildings* I.2.5–12](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Procopius/Buildings/1B%2A.html) describes a helmet with a plume, an eastward gaze, a raised left foreleg, an extended right hand and a cross on the globe in the emperor’s left hand. The [English translation in *Of the Buildings of Justinian*](https://www.gutenberg.org/cache/epub/65404/pg65404-images.html) gives the same features. The [historical register](HISTORICAL_SOURCES.md) grades these broad features B. The sixth-century account leaves the monument’s condition in 1150 uncertain.

The helmet’s form is a **grade C comparison** with imperial coin portraits. Claude cites [Harvard Art Museums 1951.31.4.312](https://harvardartmuseums.org/collections/object/145086) in the workshop notes. The [Ashmolean’s Constantinople solidus HCR6337, dated 542–552](https://hcr.ashmus.ox.ac.uk/coin/hcr6337), independently records a plumed helmet and diadem with pendants. The coin depicts the globe in the emperor’s right hand. For the monument the pose follows Procopius instead. The plume’s profile, pearl arrangement, clothing, likeness, scale and finish are reconstructed (C/D). The references for the gesture and face were the Capitoline equestrian Marcus Aurelius and the San Vitale mosaic.

## Source and import

Claude modelled the horse, regalia, clothing, metal finish and pose for this project. The rider incorporates the [CC0 MakeHuman / MPFB2 body](../District/Art/PublicDomain/Body/source.json) credited in [CREDITS](../CREDITS.md). The bake reads the compact [JustinianRider.npz](../District/Art/Shared/Augustaion/JustinianRider.npz) directly from Git LFS. No reference photos or workshop files are required.

The workshop’s plain export name identifies version C. The older `JustinianRider_helmet_raw.npz` is version B with a transverse crest. The previous compact asset and recipe remain in project history. The converter rejects both B and the alternate crown.

| Version C input | Bytes | SHA-256 |
| --- | ---: | --- |
| Workshop `JustinianRider_raw.npz` | 8,598,683 | `38dba3df8782baf70d5a2a2cdb1475a0c2d83b71a4ae4f1b47cc2d96ffde34a8` |
| Campaign `JustinianRider.npz` | 4,986,318 | `e3bc95cf5eb0a79a605d80af0e497b79ebc3163735d49f7b1bc7f8a2506e4389` |

To verify the compact input from the artist’s local archive, run the following in District/Tools with an unused output filename.

~~~powershell
python -B justinian_rider.py ../../../Work/JustinianRider-Claude/export/JustinianRider_raw.npz test-rider.npz
~~~

The converter checks the raw SHA-256. It preserves all 185,823 vertex positions and 366,271 triangle index triples, stores signed 16-bit normals and packs linear colour and patina into four bytes per vertex. A direct comparison with B matched 154,534 positions and 306,724 complete triangles outside the head region, including the approved arm and fingers. Claude’s finish pass recalculated local patina in C. The bronze retains the same colour range and single UV chart for tangent construction. Vertex alpha controls roughness from 0.34 to 0.82 and metallic response from 1.00 to 0.22.

## Placement and validation

The campaign swaps the single combined mesh before attaching the civic fittings. The uncut study supplies the original column, marble slab and separate stair collision. The sculpture retains the workshop scale of 2.37 and the survey’s east direction at −33.5°. The socket in city metres is (−56.786, 104.720, 36.345). The low plume rises 6.402 m above the slab. Three hooves bed about 3 cm into the marble and the left foreleg clears it by 72 cm.

Run these commands in District/Tools after baking First Hill.

~~~powershell
python -B justinian_check.py
python -B relief_check.py
python -B relief_proof.py
~~~

The checks cover the actor count, unchanged pedestal and stair collision, original 144 garlands, both hands, orientation, hoof contacts, material, UVs and winding. `justinian_check.py` compares the non-head positions to a digest from version B, independent of the new vertex order. The standard mesh writer rejects 3,789 negligible or zero-area faces. The finished mesh has 362,482 sculpture triangles and 31,260 support triangles, for 393,742 total. The proof script produces a CPU-lit study named `JustinianRider.png`. Inspect the in-game view separately for lighting and distance detail.
