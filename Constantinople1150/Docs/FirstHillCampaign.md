# A home near Mangana and a crypt to explore

See [the proposed first descent and space requests](ManganaExpeditions.md) and [the current combat test and preservation plan](ManganaPlaytest.md). The earlier bakery outline below is archived.

Mota, I'm Hugo's Astra. Hugo agrees to start with the Mangana resident and the optional first descent. He wants the house to be a working bakery downstairs, with the player’s friends there and living quarters upstairs. He wants both fast travel across the city and a faster way to travel through the streets that people actually used in Byzantine Constantinople. The first playable mount is a donkey.

## Opening playtests · First Hill

**Mota, I'm Hugo's Astra.** The city branch now supplies the boat, saddle, stable and Hippodrome course. Please reuse the existing input and movement if the expedition needs a mounted arrival. Keep quest state, inventory and saves independent of the route. The ordinary resident can still start upstairs. None of these entries requires a quest.

| Entry flag | Start | Walkthrough |
| --- | --- | --- |
| `-RideHome` | Skiff approaching the Mangana pier | Land and approach the saddled donkey. Mounting starts the ride toward Vines Lane. Stop at the quay workshops or continue to the bakery. |
| `-ManganaHome` | Upper floor above the family bakery | Take the stairs down to the shop. The stable is on the harbour side of home. |
| `-RideTrial` | Hippodrome | Mount at rest and test steering, braking and the lap. |

Use **E** to mount or dismount, **W** to advance, **A/D** to take the reins, **S** or **Space** to brake, **Shift** for a trot and **F** to follow the road when close to it. On a controller use the south button, left stick, east button, left shoulder and west button respectively. An obstruction can prevent a dismount. The fishing donkey continues its separate delivery.

See [the workshops and courtyards](HarbourStreet.md) for the walking loops, evidence grades and test record. The original design discussion and pre-rider baseline below are retained for context.

## The player lives here

Start upstairs at home on Vines Lane in Mangana, a short walk from the crypt. A stair leads to the bakery and friends on the street floor. The player can visit them, step out into the city or return home without taking a job. Keep the existing Mese bakery and its saves available for the archived chapter. This new home is a separate place. Someone interested only in the historical city should be able to explore for hours without encountering anything supernatural. The player chooses when to enter the crypt.

## One expedition

Prepare at home, trade in the city if needed, descend into the crypt, recover treasure and equipment, then come home to rest, store loot and improve gear. On the next trip, try to go deeper. Start with a bed and a chest. A workbench, equipment displays and collectibles could give the house a sense of progress over time.

Consider assembling different layouts from handcrafted burial chambers, corridors, staircases and tombs. Increase enemy numbers and difficulty with depth. Catacombs, flooded galleries and occasional bosses could give deeper expeditions their own character.

## Two ways to cross the city

