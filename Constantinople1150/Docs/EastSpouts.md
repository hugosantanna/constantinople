# Water at the Sigma and Nea

From the curved walk at the Sigma, look through the central spray toward the Triconch. Two bronze lion heads stand along the straight side. At the [Nea](EastNea.md), the fountain court has a different arrangement. Bronze birds and horned animals surround the northern basin. A pair of carved serpents winds around the southern one.

## Evidence

The texts describe earlier buildings. We assume the installations could still be seen and used in 1150. Their precise condition and hydraulics remain uncertain.

| Grade | Account | Application |
| --- | --- | --- |
| B | [*Theophanes Continuatus* III.43, translated by J. Michael Featherstone, p. 178](https://www.academia.edu/37976134/Theophiluss_Margarites_the_Apsed_Hall_of_the_Walker_Trust) distinguishes the bronze Mystic Fountain of the Triconch on the open terrace, its silver rim and gilt cone, from a pair of bronze lion heads attached along the Sigma’s long side. | A gilt pinecone rises from the central bronze fountain. The two heads discharge separately. The account describes spiced wine at receptions. Ordinary water from the cone in this scene is a design choice. |
| B | [*Vita Basilii*, translated by Cyril Mango, quoted in F. A. Broilo, pp. 15–16](https://www.academia.edu/336466/BROILO_F_A_2009_Cleanses_the_sins_with_the_water_of_the_pure_flowing_font_Fountains_for_Ablutions_in_the_Byzantine_Constantinopolitan_Context_) places two fountains in the Nea’s western atrium. The northern rim carries bronze cocks, goats and rams around a pierced white stone cone. The southern porphyry basin has serpents and hollow white supports carrying another perforated cone. | All three species have separate castings with a pipe through the mouth or beak. The south jets leave the columns just below the circular support. |
| C | [A. Contadini and R. Camber, *Beasts that Roared*, p. 72, note 49](https://vcg.isti.cnr.it/activities/griffin/papers/contadini_griffin_2002.pdf#page=8) and [M. C. Carile, *The Imperial Palace Glittering with Light*, p. 115](https://www.researchgate.net/publication/260762501_The_Imperial_Palace_Glittering_with_Light_The_Material_and_Immaterial_in_the_Sacrum_Palatium) discuss both passages side by side. These discussions draw on the earlier accounts. | We model the lions as relief masks with open jaws following Featherstone’s reading. The long side is interpreted as the straight edge facing the semicircle. Its exact orientation, the mounts and their spacing are uncertain. |
| D | The available descriptions leave scale, water distribution, drainage and survival unresolved. | The stepped plinth, flutes, riser and catch bowls are original designs. Shallow troughs occupy the ends of two planting beds to keep the central walk dry. The older description of water filling the hollow of the Sigma does not establish these troughs. No flooded court, ceremonial distribution or wine service is simulated. |

## Placement and checks

The [Sigma](../District/Tools/east_sigma.py) keeps its original centre at (65, 484, −8.25), plinth radius of 4.063 m and central collision volumes. The [two masks](../District/Tools/east_spouts_lion.py) reuse a single casting and backing. Each assembly fits inside the original end of a planted strip. The [Nea fountains](../District/Tools/east_nea_water.py) retain their original footprint and collision. Their animal heads and the Sigma masks use a [shared method for cast profiles and streams](../District/Tools/east_spouts.py). The water jets, ripples and droplets are static geometry.

| Camera | World metres | Yaw, pitch, horizontal field of view |
| --- | --- | --- |
| Triconch and the two lions | 76.28, 484.32, −6.375 | −179.18°, +0.83°, 81° |
| Bronze basin and silver rim | 70.08, 487.408, −6.30 | −146.15°, −3.58°, 88° |
| Northern lion and receiving trough | 62.675, 472.896, −6.644 | +166.0°, −2.65°, 74° |
| Bronze ram at the Nea | 150.048, 522.790, −13.364 | −162.56°, −3.50°, 53° |

The isolated CPU audit screened 349,605 points across 159 district walks and 105 work assignments for proximity to the affected areas. It traced nearby ground, headroom and lateral clearance against visual and collision geometry at 2,620 samples plus 14 review points. The nearest sampled approach to the Sigma plinth left 0.896 m at the waiting matron. The Nea also passed its separate 41 local circulation and standing checks.

Across the 10 streams at the Sigma and 22 at the Nea, sampled centre lines and near-edge sections cleared the solid faces after leaving the outlets. Landing samples reached the displayed water surfaces within 5 mm. These are geometry checks. In-game movement, lighting and performance need verification in the assembled district.
