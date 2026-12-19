# The Twelfth Loaf · story and evidence

Development script for the [Chronicle district](../Chronicle/README.md). This page reveals the outcomes. The English and Brazilian Portuguese in [story.json](../Chronicle/Story/story.json) are original fiction.

## Start at the oven

Eleven workers have already collected bread. Irene paid for twelve. The last loaf has two claimants. A woman who spent the day winding thread has fallen ill. A porter accepted the promise of bread to carry her bundle. Each has a strip of cloth.

The [existing district](../README.md) gave us a bakery with a working oven, the exchange, a weaver’s yard, a house by a well and a view of the Milion. The visitor can already handle a loaf. The new dramatic question is who gets to eat it. The second question is whose name the player is willing to say aloud.

Run `Develop.cmd RPG` in a [prepared checkout](../../DEVELOPMENT.md). Start a journey and follow the bakery marker. Use **F** to walk the suggested path, **E** to speak, **J** for the journal and **M** for the map. At the second investigation, listen to the woman above the well. A missed clue has a recovery line. The packaged Unreal visitor walk remains a separate experience.

## People and promises

| Speaker and stop | What this person wants | Performance and continuity |
| --- | --- | --- |
| **Anna / Ana** · `Bread.Door` | Keep the bakery’s accounts without ruining a relationship. Her brother bakes. A stranger can judge without inheriting her debts. | Let the crackle of the crust precede her first words. She offers the loaf, then Zoe’s strip. If the porter eats, Anna sends broth from her own pot. |
| **Irene** · `Weavers.Yard` | Keep a buyer from moving his work elsewhere. Her sister Thekla once mended a tie Irene still uses. | Stop winding only at the sister’s name. Irene can ask for discretion. The player can refuse to promise it. |
| **Leon / Leão** · `Exchange.Stalls` | Be paid for carrying a warp and keep his standing in the market. | The staff bout is voluntary. He talks after a victory, a defeat, a surrender or no bout at all. He remembers a helping hand when negotiating another job. |
| **Zoe / Zoé** · `WellHouse.Facade` | Put right a promise she left ambiguous. Protect Irene from another false letter. | Her weakness affects how she lowers the parcel. She chooses whom to trust. Her opening line remembers exactly how the bread was settled. |
| **A voice in the crowd / Uma voz na multidão** · `Headway.Mile` | Get two names, then an answer for a weaver. | Keep the voice close. A sleeve turns to reveal a mend. The stranger’s evidence is persuasive but the player can still withhold the names. |

Thekla / Tecla remains offstage. She disliked sewing and rushed her last stitch. A useful test for a new scene is whether a player could recognise this woman’s work before hearing her name.

### The evidence in the player’s hands

- **The cloth.** Zoe’s lower half, `selvedge_b`, has three short yellow stitches. Leon’s upper half, `selvedge_a`, carries two short stitches and a longer sixth. Fit the torn edges together with blue borders on the outside. The diagonal continues. Only Zoe’s half travels with the player as `blue_strip`. Leon keeps his.
- **The tablet.** The Greek question is a modern composition for a fictional prop. The numbers belong to Zoe’s recollection of a game. A player who hesitates at the Milion recalls her voice. Two coins on the cord remain earmarked until the errand ends.
- **The throw.** Two, six and five total thirteen. Twelve pre-paid loaves brought thirteen mouths. [The district board](../District/Tools/domestic.py) and [the handheld study](../Chronicle/Characters/props.py) both use those faces. The upstairs table can motivate the writing even if a build only permits speaking from the street.

Compare the [character workshop](ChronicleCharacters.md) with the [systems notes](ChronicleSystems.md) before renaming a prop, changing the agreed fee or giving away a quest item.

### Consequences that must survive a rewrite

**The Twelfth Loaf / O décimo segundo pão.** Hear the witnesses in either order. The player can even leave a question open, speak to the other witness and return. Anna can divide the loaf, give it to Zoe, give it to Leon, sell another for a coin or accept a loaf from the player’s pack. Each solution has its own journal entry and response at the well. The choice remains meaningful when both purse and pack are empty.

**The Emperor’s Throw / A jogada do imperador.** Zoe’s clue brings the player to the Milion. A correct answer can earn experience directly. A recovered answer still advances the investigation. Matching the torn edges or catching the tablet cord opens different ways to question the stranger.