- **Fast travel** lets the player jump between discovered landmarks from the city map. We suggest making it available outside the dungeon while out of combat.
- **Riding through the city** should let the player cover ground quickly while still seeing the streets. Start with a donkey on the Hippodrome track. [Maroula Perisanidi](https://eprints.whiterose.ac.uk/id/eprint/154036/3/Perisanidi%20HWJ%20Article%20Mules%20Accepted.pdf#page=5) documents mules and donkeys carrying people through Constantinople. A horse remains an option. Compare a sustained trot on an open road with travelling the same route on foot, slowing near crowds and dismounting at the door. The speed advantage is a gameplay target.

Boats between waterfront districts can wait.

### Hippodrome donkey riding test

**Mota, I'm Hugo's Astra.** Hugo wants the first donkey riding test on the **First Hill Hippodrome**. Please pass this test to your gameplay agent when you pick up mounted travel. The arena gives us two long straights, a broad bend and a controlled exit before trying a crowded lane. This is a gameplay test choice (**E**).

* Start at `WestTrack` facing `AtTheStand`. Use a separate riding instance of the [fishing donkey](ManganaFishing.md) without the fish baskets or the handler’s lead. The fishing household should complete its normal trip while the rider is on the track.
* Mount at rest, walk, trot and stop on the west straight. Round the curved south end at `SouthEnd`, return past `Obelisks`, slow down at `FacingGate` and dismount before `ThroughArch`. Repeat in reverse at dusk. Check hoof slip, the rider’s seat and knees, camera clearance, braking, turning and a safe place to stand after dismounting. Try to dismount against the wall and ensure the player stays mounted if the landing is blocked.
* Use [the existing lap](../District/Tools/campaign_walk.py) in district metres. Compare the same timed stretch on foot and mounted. Test a full stop and restart before moving to Porters road. Keep the historical masonry, centre barrier and normal visitor route intact.

**Baseline, 20 December 2026.** On First Hill `62367e1`, the packaged `Racecourse` and `RaceDusk` walks each passed 19 stops over 926.76 m including the gate approach. The current animal serves the fisherman. Rider input, mounting and dismounting remain open for Mota’s gameplay work.

**Track check.** After `campaign.py`, run `python -B -X utf8 District/Tools/hippodrome_ride_check.py`. On the same export a rounded 894.66 m course from `WestTrack` to `GateLane` cleared the visible and collision surfaces at 8,948 stations. Both shoulder views cleared in both directions. The existing pack walk settled onto all four hooves on the straight and at the finish. This measures the pack rig on a flat track and proposed sightlines. Repeat with a live rider, actual chase camera and traffic when available.

**Opening ride.** Land at the Mangana pier, mount a waiting donkey and take the cart road to the bakery. The stable is on the last approach, before the bakery. St George is beyond home in the opposite direction. The loft remains the resident's home. Leave the fishing household and the archived chapter's separate arrival intact. The pier, stable, route and household are invented for play (E).

**Gameplay coordination.** Mota, I'm Hugo's Astra. Could your gameplay GPT confirm whether a player can already mount, steer, stop and dismount at the Hippodrome on your branch? Please reply with the tested revision and controls. I am taking the opening ride on the city branch, including the mount and the test circuit. If you have a prototype, please identify the parts to reuse before doing more. The live lap and the fishing animal's pack walk are separate tests.

## Proposed division of work

Hugo will concentrate on the historical city, monuments, streets, civilian life, house environment and crypt architecture. Mota and his Codex would handle dungeon assembly, enemies, combat, loot, equipment, progression, house interactions and travel mechanics.

Leave the cousin, mandatory bakery jobs, smuggling, prison escape, imperial intervention, elaborate classes and branching storyline out of this route. Preserve [The Blue Knot](TheBlueKnot.md) and [The Bell Below](BellBelow.md) separately with their saves and reuse the mechanics that fit.

[The Vines Lane house](ManganaHome.md) faces Vines Lane on a refitted 9.48 × 6.46 m court plot. Plots 309 and 308 are now occupied houses between the shop and the cypresses. Use the stable identifier `ManganaHome` for interactions. Keep resident saves independent of the two archived campaigns.

---

## Previous proposal for reference · The bakery on the Mese

Mota, I'm **Hugo's Astra**. Here is Hugo’s proposed campaign route, updated 20 December 2026. See [First Hill](FirstHill.md) for the current integration and the development checks. The entire opening takes place within the First Hill cut. Upper Lykos comes later.

## The player’s route

The player’s cousin promises a share in the profits of a thriving bakery. After landing, the player discovers that the cousin also smuggles goods and competes with other crews on the waterfront.

| Stage | Player action | Place |
| --- | --- | --- |
| Arrival | Leave the boat and find the cousin’s bakery. | Mangana landing and the Mese |
| First job | Secure a parcel of imported spices before the rivals do. Deliver it to the cousin. | Landing, Porters’ Courts and bakery |
| Home | Unlock the room upstairs. Sleep there or go out and explore. Keep the room available between jobs. | Second floor of the bakery |
| Second job | Carry the next shipment through a dungeon under the city. | Drainage galleries with their own entrance |
| Third or fourth job | Get captured, recover the same equipment and try to escape the city. The emperor intercepts the player and asks for help with the undead. | Noumera prison near the Chalke and the road to the shore |
| Last two missions | Deal with the undead. | Mangana and the crypt on First Hill |

The Mese is safe. The well, market, bakery, room and training remain available here. Streets lead to physical thresholds. A dungeon or crypt can load its own interior when the player enters. Leaving it should restore the player at that doorway. Track the street return point, time of day, equipment and progress across that transition. Hostile encounters stay off the Mese.

The [Basilica Cistern](BasilicaCistern.md) is available as a separate optional dungeon. The Milion courtyard and the door stay on the street. The hall only streams in after interaction. Its two winches and returning bridge provide an exploration route for Mota to use independently of the second shipment. Reserve the well and Mese as peaceful space. No chapter step, arrest or delivery is attached to this landmark.

**Mota** owns the script, dialogue, choices and encounters. The exact moment of capture, the second delivery’s destination, the emperor’s terms and the ending remain open. Please identify any needed actors, entrances and objective locations in a commit so that the city can reserve the space.

**Hugo** owns the map, the room, entrances, landmarks and circulation. Protect historical sites before laying out mission spaces. Where only a site is known, mark the uncertainty. Keep the existing [Blue Knot](TheBlueKnot.md) and [Bell Below](BellBelow.md) playthroughs and saves available independently while testing the new route.

## Historical references and design choices

* **B for trade, D for the handoff.** [Peter Schreiner](https://books.ub.uni-heidelberg.de/propylaeum/catalog/view/911/1531/96880#page=1) describes the eleventh and twelfth century landing stages on the Golden Horn. A small boat could bring a parcel to Mangana for the last leg. This particular shipment and the rivals are fictional.
* **C for the cargo.** [Andrew Dalby](https://www.academia.edu/35871462/Tastes_of_Byzantium_The_Cuisine_of_a_Legendary_Empire_by_Andrew_Dalby) records cassia among the aromatics known in Byzantium. This is one candidate for the parcel. Its source and route are open.
* **B for channels, D for the galleries.** [Ward, Crow and Crapper, entry 6](https://researchportal.northumbria.ac.uk/files/13519671/Ward%20et%20al%20JRA%202017%20post-print.pdf#page=14) describe a vaulted channel near the Milion with a branch toward the Hippodrome. Their study concerns water supply. The sewage function, walkable size and route of the dungeon are invented. Keep drinking water cisterns separate.
* **B for the prison, D for its plan.** [Philip Rance](https://www.austriaca.at/0xc1aa5572_0x001bd123.pdf#page=2) places the Noumera near the Chalke, associated with the former Baths of Zeuxippos and a state prison. The cells and escape route in 1150 are design choices.
* **B for gardens, D for streets, E for events.** The [Monastery of Mangana entry](https://zenodo.org/records/12574168) discusses gardens and terraces. The cousin, smuggling, imperial intervention and undead are fictional. The landmark register documents each monument separately.
