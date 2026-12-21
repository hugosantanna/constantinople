# The Chrysotriklinos and the chapel of the Theotokos of the Pharos

## A walk through the lower palace

Enter from the north at the high court. The three arches just to the left lead through a short wing into the throne hall. The sixteen high lights help you find the centre. Face the throne, then turn back through the parted curtains and silver doors to find the water clock in the western porch, the Tripeton. In the next bay clockwise on the plan, look for the palace keys on a cushioned bench. In the next, look for the roses framed in silver.

Return to the throne and take the passage on its right. Two flights descend to the garden. At the foot of the second flight take the first long walk to the right. Follow the paving around the bend until the two low, tiled porticoes frame the white marble chapel. The covered porch opens into a vestibule. Beyond it, four green shafts mark the central space. Stand just inside the doorway to see the Mother of God above the altar. The side chambers have small closed caskets.

## What the evidence supports

These buildings represent a possible visit around 1150. The texts span several centuries. The labels below distinguish **A** for a directly described feature, **B** for a supported reconstruction, **C** for an analogy, **D** for a design choice and **E** for a conjecture.

* **A and B — Hall.** Later sources associate the sixth-century hall with Justin II and Tiberius. A post-Iconoclast programme placed Christ above the imperial seat. The tenth-century refurbishment provides a precedent for silver doors and the silver-framed garden of roses. The pattern, scale and position of that garden panel are new. [Nigel Westbrook, *Lux sacra palatia complet, lux urbis et orbis*, SAHANZ 33, pp. 710–718](https://www.sahanz.net/wp-content/uploads/Westbrook_lux-sacra-palatia-conplet-lux-urbis-et-orbis.pdf#page=5)
* **A and B — Ceremony.** The ceremonial accounts support eight vaulted spaces, an eastern apse, seven curtains, sixteen high openings, small alabaster lights, the western porch, connections to adjoining rooms, a steward’s bench for keys and a way out to the east. The northern side served officials and the southern side led to the private apartments. The probable breakfast-room association is less certain. The side wings show only thresholds and short sections of the adjoining suites. [J. Michael Featherstone, *The Great Palace as Reflected in the De Cerimoniis*, pp. 51–55](https://www.researchgate.net/publication/338739585_The_Great_Palace_as_Reflected_in_the_De_Cerimoniis)
* **E — Clock.** Featherstone allows for a clock or a sundial in the Tripeton. The header vessel, spout, receiving bowl, float indicator and level marks here illustrate one possible water-driven mechanism. The model is static. The dial has no connection to game time.
* **A and B — Chapel.** The shrine is attested by 769. A ninth-century description associated with Photios and the rededication around 864 informs the white marble façade, the image of Christ overhead and the praying Virgin in the apse. The reconstruction follows the small cross-in-square interpretation with three apses, a four-column core, narthex and atrium. The bust form and colours are original interpretations. The wider iconographic cycle is incomplete. [Georges Kazan, *The Church of the Virgin of the Pharos in Constantinople*](https://www.godscollections.org/case-studies/the-church-of-the-virgin-of-the-pharos-in-constantinople) and [Alexei Lidov, *A Byzantine Jerusalem*, pp. 72–74](https://hierotopy.ru/contents/PostedPapers_6_Lidov_ByzantineJerusalem_NarrativeJerusalem_2012_Eng.pdf#page=14)
* **B through D — Furnishings.** Descriptions of precious altar furnishings around 1200 inform the much simplified canopy, screened sanctuary and silvered columns. Their presence in this particular form in 1150 is uncertain. The chests remain closed, carry no invented inscriptions and identify no particular relic. The late descriptions cannot locate all the objects reliably. [Lidov on Mesarites, pp. 73–74](https://hierotopy.ru/contents/PostedPapers_6_Lidov_ByzantineJerusalem_NarrativeJerusalem_2012_Eng.pdf#page=15) and [Brad Hostetler on the evidence for the collection](https://ejournals.uni-muenster.de/byzrev/article/download/5975/6066/16028#page=1)
* **C through E — Site.** The sources put the chapel beside the hall on the lower palace terrace. Project atlas pins 10 and 11 are design controls. Their separation, the 4.10 m difference in level and the garden stairs between them adapt the scheme to campaign terrain. Exact footprints, door widths, walks, retaining walls, views, roof profiles, planting beds, fountains and the choice to keep these rooms accessible in 1150 remain interpretations. Neither structure uses a surveyed surviving plan.

## District controls

The district X axis points 123.5° clockwise from north. Both principal axes run toward geographic east at a local yaw of −33.5°. The throne stands at the eastern end and faces back toward the western doors. All coordinates are world metres. Heights are the ground or level required to stand at a point.

| Control | X | Y | Z |
| --- | ---: | ---: | ---: |
| Chrysotriklinos centre | 8 | 554 | −9.40 |
| Tripeton clock | −5.2859 | 567.9383 | −9.40 |
| Throne | 20.1330 | 545.9693 | −9.40 |
| Pharos centre | 90 | 571 | −13.50 |
| High north gate | 8 | 525 | −9.40 |
| South gate below the hall | 8 | 603 | −12.50 |
| Lower north gate | 90 | 525 | −13.50 |
| Lower south gate | 90 | 603 | −13.50 |
| East gate | 119 | 571 | −13.50 |

The five joins keep a clear six-metre lane. At either Y 543 or Y 578 the walks descend from X 37 to 43, cross a level landing at −11.45 m and descend again from X 47 to 53. Below the hall the broad stair at X 8 descends from Y 582 to 594. A short stair at Y 598.5 connects the two southern levels.

## Integration and review

[The entry point](../District/Tools/east_gold.py) is `east_gold.build(world)`. Register palace finishes and Marmara stone first. The module emits geometry, proxies and lamp positions. It leaves the full city, start, saves, dialogue and population ownership alone.

* `GATES` and `WALKS` contain exact route controls. `BASINS` marks the three garden basins and the atrium fountain.
* `RESIDENTS` gives eight short suggested paths. The first point is a suitable standing position. The keeper, steward, usher, clock attendant and guard are on the upper level. The gardeners, sacristan and attendant belong to the lower court. The module creates no NPCs.
* `CAMERAS` gives thirteen eye positions, targets and horizontal fields of view. Use `ThroneHall`, `Roses`, `Timekeeper`, `Atrium`, `Chapel` and `Shrine` for the principal inspection.

The standalone CPU check loaded the prior campaign palette and meshes with the new stone finishes. It tested twelve linked walks, eight resident paths, thirteen camera points and all five gate widths against both visible geometry and collision. All 104,689 samples within the parcel passed. The lowest sampled headroom was 2.96 m. Smooth collision slopes differ from individual visible steps by up to 0.15 m. The underlying terrain passed at 43,555 half-metre grid positions. Those checks cover this parcel in isolation. Engine lighting, player movement, navigation, surrounding geometry and performance require the integrated campaign test.
