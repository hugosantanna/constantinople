# Chronicle game rules and sparring yard

Chronicle is an experimental browser game set in the eastern Mese around 1150. A visitor can spend the first three coins on bread, invest in equipment or save them. A character can grow through negotiated settlements. A consenting opponent offers another way to practise.

## First comparison

From the repository root in the [project environment](../Chronicle/README.md), start the local, read-only service.

```powershell
Set-Location Constantinople1150\Chronicle
python -X utf8 serve.py --page systems --open
```

At [Sparring yard](http://127.0.0.1:11500/Systems/lab.html), choose **Courier**, **Leon**, **Early guard**. Pin the baseline. Equip **Hand wraps** and eat a **Mese loaf**. Keep the first seed at 1150. Together the two purchases cost the starting purse in the campaign. The lab issues free test equipment. Inspect the same bout in both runs with **Restore**. Follow the yellow stamina trace to a broken guard. The two ribbons show wind-up, contact diamonds and recovery. Click a log entry or drag the timeline to review a contact.

For a delivery test, start with the default Courier, tick **Fill spare capacity with loaves** and pin that result. Open **Road** and choose **Relay pace**. Follow **Field test** to compare the uninterrupted sprint, time spent catching your breath and actual pack mass. The gold values below changed readings are the pinned measurements. Click the current lesson there to return to the tree. Select a parent to try just its basic lesson. **Clear** in the apprenticeship panel removes both choices.

**Export tuning** writes a flat JSON object of 12 numbers. **Import tuning** validates a file up to 16 KiB and supplies defaults for omitted fields. Fighter choices and test inputs stay in the tab. The lab neither reads nor writes campaign saves. Use **PT** or [open in Brazilian Portuguese](http://127.0.0.1:11500/Systems/lab.html?lang=pt).

## Starting point and interpretation

Build 88 already has the baker's exchange, visual inspection, stowing and eating. The [visitor controls](../Controls.txt) describe the three-coin purse, one-coin loaf and F5/F9 viewpoint. [Bakehouse.cpp](../District/Source/Regia/Bakehouse.cpp) checks the queue and reach before delivery. Movement away during the wait can release the visitor without payment. During the 5.47 s exchange, ownership and payment commit together at phase 0.794. [DistrictMode.cpp](../District/Source/Regia/DistrictMode.cpp) uses 176 and 467 cm/s for ordinary walking and running.

Chronicle keeps the purse, bread price and unmodified speed references. It extends a single loaf to a pack, equipment, a stash, skills and bout state. These JavaScript modules run independently of Unreal. F5/F9 in the original walk still concern the saved view. This work makes no change to the packaged walk.

* **B, D and E.** The trade is supported, the exact eastern bakery and its people imagined. See [Mese and bakery](HISTORICAL_SOURCES.md#mese-and-bakery--18-december). Coins are abstract units. The game proposes no historical prices, wages or named denomination.
* **C.** Practice with wooden rods and swords has a military precedent in older texts surveyed by [Mattia Caprioli, pp. 11–12](https://www.tabedizioni.it/web/content/296906#page=9). [Georgios Chatzelis, p. 142](https://pureportal.spbu.ru/files/127804270/Paideia.pdf#page=142) discusses Manuel I's military exercise with blunted lances. These sources provide context for training. Neither documents this civilian market challenge.
* **D and E.** Leon, the agreed exchange in the market, the clothing and equipment bonuses, travel speeds, weights, costs and combat cadence are design choices. No text, images or models from those articles are bundled. Keep new interpretations labelled using the [project evidence scale](../../PROJECT_SCOPE.md#evidence-and-other-periods).

## Rules shared by play and tools

[Systems/index.mjs](../Chronicle/Systems/index.mjs) is the public interface. It needs modern ES modules and no package, DOM, wall clock or network. See [catalog.mjs](../Chronicle/Systems/catalog.mjs) for immutable English and Brazilian Portuguese names, descriptions, prices, enemy patterns, error messages and tuning bounds.

| Background | Might | Agility | Insight | Starting weapon |
| --- | ---: | ---: | ---: | --- |
| `runner` | 2 | 3 | 1 | Walking staff |
| `porter` | 3 | 1 | 2 | Short club |
| `scribe` | 1 | 2 | 3 | Walking staff |

* Might raises health, carrying capacity and damage. Agility improves speed, stamina and recovery. Insight widens the parry window and reduces some equipment prices. A purchase always costs more than its resale value.
* The padded vest absorbs more damage. Above half the carrying limit, added mass slows movement and increases stamina costs. The sash adds 3 kg of capacity. Hand wraps reduce guard cost before rounding.
* A meal restores resources immediately. Bread adds 12 maximum stamina, figs add 4 stamina recovery per second. The latest meal replaces the previous bonus. The effect ends at victory, defeat or surrender. Eating and resting require peace.
* Experience thresholds are cumulative, starting at 50 and 125. Each new level awards one point. Train a stat up to rank 6, with an overall level cap of 13. Apprenticeships use experience as a threshold and leave all of those points available.
* A quest item such as `blue_strip` or `wax_tablet` weighs nothing and cannot be sold or stashed. An equipped copy remains inside the pack's count. `available` subtracts that copy. Quest and duel receipts share `claimed`, so prefix new keys by feature.

### Apprenticeships · Aprendizado

The three schools are fictional **D/E** ways to learn from a livelihood. A background invites the player into one school. The work they take on opens others. The default character has no active lessons. Each peaceful ending of the investigation can open all three schools and reach 50 XP with no repeat jobs.

| School | Any one invitation suffices | Basic lesson |
| --- | --- | --- |
| The porters’ road · Caminho dos carregadores (`road`) | Courier, Anna’s order (`loaf_order`) or accepting The Fourth Cup (`market:fourth:accept`) | Half the penalties above half capacity, same carrying limit, 8% lower sprint cost |
| The practice yard · Pátio de treino (`yard`) | Porter, any first victory (`duel:*`) or settling Leon’s claim (`loaf_settlement`) | An extra 0.10 s to land a counter after a parry or a successful sidestep |
| The workbench · Bancada de ofício (`bench`) | Scribe, Irene’s account (`loaf_weaver`), any completed pottery delivery or the quay inquiry | Save a coin on the first eligible weapon or padded vest in the journey |

Choose one school, then one of its two specialties at 50 XP. Leave at any time outside a bout to try another combination. Learning and leaving preserve health, fatigue, meals, pack contents, prices already paid and receipts. Effects come from the current path in [apprenticeship.mjs](../Chronicle/Systems/apprenticeship.mjs). A new choice never changes an item definition.

| School | Specialty | Benefit | Cost |
| --- | --- | --- | --- |
| Road | Relay pace · Passo de revezamento (`relay`) | 5% faster sprint at 75% of ordinary cost, replacing the school’s 92% rate | Recovery starts 0.30 s later |
| Road | Slip the blow · Esquiva rente (`slip`) | Escaping an incoming hit refunds 80% of the actual sidestep spend | Guard cost rises 15% |
| Yard | First touch · Primeiro toque (`riposte`) | Quick counter deals 1.95× base damage | Heavy counter falls to 1.25× |
| Yard | Full turn · Giro completo (`drive`) | Heavy counter deals 1.90× | Quick counter falls to 1.20× |
| Bench | A measured meal · Refeição na medida (`ration`) | Recover 4 extra stamina per second while fed | Recover 2 less per second without a meal |
| Bench | Steady grip · Pegada firme (`grip`) | 25% lower guard cost before rounding | Parry window narrows by 0.04 s |

The bench discount applies after Insight and only above the floor of resale plus one coin. A bulk order gets one discount on its first unit. The purchase records `apprentice:bench:rebate` in the same transaction. Previews, unsuccessful orders, food, accessories and prices already at the floor leave it unused. Selling, changing schools, dressing and reloading cannot renew it. `quote` gives the first unit price, while a successful trade event includes `qty`, first-unit `price` and the complete positive `total`.

Use `apprenticeship(game, 'en')` or `apprenticeship(game, 'pt')` from the public interface. Each entry in `schools` has localized `name`, `description`, `unlock`, `unlocked`, `active`, `ok`, `reason` and `specialties`. The top-level `school`, `specialty` and `active` are IDs or null. `rank`, `nextXp` and `reset` describe progress and whether leaving is possible. A successful change emits an `apprenticeship` event with the previous and current paths in `previous` and `talents`.

### Use the same transactions in every interface

```js
import { act, apply, available, createGame, inspect, load, quote, save } from './Systems/index.mjs';

const game = createGame('scribe');
const cost = quote(game, 'bread').buy;
const order = { type: 'buy', id: 'bread' };
if (act(game, order, { dryRun: true }).ok) {
    // In a timed exchange, call this once at handover. Cancel by omitting it.
    act(game, order);
}
const decision = { key: 'example:share', items: { bread: -1, blue_strip: 1 }, xp: 50 };
if (available(game, 'bread') && apply(game, decision, { dryRun: true }).ok) {
    apply(game, decision);
}
const resumed = load(save(game));
```

`act`, `apply`, `advance` and `retune` return `{ ok, reason, events }`. Resolve errors with `catalog.messages[reason][lang]`. A preview is a check. It reserves no items. Check the final result too. `apply` validates signed coin and item deltas, nonnegative XP and a unique optional key before committing all or none. No failure spends a coin or claims a receipt.

| Action type | Fields |
| --- | --- |
| `buy`, `sell`, `stash`, `take` | Item `id` and optional positive `qty` |
| `equip`, `unequip`, `use` | Item `id`. Replace the last weapon by equipping another. |
| `train`, `rest` | Stat `id` for training. Rest restores health and stamina. |
| `learn`, `unlearn` | School or specialty `id` for learning. Leaving clears this path. |
| `grant`, `pay` | Unsigned `items` and `coins`, optional receipt `key`. Grants also allow `xp`. |
| `duel` | `id` of `spar`, `leon` or `master` |
| `guard` | Boolean `held` on press and release |
| `attack`, `heavy`, `dodge`, `yield` | No additional fields |

`save` validates and serializes player state version 2. The outer campaign remains version 1. `load` accepts a string or object. A legacy player record must have exactly the original keys. Migration adds an empty `talents` array and updates the inner version. Both paths validate inventory, receipts, stat totals, active swings and timing. Version 2 additionally checks the invitation, parent and earned XP for each learned node. No branch is inferred from an old build or receipt.

Invalid saves throw before installation. Keep the old session until all world, story and game sections validate. Save world position, headings, camera, input ownership and story state in the outer application. Release held guard when input focus is lost. Freeze the simulation while a menu owns the clock.

### Resolve a frame

1. Submit the input edge with `act`. React to its events as well as the events from `advance`.
2. Use `inspect(game)` for `speed`, `sprintSpeed`, `canSprint`, `player.moveScale` and the opponent's `desiredDistance`, `approachSpeed`, `retreatSpeed` and `cooldown`. The renderer owns navigation, collision, facing and camera.
3. Call `advance(game, seconds, { distance, facing, enemyFacing, lineOfSight, sprinting, moving })`. Supply centre distance in metres and booleans for the other fields. Contact uses the geometry supplied for that call. Subdivide long frames with fresh positions if movement could cross a reach boundary. The 100 Hz rules retain the fractional tick between calls.
4. Read `inspect` again. `player` and `enemy` expose action, phase, elapsed time, duration, contact time, reach and progress. Map a clip's apex to `contact` and its tail to `duration`. The opening of a swing emits `attack`. Only a `hit` event changes health. Reaction, guard break, miss and parry can interrupt a pose. Treat an empty `enemy` as peaceful.
5. Process `duelEnd` once. Results are `won`, `lost` or `yielded`. A first victory can grant a receipt. Defeat leaves the player alive. Keep a dialogue exit and a nonviolent route available.

For comparisons, `inspect` includes `sprintDelay`, `dodgeRefund`, `parryCounter`, `evadeCounter` and both strikes’ `counterDamage`. They describe the next move. A sidestep in progress retains its original spend through live tuning changes.

For an Unreal port, convert centre distances from centimetres once at the boundary. Reuse the baker's commit-at-contact convention. Reproduce the fixed ticks, apex timing and receipts in native code before feeding HUD, animation and audio. Compare a recorded action sequence with the Node tests. Verify the visitor walk, cancellations and trade review separately after any port.

## Combat timings

| Weapon | Reach | Quick contact / end | Heavy contact / end | Base damage, quick / heavy |
| --- | ---: | ---: | ---: | ---: |
| `baton` | 1.47 m | 0.23 / 0.54 s | 0.44 / 0.96 s | 13 / 26 |
| `staff` | 1.95 m | 0.32 / 0.72 s | 0.60 / 1.23 s | 16 / 32 |
| `sword` | 1.74 m | 0.29 / 0.68 s | 0.58 / 1.28 s | 19 / 39 |

A held guard can absorb a frontal hit until stamina breaks. A fresh guard shortly before impact can parry, spending about a quarter of the normal block cost and opening 0.85 s for a counter. The starting window is 0.16 s plus 0.025 s per Insight rank above one, rounded to ticks. Rapid releases cannot restart the window continuously. A sidestep lasts 0.54 s and evades from 0.05 s through 0.35 s inclusive at defaults. Escaping a real contact refunds 45% of the cost rounded down and opens 0.80 s for a counter. A counter hit adds 55% before rounding. A heavy strike can break a planted guard. The final 0.12 s of a controllable move accepts one queued input.

`validateTuning(patch)` supplies `{ ok, value, errors }` over defaults. `retune(game, patch)` merges a validated patch over the live values. A swing in flight retains its damage, range and timing. A health edit preserves the opponent's remaining fraction, rounded to a living whole number. Generate controls from `limits`. Each slider step is an editing aid. Any finite number inside the bounds is valid.

## The Fourth Cup

An optional delivery gives the potter’s daughter enough cups to invite the neighbors into her first room. In [market.mjs](../Chronicle/Systems/market.mjs), call `marketSites(world, ground)` once per district load. It returns `potter`, `scale` and `table` markers with reachable foot positions, target coordinates and the actual source objects. A missing route returns `null`. The application owns the proximity check.

The [placement resolver](../Chronicle/Systems/market-sites.mjs) looks first for the existing pottery display, cashier’s balance and table by the well. This keeps the sketch, the cashier’s camera and the two witness walks tied to the same public stall when a bake adds another scale. When those displays are missing, a supplied `world.wares` version 1 can provide a pottery bench, a balance beside a bronze weight and a meal table beside a stool. It requires different households. Call `marketSites(world, ground, {household:true})` to study only the household circuit. These static meshes stay in place. The commissioned set travels as an agreement, separate from the visitor’s equipment.

* Read `marketView(game, site, lang, packing)` for localized text, actions, next site and optional load. Start with packing zero. Pass the returned `packing` from `marketAct(game, site, actionId, packing)` into the next view. Closing the panel resets loose counters. Agreements, the one-coin packing service and the selected reward persist through `market:fourth:` receipts.
* If a load is present, append `scaleFigure(view.load, previousLoad)` from [scale.mjs](../Chronicle/Systems/scale.mjs). The previous load is optional. Its return value is a responsive SVG. The two pans stay level during motion. Reduced-motion preferences suppress animation.
* **D.** The jug, bowl and cup follow the design masses in the 89 district’s `District/Art/Shared/Props/props.json`. Each small counter stands for a vessel. The jug is fixed on the left. A 900 g jug and two 150 g cups balance two 450 g bowls and two more cups at 1200 g each. Identical basket weights cancel. These are modern game readouts.
* **C.** Compare the Met’s [Bowl with Cheetah](https://www.metmuseum.org/art/collection/search/465951) and [Bowl with Bird of Prey](https://www.metmuseum.org/art/collection/search/466117), both dated broadly to the 11th–13th centuries. [Gülbahar Baran Çelik’s Yenikapı report](https://akmedmedia.ku.edu.tr/Hayirseverlik/2023/Shopping_Symposium_abstracts_38.pdf#page=5) describes scales and earlier weighing equipment at the port. **D/E.** The exact shop, balance mechanism, counters, prices, family and events are invented. The SVG is original.

## Repeatable evidence

Run from `Constantinople1150/Chronicle`. The browser check uses the project's Python Playwright environment and installed Chrome. Pass `--channel msedge` to use Edge instead.

```powershell
node --test
node Systems/balance.mjs
node Systems/balance.mjs --count 24 --seed 1150 --json
node Systems/balance.mjs --study --laden
node Systems/balance.mjs --study --encounter master --strategy quick
node Systems/balance.mjs --study --encounter master --strategy counter
node Systems/balance.mjs --build runner --encounter leon --strategy guard --accessory wraps --meal bread
node Systems/balance.mjs --talent slip --strategy evade --jitter 120 --json
python -X utf8 Systems/test/lab_smoke.py --screenshots
```

Pass an exported JSON path as the first argument to `balance.mjs` to compare a change. The default report covers all three backgrounds, three encounters and five input strategies. `--study` compares the same inputs across no school, three schools and six specialties. The default study pairs Courier and Leon with sidestep inputs. `--help` lists the controls. The smoke check opens its own loopback port. Optional screenshots go to ignored `Work/Systems`.

The first pass exhausted successful sidesteps too quickly. Tracking spending at input time exposed the problem. A refund only when an incoming strike would otherwise connect rewarded good timing while preserving the cost of empty dodges. The first interface pass also used the same identifier for a button and its SVG symbol. The browser check now asserts unique IDs and exercises reset, replay, file roundtrip, rejection, language, widths 320–1440 px and a browser without workers.

With starter equipment and default tuning, 24 trials per row, first seed 1150, 260 ms base reaction and ±270 ms timing error, the Courier produced these repeatable comparisons.

| Encounter | Strategy | Wins | Median seconds |
| --- | --- | ---: | ---: |
| First lesson | Press attack | 24 | 3.43 |
| Leon | Press attack | 0 | 9.03 |
| Leon | Early guard | 0 | 12.795 |
| Leon | Sidestep | 20 | 13.825 |
| Leon | Timed parry | 24 | 6.72 |
| The old hand | Timed parry | 14 | 10.745 |

Adding hand wraps and bread brought the Courier's early guard against Leon to 20 wins in the same 24 trials. The [simulation](../Chronicle/Systems/simulation.mjs) drives game inputs along one clear lane from 2.85 m apart. Timed responses use the exposed contact signal plus seeded error. Seed spacing is 7919, wrapping through 1–999999. Only the lab cuts off a bout after 60 s. Health at defeat is measured before recovery. The bout model omits sprinting, terrain, line-of-sight changes and camera motion. These are regression cases. Human difficulty, footing, animation quality and feel still require playtests in the street.

### Apprenticeship comparison

The development pass began at `5e28577`. The reference encounter is the agreed bout with Leon at Exchange/Stalls, with the campaign at dawn. The browser yard is a separate dashboard using the Dawn Approach image. It needs no 3D profile. Its independent field test runs from full stamina until exhaustion, then counts recovery ticks until running is available again. The two shop prices are independent initial quotes. Delivery loads use ordinary 450 g loaves. Test specialties receive 50 XP on a disposable character with the level point unspent.

With the same seeds, 10 choices, three backgrounds and seven combinations of encounter and response produced 5,040 simulated bouts. The Courier against the old hand showed the cost of favouring the wrong counter. Timed parry attempts a heavy return when there is enough time. Parry and tap favours the quicker contact.

| Courier lesson | Parry and tap, wins / 24 | Timed parry, wins / 24 |
| --- | ---: | ---: |
| None | 12 | 14 |
| First touch | 14 | 11 |
| Full turn | 4 | 15 |

The Courier carries fourteen spare loaves at 8.05 kg total, just under 8.20 kg. The first sprint covers 34.2 m untrained, 42.1 m on the road and 54.4 m with Relay pace. Recovery until another sprint takes 2.22, 2.22 and 2.52 s respectively. With an ordinary light pack and no sprinting, Relay pace leaves the simulated duel unchanged.

An early Slip the blow returned 70% and charged 20% extra for guarding. Across all three backgrounds the sidestep strategy won 56 of 72 bouts against Leon, below 60 without lessons. An 80% refund with a 15% guard surcharge reached 61 of 72, rising to 67 with ±120 ms timing error. A 90% refund with a 25% surcharge also reached 67, but won only 17 of 72 against the old hand at ±200 ms compared with 20 at the chosen values. All variants charged full price for an empty dodge.

The compatibility check replayed 15 campaign envelopes generated from the old rules, covering every new background, a live swing in each and all nine combinations of background and peaceful ending. The committed test recreates the legacy key set around an active campaign in memory. It needs the prepared district. Saved journeys and generated screenshots stay outside source control.

The development check passed 44 Systems tests and the full 134-test Chronicle run. Headless Chrome exercised both languages at widths from 320 to 1440 px, including a 1280 × 720 laptop layout, pinned measurements, trial lessons, a loaded pack, replay and a fallback without workers. This dashboard check measures rules and layout. A separate in-game playtest is still needed to judge challenge and movement by hand.
