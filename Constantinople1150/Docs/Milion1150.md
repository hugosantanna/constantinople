# Milion at the head of the Mese

**Regia · Architectural interpretation for about 1150 · 21 December 2026**

As you approach from the shops, the western arch frames the way into the Augustaion. Look up past the lamp. Four curved triangular vaults carry a smaller dome lined with blue and gold mosaic. Stone paving leads back out to the side streets. Walk back from the Augustaion to see the imperial pair above the east arch.

The street and First Hill share the same monument. The [district model](../District/Tools/world.py) builds it during the Forecourt stage through [forum.py](../District/Tools/forum.py), [arcades.py](../District/Tools/arcades.py) and [milion_arch.py](../District/Tools/milion_arch.py). The separate city study retains its schematic model.

## How old would it look in 1150?

**The Milion predates Justinian’s Hagia Sophia.** An early fifth-century inventory, the *Notitia urbis Constantinopolitanae*, names the Golden Milestone in Region IV. [John Matthews, *Two Romes*, chapter 4](https://doi.org/10.1093/acprof:oso/9780199739400.003.0004), identifies the golden four-way arch in its citywide tally with this milestone. His note 77 records Albrecht Berger’s alternative identification with another arch farther along the Mese. The inventory establishes the marker more securely than it establishes the building’s form.

[Justinian’s Hagia Sophia](https://projects.mcah.columbia.edu/medieval-architecture/pdf/medarch_constantinople.pdf#page=7) dates to 532–537. Its predecessors were dedicated in 360 and 415. The Milion’s founding date relative to the first church remains open. A Constantinian origin is plausible, although [Treccani’s review of the texts](https://www.treccani.it/enciclopedia/costantinopoli_%28Enciclopedia-Costantiniana%29/) finds no explicit attribution. The junction itself belonged to the older Roman street layout.

The [annotated Suda](https://www.cs.uky.edu/~raphael/sol/sol-entries/mu/1065) describes changes to the vault decoration centuries before 1150. Thirty-one years after our setting, [Niketas Choniates, *Annals*, trans. H. Magoulias, p. 132](https://www.cristoraul.org/BYZANTIUM/1118-1207-City-of-Byzantium-Annals-of%20Niketas-Choniates.pdf#page=168), recounts soldiers taking up positions atop the monumental arch during the fighting in 1181. This supports a substantial structure near our date. How much earlier fabric it retained remains unknown.

**How to read the model.** Follow a tall fluted shaft up to its white capital. Two tiers of acanthus leaves turn out beneath the corner scrolls. The full entablature projects 28 cm over that shaft before returning to a recessed span above the keystone. A useful comparison is Rome’s [Arch of Constantine](https://www.rct.uk/collection/910780/arch-of-constantine-rome), dedicated in [315](https://colosseo.it/en/restauri/the-maintenance-of-the-arch-of-constantine/). Its warm yellow shafts, white Corinthian capitals and projecting stone courses inform this late antique civic design. The analogy supplies neither an elevation nor a builder for the Milion. On the northern approach a missing plate exposes two fixings. This and the repaired stonework below suggest long use. Both are conjectural.

## What the sources support

| Feature | Confidence for this reconstruction |
| --- | --- |
| Junction west of the Augustaion, near Hagia Sophia and the Basilica Cistern | **B.** [The Byzantine Legacy](https://www.thebyzantinelegacy.com/milion) describes the location, road measurements and ceremonial use. [Treccani, section Il Μίλιον e la Basilica](https://www.treccani.it/enciclopedia/costantinopoli_%28Enciclopedia-Costantiniana%29/) discusses the meeting of streets and uncertainties over when the monument was built. |
| Great arch, vaulting and four fronts | **B for arches, C for the square arrangement.** The [annotated Suda, μ 1065](https://www.cs.uky.edu/~raphael/sol/sol-entries/mu/1065) discusses Niketas Choniates’ references to a large arch and to arches in the plural. Its notes distinguish later twelfth-century evidence from earlier accounts. A four-sided arch is a strong candidate. None of these texts gives a complete elevation. |
| Marble and gilding | **C.** The scholarly commentary accompanying the Suda entry describes a marble arch and gilded roof. We use pale revetment, gilded sheets over the dome and lead on the slopes below. The underlying metal, the extent of the gilding and its condition in 1150 remain uncertain. |
| Constantine and Helena with a cross | **A for the literary association, E for survival and exact arrangement in 1150.** The Suda associates both figures, a cross and a Tyche with the Milion. Its editor notes the ambiguity of their positions. [Natalia Teteriatnikov, 1995](https://doi.org/10.12681/dchae.1153), pp. 169–188, discusses the later iconography of the pair flanking the cross. The two bronze figures, their gestures, dress and position above the Augustaion approach are an original interpretation. |
| Vault decoration | **B for earlier changes, D for the visible design.** Accounts of church councils and their replacement with Hippodrome scenes belong to earlier periods. We have no secure record of which scenes survived in 1150. The radial mosaic, coffers, leaf sprays, coloured stone, pavement rosette and lamp are design choices. |
| Paired columns, dimensions and cap | **D/E.** The paired orders and ribbed cap respond to the modern [reconstruction by Greek Strategos](https://commons.wikimedia.org/wiki/File:Milion_of_Constantinople_reconstruction.pdf) shown on the [Milion page](https://en.wikipedia.org/wiki/Milion). Its approximate 14.6 m width serves as a scale comparison. Here the outer cornice spans 14.6 m. The arch span, structure and decorative programme are independently drawn. |

Reports collect statues from different dates. Their combined lists cannot establish which pieces still stood together in Manuel I’s reign. This pass leaves the Tyche, chariots, nearby equestrian monuments and later imperial family groups unresolved. The level pavement keeps the crossing open. Its central inlay evokes the start of the routes without inventing a surviving inscription, a list of distances or a freestanding block on the traffic line.

## Position and alignment

The [city study](../City/Source/geography.py) uses an azimuthal equidistant projection centred on 28.98° E, 41.008333° N. Rotate district XY by +33.5° to get metres east and south. The game’s floor centre **(−128, 116, −0.381)** becomes **(−170.762, 26.083)**, 0.252 m from the rounded study anchor **(−171, 26)**. The corresponding modern position is approximately 41.008098° N, 28.977970° E. This numerical precision lets us compare the software models. Archaeological uncertainty is much greater.

| Reference | Relation to the game centre |
| --- | --- |
| [Modern mapped marker](https://mapcarta.com/N1908677124), OpenStreetMap contributors, node 1908677124 | About 5.23 m away at the published rounded coordinates. It falls inside the platform and under the cornice. |
| [Milion article coordinates](https://en.wikipedia.org/wiki/Milion) | About 5.90 m away, also within the platform. |
| [Wikidata Q1187329](https://www.wikidata.org/wiki/Q1187329), local CC0 survey snapshot | About 10.12 m away. The snapshot and the mapped marker differ by several metres. |
| [Basilica Cistern centre](../District/Tools/basilica_site.py) | 34.2 m away, about 4.1 m west and 34.0 m north. The playable service door is an invented access. |
| [Augustaion centre](../District/Tools/forum.py) | 88.36 m away, about 77.8 m east and 41.9 m south. |

The excavation near the Ottoman waterworks identified masonry generally associated with the Milion. One major alternative matters for placing it. [Luke Lavan, *Public Space in the Late Antique City*, 2021](https://doi.org/10.1163/9789004423824), vol. II, discussion of the lower Mese and the Milion sondage, reinterprets the excavated pier and parallel foundations as part of a street portico. The stone on display cannot establish the exact centre, orientation or span of the tetrapylon. We retained the centre already shared by the two project surveys.

The [Mese](../District/Tools/street.py) approaches on a heading of −16.15° in district axes. The line to the [gate](../District/Tools/precinct.py) at (−98.089, 115.125) heads −1.676°. The intervening arch runs at −6°. At the columns 6.635 m from the centre the incoming line crosses 1.188 m from the western opening’s centre and the outgoing line crosses 0.502 m from the eastern opening’s centre. Both fit within the 3.329 m clear half-width. The axis change is visible in the sightline down the street.

## Dedicated civic finishes

The following details are artistic choices for this crossroads. The inner faces of the piers expose broad courses of stone with chipped edges, recessed joints and occasional bronze dovetail repairs. Runoff marks follow the joints, salt gathers at the foot and traffic abrades the staggered paving slabs. Twenty carved flutes catch light on each warm amber shaft. Pale marble capitals, a patinated bronze fascia and a low bronze marker keep the road legible. The imperial group retains its form with a separate cast bronze finish.

The first version of the roof repeated a small patch of green patina across a flat bronze surface. The new dome rests on a ring of jointed marble. Its metal sheets narrow as they rise. The lower roof has 64 sloping bays with folded edges that drain into a gutter behind the stone curb. A pair of outlets opens on each face. We used [Oleksandra Kolomiiets on medieval Byzantine roofing](https://ethnic.history.knu.ua/en/2022/66/11) for comparison. Her examples concern churches. The falls, joints, gutter, stone curb and use of lead here are design decisions. The Suda itself describes the statues. The reference to gilding comes from the modern editorial note.

Forecourt registers eleven [texture recipes](../District/Tools/milion_finishes.py) through the existing district material cache. Resume from `Mese` to rebuild the finishes. Each recipe generates base colour, a tangent-space normal and a packed occlusion, roughness and metallic map. Marble, pier stone, road flags and both types of roofing sheet use 1024 px square maps. Fluted stone, bronze, casting and gilding use 512 px. The two vault glass finishes use 256 px. The separate hanging lamp remains a shared prop.

## Repeatable checks

Use `python -B -X utf8 Tools/milion_check.py --prepared .` from a baked District folder with the review routes. Without `--prepared` the check works from source and omits the generated route comparisons. It constructs geometry and tests all eleven material recipes in memory and leaves the scene files untouched.

Before the district joins, the source check measured 183,740 triangles in `Milion`, 6,856 in the reusable `MilionOrder` and 7,800 in the revised `Milion_Body` collision proxy. All three meshes passed the winding and finite-value checks. The two art meshes use only dedicated finishes. Eight instances of `MilionOrder` replace the former `MarkerRose` and `MarkerWhite` columns here. Other sites retain their original columns. Upward probes saw an underside at all 969 art and 4,173 collision samples. Collision follows the lead sheets and stepped base of the dome. The central platform remains 16.2 m square at collision grade. The crown reaches 16.017 m above the project datum, compared with 17.853 m before.

| Walk | Previous nearest collision | Revised nearest collision |
| --- | ---: | ---: |
| Headway, Mese to Augustaion | 1.668 m | 1.949 m |
| BasilicaApproach, diagonal towards the cistern | 0.699 m | 1.101 m |
| Zeuxippos, south towards the well | 2.759 m | 3.205 m |

The table measures horizontal distance from the scripted centreline to this monument’s proxy through 2.6 m above its pavement. It excludes moving people and other buildings. Run the same paths in the packaged city. Check rider and third-person camera clearance, the folds against daylight and the hanging light after dusk.

For visual review use the Mese at (−154.7, 123.7, −0.45) with pitch 11°, yaw −16.1° and horizontal field 61°. Look up from (−130.5, 115.98, −0.38) at 69°, 6°, 91°. View the group from (−107.2, 126.7, 3.9) at 20.2°, −153.5°, 51°. Widen to 88° and lower the pitch to 3.6° for the full profile.

The geometry and eleven texture families are original procedural work. Linked texts and diagrams are references. No third-party drawings, meshes or textures were imported for this revision.
