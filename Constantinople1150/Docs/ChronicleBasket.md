# The Empty Basket · A cesta vazia

A development chapter after [The Crooked Mast](ChronicleQuay.md). These notes include spoilers. The opening takes place on a later working day. Zoe can sit at the window again, and she is tired of being called “the one who coughs”. Thekla’s whereabouts remain unknown.

## Give the basket back empty

Zoe has stitched a cloth sleeve around a rough handle. She wants Anna to judge it under load. A second witness could bring in an order for six. A neighbour who follows the bright test knot home could also tell a buyer where to find a woman they believe will work for half pay.

Start under Zoe’s gallery at the well. Ask about her price. The next decision sets the kind of play.

- **At the board**, use the counters for a private negotiation. One paid sample is Zoe’s. For two she needs Irene. Try offering nothing, then ask for payment for more work than the messenger can carry. Zoe and the messenger each have grounds for refusing. Adjust the counters or take the sample yourself. There is no timer.
- **On foot**, take the grip to Anna. Someone should see the handle carry three loaves to the scales. At the scales, rotate the sleeve until the raised seam is on top, tuck the loose edge and press from underneath. A wrong answer shows what caught. The weigher can demonstrate. Now the bread goes to its destination. Carry the basket home empty.
- **On the way back**, keep the bright knot as evidence or cut it to protect the address. The guest leaving the scales watches the street. At the well the cook has a clear view of one side. Move away if someone is watching, use a promised diversion or negotiate in public. Being seen changes the price conversation. There is no forced restart.

The new sleeve repeats the five short stitches and the long sixth from the opening. The spent ribbon stays spent. This sample, the counters and Anna’s loaves belong to the errand. They never become saleable inventory.

## Who owes whom

Each agreement in the earlier chapter gives Zoe a different opening. At the bakery the player can call on the corresponding connection or rely on the street.

| Earlier work | Help at the bakery | Effect |
| --- | --- | --- |
| `oven`, `one_day_rate`, `relief_paid` | Anna’s helper, the caller or the neighbour | Supplies the second witness even if the street seller is absent |
| `uncertain`, `porter_free`, `porters_warned` | Fish seller, Leon or Leon’s brother | Draws the first observer’s attention away on the return. A second observer can still recognise the work. |
| `half_day_lost`, `joint_terms` | Irene has a stake in the order | Allows a two-person trial even if the bright knot was cut |
| `porter_paid` | Leon knows how the mast was lashed | Starts with the seam on top. The player still needs to secure the loose end. |

A clerk who saw the player earlier has described them around the district. Recognition takes 0.78 s instead of 1.3 s on the return. The seller needs 0.95 s of continuous attention on the way out. Partial attention fades while hidden and never transfers between people. The thresholds are game tuning.

The cook can see people on both sides of the well. Recognition of the small knot reaches the centre of the well, up to eight metres away. On the kitchen side, peripheral awareness increases over the last 4.5 metres and reaches all directions at 2.25 metres. This gives a nearby cook time to notice the public approach while keeping a route on the far side. Confirm both approaches after moving a kitchen or changing the street. An eight-metre circle alone covered every handoff point when the cook moved closer.

A paid trial for one, a paired trial, six grips for Zoe, an equal share for six workers and a gift to the woman who brings water are distinct results. They change the later lines at the well and at the bakery. Zoe has a say in the pace, the place of collection and whether she will give a name. The delivery pays the player one coin and 24 XP. Work at the board earns 20 XP. Zoe’s own earnings stay with her.

## What we can support

The letters use the [project evidence scale](../../PROJECT_SCOPE.md). Sources checked 19 December 2026.

