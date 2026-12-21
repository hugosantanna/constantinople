# Great Palace · Marble at the water

This is a First Hill development study for the surface city. Street and waterfront work stays separate from the dungeon run.

## Texture pass

[Six surface recipes](../District/Tools/marmara_stone.py) produce an sRGB base colour, a tangent normal and a linear occlusion, roughness and metal mask for each finish. Five sets are 2048 px square. The carved band uses 1024 px. The support walls use alternating stone and brick beds. Individual [projecting blocks](../District/Tools/palatine_dress.py) use a separate limestone surface with local UV offsets, broken outlines and varied depth. Simple proxies keep feet off the bevels. Each large face shares one mesh with its neighbours.

| Surface | Repeat in metres | Intended use |
| --- | --- | --- |
| PalatineBlock | 2.2 × 2.2 | Individual blocks and heavily worn faces |
| PalatineBond | 5.76 × 3.20 | Recessed bays, garden and office walls |
| PalatineVein | 2.6 × 2.6 | Marble jambs, capping and sills |
| PalatineVine | 1.44 × 0.36 | Relief, leaves and drilled rosette centres |
| BoukoleonPlinth | 4.8 × 2.0 | Quay skirt with the waterline at V 0.625 |
| BoukoleonQuay | 2.4 × 2.8 | Sixteen marble slabs |

### Evidence

* **B**. D. Heher, [The Harbour of the Bukoleon Palace](https://books.ub.uni-heidelberg.de/propylaeum/catalog/view/911/1531/96877#page=14), especially the section on the harbour basin, describes work in limestone, rubble and brick mortar and marble paving of about 60 × 70 cm. The excavated phases do not establish a complete surface for 1150.
* **B**. E. Bolognesi Recchi Franceschini, [The Great Palace 1999](https://ukaas.ktb.gov.tr/Eklenti/130225%2C19arastirma1pdf.pdf?0=#page=159), reports marble openings, the landing stair and the terrace by the sea. Keep those features legible as separate elements.
* **C and D**. The contrast between repaired courses, exposed salt, cut stone and a drier upper court is interpretive. All course counts, relief motifs, drill holes, specific repairs and wear are original design decisions. No monument scan, church skin or game art enters the recipe.

### Repeatable review

In the First Hill tool directory run `python -B marmara_stone_check.py` after generating the textures. Add `--scene ../Checks/Campaign/Scene` to verify every binding after both the court and the waterfront have been built. The checks cover repeat boundaries against neighbouring gradients, output independent of strip length, tangent length, nonmetallic surfaces and a roughness change at the waterline.

Compare the Tribunal from game XYZ (−11.3, 228, 1.32) looking at (−7.77, 224.3, 1.10) with 57° horizontal field of view. The garden wall is at (15.2, 241.2, 1.19) looking at (11.43, 244.24, 0.65) with 59°. Check the relief under oblique light and walk the opening from both sides. Offline views test geometry and materials. Test the imported world for texture streaming, collision, animated residents and lighting.