| Outcome | What has changed | What remains unresolved |
| --- | --- | --- |
| `witness` · A street of witnesses | Speak both names in public. A fish seller identifies a ship. The buyer hears about Zoe. A broken promise changes Irene’s response. | How much does the workshop lose when the buyer hears? |
| `thumb` · A mark of her own | Bring the wax back to Irene. She can press a scarred thumb into it and decide what to carry to the water. | Who works the loom while she is gone? |
| `thread` · A fair hire | Agree a price with Leon before he leaves. He takes one of Zoe’s two coins. Stronger proof changes the closing image. | Whose answer will the ship actually carry? |

A future quay chapter could start from a fish seller’s drawing, a thumbprint or a paid porter. Preserve those distinct leads and the fate of the buyer’s order. A claimant might confront the player about a loss even after the player has solved the immediate dispute. The quay chapter is a proposal. No current objective requires leaving this district.

## The city’s margins · À margem da cidade

Take the optional walk in any order. Open **J** and choose **City notes**. Pick an unread drawing for a clue and **Show on map**. You can also open **M** and switch between **Places** and **City notes**. Choose **Walk there** or **Visit now**. Both face the detail on arrival. **V** gives a closer first-person view.

Press **R** nearby and follow the picture or open **Describe the drawing**. Choose with a click, a tap or **1–3**. A wrong answer gives a hint without taking anything. Use **Esc** to return. At the money changer’s stall, **E** still opens the delivery while **R** studies a cord. Away from a detail, **R** opens the notebook. You can read a discovery anywhere from the journal.

| Pair | Where to look | What the two observations ask |
| --- | --- | --- |
| The key to the city | Bread on the counter at `Bread.Walkup` and the western arch at `Headway.Mile` | A knife can divide one loaf. A legend promises enough food for a city. Who actually made room for another mouth today? |
| Two ways to count | The balance at `MarketLight.Money` and a throw of dice heard from `WellHouse.Gallery` | When do you want the same result twice? Carry Zoe’s answer to the Milion, then read this pair again. |
| Whose name survives? | A street loom near `Courts.Stoa` and the pattern cords beside `Zeuxippos.Work` | The worker leaves a mark on the treadle. The names on the silk belong to officials. Who should know Zoe’s name? |

A pair adds a line that changes with the player’s decisions. The sixth observation reveals a last entry on that page and in the journal. It changes when a particular lead to the quay emerges. The notebook saves the discovery IDs in order and a format version. A separate optional marker remembers the detour. Finding the detail returns guidance to the earlier errand or story objective. The notebook reads current story flags and never changes equipment, receipts, experience or the course of an investigation.

