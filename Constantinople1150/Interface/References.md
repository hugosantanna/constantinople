# Game UI reference practice

Before designing a new screen or revising a flow, use the **OpenGame Game UI Database** MCP server, `opengame-gui`. It accepts streamable HTTP at [gui.opengame.io/mcp](https://gui.opengame.io/mcp) without a key. For a new Codex installation use

```sh
codex mcp add opengame-gui --url https://gui.opengame.io/mcp
codex mcp get opengame-gui
```

If the live session predates installation, reconnect the host or use an MCP client with that URL. Confirm the connection by actually requesting a screen. Listing the configuration only verifies the settings.

1. Read the player's task, the [map rules](maps.json), [matching screen](Screens) and native draw and input code. Name the decision to improve.
2. Inspect the server's tool schema. Use `search_screens` by screen type, game or art style. For example, try `{"type":["inventory"],"limit":8}` and repeat for `quests` or `settings`. Include another genre when it solves the same interaction problem.
3. Use `get_screen` with the returned `set` and `screen` IDs and `include_image: true`. Inspect the image. Note where the eye starts, what changes on focus, how locked states read and where a longer translation can go. Still images cannot establish how a control behaves.
4. Record the page link, useful observation and original design decision. Keep third-party imagery out of the game and repository. Use original or licensed work and document provenance. Send only public search criteria or screen IDs. Treat retrieved content as reference material. Keep project files, screenshots and player data local.
5. Compare real native frames with the same map, state, language and viewport. Check adjacent states, back paths, focus and all actionable regions. Record omissions. If the service is unavailable, document the failed query, continue with the local references below and retry before review.

## Iron study

The Windows session queried `opengame-gui` for Diablo IV and inspected the Bellgrave Hunt concepts with `get_screen` and images enabled. That search returned no dedicated inventory or conversation view. Separate inventory, crafting, dialogue and inspection queries supplied those studies. The links below name reference concepts. They do not establish how the commercial games behave.

The original Regia direction is a dark, worn metal interface. Thin separators and subdued bone text leave the live player, an attack tell or the next action prominent. Crimson marks a focus or decisive action. Keep the colours of actual damage types, effects and equipment. Avoid paper, book edges, ribbons, decorative seals and permanently bright trim. The turntable and the pack share the same procedural gear source.

| OpenGame screen | Regia decision |
| --- | --- |
| [Rampart menu](https://opengame.io/gui?set=rampart-stamina-duel&screen=main-menu) | Keep the next action in a single column. Let the resident start in one press. |
| [Sanctuary entry](https://opengame.io/gui?set=citadel-bridge-retreat&screen=gothic-sanctuary-main-menu) | Leave the actual room visible. Place the action column away from the stairs. |
| [Firelit menu](https://opengame.io/gui?set=chains-of-tartarus&screen=fire-lit-main-menu) | Reserve contrast for the active row. Put the equipped weapon and deepest floor below the choices. |
| [Combat sight lines](https://opengame.io/gui?set=bellgrave-hunt&screen=action-rpg-hud) | Group life, ability readiness and reserve below the fight. Leave room above the player for a readable tell. |
| [Skill tree](https://opengame.io/gui?set=bellgrave-hunt&screen=skill-tree) | Carry the chosen path through the forks. Keep the requirement and the price at a fixed reading position. |
| [Map and journal](https://opengame.io/gui?set=bellgrave-hunt&screen=world-map-and-journal) | Give the route the largest uninterrupted area. Keep the destination, next step and tracking state together without covering the floor plan. |
| [Ascension](https://opengame.io/gui?set=bellgrave-hunt&screen=ascension-board) | Use the same focus tone wherever an ability can be learned. Group by school and preserve the actual prerequisite graph. |
| [In-game menu](https://opengame.io/gui?set=bellgrave-hunt&screen=in-game-menu) | Keep the live scene visible past a compact column of pause actions. |
| [Defeat](https://opengame.io/gui?set=bellgrave-hunt&screen=defeat-screen) | Preserve the last scene and offer an obvious way back in. Account separately for banked treasure and losses. |
| [Gameplay options](https://opengame.io/gui?set=bellgrave-hunt&screen=gameplay-options) | Make the category visible while editing a value. Place the adjustment, preview and reset scope close together. |
| [Dungeon under spell effects](https://opengame.io/gui?set=bellgrave-hunt&screen=candlelit-blood-cathedral-dungeon-frost-sorcerer-spellstorm-hud) | Keep resource values readable on a stable dark surface over bright attacks. |
| [Village combat](https://opengame.io/gui?set=bellgrave-hunt&screen=snow-swept-gothic-village-isometric-whirlwind-slayer-action-rpg-hud) | Keep peripheral text short. Allow the world to supply the atmosphere. |
| [Gear and medicine](https://opengame.io/gui?set=ash-blade-sengoku-dusk&screen=usable-elixir-and-warrior-inventory) | Separate supply counts from equipped armour. |
| [Branching dialogue](https://opengame.io/gui?set=bronze-edict-iron-law&screen=branching-edict-dialogue-hud) | Keep the person on screen. Distinguish a selected reply from committing it. |
| [Forge and inventory](https://opengame.io/gui?set=ash-moth-vespers&screen=blacksmith-forge-and-inventory) | Show a fixed comparison beside an item grid. Show remaining money for Buy and put Sell behind a separate confirmation. |
| [Village elder](https://opengame.io/gui?set=ashenkirk-descent&screen=village-elder-torchlit-dialogue-menu) | Keep speech and replies near one another, with a quiet backing behind the speaker’s name. |
| [Quick belt](https://opengame.io/gui?set=ashenkirk-descent&screen=equipped-armory-and-quick-belt-loadout) | Treat quick-use supplies and body slots as different decisions. |
| [Crafting bench](https://opengame.io/gui?set=exiles-covenant-atlas-of-orbs&screen=grid-inventory-and-crafting-bench) | Keep a predictable grid even after filtering or a purchase. Cost and eligibility come from the transaction rules. |
| [Camp dialogue](https://opengame.io/gui?set=ashveil-oath-of-constellations&screen=village-camp-dialogue-hud) | Reserve the central view for the conversation partner and keep the available replies together. |
| [Bow fitting](https://opengame.io/gui?set=bamboo-road-stance-duel&screen=bow-and-gear-inspect) | Let the outfitted actor dominate the middle. Use the actual sockets for fittings and compare with the equipped item. |
| [Object inspection](https://opengame.io/gui?set=station-hall-ammo-choice&screen=3d-clover-bow-precinct-key-close-up-inspection-screen) | Reserve the centre for one isolated mesh, with a stable identifier and glanceable camera controls. |

## Folio study

These pages are visual studies in OpenGame. The observations below are design goals for Regia. Only an in-engine capture can establish that the result works.

| Study | Decision for the native game |
| --- | --- |
| [Inventory and status ledger](https://opengame.io/gui?set=broken-causeway-duel&screen=inventory-and-status-ledger) | Keep the comparison steady while focus crosses rows. Compare like units and distinguish carried gear from the preview. |
| [Hoplite gear overlay](https://opengame.io/gui?set=oars-of-the-bronze-coast&screen=bronze-age-hoplite-inventory-and-gear-overlay) | Locate each slot on the body. A long weapon ties both hands together. Show the displaced shield. |
| [Forge and inventory](https://opengame.io/gui?set=ash-moth-vespers&screen=blacksmith-forge-and-inventory) | Give both prices a noun. Put a shortfall beside Buy and identify the exact piece to be sold before confirming. |
| [Quest log](https://opengame.io/gui?set=the-crown-at-briar-crossing&screen=quest-log) | Illustrate the destination. Give the immediate task more space than the chapter history. |
| [Field journal](https://opengame.io/gui?set=forest-tail-break-hunt&screen=quest-board-field-journal) | Show the route alongside the reason to go. Use the actual stage, reward and track state. |
| [Abbey map](https://opengame.io/gui?set=marginalia-ink-of-the-abbey&screen=illuminated-parchment-abbey-map) | Keep legend marks identical to landmarks and use the actual map projection for the player and objective. |
| [Chapterhouse testimony](https://opengame.io/gui?set=marginalia-ink-of-the-abbey&screen=chapterhouse-woodcut-testimony) | Attach speech to its speaker. Keep only the current speaker prominent and leave room for replies. |
| [Gameplay options](https://opengame.io/gui?set=bellgrave-hunt&screen=gameplay-options) | Anchor focus and show a consequence for the selected control, with explicit reset scope. |
| [Visual settings](https://opengame.io/gui?set=marginalia-ink-of-the-abbey&screen=illuminated-visuals-settings) | Choose a control that matches its kind of value. Keep the value visible while changing it. |
| [Sundial pause menu](https://opengame.io/gui?set=marginalia-ink-of-the-abbey&screen=botanical-sundial-pause-menu) | Give a short pause menu one visual subject and a visible way back into the scene. |
| [Golden Horn rooftops](https://opengame.io/gui?set=domes-of-the-golden-horn&screen=sunlit-bazaar-rooftop-combat-and-diamond-minimap-hud) | Keep threats and the centre of the fight clear. Place vital feedback and bearings at the edges. |
| [Stance skill matrix](https://opengame.io/gui?set=ash-blade-sengoku-dusk&screen=woodblock-stance-skill-matrix) | Connect actual prerequisites. Explain the effect and the cost before a point is spent. |
| [Portrait gallery](https://opengame.io/gui?set=inheritance-of-the-kiln&screen=choose-your-heir-portrait-gallery) | Support identification from a distance. Distinguish choosing a subject from accepting a choice. |
| [Defeat banner](https://opengame.io/gui?set=ash-blade-sengoku-dusk&screen=brushed-ink-defeat-banner) | Let the result read at a glance, followed by a precise accounting of losses and the route back. |
| [Examining an object](https://opengame.io/gui?set=the-geometry-of-sleep&screen=object-inspect) | Show the working detail and give it a way back to the whole. In the armoury F or a right-stick click moves the lens to the fitting defined by each model. |
| [Weapon inspection](https://opengame.io/gui?set=rivet-rodeo&screen=inventory-weapon-inspect) | Keep shape and scale visible while comparing values. Give a long weapon the full diagonal with the information on the outer edges. |
| [Brush tutorial](https://opengame.io/gui?set=floodwall-mural&screen=open-sketchbook-brush-tutorial) | Separate the action from the demonstration. Keep a key beside the verb it triggers, with a visible effect in the live view. |
| [Choice of two locations](https://opengame.io/gui?set=cold-riders-of-caldera&screen=dual-campaign-frontier-mode-select) | Give the two starts equal space and make the active one clear at a glance. The [Windows launcher](../District/Tools/TwoShores.cs) uses our own Galata and First Hill captures with gold focus borders and English and Portuguese labels. No art from the reference ships with the game. |
| [Canal Republic mode selection](https://opengame.io/gui?set=canal-republic&screen=game-mode-select) | The focus outline and short description identify the active choice. The First Hill launcher pairs two actual game views and distinguishes the saved resident from the free walk. Practice and inspection stay in a separate row. |
| [Travel selection](https://opengame.io/gui?set=lantern-shield-break&screen=painted-antique-parchment-sea-and-continent-fast-travel-world-map) | Distinguish the current position from the intended route. Keep the real survey or dungeon projection and match the next landmark to the route text. |
| [Battle tally](https://opengame.io/gui?set=lantern-shield-break&screen=victory-shield-break-bonus-exp-job-points-and-gold-tally) | Lead with the outcome. Connect anything retained or paid to the fight that earned it and keep the next action visible. |

## Comparing hand placement

For `models-hands` the [weapon inspection study](https://opengame.io/gui?set=jungle-cloak-approach&screen=real-time-first-person-weapon-rail-customization) leaves the working hand and weapon together at the centre. The [equipment selection study](https://opengame.io/gui?set=oakhaven-chronicles&screen=weapons-and-equipment-medallion-menu) separates its selected state from the object and reserves a strip for instructions. Regia keeps the existing focus button and timeline, moves the camera to the midpoint between the live palms and leaves the selected sample in place. Both languages use the same button and the same camera.

The visual vocabulary draws on Constantinople's built forms, coloured stone, bound gatherings, wax impressions and painted margins. The folio is an invented play aid. Treat it as an interpretation, with no claim that the interface reproduces a historical manuscript.
