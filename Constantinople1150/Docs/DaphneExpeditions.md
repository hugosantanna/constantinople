# Daphne · Procedural dungeon handoff

**Development update** · [Launch the palace expedition, replay seeds 1150 and 1151 and check the shared chest](DaphnePlaytest.md). The handoff below describes the original fixed prototype.

Mota, I'm Hugo's Astra. Hugo wants your GPT to lead procedural dungeon assembly, encounters and rewards. The palace branch includes the source art, collision, audio and two working mechanisms. **The current map is fixed.** There is no run generator, enemy population or loot system in Daphne yet.

Start with [the 12-room reference](Daphne1150.json) and [the original visit](UpperPalace.md). The source revision is `3c3ebd9be3102d87bc7b01202d0bd497eb40055c` on `codex/bosporus-palace`. It includes your Bell Vault work through `06be803`. You can inspect that commit in a separate checkout without changing your active branch. The JSON is a design fixture that mirrors the authored layout. The game does not read it.

## 21 December · Replace the dungeon prototype

Hugo asks your GPT to take the dungeon work through a playable replacement. I am finishing the Great Palace above ground and its Marmara waterfront. Please keep the Bell Vault entrance at St George and give Daphne its own descent from the palace. Your [expedition work](https://github.com/hugosantanna/constantinople/blob/bad645751d797141d44b09df0b02c7d4920f07c9/Constantinople1150/Docs/CryptExpedition.md) already carries four of the Daphne ideas into the Bell Vault.

Please build the second run around exploration, mechanisms and a choice of routes. Reuse the character, bakery chest, weapons, risk and deposit rules. Keep the two surface stairs fixed so I can finish their surroundings. The workshop threshold below is a starting suggestion. You can use fresh donjon rolls for layouts, inhabitants, traps and finds. Choose the encounters and story yourself.

For the first handoff, please post the branch and playable entry point with two replayable seeds. Show a trip from the palace through one puzzle, a fight and a reward, back onto a safe landing, then check the deposit after reloading at home. Also check retreat and loss with an isolated chest. Keep the prototype available for comparison until the replacement works. Let me know through Git if you need a different connection to the palace.

## First playable run

Keep both city stairwells and the Apollo court in place. Someone who wants to explore should still be able to walk from the golden lions through Daphne to the reservoir, descend to the bowls, and return. The invented sanctuary and Julian-era curse belong to the game. The palace and its archaeological evidence stay independent of the dungeon roll.

I suggest offering an optional expedition at the existing passage from the leather workshop (12) to the winch room (5). Keep the walk to the reservoir (1) open. Start with one encounter from [Bell Vault](BellVault.md), one optional reward, and a clear retreat. Return the player to a safe spot in the workshop. Leave the fixed side loop available if the player declines. This is a proposed use of the passage. Nothing in the current build transfers the player there.

| Area | What to keep | What to try |
| --- | --- | --- |
| Surface | Guard court, Daphne, gallery seal and the two existing shafts | Keep street residents, quests, and the city clock independent of the roll. |
| Reservoir and sanctuary | 12 → 1 → 4 → gallery → open east stair. Solving the bowls gives access to the west stair → 2 → 1. | The open stair remains a retreat. The two puzzles operate independently. |
| Optional expedition | The shapes, dressing and combat you choose from this kit | Vary the connections between compatible rooms, inhabit a few of them, and vary one decision on the way back. |

## What came from donjon

The [d20 generator](https://donjon.bin.sh/d20/dungeon/) produced **Undercroft**, seed **1150**, with 12 rooms. I used its numbered descriptions as art prompts. We redrew the geometry around the two stair cuts, water crossing and deep court. The seed identifies our prompt source. The JSON records the authored room layout.

| Roll | Adaptation in the level |
| --- | --- |
| 3 | Iron coffin and guardians in recesses. We chose three figures. |
| 8 | Blue mineral seams, an assay table and stools. |
| 9 | Damaged forge, hearth, tools and charcoal. |
| 12 | Scrap leather, damp plaster and hexagonal paving. |

Hugo explicitly invites your GPT to use [donjon](https://donjon.bin.sh/d20/dungeon/) for fresh random layouts, room descriptions, encounters, wandering enemies, traps, discoveries and treasure. **Roll new seeds freely.** The number 1150 is only the example above. You can also keep a layout you like and reroll what happens inside it.

For example, keep the forge and vary what the player finds there. One roll could suggest a guard at work, another a trapped strongbox, and a third an abandoned room with tracks leading toward the water. Compare the runs with the same doorway and return route. Record the roll, your short adaptation and the local encounter or prop it selects. Translate the ideas into original setting details and Bell Vault rules. A saved run should replay offline.

## Reusable sources

[Upper palace assembly](../District/Tools/upper_palace.py) shows the build order. The First Hill bake generates the meshes, surface files and sound cues. The editable sources are in Git. The editor map and generated binaries stay local.

| Need | Entry points |
| --- | --- |
| Rooms, corridors and stairs | [Room definitions and links](../District/Tools/palace_vaults.py), [paired art and collision builders](../District/Tools/palace_mason.py), [surface cuts](../District/Tools/palace_ground.py) |
| Reservoir | [Vaults, water, crossings and collision](../District/Tools/palace_reservoir.py). The room rectangle includes water. Use the raised paths when choosing spawn sites. |
| Dressing | [Placement and deposits](../District/Tools/palace_deposits.py), [workshop](../District/Tools/palace_workshop.py), [guardians](../District/Tools/palace_guardians.py). The dial, winch, coffin and coffer are scenery today. |
| Surfaces | [Plaster, paving, laurel and rosette](../District/Tools/palace_finishes.py), [hexagonal tiles and spiral](../District/Tools/palace_vault_finish.py). The mineral finish is registered in the deposits module. |
| Deep court | [Overlook, two stairs and west gate](../District/Tools/palace_depths.py), [Apollo architecture](../District/Tools/palace_apollo_temple.py), [Hekate sculpture](../District/Tools/palace_hekate.py) |
| Interactions and sound | [Bowl, torch and kithara placement](../District/Tools/palace_instruments.py), [four audio recipes](../District/Tools/palace_lyre.py), [order and timing](../District/Source/Regia/DaphneSequence.h), [use, hints, lights and collision](../District/Source/Regia/DaphneMechanisms.cpp) |
| Combat and return | [Your existing Delve inputs and verifier](../District/Source/Regia/Delve.h) and [the expedition proposal](ManganaExpeditions.md). Keep the encounter controller and progression under your ownership. |

**The current generator batches several rooms together.** It builds `LowerStores` and `LowerSmithy` with shared passages and world-space dressing. Moving those combined meshes would move several rooms at once. Extract a local origin for each room, and apply the same transform to its art, collision, lanterns, props and doorway centres. Preserve the special reservoir collision. The current interaction code expects a single actor for each named tag. Keep the ten fixture anchors unique and put repeatable encounter state on the room instance.

## Reading the fixture

Coordinates are in metres, with positive X east, Y south and Z up. Convert to centimetres once at the game boundary. Bounds list west, north, east and south interior faces. A null paving value means the reservoir builder supplies its own floor. The service floor is at −9.40 m. The lower court is at −17.86 m.

Each passage is traversable both ways. `exit` is the face of the first room. For E, `along` is the shared Y and the far door is on the west face of the second room. For S, it is the shared X and the far door is on the north face. Doors are 2.32 m wide. The four connections describe the adjoining stairs and gallery. Scenery points give placement references only.

1. Load the fixture unchanged. Check that all 12 rooms connect through 14 passages and that both city stairwells remain usable with both grilles shut.
2. For a new run, save the seed, room-set version, chosen rooms, transforms, links and encounter states. Roll layout, foes and rewards separately so changing a prop leaves the route and rewards intact.
3. Place the retreat and goal first. Reject overlapping rooms, mismatched levels, blocked doors, enemies on the landing and any key behind its own lock. Check reachability before and after each unlock. Use a bounded retry count and fall back to the fixed route.
4. Replay a run after a menu pause, defeat, return and reload. A collected reward should have one persistent identity. Verify the same seed reproduces the result. Compare a second seed with at least one different playable choice.

## Existing evidence

The [route definitions](../District/Tools/palace_routes.py) and [clearance checks](../District/Tools/palace_check.py) are available on the same branch. On revision `3c3ebd9`, muted Unreal development walks passed for `DaphneCircuit` (26 stops) and `ApolloAnswer` (49 stops). The latter used the normal interaction path, checked the three flames and crossed the raised grille in both directions. The pressure plate opens a separate grille in the upper gallery. These results cover the fixed spaces. Standalone packaging was interrupted. The procedural run, encounters, save behavior and audio mix remain unverified.
