# The hare and the peacock

The East Gardens repair exposes a piece of an older palace pavement. A hare rises toward a low bunch of grapes while a peacock approaches from the other side. A goldfinch balances on a twig. A second bird appears in the acanthus scroll beside the viewer.

## Evidence

- **A for the surviving technique.** The [Great Palace Mosaics Museum](https://muze.gov.tr/muze-detay?DistId=MOZ&SectionId=MOZ01) describes small pieces of limestone, fired clay and coloured stone averaging about 5 mm. The museum identifies a white marble ground set in a fish-scale pattern and outlines around the figures. The recipe follows these changes of direction in the courses.
- **B for the architectural sequence.** The [peristyle survey and scene inventory](https://www.thebyzantinelegacy.com/mosaic-museum) describes a later Proconnesian marble floor covering the mosaic, an inhabited scroll, animal vignettes and hare scenes. Dates for the covering vary. [David C. Parrish](https://www.persee.fr/doc/efr_0223-5099_2005_act_352_2_8441) places the work in the wider context of early Byzantine figural art. The identity of this palace hall remains disputed.
- **C for a visual parallel.** A [fifth-century Syrian pavement in Cleveland](https://www.clevelandart.org/art/1969.112) combines a peacock and a grape harvest. It supplies a comparison for two motifs in another region. Its interpretation and its layout belong to that object.
- **D for this design.** The encounter, both finches, the vine and olive leaves, the acanthus folds, the palette, the fractures, the square's dimensions and its temporary exposure during work in 1150 are artistic choices. The artists' working drawing is original to the game. No photograph, tracing or museum image enters the texture.

## Integration

Register the material once in the First Hill build, then place one section under the raised or missing marble slabs. The visible repair can be smaller than the drawing.

~~~python
import east_tesserae
report["pavement"] = east_tesserae.register(world)
east_tesserae.lay(frame, x=0., y=0., z=.006)
~~~

The origin is the centre of the 3.2 m square in a unit-scale mason.Frame. Local +X points right. The acanthus lies at local +Y. Set the surface elevation relative to the bedding. The helper adds two upward-facing triangles. The supporting floor owns collision.

Use bounds=(u0, v0, u1, v1) to expose a smaller rectangle. Each crop retains its position and scale relative to the same centre. The figures meet at approximately (0.51, 0.34) in UV space. The scroll begins at V=0.769. Keep a single composition, with the later pavement concealing its edges.

## Material and proof

The PalaceTesserae recipe generates three 2048 × 2048 maps through the district cache. C contains colour, N contains tangent-space normals and M contains occlusion, roughness and a black metal channel. Each stone has its own tone, bedding height and tilt. The contour courses follow the drawing. Arcs of smaller and larger radii take different numbers of stones. In the initial CPU proof the 10.24 m² field contained 337,177 distinct cell IDs, equivalent to a 5.51 mm average square pitch including joints. That is a property of this reconstruction.

From District/Tools, run the following after the First Hill bake.

~~~powershell
python -B east_tesserae_check.py --textures ../Art/Textures --scene ../Checks/Campaign/Scene --proof ../Checks/Campaign/Mosaic
~~~

Omit the scene and texture arguments for an independent recipe check. The checks cover normals, winding, scale, partial reveals, colour contrast, material channels, actual map bytes and any scene mesh using the surface. The optional proofs show the complete artwork, a standing view from 1.65 m and a close study of individual courses. These CPU renders isolate the material. The reported area measures the triangles before any overlap with the marble slabs. In the game, confirm the amount of exposed floor after the slabs, tools, workers and lighting are in place.
