# The first descent at Mangana

**Original design proposal · 20 December 2026 · Unreal First Hill.** For current controls and implemented rules see [Crypt Expedition](CryptExpedition.md). The generated rooms and persistent chest have their own development entry point. [Bell Vault practice](BellVault.md) still offers the fixed chamber. The [earlier playtest record](ManganaPlaytest.md) preserves the duel baseline. Start with [Hugo’s brief](FirstHillCampaign.md) for the city and the division of work.

The player starts upstairs in a house on Vines Lane in Mangana. A bakery occupies the street floor. The player’s friends gather downstairs. The city can fill an evening on its own. A deeper door in the public crypt offers a different experience. Someone who never opens it should be able to walk the streets and burial chambers at any hour without a monster, a quest prompt or a scripted arrival.

## First decision to test

**Would you go home with the iron you found, or ring the bell for one more fight?**

1. Wake in the room above the bakery. Choose a sword and kite shield or a two-handed longsword from the chest. The bed restores supplies. No class selection or introduction is needed.
2. Go downstairs past the friends in the bakery, walk past the cypresses, down the existing stair and into the public burial vault. A sealed side door offers a descent. State what death will cost before the player accepts. Backing away always works.
3. In a single authored room, defeat a Hollow Sentinel and collect a piece of worked iron. Let the player see two things at once, the way home and a bell with a darkened cord.
4. The stairs secure the iron on return. Ringing the bell risks it against the Bell Keeper for a second piece and a visible trophy. Show the risk, the reward and remaining flasks before commitment. Keep wounds, mana and supplies between fights. A death returns the player home with equipped gear and previously stored items intact. Only unbanked finds are lost.
5. At home, show the deposit in the chest. Spend one iron on a shield grip that reduces the stamina cost of blocking or a longsword fitting that shortens recovery after a missed heavy blow. Compare the change on the next descent. A player who always takes the stairs can still improve both items.

The second encounter reuses the same room for the first playtest. Keep the story in the objects, the sound and the choices. The home, bell challenge, upgrades and supernatural events are fiction. No event changes the public monuments.

## Build in this order

| Order | Work | Evidence required before expanding |
| --- | --- | --- |
| 1. Fight | Bring one existing Bell Keeper into a fixed test chamber. Start with one opponent, one pillar, a doorway and a corner. Compare sword and shield with the longsword. | Players can predict an attack, explain a death and deliberately punish a miss. Neither participant can attack through stone or lose the camera in the wall. See the [test card](ManganaPlaytest.md#fight-test-card). |
| 2. Return | Connect the bed, chest, voluntary threshold, first enemy, bell, one deposit and one upgrade. | Complete the safe route and the risky route, lose once, quit and reload during each. Each pickup is awarded at most once. The next trip reflects the upgrade. |
| 3. Vary the floor | Join a small library of authored entrance, combat, treasure and exit rooms by compatible doors. Roll a layout from a saved seed and room-set version. | The same seed reproduces the route and loot. Reject disconnected exits, overlaps, inaccessible treasure and blocked landings. Retain a known good fixed layout. |
| 4. Deepen | Introduce a different range problem, such as the Ash Archer, then harder combinations, optional chambers and bosses. | Vary what a player has to read, where they stand and what they risk. Test more than one active enemy only after replacing the two-fighter assumption. |

Run a second short session with the same room before building a generator. Look for a different decision after the first defeat or upgrade. If the return to the chest feels like a chore, shorten the trip or improve what changes at home.

## What stays in the project

| Keep and adapt | Set aside |
| --- | --- |
| Hugo’s streets, civilians, landmarks, clock, house shells, public crypt, wayfinding and room streaming | Mandatory boat opening, character interview, bakery investigation, smuggling, arrest and imperial storyline |
| [Bronze Yard](BronzeYard.md) for practice, [creature fights](Hunts.md), weapon timing, damage types, spells, animation, sound and gear previews | Arena rounds and prize rules inside the dungeon, campaign-specific rewards, mandatory classes and expanded talent trees |
| Equipment slots, pause and sensitivity, map, controller input, English and Portuguese, [UI review](../Interface/README.md) and headless checks | Bakery tracker as the default HUD, automatic hauntings in public streets, extra dialogue production and voice sourcing |

Keep the ordinary bakery and the people who use it. Keep the historical walk, expeditions and [archived playthroughs](ManganaPlaytest.md#preservation-and-separation) independent. Reuse the same map sources. Give the expedition its own persistent character, chest and active run. Keep training money and loaned gear outside that economy.

## Space to agree with Hugo

All coordinates below are district metres relative to the dome axis. These are requests for site review. No house or doorway has been reassigned.

| Need | Candidate and constraint |
| --- | --- |
| Home | Use the [Vines Lane house](ManganaHome.md) for the bakery and upstairs room. Its street door is near `(262.52, −46.41, −15.57)`, about 127 m along the walking route from the crypt. Leave plots 309 and 308 in place as neighbours. Keep the sixteen scheduled grove households intact. |
| Threshold | Keep the public stair at `(224, −123.76, −12.42)`. Survey a side wall off `CryptWalk / InnerHall` near `(224, −98, −18.90)` for a deeper entrance. Preserve the public path, landmark views, both stair flights and the exit marker. |
| First chamber | A dry, level floor with a pillar, a clear retreat lane and a doorway. Existing attacks and camera need room to turn. Mark the safe return position and facing on each side. Avoid placing a monster on the landing. |
| Travel | Survey an off-lane arrival near `Vines3`, then reuse the pier and well as discovered map stops. Keep travel outside combat and underground rooms. Compare foot and mounted travel on the 182 m Porters road. Slow near people and dismount at doors. |

Hugo owns the city, house environment and room architecture. Mota owns the interactions, combat, rewards, dungeon assembly and travel rules. A shared threshold needs a stable identifier and a safe landing before either side depends on it.

Start travel with discovered map stops. Start mounted trials with the [Hippodrome donkey test](FirstHillCampaign.md#hippodrome-donkey-riding-test). Use the same route for any later comparison with a mule or horse. Boats can follow once a second waterfront destination is useful.
