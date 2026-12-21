# Justinian in the Augustaion

First Hill uses version B of Claude (Fable)’s horse and rider, exported on 20 December 2026 at 23:47 local. The artist’s 23:50 handoff identifies this as the revision with a gently rising right forearm, palm down and index finger slightly lifted. The alternate crown and the original uncut city study remain available separately.

## Evidence and interpretation

[Procopius, Buildings I.2.5–12](https://penelope.uchicago.edu/Thayer/E/Roman/texts/Procopius/buildings/1B%2A.html) describes a helmet, an eastward gaze, a raised left foreleg, an extended right hand and a cross on the globe in the emperor’s left hand. This is the reason for choosing the helmeted variant. The passage describes the sixth-century monument. Its precise condition in 1150 is uncertain.

The project rates those broad features B. As in the [historical register](HISTORICAL_SOURCES.md), details of costume, plumage, likeness, scale and finish are reconstructions (C/D). The transverse crest is an interpretation. Claude used the Marcus Aurelius equestrian statue as a comparison for the gesture and the San Vitale mosaic as a reference for the face.

## Source and import

Claude modelled the horse, regalia, clothing, metal finish and pose for this project. The rider incorporates the [CC0 MakeHuman / MPFB body](../District/Art/PublicDomain/Body/source.json) credited in [CREDITS](../CREDITS.md). The only new binary input is [JustinianRider.npz](../District/Art/Shared/Augustaion/JustinianRider.npz) in Git LFS. The bake reads it directly. No reference photos or workshop files are required.

To verify the compact input from the artist’s local archive, run the following in District/Tools with an unused output filename.

~~~powershell
python -B justinian_rider.py ../../../Work/JustinianRider-Claude/export/JustinianRider_helmet_raw.npz test-rider.npz
~~~

The converter checks the raw SHA-256. It preserves vertex positions and triangle indices exactly, stores signed 16-bit normals and packs linear colour and patina into four bytes per vertex. The bronze uses a single continuous UV chart for tangent construction. Vertex alpha controls roughness from 0.34 to 0.82 and metallic response from 1.00 to 0.22. Colour and patina need no texture sampler.

## Placement and validation

The campaign swaps the single combined mesh before attaching the civic fittings. The uncut study supplies the original column, marble slab and separate stair collision. The sculpture retains the workshop scale of 2.37 and the survey’s east direction at −33.5°. The socket in city metres is (−56.786, 104.720, 36.345). The helmet crest rises 6.524 m above the slab. Three hooves bed about 3 cm into the marble and the left foreleg clears it by 72 cm.

Run these commands in District/Tools after baking First Hill.

~~~powershell
python -B justinian_check.py
python -B relief_check.py
python -B relief_proof.py
~~~

The checks cover the actor count, unchanged pedestal and stair collision, original 144 garlands, both hands, orientation, hoof contacts, material, UVs and winding. The standard mesh writer rejects 1,477 negligible or zero-area faces. The finished mesh has 353,906 sculpture triangles and 31,260 support triangles. The proof script produces a CPU-lit study named `JustinianRider.png`. Inspect the in-game view separately for lighting and distance detail.