- **C** · Kateryna S. Sorochan and Serhii B. Sorochan discuss common materials for woven containers and a small basket associated with bread in [Wicker Goods as a Commodity in the Byzantine Market of the 4th–9th Centuries, pp. 117–118](https://history.karazin.ua/themes/history/resources/0ae427f9010435f7b005bac4dd5a8602.pdf#page=117). The period is substantially earlier and the evidence spans several regions.
- **C** · A late twelfth-century mosaic at Monreale associates loaves and baskets in a biblical setting. See [the image and inscription at Christian Iconography](https://www.christianiconography.info/sicily/feeding5000Monreale.html). The work is Sicilian and later than the game. It offers a comparison only. No imagery from it is included.
- **B / D** · Julia L. Galliker distinguishes domestic textile work from professional production of elaborate silk in [Middle Byzantine Silk in Context, printed pp. 14–15](https://etheses.bham.ac.uk/id/eprint/5560/5/Galliker15PhD.pdf). Written expectations about women making cloth at home leave many individual arrangements open. Zoe makes a sleeve from an ordinary offcut. Her rates, independence and particular work history are imagined.
- **D** · The delivery, commissioning process, raised seam, witness knot and counting-board negotiation are original inventions. A counter means one handle in this game. It does not establish a coin denomination or a Byzantine pricing practice. The occupational names and sight lines belong to the existing district art.

## Binding the chapter

Use [Basket](../Chronicle/Story/basket.mjs) after the original story, street and [Quay](../Chronicle/Story/quay.mjs) have been restored. The instance retains the existing game ledger. Preserve the ledger identity across equipment and wardrobe changes.

```js
c.basket = new Basket({
    quay: c.quay, sites: c.sites, street: c.street, ground: c.ground,
    saved: previous?.basket
});
c.lead = c.basket.describe() ?? c.quay.describe();
```

- Include `basket: c.basket.serialize()` in the campaign record. It is null until the first conversation advances. Earlier saves without the field remain valid. Restore checks the prior work, phase, seal, witnesses, attention and one payment receipt. It never reads positions or actor identifiers from a user-supplied route. The stable roles stand in for particular people.
- The new lead is visible after the quay settlement. It supplies `chapter: 'basket'`, objective, evidence, remembered attention, ordered targets and outcome. Keep the previous ending and quay result in the journal. After this chapter, `c.basket.echo(id)` can override earlier greetings at `anna` and `well`.
- Try `c.basket.talk(id, c.player)` first. Route nodes beginning with `basket.` to `c.basket.choose(node, id, c.player)`. Process returned events once, refresh and save, then show `result.dialogue` or return to play. Do not reopen the earlier ending. At `scale`, offer the separate pottery interaction too. The normal shop remains available from Anna.
- Pass `basketArt(dialogue, lang)` from [basket-art.mjs](../Chronicle/Story/basket-art.mjs) into the conversation art slot. It returns an inline SVG or null. The drawing, text alternative and reply list communicate the same operation. The movable counter and quarter turn respect reduced motion.
- During `c.basket.active`, allow normal and guided walking. Disable instant visits. Call `c.basket.advance(dt, c.player)` on playing frames only. On a non-null event refresh, save and show `event.text`. Calling it on a paused menu would let an onlooker recognise the player while they read.
- For the carry indicator, `observe(c.player)` returns null or a mode of `show`, `hide` or `safe`, plus localised text. A safe state has no actor. A visible actor can be marked. Draw `exposure` as progress when showing the grip, or as risk when hiding it. Neither counter should announce every frame to a screen reader.
- `c.basket.carry` is null except between bakery and scales, and between scales and the well. It gives `{loaves, seam, tucked, marked}`. The inward leg has no loaves and only shows a coloured knot while marked. A missing resident pack leaves the board, helper and paid trial playable.

For compact save menus use [journeyLabel](../Chronicle/Story/journey-label.mjs) with a campaign record or its JSON text and `en` or `pt`. It checks the earlier story and payments before returning a short localised description. A null result leaves room for the existing recovery UI. Only restoring a campaign on the current ground establishes whether a slot is playable.

## The woven prop

Open [the basket studio](../Chronicle/Tools/basket_review.html) through the Chronicle server at `/Tools/basket_review.html`. It uses the local cast, runs separately from the campaign and writes no save. Drag to orbit, turn the seam, switch between a full and an empty return, and scrub the same pose twice. The Italian mosaic above supplied a historical comparison only. The geometry, colouring, stitches and motion are original staging choices, **D**.

[BasketProp](../Chronicle/Engine/basket-prop.mjs) generates four batches in metres. Thirty-two stakes alternate over and under twelve courses. A coiled foot and rim trap the ends. Six thin rods around a central reed echo the [cross-section drawing](../Chronicle/Story/basket-art.mjs). The bright binding is on the leading riser, beyond the fingers. The rim and its lashings measure 279 × 378 mm. The foot sits 337 mm below the origin. A 120 mm long, nominally 32 mm thick sleeve runs along local +Z towards the index finger. Local +Y points up.

Construct `new BasketProp(library)`, add `.object` to a Three.js scene and call `.set(load, move, progress)`. The final load has the shape of `c.basket.carry`. Optional moves are `roll`, `tuck`, `tie` and `cut`. Progress runs from 0 to 1. A still needs only the load. The seam positions run clockwise in end view from top through right, bottom and left. Cutting the mark also conceals the blue sleeve. The knots and loose edge animate as single pieces, a simplified representation of tying and tucking. Loaves enter and leave between shots.

The three smaller rounds use the project's existing `loaf` model on edge. The planar crust texture streaked at the rim when seen sideways. A single private geometry copy shared by the three rounds now projects the crust from below and recomputes tangents. This preserves Anna’s display loaf, the original material, the inventory model and all of their textures. Only local resources are released by `.release()`.

### Carrying and passing

Use one [BasketCarry](../Chronicle/Engine/basket-carry.mjs) per actor and scene. Keep the prop outside the dyed clothing hierarchy. Position the player first. On every update, even when the body is hidden, let the controller restore the previous arm pose before normal animation.

```js
const carrier = new BasketCarry(scene, player)
// Inside the frame loop
if (player.object.visible) player.at(c.player)
const held = carrier.play(dt, movement, c.basket?.carry, { steady })
if (!held && player.object.visible) player.play(dt, movement)
// Before releasing the actor and library
carrier.release()
```

The arms scene can use its own controller with `{steady, shown: inView}`. The caller still positions the arms with the camera. An old first-person pack without a carry pose returns false. Never redirect staff attacks into the basket. Armed movement, combat actions, conversation and result poses yield control to normal playback. A missing cosmetic pose never blocks a quest.

When present, the rig supplies `carry`, `carry_walk` and `carry_run`. The older world rig uses the one-handed finger pose plus an analytical shoulder, elbow and wrist adjustment. The basket origin remains on `grip_r`, with its long axis pinned to the grip’s +Y. A damped pendulum responds to acceleration across the handle. Constraining the inward swing protects the tunic on a sharp turn. A camera cut, teleport, long frame or steady view resets the swing. The studio also recognises optional `carry_pick` and `carry_pass` clips. Use `carrier.follow(0, load, true)` after an exact contact pose to leave the prop there while the fingers open. The rehearsal counter is 580 × 400 mm at a height of 720 mm. These are staging dimensions.

## Verification

```powershell
node.exe --test Constantinople1150/Chronicle/Story/test/basket.test.mjs
node.exe --test Constantinople1150/Chronicle/Story/test/basket-carry.test.mjs
node.exe --test Constantinople1150/Chronicle/Story/test/journey-label.test.mjs
.\.venv\Scripts\python.exe -B -X utf8 Constantinople1150/Chronicle/Tools/basket.py --plates --captures
.\.venv\Scripts\python.exe -B -X utf8 Constantinople1150/Chronicle/Tools/basket.py --captures
.\.venv\Scripts\python.exe -B -X utf8 Constantinople1150/Chronicle/Tools/basket_review.py --captures
.\.venv\Scripts\python.exe -B -X utf8 Constantinople1150/Chronicle/Tests/test_trial_cast.py
```

Both basket tools accept `--library` followed by the path to an alternate generated cast under `Work/Characters`. Use `--output Work/Story/Trial` to preserve the earlier captures. The [temporary mount](../Chronicle/Tools/trial_cast.py) lasts for the test server only. It restores the previous cast even if a shot fails. A trial library with the five new carry clips enables three extra reviews. The pickup holds the basket on a counter through contact. The pass lets the arm release it at full reach. The first-person camera uses a 16∶9 frame at 67° to keep a narrow workbench from cropping off the hand.

The [logic checks](../Chronicle/Story/test/basket.test.mjs) start from legal histories. They cover all nine previous agreements, the board, the four sleeve positions with both tail states, exposure and cover, rerouting, actor order, blocked credit, interrupted conversations, late arrivals and restoration. A district-dependent case runs five approaches through the prepared streets.

The full English browser run passed the pair, public circle and private six routes at 1280 × 720. It included two mid-chapter reloads, a clean return by keyboard and mouse, a side trip to the pottery menu and one payment per slot. The [physical checks](../Chronicle/Story/test/basket-carry.test.mjs) measure grip and shaft drift, seeded fibres, every loaf vertex below the rim, and sampled skinned clothing through 201 frames. The early pack showed 13 mm of minimum sampled clearance after correcting an inward swing. This is a bound on those samples only. The separate studio check renders desktop shots and Portuguese controls at widths of 390 and 320 px.

With the current survey, following from Anna’s doorway in daylight finds a willing seller after roughly 3 s. A guided return attracts the guest near the scales. With help from the porters, the guest turns away but the cook can still see the final approach. Walking to a point 1.4 m along the district’s positive X axis and 0.7 m along negative Y from the well protects the handoff in that trial. A solo runner can sprint past the guest to the same point. A night approach leaves the seller absent and the cook on duty. These measurements describe the game district.
