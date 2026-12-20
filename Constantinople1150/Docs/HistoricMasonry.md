# Walls of First Hill

The campaign distinguishes the earlier church fabric, a possible later repair in the service yards, palace masonry, the working bakehouse and the fictional crypt. The full-city study keeps its previous plates. All new colour, relief and packed masks are original procedural work. The studies below supply measurements and comparisons. No illustrations, photographs or scanned surfaces enter the game.

## What the evidence supports

* **B, Hagia Sophia.** The [European Council of Civil Engineers conservation account, July 2018, p. 22](https://arhiv.izs.si/fileadmin/dokumenti/ecce/ECCE-E-journal-16-Julij-2018.pdf#page=22) reports sixth-century wall units of 380 × 380 × 45–50 mm and changes in later repairs. The main bond sets 11 nominal faces about 380 mm wide and 48 mm high across the existing 4.52 m plate. [Moropoulou and colleagues, 2002, p. 2 of the PDF](https://www.emccement.com/pdf/HS_Earthquakes_2002.pdf#page=2) describe Van Nice’s 1949 dome rib sample with 50 mm brick and a joint 1.1 times as thick. A 103 mm pitch gives a substantial bed of lime and crushed brick. Extending that proportion to the church walls is an interpretation. The narrower head joints and darker patches along openings continue the two distinct UV scales of the [church envelope study](HISTORICAL_SOURCES.md#the-church-envelope-and-the-review-of-18-december).
* **B/C, dome base.** [Lethaby and Swainson, pp. 155–156](https://www.gutenberg.org/cache/epub/66302/pg66302-images.html) record 27 × 9 × 2 inch brick at the base. The window ring shows long faces and short ends from these dimensions. The distribution, the dating of individual repairs and which faces were visible in 1150 remain uncertain. Existing lead and marble remain in place.
* **C, later technique.** [Ulukaya and colleagues, 2017, p. 209](https://pp.omikk.bme.hu/ci/article/download/8868/7183#page=1) studied foundations of a probable chapel at Üsküdar across the Bosporus. Their 250 × 250 × 25 mm bricks and 45–55 mm mortar beds provide a comparison for a technique associated with the later eleventh to late twelfth centuries. A recessed course lies under the thick bedding. A few breaks reveal part of that course in seven ancillary precinct models. This placement is conjectural. No work on the Justinianic body uses that setting.
* **B/C, palace.** Ward-Perkins’s early Byzantine substructure observations, summarized in the [University of Edinburgh study, §3.2.2](https://era.ed.ac.uk/server/api/core/bitstreams/3c5e947e-2920-47ab-b31a-08384bda4378/content#page=51), support reused grey limestone, lime mortar with crushed clay and small pebbles, and thick bedding. Applying those materials in bands to the enclosure and varying the firing in the service bays are design choices.
* **D/E, surface treatment.** The skim coat around the court, the exact colours, chisel marks, repairs, weather, bakery firing and salt in the crypt are artistic choices. The crypt is a game location. No excavated structure or dated repair is claimed for it. The public [survey notes](HISTORICAL_SOURCES.md) cover the uncertainties in visible church cladding.

## Applying and checking the work

[historic_masonry.register(world)](../District/Tools/historic_masonry.py) returns a dictionary of original model names and their existing surface slots mapped to First Hill materials. Only the campaign caller installs these overrides. Registration adds the needed material recipes and preserves each source multiplier, weathering flag and metre scale. No actor, collision, mesh or UV is rewritten.

**Reading the dimensions.** The plate gives nominal face widths. The original meshes use a planar horizontal projection on some oblique wall facets, particularly at the dome drum and sanctuary. In the development scene, a metre along the wall can cover as little as 0.71 m on the texture’s U axis. A brick can therefore appear about 41% wider on a diagonal facet. The course height stays at the intended scale. The audit checked the vertical coordinate against elevation across all 190 assigned slots on near-vertical triangles larger than 0.02 m² and taller than 0.20 m. Review the drum and sanctuary at an oblique angle before deciding whether to adjust these coordinates.

The bakehouse uses only its old brick because its red brick includes the oven floor. The crypt uses only the entry, flight and chamber wall and vault slots. The carving, wet paving and inlays remain separate. The church and palace lists are explicit. A model with a similar name receives nothing by default. The recipes leave all marble, gold, mosaic, glazing, civic floors, timber, sculpture and special palace bonds intact.

[Masonry generation](../District/Tools/masonry_craft.py) emits nine sets at the existing 4.52, 4.184 and 2.88 metre repeats. Seven are 2048² and two are 1024². The wall colour is sRGB. Tangent normals and packed occlusion, roughness and metal are linear. Fifteen material variants reuse these maps. A cold source bake and the lighting proof need about a minute each on the development machine.

Run from the project folder against a campaign scene with the original named slots available.

```powershell
python -X utf8 -B District/Tools/masonry_check.py --proof
```

The source check on the First Hill development scene covered 88 models, 190 slot assignments and 27 maps. It verifies repeat closure, channel format, normal length, seam continuity, original records, exclusions and repeatable registration. The optional `District/Checks/Campaign/MasonryProof.png` compares fresh samples at a common width of 1.50 m. This is an offline lighting proof. Unreal import, in-scene lighting and packaged review belong to the combined campaign build.
