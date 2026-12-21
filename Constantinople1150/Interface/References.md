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
| [Travel selection](https://opengame.io/gui?set=lantern-shield-break&screen=painted-antique-parchment-sea-and-continent-fast-travel-world-map) | Distinguish the current position from the intended route. Keep the real survey or dungeon projection and match the next landmark to the route text. |
| [Battle tally](https://opengame.io/gui?set=lantern-shield-break&screen=victory-shield-break-bonus-exp-job-points-and-gold-tally) | Lead with the outcome. Connect anything retained or paid to the fight that earned it and keep the next action visible. |

The visual vocabulary draws on Constantinople's built forms, coloured stone, bound gatherings, wax impressions and painted margins. The folio is an invented play aid. Treat it as an interpretation, with no claim that the interface reproduces a historical manuscript.
