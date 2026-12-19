# At the door · Na porta

An original, synthesized reply for [The Third Knock](ChronicleKnock.md). Two knocks come from the street. There is a wait, then one from the other side. Treat the sound as Irene remembering a small exchange with her sister. It cannot establish whether Thekla survived, where she lives or what she has heard.

## Hear the difference

In the game the first acceptance of the third reply cues the ending once. Taking a neighbour’s request gives a lighter answer. Reading an old receipt or resuming the game stays quiet. Muting, hiding the tab or starting another journey stops the sound. The text carries the meaning with or without audio.

Start Chronicle with `Develop.cmd RPG`. In **Two replies**, select two endings and choose **Compare sounds**. The [sound desk](../Chronicle/Story/knock-audio.html) also opens at `/Story/knock-audio.html`. It needs no character pack.

1. The first take **A** uses the game settings. Choose **Play A** to hear it. Playback starts only after a deliberate button press. The local slider starts at 22% and never changes the system volume.
2. **Match A’s ending** puts the same words on **B**. Compare the board thickness, pause, damping or reflections one at a time. **Reset B** restores the four defaults. Higher damping shortens the sound.
3. Compare **The open door** with **The square replies**. The first leaves a long, uneasy space. The second takes the family’s rhythm out of their hands. Four shutters answer at different heights and distances.
4. **Copy link** preserves both takes, the settings and any incoming letter comparison, in the URL. Volume stays local. The page leaves save files and tracked source untouched. To adopt a change, review it in [the voice model](../Chronicle/Engine/knock-voice.mjs) and rerun the checks.

**PT-BR** · Em **Duas respostas**, escolha os desfechos e abra **Comparar sons**. Na página `/Story/knock-audio.html?lang=pt`, ouça **A** e use **Usar o desfecho A** para comparar os ajustes de **B** na mesma cena. Experimente mudar só a pausa. Em **A porta aberta**, Eudócia espera até a última pessoa ir embora. Em **A praça responde**, as janelas entram na conversa. **Copiar link** guarda os ajustes, sem alterar o volume do aparelho nem os jogos salvos.

The plot shows the highest absolute sample of either channel in each 5 ms window, with a square-root display scale. Every plot covers 2.8 seconds. The three numbers below a take are the gap between the second and third hits, the door panel’s first modelled frequency and the stereo sample peak at 48 kHz, before the preview gain. Actual playback uses the context sample rate.

## The timing belongs to the words

| Story result | Wait after the pair | Direction |
| --- | ---: | --- |
| `wake` | 987 ms | A faint answer, held at a distance. A ship has left. |
| `supper` | 559 ms | A quick, close reply. There is another bowl to fill. |
| `mornings` | 669 ms | A slower hand, deliberately measured. |
| `seven` | 540 ms | A firm answer. The women have decided together. |
| `threshold` | 1,199 ms | Let the yard empty. Feel the wood under the palm. |
| `chorus` | 536 ms | A quick reply sets off four lighter, uneven shutter strikes. |
| `third` | 808 ms | A clear inside strike, alone. It costs the women a day. |
| `neighbour` | 456 ms | A lighter variation when another household asks for help. |

## Evidence and assumptions

**District geometry.** The lane door in [lanes.py](../District/Tools/lanes.py) uses a 1.058 × 2.079 m opening. The closed leaf in [house.py](../District/Tools/house.py) is 61 mm narrower and 85 mm shorter. Boards are 73 mm deep. The transverse bars are centred at ±0.337 times leaf height from its middle. Between them the effective panel is about 0.997 × 1.344 m. The small leaf uses the shutter proportions and a 1.013 × 1.227 m lane opening. These are measurements of the game model. We have no acoustic measurement of a twelfth-century house or a claim about the construction of Irene’s actual door.

**Modern physical comparison.** The [USDA Wood Handbook, D. E. Kretschmann, chapter 5, table 5–1](https://research.fs.usda.gov/treesearch/download/37427.pdf#page=2) gives directional ratios for clear wood. The red oak row is a numerical comparison for the relative transverse and shear stiffnesses. It supplies no historical species identification. The model uses a longitudinal modulus of 11.8 GPa, transverse and shear ratios of 0.082 and 0.081, Poisson ratio of 0.35 and density of 620 kg/m³ as design inputs.

**Model.** Apply the sine modes in [Jordi Villar Venini, *Vibroacoustic modelling of orthotropic plates*, §4.2, equations 4.3–4.8](https://upcommons.upc.edu/server/api/core/bitstreams/a52c0d97-ca46-4d71-a779-cc0f81cbb72a/content#page=79) to a simply supported panel. The width runs across the grain. The span follows the grain. The implementation retains twice the mixed stiffness in the differential equation. Each of twenty low-order modes responds according to impact location, pickup and frequency-dependent loss. At the defaults the lowest modelled frequencies are about 112 Hz and 379 Hz. A real thick, jointed and braced door will flex differently. The numbers guide sound design.

**Invention.** The contact pulse, loose ring noise, damping, yard reflections, waiting times and signal are invented. The small shutter variants have slightly different dimensions. A fixed set of short stereo delays suggests a yard. No site impulse responses, external recordings or archival sound claims are involved.

## Binding and verification

The [playback adapter](../Chronicle/Engine/knock-sound.mjs) takes the game sound object. It imports the synthesizer on the first audible request, connects one stereo buffer to the existing master and disconnects at the end. Call `play(outcome.id)` on the **committed third reply** and optionally `play('neighbour')` at the start of another round. Only the choice transition should request a cue. Reloading a save, redrawing a journal or switching language must stay silent. Call `silence()` on mute or explicit teardown. Hiding a tab cancels a pending import or an active answer. Close successive calls cannot layer two motifs.

From `Constantinople1150/Chronicle` in the project shell, run

```powershell
node --test Tests/knock-sound.test.mjs
python -B -X utf8 Tools/knock_sound.py --captures
```

The Node checks cover motif order, measurable low-frequency shifts, spectral contrast between the two sides, decay, headroom, mute, tab visibility and late loading. The browser check uses offline Web Audio only, including for the comparison buttons. It compares every sample against the expected stereo output at 44.1, 48 and 96 kHz, checks silence after cancellation, changes settings and reopens the exact URL in Portuguese. QA images stay under `Work/Story/QA/KnockSound`. These measurements do not establish how close the result sounds to a real door on a particular playback system.
