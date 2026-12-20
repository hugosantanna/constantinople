# St George of Mangana

First Hill development study, 20 December 2026. This uses the traditional identification of the complex for a walk set around 1150. There is no surviving complete elevation. See the [church study](StGeorgeChurch.md) and [surface notes](ManganaFinishes.md).

## What the two positions mean

The east and west control points are the register's [northern structure](https://kulturenvanteri.com/asset/hagios-georgios-manastiri-alt-yapisi) and [western courtyard cistern](https://kulturenvanteri.com/asset/hagios-georgios-manastiri-avlusundaki-sarnic). They are about 69 m apart in the game's plane. [The shared transform](../District/Tools/monastery_site.py) uses that vector for orientation. Neither inventory position gives survey precision. The earlier, broader St George reservation remains useful for clearance. It does not locate a second church.

[Ayşe Ercan Kydonakis, 2024, pp. 307–313 and note 27](https://doi.org/10.1007/978-3-031-68869-0_12) explains the uncertainty of the church identification and the significance of the recent sanctuary finds. The earlier [1939 plan reconstructed by Mamboury](https://commons.wikimedia.org/wiki/File:Catholicon_of_Saint_George_of_Mangana.png) is a working hypothesis, grade C–D. This project does not infer the dedication of every structure from the tourist map or reuse the plan as a texture.

## A walk below the gardens

* **Northern support, B–D.** The [description and drawings of the remains](https://www.thebyzantinelegacy.com/georgios-mangana) inform the central square, four smaller bays, cross-shaped support and perimeter chambers. The extra support is below the church floor only. We keep this route dry. There is insufficient reason to make every vaulted space a flooded cistern. The documented imperial burials in the church do not establish a subterranean cemetery.
* **Southern group, C–D.** A barrel-vaulted continuation about 19.25 m long connects the central support to a hall approximately 24.45 × 12 m with six bays. The long partition, changes of level and paired arches give this walk a direction. The exact openings, risers and connections are interpretive. The door in the northernmost bay opens an optional practice encounter.
* **Western reservoir, B–D.** The reservoir uses twelve supports, two rows of six with impost capitals, and a three-by-seven grid of sail vaults. Compare [Altuğ’s cistern study](https://polen.itu.edu.tr/entities/publication/22e121e2-6d8a-4e00-871c-2f2088f49dd2) and the courtyard inventory. Water depth, low water staining, inspection ledges, grilles and a usable service stair are design decisions. This smaller cistern and the Basilica Cistern are independent.
* **Terraces, B–D.** [Psellos, VI.185–187](https://sourcebooks.fordham.edu/basis/psellus-chrono06.asp) describes a costly, often altered establishment with running water, cloisters, flowers and shade. The [study of the monastery and gardens](https://journals.lub.lu.se/sjbmgs/article/download/23553/20875#page=7) and [Asgari’s report, pp. 44–45](https://ukaas.ktb.gov.tr/Eklenti/130204%2C02arastirmapdf.pdf?0=#page=49) inform the change of level, recesses and water work. Height, masonry rhythm, parapets and the approach across the fall of the land are conjectural. The 98 ha design perimeter includes sea and steep terrain.
* **Gameplay, E.** The abandoned wing, access stair and Bell Vault are inventions. The rest of the monastery remains in use. This does not assign a supernatural history to a real religious foundation.

## Getting there

In the First Hill resident game the baker works downstairs. Go out of the shop, turn left and pass the gardener and the widow. Follow the lane to the right along the parapet, then turn through the arch. Take the south wing stair to the old vault or cross the court for the church. A side incline from the seventh leg of the coastal road connects the same neighbourhood to the landing. The bakery, houses, incline and walking route are invented. This shifts the resident's starting point without moving the historical Mese, requiring a particular quest or removing the earlier grove demonstration.

Use **E** or **A** on the controller to operate a door. The three large thresholds are represented by the bronze church pair, the bakery pair and the vault interaction. The last one starts the optional Bell Vault encounter. The nine domestic doors lead to entrance recesses. They are barred at curfew, with safe exit from inside. In the resident game **Y** takes you to the approach in the undercroft and brings you back. The dedicated grove study keeps its original destination.

## Development checks

Run `python -X utf8 -B District/Tools/monastery_check.py --isolated` with a complete source district. It exports the two terraces to a disposable checks folder, probes the visible treads and the collision inclines separately, and tests 467,712 upward rays under the covered areas. Omit the switch for the First Hill overlay after assembly. Use the church-specific check separately. Candidate floors, proxies and rays alone cannot establish how the game feels in motion.