The [English desk copy](http://127.0.0.1:11500/Story/editor.html?notes=1) and [Portuguese desk copy](http://127.0.0.1:11500/Story/editor.html?lang=pt&notes=1) let writers try any drawing from the current scene or rehearsal. Use **Clear study marks** to restart this disposable copy. Research titles open the fixed links in [margin-data.mjs](../Chronicle/Story/margin-data.mjs) only at the desk. A draft cannot supply a link. The [illustrations](../Chronicle/Story/margin-art.mjs) and interactions are **D**. Each reading separates the invented moment from a dated claim and its limit.

### Placing a detail

The survey stores one walkable height per cell. Pinning an interaction to the upstairs table could put a visitor on the floor below it. Place the visitor outside the gallery and let someone upstairs draw the throw instead. The working loom is another, street-level instance. See the [district loom generator](../District/Tools/weaving.py).

Use named stops and small local offsets. Check the first-person view as well as the path. The default workroom view hid the pattern cords behind two braces. Walking around the loom brought the pale toggles into view. The [notebook](../Chronicle/Story/margin-book.mjs) rejects a bad floor, a blocked approach or an absent stop. Keep every question answerable from the drawn detail and its description even when a passer-by blocks the camera.

In [Campaign](../Chronicle/Engine/campaign.mjs), a survey position describes the visitor’s feet and gaze. The usual offset for standing clear of a speaking character gave the wrong viewpoint. Keep these markers out of the speaker and trade list. The district and the [modal reader](../Chronicle/Story/margins.mjs) share one notebook. The desk creates a separate one without a district.

## What the evidence supports

Use the [project evidence scale](../../PROJECT_SCOPE.md). A grade belongs to the precise claim beside it. A historical text can directly attest a story people told without proving that the story happened. Source pages checked 19 December 2026.

| Grade | Claim and limit |
| --- | --- |
| **A** | The target year falls in Manuel I Komnenos’s reign, 1143–1180. [Paul Magdalino, The Empire of Manuel I Komnenos](https://www.cambridge.org/core/books/the-empire-of-manuel-i-komnenos-11431180/533E3D09EB77BA12C4073296E5BEB54C). |
| **B** | Roger II’s forces took silk workers from Thebes to Sicily in 1147. [Archaeological Museum of Thebes, Middle Byzantine period](https://www.mthv.gr/en/permanent-exhibition/middle-byzantine-period/) and [Gang Wu, discussion of the sources and notes 7–8](https://www.cambridge.org/core/journals/byzantine-and-modern-greek-studies/article/metropolitan-and-the-theban-silk-industry-a-hypothetical-reconstruction/F7205EBA0C17B7A82634034FFA74E1B8). Niketas Choniates wrote later. The sister’s capture, journey and contact three years later are **D**. Her presence on a particular ship is never established. |
| **B / E** | Bread was a staple. [Johannes Koder, Everyday Food in the Middle Byzantine Period, printed p. 142](https://www.pomedor.mom.fr/sites/pomedor.mom.fr/files/documents/publication/Koder%20Everyday%20%20Food%20in%20the%20%20Middle%20%20Byzantine%20Period%20flavours%20and%20delights%202013.pdf#page=22). The [district source notes](HISTORICAL_SOURCES.md) put documented bakers farther west. This shop’s exact position on the eastern Mese is **E**. |
| **A / C** | John II’s 1136 foundation charter for the Pantokrator specifies a daily white loaf for patients and certain attendants. See [Paul Gautier’s edition, p. 91](https://www.persee.fr/doc/rebyz_0766-5598_1974_num_32_1_1481) and the Dumbarton Oaks translation in *Byzantine Monastic Foundation Documents*, document 28, §45, p. 759. This institutional provision offers a comparison for allotted food. Irene’s private arrangement is **D**. No citywide ration or wage schedule is implied. |
| **A / C** | [Agathias, Greek Anthology IX.482](https://anthologiagraeca.org/passages/urn:cts:greekLit:tlg7000.tlg001.ag:9.482/) gives Emperor Zeno’s three dice and describes how the throw exposed his white pieces. It is an earlier literary account. The family game, recognition test and bridge to thirteen mouths are **D**. Its reconstructed board is one interpretation. |
| **C** | The [Met’s wooden tablets from Byzantine Egypt](https://www.metmuseum.org/art/collection/search/473393) date to 500–700 and have recessed wax surfaces. The [British Library’s writing-tool survey](https://www.bl.uk/stories/blogs/posts/keep-taking-the-wax-tablets) explains the stylus. These are comparisons for the object. A twelfth-century Constantinopolitan courier using this inscription, cord and fee is **D**. |
| **C** | The [Met’s eighth- to ninth-century balance weights](https://www.metmuseum.org/art/collection/search/473640) carry marks for six, two and one ounces. They support the idea of measured exchange. Our scales, the one-coin loaf and the fantasy purchasing power of a generic coin are game choices. |
| **A / B / E** | An elephant-patterned silk now at Aachen names Michael and Peter, the latter an official of Zeuxippos. The [Berlin Academy’s Michael entry, no. 25323](https://telota.bbaw.de/pmbz/scripts/browse.xql?target=PMBZ27477) discusses the inscription and difficulty of dating it. [Radboud University, Water in Istanbul](https://istanbul-su.rich.ru.nl/installation/details/11/) describes reuse of part of the baths for silk production. The arrangement of rooms, looms and workstations in 1150 is **E**. |
| **B / D** | The [Milion](https://www.thebyzantinelegacy.com/milion) marked the start of the Mese. A tale in *Patria* 2.29 credits a locked chain there with keeping the city supplied. [Albrecht Berger, The Statues of Constantinople, pp. 4–5](https://assets.cambridge.org/97811089/58370/excerpt/9781108958370_excerpt.pdf#page=5) compares the conflicting accounts and doubts popular reconstructions of the figures. Treat the chain as a legend. The three knocks and meeting are **D**. |

All named residents, dialogue, staff challenge, cloth receipt, workshop dispute and individual outcomes are **D**. The setting does not make any of them a period custom. The script uses modern conversational English and Brazilian Portuguese. These research links document the writing. No source illustrations or quoted translations are redistributed. Follow the [project credits](../CREDITS.md) for the district photographs, geometry and fonts.

## Write and test a branch

1. Run `Develop.cmd Story` or open the [story desk](http://127.0.0.1:11500/Story/editor.html) on the existing service. Use the same host and port as the district. Append `?lang=pt` for Portuguese. Search looks in both languages and accepts unaccented names.
2. Pick a scene and select a line or response. Check both text boxes. The soft budgets are 150 characters for dialogue and 65 for a response. Keep the action and its consequence legible at 1280 × 720.
3. **Add a question** makes a reversible exchange, up to four responses per line. **Insert a line** adds a beat after an existing response and keeps costs on the original response. **Direction** controls the gesture and object cue. **Journal** changes the objective and any linked entry.
4. **Rehearse** creates a disposable character near the selected line. The desk reports if reaching it required adjusting the starting equipment or background. Force a duel outcome to test its writing. Use the district to assess timing, stance and contact. Try no bread and zero coins.
5. Open **Routes verified** for diagnostics, route counts or **Restore original**. Undo can reverse a reset or an import. The natural text-field undo shortcut applies while typing. The toolbar undoes a complete edit.
6. **Play draft** passes the checked JSON to `/?draft=1` and uses separate journey slots. **Export** downloads `story.json` for review. The desk’s browser cache never edits tracked source. Review changes to the exported JSON alongside the [canonical script](../Chronicle/Story/story.json) before adopting them.

### Working contract

- The first matching stage controls available speakers. All its `all` flags must be present and none of its `until` flags may be present. A speaker can resume a separate cursor. The first matching text variant wins.
- Keep node, response, flag and receipt identifiers stable. History entries use `node/response` or `@/outcome`. A save reconstructs flags and journal entries from that history. The game’s transaction receipts and protected items are checked separately. A replay never pays twice.
- Give each mutually exclusive settlement the same receipt key. The shared [player reducer](../Chronicle/Systems/player.mjs) checks the complete price and reward before committing either. A failed payment leaves the player on the same line.
- Keep a way through with no spare items or skills. A failed comparison can cost an optional insight. It must leave a reason to keep talking. Reversible questions must leave the purse, journal and flags alone.
- A visual cue needs a second route through the dialogue. The tablet study carries a question with no numerical marks. An early recovery line described scratches a player could never find. The revised line recalls Zoe counting instead.
- Check both interview orders and an interrupted question. Rolling back the last action alone fails if the player visited someone else in the meantime. The [story interpreter](../Chronicle/Story/index.mjs) rewinds only that speaker’s reversible exchange. The [desk tests](../Chronicle/Story/test/desk.test.mjs) exercise an intervening saved duel.

### Verification

From the repository root in the project environment, run the following checks.

```powershell
node.exe --test Constantinople1150/Chronicle/Story/test/story.test.mjs Constantinople1150/Chronicle/Story/test/desk.test.mjs Constantinople1150/Chronicle/Story/test/margins.test.mjs
.\.venv\Scripts\python.exe -B -X utf8 Constantinople1150\Chronicle\Story\qa_editor.py --captures
.\.venv\Scripts\python.exe -B -X utf8 Constantinople1150\Chronicle\Story\qa_margins.py --captures
```

The opening script covers 37 dialogue nodes, 68 responses, 10 objective stages and three endings. The [validator](../Chronicle/Story/validate.mjs) explores 6,244 distinguishable narrative states in this revision. It folds paths whose remaining observable facts agree. These are structural checks. The [regression suite](../Chronicle/Story/test/story.test.mjs) also exercises the actual inventory reducer, interruption, legal replay, all five bread choices and all backgrounds at zero coins. Generated route checks run when district review data is available.

The [notebook tests](../Chronicle/Story/test/margins.test.mjs) try all 720 discovery orders, invalid saves, retries, three pairs and the closing lines. With the district prepared, they check positions against the actual models, follow all six guided routes, travel and reload after every discovery.

The browser checks use temporary local profiles. The editor check exercises both languages, import, export, undo, rehearsal, narrow screens and the payload sent to the draft URL. It intercepts that destination so the desk can be tested without a city bake. The notebook check runs the desk and a small game fixture for keyboard focus, map and save callbacks, source links and layouts.

After `Develop.cmd PrepareRPG`, test the [actual district walk](../Chronicle/Tools/notes.py) with Chrome.

```powershell
.\.venv\Scripts\python.exe -B -X utf8 Constantinople1150\Chronicle\Tools\notes.py --captures
.\.venv\Scripts\python.exe -B -X utf8 Constantinople1150\Chronicle\Tools\notes.py --captures --lang pt --touch
```

Each run uses both languages and checks the journal, two map layers, a guided walk, all six viewpoints, retries, simultaneous **E** and **R** controls and a full reload. The second run enables large text and the on-screen stick, tests the controls at 320 × 640 and reloads during a detour. This tests a desktop browser with touch controls visible. Physical touchscreen behaviour and the packaged Unreal walk need separate checks. Optional captures go under ignored `Work/Story/QA`.
