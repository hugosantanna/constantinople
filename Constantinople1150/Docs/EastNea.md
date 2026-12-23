# Nea Ekklesia and the Mesokepion

The [East Gardens](EastGardens.md) walk crosses a fountain court, passes through the narthex and opens into a four-column church. Stand beneath the ring of lamps and look up to see the central image. The four smaller domes rise over the corners. Go out through a side door and follow the garden walk past the apses. The stair in the south portico gives a second view of the courtyard.

## Evidence and choices

The descriptions span centuries. Confidence in the arrangement under Basil I is higher than confidence in the precise condition of the church, fountains and garden in 1150. The game keeps an active church here. Its pin belongs to the project’s palace study. An exact archaeological footprint, elevation and measured plan remain uncertain.

| Grade | Historical basis | Reconstruction |
| --- | --- | --- |
| B | [A. I. Komech, *Architecture of the Late 10th – Mid-11th Centuries*, pp. 4–5](https://hra.sias.ru/upload/hra/hra_t1_pp_109-177_arhitektura_konza_X_ser_XI_vv_eng.pdf#page=4) discusses the dedication in 880, five gilt copper domes, western atrium, saints in the north portico and a two-storey southern gallery. | The church has a separate windowed drum and curved shell under each crown. The north arcade carries portraits. The two-storey arcade opens toward the sea side of the terrace. |
| B | [The *Vita Basilii* passage translated by Cyril Mango, reproduced in Federica A. Broilo, *Fountains for Ablutions*, pp. 15–16](https://www.academia.edu/336466/BROILO_F_A_2009_Cleanses_the_sins_with_the_water_of_the_pure_flowing_font_Fountains_for_Ablutions_in_the_Byzantine_Constantinopolitan_Context_) distinguishes the two western fountains by material and sculptural subject. | Carved serpents wrap the southern porphyry basin. White columns support its pinecone. The north has a white cone, a pale approximation of the Sagarian stone mentioned in the text and water spouts cast as cocks, goats and rams. The drinking cups stand dry. |
| B | [Komech, pp. 4–5](https://hra.sias.ru/upload/hra/hra_t1_pp_109-177_arhitektura_konza_X_ser_XI_vv_eng.pdf#page=4) discusses multicoloured wall marble, animal and geometric floor work, silver, niello, enamel, the sanctuary screen and altar. | Paired marble panels, silver waterbird inlays, a raised sanctuary and an open templon carry the material contrast. All designs and images are original interpretations. |
| B–C | [Holger A. Klein, *Sacred Relics and Imperial Ceremonies at the Great Palace*, pp. 12–14](https://arthistory.columbia.edu/sites/arthistory.columbia.edu/files/content/faculty/pdfs/klein/Sacred-Relics-and-Imperial-Ceremonies.pdf#page=12) distinguishes the Nea and Pharos and reviews ceremonies and later pilgrim reports. | Lamps, candles and a furnished altar support worship. No particular relic, historical visitor, routine or unrestricted public access to the sanctuary is asserted here. |
| C | Komech infers a cross-in-square church with subsidiary domes above the corners. The east garden lay between the porticoes toward the playing ground. | The four-column layout, three apses, vault transitions and scale are a design hypothesis. Only a compact part of the Mesokepion is shown. The continuation to the playing ground and the historical palace connection at the upper gallery remain outside this study. |
| D | The precise hydraulic system, dimensions, survival of both water displays in 1150 and planting schedule are unknown. | The basin sizes, animal counts, jet trajectories, garden beds, figs, cypresses, flowers, shelter, working pots, benches, terrace and its four entrances are design choices. The fountain jets and droplets are static geometry. The projecting western doors stay open. |

Broilo also discusses a later transfer of a serpent basin from the palace gardens under Andronikos I and a possible surviving counterpart. That identification is uncertain. We have used the earlier description for the Nea and have assigned no excavated dimensions to the basin.

The [fountain comparison](EastSpouts.md) separates these animal spouts from the bronze lions described at the Sigma and records the water and clearance checks for both courts.

## Integration

Use [east_nea.build(world)](../District/Tools/east_nea.py) after palace materials and Marmara stone are available. The new components use the `FH_EastNea` prefix. The architecture, icon geometry and furniture use the district material library. The planted areas also instance existing city trees and ferns.

The centre of the nave is **(167, 514, −15)** in world metres. Local X points east along **(+0.834, −0.552)** at yaw −33.5°. Local Y points south. [location(x, y, z)](../District/Tools/east_nea_order.py) applies the rotation and floor datum. All entries have a 5.652 m clear collision opening at Z −15. Their world centres are west (127, 514), north (166, 473), east (199, 492) and south (157, 546). District links meet those coordinates.

`east_nea.walks()` supplies sixteen named routes with explicit XYZ points. The endpoints at the four landings start 3 cm inside the terrace. `NeaWest` goes through the central doors, `NeaCrossing` joins the lateral doors, and `NeaBema` climbs two 0.134 m steps to the sanctuary floor at −14.732. `NeaSeaGallery` ascends 27 treads over a collision ramp to −10.32. `NeaUpperPortico` passes the stair opening on the church side. The two garden routes run on opposite sides of the planted beds.

| Use | World position in metres | Direction or role |
| --- | --- | --- |
| Western entry | 156.159, 521.175, −15 | Look east to the altar |
| North and south water audio | 148.146, 520.483, −14.28 and 153.666, 528.822, −14.28 | Independent emitters |
| Congregation | 166.170, 516.588, −15 and 165.149, 513.516, −15 | Face yaw −33.5° |
| Officiant | 172.266, 510.874, −14.732 | Inside the screen |
| Candle tender | 169.988, 503.819, −15 | North chapel |
| Gardener | 181.798, 506.644, −15 | By the garden channel |
| Nave camera | 160.762, 518.417, −13.35 | Yaw −34.5°, pitch +10°, FOV 94° |
| Dome camera | 164.331, 515.059, −13.1 | Yaw −24.7°, pitch +76.5°, FOV 93° |
| Western elevation camera | 136.285, 534.450, −3 | Yaw −33.65°, pitch −5.52°, FOV 71° |

The district owns resident schedules and sound. These positions are suggested anchors for integration.

## Checks

An isolated CPU build tested the sixteen named walks and twenty-five independent approaches, circulation and standing checks against both visible and collision geometry. Each pass used 30,300 samples at intervals of at most 4.3 cm, with overhead rays and horizontal clearances at several heights. All 41 checks passed on each model. The 5 m perimeter walk and four 5.5 m landing approaches cleared the prescribed test widths. The narrowest checked upper bypass cleared 0.525 m sideways in visible geometry and 0.531 m in collision. The screen passage had 2.752 m collision headroom.

The terrace and all placed meshes stayed within X 127–199 and Y 473–546, with Z from −27.503 to +6.747. The historical ground survey and installed campaign geometry were checked below the deck. The isolated build used 30 generated meshes, 270,222 distinct generated triangles and twelve light entries. Placed visual geometry including existing vegetation totalled 1,425,659 triangles, with 25,394 collision triangles. Material checks passed. No degenerate faces were detected.

CPU sightlines and mesh checks establish local geometry. The district build still needs to verify linked approaches, streaming, character movement, night lighting and performance in the engine.
