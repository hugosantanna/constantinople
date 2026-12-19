# A hand’s breadth · Um palmo de pano

An optional job after [The Third Knock](ChronicleKnock.md). Once three paid letters have been answered, open the journal and choose **Street loom**. Follow with **F**, then press **E** to work. **R** still opens the separate city note about the treadles. The job waits while you take another letter.

Once you mend the cloth, follow [The Last Lamp](ChronicleHouseholds.md) to invite someone at dusk. What they see on the roller that evening can change the conversation the next day.

**PT-BR** · Depois das três respostas, abra o diário e escolha **Tear da rua**. Siga o caminho com **F** e pressione **E** para começar. Ao fechar o tear, a última passada fica salva com a jornada. Use **R** para ler a nota sobre os pedais.

From the checkout root, choose `Develop.cmd RPG` for the campaign. You can also try [Zoe’s stool in the lane](http://127.0.0.1:11500/?practice=loom&ending=third) or [sete lugares ao entardecer](http://127.0.0.1:11500/?practice=loom&ending=seven&hour=dusk&lang=pt&desk=1) without saving. In these rehearsals **F4** returns to the frame. The separate material editor has no access to the campaign slots. Launch it with

```powershell
.\Develop.cmd Loom
```

- [Play the repair](http://127.0.0.1:11500/Story/loom.html?lang=en&ending=third&mode=repair). Three consecutive rows start on the same threads. Choose the middle one. Alternate odd and even threads, pass the shuttle and beat the weft down with the comb. Drag across, then down, or use the buttons. There is no timer. Undo goes back one action until the last beat. Choose whether to leave the repair visible.
- [Jogue o conserto](http://127.0.0.1:11500/Story/loom.html?lang=pt&ending=seven&mode=repair). Três carreiras seguidas começam nos mesmos fios. Escolha a do meio. Alterne os fios pares e ímpares, passe a lançadeira e assente a trama com o pente. Arraste para o lado e depois para baixo ou use os botões. Não há limite de tempo. Dá para desfazer cada gesto até assentar a última carreira. Você decide se deixa o conserto à vista.
- [Material editor](http://127.0.0.1:11500/Story/loom.html?lang=en&pattern=quay) · [Editor de materiais](http://127.0.0.1:11500/Story/loom.html?lang=pt&pattern=eyes). Click a crossing or use arrows on the diagram. You can also select a warp and row by number. Give the vertical thread a dye and a group. Pick a weft dye and the groups to raise across this row. Change the light and tile count to inspect edges. Save JSON or download the ZIP. No external assets are fetched.
- Para editar, clique no cruzamento, use as setas no diagrama ou escolha os fios pelos números. Atribua cor e grupo ao fio vertical. Escolha a cor da trama e os grupos que sobem juntos nessa carreira. Mude a luz e o número de repetições para conferir a emenda. Salve o JSON ou baixe o pacote ZIP.

## What carries over

Irene or Zoe lends the player the width of the band already in her hands. A pale end conceals the repair. A single red pick makes it visible. The player is free to reopen the completed pattern and make a separate working copy. The next game scene can show the original band in its new place.

| Paid letter | Speaker | Why the strip matters |
| --- | --- | --- |
| `wake` | Irene | A snag at the gate leaves a mark on her wrist. The letter is still at sea. |
| `supper` | Irene | The third bowl rocks on the board. Neither woman wants to let it go. |
| `mornings` | Zoe | The tie shows where her half of the workday ended. |
| `seven` | Zoe | Six stools, seven workers. The strip goes to whoever stands next. |
| `threshold` | Irene | Wrapping the latch quiets the house after the crowd outside. |
| `chorus` | Irene | A shutter needs tying before the entire street joins in again. |
| `third` | Zoe | The new stool has a splinter. The lost day’s pay stays lost. |

The 14 closes live in [loom-story.mjs](../Chronicle/Story/loom-story.mjs). None settles Thekla’s fate. The house keeps the repair. The player gains a place to exhibit a pattern in the lane. Coins, experience and the earlier wage stay unchanged.

## The sample in the lane

After the last beat use **Edit this cloth** or **Materials**, then **View in the lane**. Compare the original band, your draft and an installed sample from the same camera. Turn the lens up to 42 degrees either way, zoom from 1× to 6× and inspect the cloth from dawn to night. **Esc** restores the desk. The camera leaves the visitor, hour and inventory unchanged. **Hang this pattern** puts a copy on the front roller. **Restore the band** returns the household sample. You can keep editing either way. If a thread runs free across a whole repeat, use **Bind** before hanging or packing.

**PT-BR** · Use **Editar este tecido** e **Ver na rua** para comparar o desenho com a fita da casa. Troque a luz e o ângulo. **Esc** volta ao tear. **Pendurar este desenho** põe uma cópia no rolo da frente. **Repor a fita** recupera a amostra da casa.

[band.mjs](../Chronicle/Engine/band.mjs) locates the ground-floor `FrameLoom0` beside `note_loom`. A taller frame or a nearer duplicate upstairs would put the work behind a wall. [band-roll.mjs](../Chronicle/Engine/band-roll.mjs) uses the wooden axle centre at 931 mm, the existing roll radius of 112 mm and a 5 mm allowance. A continuous tangent leads from the roller to the free edge and fringe. The street uses a shaped mesh with the draft’s real repeat pitch. The seven-peg cloth simulator is available separately under **Drape**.

The active slot stores the two drafts and the interrupted gesture. A completed repair cannot be reopened for another mark. A damaged display copy falls back to the household band. A rehearsal takes only an ending ID, hour and view, reconstructs the three letters through their normal choices and never writes a slot.

From `Constantinople1150/Chronicle` run

```powershell
node --test Tests/band.test.mjs
python -B -X utf8 Tools/band_journey.py --preview --ending threshold --hour dawn
python -B -X utf8 Tools/band_journey.py --preview --ending seven --lang pt --width 390 --height 844 --mark match --profile light --output ../../Work/Chronicle/Band/Phone
```

For a complete journey in both languages use the command below. It starts fresh with Anna in a temporary browser profile, carries the three paid letters and a fourth note from a neighbour, then tries both marks on separate runs. It closes the game at the comb, reopens the same slot, finishes the band and reloads a custom sample before returning through the journal. The four replies, three claims, purse and experience must survive intact.

```powershell
python -B -X utf8 Tools/knock_journey.py --only split --require-watch --require-gallery --loom --captures
```

## Evidence and interpretation

**Form of the loom.** Gang Wu’s [How Did Byzantines Weave?](https://grbs.library.duke.edu/index.php/grbs/article/view/16558), *Greek, Roman, and Byzantine Studies* 61 (2021), pp. 368–395, argues from several kinds of evidence for ordinary use of a vertical loom with two beams and accessories. The [discussion of combs and reconstruction](https://www.researchgate.net/publication/362824121_How_Did_Byzantines_Weave_A_Synthesis_of_Textual_Pictorial_Ethnographic_and_Archaeological_Evidence), especially pp. 386–393, informed the little upright practice frame. The study covers more than the capital. It cannot establish the equipment of one household in 1150. Leave room for other technologies.

**Thread paths.** The [Textile Museum’s guide to structure](https://museum.gwu.edu/structure) explains alternating plain weave and the offset interlacings that form twill. The [National Park Service’s pattern guide](https://www.nps.gov/articles/000/weaving-patterns.htm) helps identify point twills. Both are technical references. For an actual comparison, the Cleveland Museum of Art identifies its [Basilisk, 1974.99](https://www.clevelandart.org/art/1974.99), as a 12th-century Byzantine silk in compound twill. Our editor has one warp and one weft system. A silk setting adjusts the appearance of yarn. It cannot reproduce that compound structure.

**District art.** The street loom at `Exchange / Courts.Stoa` and the pattern cords at `Zeuxippos.Work` are two observations in [the walking trail](../Chronicle/Story/margin-data.mjs). The [existing workshop models](../District/Tools/weaving.py) show four treadles, 112 or 136 visible warp groups and extra cords on the larger frame. Those floor looms are an artistic interpretation. Their blue, flax and yellow edges inspired the original palette. The house loom is upstairs. For a street encounter, use an accessible bench or the street loom’s approach.

**License taken.** The scenes, damage, shuttle shape, carved frame, four numbered groups, dye shades, exact pitches and six drafts are original studies. The enlarged drawing, moving comb and labels teach a gesture. Neither the interface nor the exported geometry establishes a construction plan, a colour recipe or an attested local pattern. No museum drawing, photograph or pixel was copied.

## Host contract

Link `/Story/loom.css` once. Only the standalone page uses `body.loom-home`. Import [mountLoom](../Chronicle/Story/loom.mjs) when the workbench opens. The host owns pausing, suppression of gameplay input, selection of a paid ending, slot writes and focus return. The following names beginning with `host` stand for the game’s own callbacks.

```js
import { readLoomState, bandResult } from '../Story/loom-story.mjs'

const prior = slot.loom ? readLoomState(slot.loom, paidEnding) : null
const { mountLoom } = await import('../Story/loom.mjs')
const panel = mountLoom(container, {
    ...prior,
    lang, ending: paidEnding,
    onSave(snapshot) {
        const saved = readLoomState(snapshot, paidEnding)
        const order = saved.repair.phase === 'finished' ?
            bandResult(paidEnding, saved.repair) : null
        hostStoreOrderOnce(saved, order)
    },
    onFinish(order, snapshot) { hostShowOutcome(order, snapshot) },
    onLeave(snapshot) { hostClosePanel(snapshot) }
})
panel.focus()
// Before removing the panel or switching slots
panel.destroy()
```

**Save order.** The snapshot is a frozen, plain `{v:1,lang,ending,mode,repair,draft}`. A successful action writes `onSave`, including the final beat. Also expect saves for language, mode and material edits. On that last beat the view calls `onFinish` once, after the save callback returns. Resuming completed work or opening its draft does not repeat `onFinish`. A host can persist closure, ownership and a one-time claim in the same transaction as the completed save. Avoid a second award in `onFinish`. A standalone replay is always a rehearsal.

**Two different objects.** `bandResult(ending, repair)` reconstructs the delivered band with `{ending,mark,text:{en,pt},draft}`. The `mark` is `match` or `sign`. The draft for that order is always bound. Keep it as the household’s default. A player may subsequently open it in Materials or change a completely separate working draft. The saved `draft` allows loose threads while editing. To place it in town, first use `binding(draft).bound` from [loom.mjs](../Chronicle/Engine/loom.mjs) and explicitly choose to replace the displayed pattern. Do not change the story mark when someone adjusts a dye.

**Recovery.** `readLoomState(value, paidEnding)` accepts a JSON string up to 4096 characters or a parsed object. It throws for a mismatched letter, unreachable pick state or invalid draft. Restore the previous good record or open a clean bench for that letter without erasing any other quest. An older slot may omit the entire field. Validate the outer ending even when it points to the same missed row. The optional `rehearse:true` adds a letter selector and restart button for the authoring desk only.

**Lifecycle.** `panel.state()` returns a snapshot, `panel.focus()` enters its controls, and `panel.destroy()` terminates preview and export workers and removes only the mounted shell. A bare mount can recover a malformed draft or repair independently and returns `panel.recovered`. Only the standalone [loom-page.mjs](../Chronicle/Story/loom-page.mjs) uses browser storage at `chronicle.loom.v1`. Compact JSON for the baseline scenes measured 375–385 bytes. All current variants fit in 512 bytes. The diagram cursor, lamp angle, undo stack and generated bitmaps are temporary.

**Durable state.** A repair stores `{v:1,fault,phase,row,mark}`. Row indices start at zero from the bottom. The view adds one to identify a pick. At rest the phases are `locate → lift → pass → beat`. The last pick adds `choose` before `lift`. `finished` is terminal. Wrong guesses leave the state untouched. An undo reverses one settled hand movement until completion. A drag commits only on release. All actions have keyboard and single-button equivalents. Reduced motion skips automatic travel.

## Authoring a repeat

The [draft](../Chronicle/Engine/loom.mjs) has exactly 24 ends and 24 picks. The strings `warp` and `weft` select one of four sRGB hex colours by indices 0–3. `groups` gives the group of each vertical thread. Each hexadecimal digit in `lifts` is a four-bit mask of raised groups for one pick. Repeating `5a` over a straight `0123` threading alternates groups 1 and 3 with groups 2 and 4 in the visible controls. `36c9` shifts a two-over, two-under twill. The editor flags long floats across the repeat seam and stops material export only if a whole thread is unbound. Saving the draft remains available. Bind preserves the palette and both sets of coloured stripes.

The yarn model uses intersecting elliptical profiles, height interpolated along each strand, small periodic changes in thickness, and deterministic twist. It picks the visible surface and estimates partial coverage near crossings. Wrapped central differences generate a tangent normal. A short horizon sample estimates occlusion. The lamp is a preview only. The fibre settings are artistic parameters without measured optical or strength data. `pitch` counts tenths of a millimetre between centres. `relief` scales the generated vertical range as a percentage.

### Downloadable material

**Material ZIP** contains a glTF 2.0 material card, its small vertex buffer, eight PNGs, the complete editable `Pattern.json` and a bilingual README. Extract the file set together. The card shows eight repeats per side at the chosen pitch. The normal and colour conventions follow [Khronos glTF 2.0, §§3.9.2–3.9.3 and §5.19.5](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html). Images are original procedural textures with no source scans.

| Map | Read as | Use |
| --- | --- | --- |
| BaseColor | sRGB | Directly usable colour with yarn variation |
| NormalGL / NormalDX | linear | Use one. The first uses +Y up, the second reverses green |
| ORM | linear | Red occlusion, green roughness, blue metalness fixed at zero |
| Height | linear | Neutral plane at 2/7. Full range is `0.70 × pitch_mm × relief / 100` mm |
| Dye | linear | Red, green and blue are dye weights 1, 2 and 3. The fourth is the remainder |
| Detail | linear | Tint brightness, independent of the inspection lamp |
| Grain | linear | White marks the visible warp, black the weft |

For tinting, decode the four desired colours into linear RGB. Let `w = Dye.rgb` and `q = max(0, 1 − w.r − w.g − w.b)`. Feed `(c1*w.r + c2*w.g + c3*w.b + c4*q) * Detail.r` into base colour. Apply the material’s normal, occlusion and roughness separately. For Unreal, select one tangent convention and check that green is inverted only once.

## A hanging sample · Caimento

In Materials, choose a bound design, set the map resolution and press **Drape**. A 32.4 × 36 cm panel hangs from seven ties. Drag or use the arrows to turn it. Use the zoom slider or + and − to inspect a crossing. Gather adjusts the spacing between the ties. A tug pulls one lower corner outward. Hold still to keep a fold, then **Save pose · GLB**. Stretch switches to a grid with local compression and extension, both shown as percentages. The GLB always contains the painted cloth, even when the grid is visible.

Em Materiais, escolha um desenho sem fios soltos, defina o tamanho dos mapas e abra **Caimento**. Arraste ou use as setas para girar o pano. Use o zoom ou as teclas + e − para examinar os fios. O franzido aproxima os sete laços. Puxe uma ponta, marque **Manter parado** e salve a pose em GLB. Em Deformação, confira na grade os pontos de compressão e alongamento. O arquivo leva o tecido com suas cores, mesmo com a grade aberta.

**Optional host path.** Only the standalone page opts in by default. Pass `drape:true` to a mounted bench to show the button. It uses the game’s import map for `three` and requests its own WebGL 2 context only when opened. A failed context leaves the flat editor, source download and material ZIP available. Reduced motion starts in still mode. No motion runs until a tug. Closing the dialog releases the geometry, maps, preview context, event handlers and pending export. These controls and folds never enter a player save.

**Reuse in a scene.** Unpack the material ZIP for flexible tinting or import the independent binary GLB to keep the current folds. The GLB has one surface, 5,913 vertices, 11,520 triangles and three embedded textures. It includes the draft at `materials[0].extras.draft`. Keep the mount origin at the middle of the top ties, +Y up and +Z toward the viewer. The rail, fixtures, lighting, studio sheen and diagnostic colours belong to the inspection room. For a live custom panel sharing a game renderer, [the pure solver](../Chronicle/Engine/loom-drape.mjs) needs no DOM or GPU.

```js
import { Drape, drapeMesh, pose, rail } from '../Engine/loom-drape.mjs'

const body = new Drape(draft.fibre, 0.23).settle()
const cloth = pose(drapeMesh(24 * draft.pitch * 0.0001, true), body)
const anchors = rail.pegs.map(i => body.positions.slice(i * 3, i * 3 + 3))
// Use the typed positions, normals, tangents, uv and indices from cloth.
// A tug is optional. Static scene props need no per-frame step.
body.pull(-1)
body.advance(elapsedSeconds)
pose(cloth, body)
```

Live UVs assume the texture is flipped vertically at upload. The GLB writer flips V instead and writes the binary chunks as specified in [Khronos glTF 2.0 §4](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html). The viewer uses [Three data textures](https://threejs.org/docs/pages/DataTexture.html) and the [physical material’s sheen controls](https://threejs.org/docs/pages/MeshPhysicalMaterial.html).

**What the model measures.** The solver follows the general constraint projection approach in Müller and colleagues’ [Position Based Dynamics](https://matthias-research.github.io/pages/publications/posBasedDyn.pdf). This implementation uses 37 × 41 points, a 90 Hz time step, gravity, damped displacement, two-way stretch constraints, shear diagonals, bending distances and upper bounds from the nearest ties. A backing plane stops the cloth at the wall. The preview measures the change in length of warp and weft edges relative to their rest length. It cannot infer historic fabric strength. Fibre parameters are artistic settings. The one-sided panel has a double-sided material, no modelled thickness, no self-collision and no body fitting.

The grid caught a coloured horizontal stripe caused by solving extra constraints on only the top eight rows. Extending that pass over the whole piece removed the false boundary. Preserve that check when changing mesh density.

## Verification

```powershell
node.exe --test Constantinople1150\Chronicle\Tests\loom.test.mjs Constantinople1150\Chronicle\Tests\loom-texture.test.mjs Constantinople1150\Chronicle\Tests\loom-drape.test.mjs
.\.venv\Scripts\python.exe -B -X utf8 Constantinople1150\Chronicle\Tools\loom.py --captures --size 2048
.\.venv\Scripts\python.exe -B -X utf8 Constantinople1150\Chronicle\Tools\loom_drape.py --captures --size 1024
```

The sixteen Node checks cover legal transitions, all seven endings and both marks, six patterns in four palettes, save recovery, wrapped floats, seam normals, portable packaging, attachment stability, fixed time steps, smooth geometry and exact GLB vertices. Local software Chrome played the repair in EN and PT-BR, checked the controls and layouts from 320 to 1440 pixels, rejected malformed imports and restored a mid-pick save. The 2048 px browser download passed a ZIP checksum check and a full-pixel tint reconstruction. The project’s Three loader read its card directly from that ZIP in an isolated test page. The smaller 512 px export also passed the image checks. The hanging panel checks reopened 512 and 1024 px GLBs, held a pose, verified keyboard focus, examined the strain view and forced a WebGL failure. Unreal import and the production workbench are separate checks.

**Performance note.** Drawing every wood grain and clipped thread on each pointer event ran at roughly four frames per second in one local software Chrome study. Caching the frame, comb and warp sets, and sizing the canvas for the actual display brought that trial to about 32. There is no continuous render loop at rest. These are local observations from a short 1280 × 720 test. Hardware and browser settings matter. Keep screenshots and sample packages under `Work`, outside version control.
