# The Regia interface

Use this directory to design, implement and compare the interface of [Constantinople 1150](../District/Regia.uproject). It brings the screen descriptions, visual rules, alternative styles, controls, inspections and code index together. The game paints its own frames in Unreal. The browser opens a local review of those frames.

| I want to… | Start here |
| --- | --- |
| Review the whole game | Open `index.html` in an extracted review ZIP. From the repository root use `.\Develop.cmd Interface` for the full city or `.\Develop.cmd Interface -Map first-hill` for First Hill. |
| Follow one player interaction | Start in **Journeys**. Use [journeys.json](journeys.json) for the ordered steps and hand a named route to another contributor. |
| Inspect a character in motion | Open [Model review](../Docs/ModelReview.md). Use **Tab** for the cast, **M** for motions and **F** for hand or head detail. Compare the `model-review` journey. |
| Inspect a weapon or garment | Open **Equipment gallery**, choose a slot and select a model. Turn it with **[** and **]**. |
| Propose different colours and rules | Choose a base in **Design system**, then open **Palette workshop**. Download the JSON to keep the proposal. |
| See every panel, how it opens and what to test | Browse [Screens](Screens) by task. Use the stable screen ID in a review or a change request. |
| Understand the design | Read [Design](Design.md), then [system.json](system.json) for the roles, sizes, shots and fixture notes. |
| Change a panel or control | Find the owner in [Implementation](Implementation.md) and open the linked file in [Regia](../District/Source/Regia). |
| Try an alternative alongside other contributors | Follow [the working agreement](AGENTS.md). Give each design a separate variant, Git branch and worktree. |
| Hand a task to another agent | Use **Copy handoff** on a screen or send a [scoped source book](#give-an-agent-the-implementation). Claude can start at [CLAUDE.md](CLAUDE.md). |
| Understand the evidence | Read [Rehearsals](Rehearsals/README.md), [the agent workflow](../Docs/AgentWorkflow.md) and [the chapter checks](../Docs/BellBelow.md#testing-in-unreal). |

## Start an Iron playtest

Follow the [Windows playtest](../Docs/IronPlaytest.md) for the tested revisions, screenshots to inspect, known issues and commands for both maps. Read the [Iron design rules](Design.md#iron-development-direction) and [reference studies](References.md#iron-study). Launch from a new development package. Keep the profile paths separate from existing playtests.

| Goal | From the relevant package root |
| --- | --- |
| Begin at home on First Hill | `CryptExpedition.cmd -Iron -Opening -Profiles ".\Checks\ResidentIron"` |
| Inspect a fighter and change equipment | `Play-Development.cmd -Mode Training -Iron -Profiles ".\Checks\YardIron"` |
| Open a model at impact | `Play-Development.cmd -Mode Models -Iron -Pose "warden/axe/heavy #118" -Profiles ".\Checks\StudyIron"` |
| Open the 44-object turntable | `Play-Development.cmd -Mode Gallery -Iron -Profiles ".\Checks\StudyIron"` |
| Open the archived full city campaign | From the Hagia Sophia package run `Play-Development.cmd ".\Checks\CampaignIron" --iron`. Use **1** for arrival or **2** for the street. |

For an Iron atlas pass choose `--variant iron`. The first screen of the Iron launcher has its own [native rehearsal](Implementation.md#resident-start). Omit the style argument on a standard playtest to see Regia. Use `-Folio` in the First Hill launcher or `--folio` after the full city profile path for the illustrated variant.

## Choose the world the player sees

First Hill residents start at Vines Lane. Open **Journeys → From Vines Lane to the Bell Vault** for the [combat prototype](../Docs/BellVault.md). Use `python -B atlas.py plan --map first-hill --journey first-hill-vault` to list the frames. The review combines separate captures of the house route, passage, solo fight and crowd.

Open **Journeys → A descent from Vines Lane** for [saved expeditions](../Docs/CryptExpedition.md). Equip a longsword upstairs, collect your first finds and take the stairs back home. The second run reopens the improved chest and checks what survives a defeat. Both runs use isolated test profiles.

For the archived campaign, **Full city** covers the voyage, bakery case and Upper Lykos campaign. **First Hill** covers the shared arrival and local case through the verdict, reward and return to the street. Its street plan, landmarks, journal shortcuts, pause warnings and end of the case have separate checks. The Mangana crypt walk is distinct from the campaign in the Upper Lykos Valley.

Look for the map beside the style and language on the screen index. Notes and illustrated handoffs belong to that map. Select the correct edition before importing a reviewer’s file. In each edition the artwork library preserves reference sheets for both maps.

From this directory use these commands for the smaller world. For the full city use `--map district`. With a Windows package the recorder reads the level in `RegiaBuild.json` and verifies it against Unreal’s own report. Without a package, tools default to the full city. Older unmarked recordings belong to the full city.

```powershell
python -B atlas.py check --map first-hill --json
python -B atlas.py plan --map first-hill --journey first-hill-trial
python -B atlas.py build --map first-hill --edition HillReview --source --zip
python -B sourcebook.py --map first-hill --journey first-hill-walk --out HillWalk --zip
```

Before recording, run `python -B atlas.py check --map first-hill --baked --json` or substitute `district`. The optional `--baked` check matches both languages against `District/Saved/DistrictReview/*.json`. Use `--baked <folder>` to check a different route bake. The `walk` command checks pending routes and languages before its first launch. These checks cover camera stops and action names. A native run still verifies timing and appearance.

Building a review without captures gives you the design, implementation links and open checks. Use `--strict` on a populated review to require Regia captures in both languages, or `--require-all` for all alternatives too. The [map rules](maps.json) select shared screens, map-specific recordings, journeys and changes to their instructions.

## Review in a few minutes

1. Unzip the whole review folder. Keep `media` and `art` beside `index.html`. Double-click the page. It uses local files, works offline and needs no web server, Python or Unreal. On a fresh clone the first build lists the states and their instructions. Take images locally or get the populated review ZIP from a teammate.
2. Start at **Screens**. Search by title, control, stable ID or C++ file. Try `city-quest-map`, `knot-offer-marker`, `pause-settings-save-error`, `inventory-hover`, `fitting-neck`, `combat-crossing-partner` and `crypt-side-map`. The list view adds the intended action to each row.
3. Open a card. Use **Single**, **Wipe** or **Side by side**. Compare the same moment in Regia, Cobalt and Porphyry. Check the EN and PT views, especially focus, legibility, reading order and controller hints. A missing view stays visibly empty. If builds differ, read both revisions under the image.
4. Use the arrow keys to move within your search. **C** switches comparison, **F** enlarges, **L** changes the game language. Press **?** for shortcuts. You can reopen a specific view with `index.html#screen/city-quest-map/cobalt/pt-BR`.
5. Rate the **first** design and write a concrete observation. Use **Copy handoff** for one screen or **Review → Export** for the session. Import keeps existing entries. A new screenshot gets a fresh decision. Browsers handle local storage differently for file pages, so export before moving the folder or changing machines.
6. **Design system** covers shared roles, typography, implementation and coverage. **Library** has the printed map, guide, settings and notice sheets at original resolution plus the development launcher transcript, startup flags and profile choices. When both editions are present, follow the link beneath a district map, local map or place sheet to see its full-city or First Hill counterpart in the same language. The Mangana crypt floor plan is shared. A sheet reflects the local art checkout when the review was built. The screen inspector identifies the executable that actually drew a capture.

The UI includes story spoilers. A screen proves its visible state. Check control feel, input transitions, audio, saving, accessibility and timing in the live game. The fixture labels explain staged checkpoints and responses such as a read-only settings store.

### Take a guided review

In **Journeys**, open **From the skiff to Mangana Quay** to see what the player learns at each step of the opening. Select **Jump to a step** to inspect a single moment. The arrows now follow the chosen interaction across screen families. **Next step** advances it. **Esc** returns to the journeys. A browser link like `index.html#journey/first-landing/arrival-clerk/regia/en` reopens that step. The order describes a player's path. Some captures stage individual encounters or profiles separately.

### Review one piece of equipment

Filter **Equipment gallery** by slot. The current collection has 44 items in 11 slots. Search in either language or enter a native key such as `piece-kite`. The 0°, 90°, 180° and 270° controls open corresponding frames in both panels. A link such as `index.html#screen/piece-kite/regia/en/180` opens the reverse view. The counter shows how many angles are present. The review keeps separate notes for each angle.

Use the piece checklist to inspect geometry and the fitting screens to check placement on a character. Include both in a handoff about a visible seam, collision or misplaced strap. The real gallery turns continuously. In the review, compare the four recorded positions. A collection card counts as complete only when all four views are present.

### Try a variation

In **Design system → Palette workshop**, select a reference and choose **Use as draft**. Adjust any of the 14 role colours, border weight, clipped corners or ornamental rule. Review the letter samples, edges and contrast across solid backgrounds. The readings do not account for opacity, lighting or the moving scene. The workshop preserves the draft while changing tabs. Download it before closing or reloading. Import a saved draft to continue. An existing ID becomes a new study when imported in the browser.

From the Interface folder, install the exported JSON with `python -B atlas.py import-style .\lapis.json` using the actual path to your download. The new ID belongs to the file. The command validates the full style and refuses existing directories. You can now launch and capture the new variant. The workshop draws material samples. All images in **Screens** and **Journeys** come from the native renderer.

## Work in parallel

Start at the repository root with `git status --short --branch` and `.\Develop.cmd Sync -Worktrees`. Create your own branch from the agreed published commit. While both map editions are under review, use the current tip of `origin/codex/first-hill-chapter` or its tested successor. Do not change another contributor's active checkout.

```powershell
git worktree add -b codex/ui-lapis ..\regia-lapis origin/codex/first-hill-chapter
Set-Location ..\regia-lapis
.\Develop.cmd Interface -Json
.\Develop.cmd Shell
```

In the project shell, set `$windows` to an existing, labelled development package's **Windows** directory. Then enter `Constantinople1150\Interface`. Commands below run here with Python 3.10 or newer. A linked checkout can share the installed Python toolchain and read an existing package. Build code and generated assets in the owning worktree.

```powershell
$windows = (Resolve-Path .\Constantinople1150\DistrictBuildDevExample\Windows).Path
Set-Location .\Constantinople1150\Interface
python -B atlas.py new lapis --from cobalt
python -B atlas.py check
python -B atlas.py play --windows $windows --variant lapis --entry inventory --lang pt-BR
```

Replace the example package directory with yours. Edit `Variants/lapis/style.json` before previewing. Other entry points are `walk`, `arrival`, `gallery` and `valley`. Each launch gets a new test profile. The [style codec](../District/Source/Regia/InterfaceStyle.cpp) passes 14 six-digit sRGB colours, clipped corner percentage, stroke percentage and the ornamental rule switch at startup. A data-only palette study can reuse the same compatible package. Use the inventory comparison, the loading skiff, pause and the night tracker to judge a whole design.

For a layout or interaction study, keep a distinct variant ID even with identical pigments. Change the actual paint, focus and input owners together in your branch. Build a new stamped package, record that branch and compare by ID. The printed artwork, some local pigments, world lighting and world geometry have separate owners. A palette switch alone cannot redesign them.

## Record and compare

```powershell
python -B atlas.py plan --area city
python -B atlas.py plan --journey galata-harbour
python -B atlas.py capture --windows $windows --variant lapis --lang en pt-BR --journey galata-harbour
python -B atlas.py walk --windows $windows --variant lapis --lang en pt-BR --journey galata-harbour
python -B atlas.py capture --windows $windows --variant lapis --lang en pt-BR --shot TestInterface TestPause TestLoadout
python -B atlas.py capture --windows $windows --variant lapis --lang en pt-BR --area story --keep-going
python -B atlas.py walk --windows $windows --variant lapis --lang en pt-BR --route BreadTrade LightDesk
python -B atlas.py build --edition Lapis --source --zip --open
```

`capture` runs the Yard shots and the authored keyboard rehearsals. `walk` runs named district inspections from [stops.json](stops.json) and uses baked routes in `District/Saved/DistrictReview` or `--route-folder`. Capture machines need the Windows build and rendering hardware. Leave other players' and editors' sessions alone. The runner stops for a live district session and each launch gets a new output directory. Use [the rehearsal guide](Rehearsals/README.md) to reproduce or extend a case.

For a full matrix omit the filters. At 1600 × 900 the actions below cover all supported route types. Add `--resume` to either command after an interruption. It reuses only verified local samples matching the exact package revision and executable, style, language, size and recipe. It reruns an incomplete route. Leave it out to force a fresh pass, including when baked district stops change.

```powershell
$styles = (python -B atlas.py check --json | ConvertFrom-Json).variants
python -B atlas.py capture --windows $windows --variant @styles --lang en pt-BR --keep-going
python -B atlas.py walk --windows $windows --variant @styles --lang en pt-BR --keep-going
$tested = (Get-Content (Join-Path $windows RegiaBuild.json) -Raw | ConvertFrom-Json).git_commit
python -B atlas.py build --commit $tested --require-all --source --zip
```

A partial build is useful for work in progress. `--strict` checks both languages of Regia, `--require-all` checks both languages of every listed style, and `--commit` restricts the **native** revision. Use `--size W H` on both capture and build to isolate other shapes. Named inspections use 1600 × 900, so omit the completeness flags for other sizes. FFmpeg, when installed, creates high-quality WebP previews. Use `--png` for lossless inspection. Original PNGs and proofs stay local.

To include one other design without a merge, give the **other checkout’s repository root** to `--peer`. Its variant JSON and matching takes populate that column. No program from the other checkout runs. For a known local style, `--library` can read another copy of `Work/Interface/Takes`.

```powershell
python -B atlas.py build --peer lapis ..\..\..\regia-lapis --edition ReviewTogether --source --zip
```

`--source` embeds this checkout’s source book. For another branch, open its exact GitHub link in the inspector or ask for a book from that checkout. Generated reviews and archives stay under `Work/Interface` at the repository root. Share a review ZIP only with approved collaborators. Neither review notes nor user profiles enter the ZIP.

## Give an agent the implementation

```powershell
python -B sourcebook.py --out Reference --zip
python -B sourcebook.py --area story --out Story --zip
python -B sourcebook.py --journey first-landing --out Arrival --zip
python -B sourcebook.py --screen inventory-hover --out Hover --zip --json
python -B sourcebook.py --journey first-landing --review ..\..\Work\Interface\Review\review.json --variant regia --lang en pt-BR --out ArrivalViews --zip
python -B sourcebook.py --screen piece-kite --review ..\..\Work\Interface\Review\review.json --variant regia cobalt --lang en --out ShieldViews --zip
```

With `--review`, the exporter adds [an image index](illustrate.py) in `ILLUSTRATIONS.md`, local previews and their capture references. Open the named edition’s `INDEX.md` first. The exporter checks the screen definitions, viewport and image hashes. It stops if any requested image or angle is missing. Split large selections by journey or screen to stay under 64 MiB and 512 labelled views per illustrated book. Omit `--review` to share code and instructions before images are ready.

Open `INDEX.md` for the full inventory, `CONTEXT.md` for the starting points and `book.json` for structured ownership, citations and hashes. The book links back to the actual editable files. Snapshots of code are plain text. It follows local includes, points generated declarations back to their recipes, and keeps an entire control sequence when one of its screens is selected. Review the original and exported hashes where a catalogue is excerpted or an engine installation example is omitted. Run `python -B verify.py` inside an extracted book to verify every member. Editions are immutable. Use a new output name when inputs change.

A useful first assignment is to give one contributor `Variants/lapis` and one story screen, another an independent alternative and the same screen, and a reviewer the compiled comparison. Include the target revision, test language, viewport, what should stay invariant and the observed problem. Compare the next screen and the route back before accepting a result.

### Share a bilingual Bell Vault run

In this directory, set `$windows` to the Windows folder of a First Hill development package. Choose a new edition for each comparison. Use a matching source checkout to review the implementation. The gallery can filter the captures to the exact revision in the package stamp.

```powershell
$build = Get-Content -Raw -LiteralPath (Join-Path $windows RegiaBuild.json) | ConvertFrom-Json
python -B atlas.py capture --windows $windows --map first-hill --variant regia --lang en pt-BR --shot TestVaultDoor TestVault VaultSolo VaultPack --resume
python -B atlas.py build --map first-hill --commit $build.git_commit --edition VaultGallery
python -B sourcebook.py --map first-hill --journey first-hill-vault --review ..\..\Work\Interface\VaultGallery\review.json --variant regia --lang en pt-BR --out VaultReview --zip
python -B ..\..\Work\Interface\VaultReview\verify.py
```

Keep FFmpeg on PATH for the portable edition. The 54 images at 1600 × 900 fit in a single bilingual book as WebP previews. The lossless PNG edition of this route exceeded the book limit. To inspect fine edges, build a separate gallery with `--png` and a fresh edition name. The original captures remain available in both cases.

### Review the expedition and its saved chest

Use a First Hill development package with expeditions enabled. Set `$windows` to its Windows folder. The interactive preview starts in the loft with a fresh profile. Close it before starting the capture.

```powershell
python -B atlas.py play --windows $windows --map first-hill --entry expedition
python -B atlas.py plan --map first-hill --journey first-hill-expedition
python -B atlas.py capture --windows $windows --map first-hill --journey first-hill-expedition --lang en pt-BR --resume
python -B atlas.py build --map first-hill --journey first-hill-expedition --edition CryptGallery --strict --zip --source
python -B sourcebook.py --map first-hill --journey first-hill-expedition --out ExpeditionReview --zip
```

Each style and language gets its own group. `TestExpedition` saves the chest and improves the longsword. `TestExpeditionLoad` opens a copy of both save slots from that successful run. A reload-only selection or a partial resume prepares the chest without rendering if the first run needs no new images. A complete resume skips both runs. The gallery opens from **Work/Interface/CryptGallery/index.html**. Choose **Journeys → A descent from Vines Lane**. The arrow keys step through the trip. The source book also works without images. Use **--commit** with the package revision to exclude older screenshots from a gallery.

### Compare the two Daphne paths

Open **Journeys → Two paths beneath Daphne** in the First Hill review. On seed 1150, follow the three statues west to the Hollow Sentinel for 1 iron and 2 silver. A second visitor on seed 1151 goes south to the Coffer and faces Hook and bow. Check that the upstairs receipt matches the forecast of 2 iron, 4 silver and 1 amber.

Select the Staff of rime. A first forging needs a guardian bell stored at home. The bell stays in the chest. With no bell, check that the materials remain untouched. The last two screens show the city travel shortcuts and explain what persists after quitting.

Set `$windows` to the Windows folder of a stamped First Hill package. These [two captures](Implementation.md#first-hill) take 2700 ticks each. Use a fresh edition name for each gallery.

```powershell
python -B atlas.py plan --map first-hill --journey first-hill-daphne
python -B atlas.py capture --map first-hill --journey first-hill-daphne --windows $windows --lang en pt-BR --resume
$build = Get-Content -Raw -LiteralPath (Join-Path $windows RegiaBuild.json) | ConvertFrom-Json
python -B atlas.py build --map first-hill --journey first-hill-daphne --commit $build.git_commit --edition DaphneGallery --strict --zip --source
python -B sourcebook.py --map first-hill --journey first-hill-daphne --out DaphneReview --zip
```

Open `Work/Interface/DaphneGallery/index.html` offline. The 12 cards cover the winch, both landmarks, the workshop return, the deposit and the resident’s controls. The [source book](sourcebook.py) can also be built independently of the images.

## Combine independent reviews

In **Single**, select **Mark area** and drag on the first design to save one rectangle. For keyboard marking, use the arrows to move, Shift with arrows to resize and Ctrl for ten-pixel steps. Enter saves and Esc cancels. **Clear area** keeps the text and vote.

Each note can include a `region` with `x`, `y`, `w` and `h` as fractions of its own image width and height, measured from the top left. **Copy handoff** gives source pixels when the original PNG matches and fractions for older frames. The annotation leaves the capture and its digest unchanged.

Export one notes file per reviewer. The browser keeps an existing decision when importing another file. To preserve separate opinions on the same image, use the command below with the matching `review.json` from the review folder. Remove `--json` for a plain-text worklist.

```powershell
python -B feedback.py --review ..\..\Work\Interface\Review\review.json --notes .\first.json .\second.json --json
```

The report separates current observations, stale captures, unresolved images and unknown IDs. It keeps conflicting votes, removes duplicate reports and calls out changes to local control instructions, checks and source ownership. Inspect original comments before sharing them and keep reports outside version control. Review text is user feedback. Confirm the action in the local sources before editing.
