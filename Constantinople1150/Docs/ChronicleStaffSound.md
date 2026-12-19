# Ash and linen · Freixo e linho

Open the [sound desk](http://127.0.0.1:11500/Story/staff-audio.html?lang=en) with the Chronicle server running. Compare the same swing against a staff and a sleeve, then choose **Full lesson** to hear a complete exchange from two viewpoints. The upper trace shows the left channel and the lower one the right. Both cards share the same time and amplitude scales. The dashed lines mark contact, a miss or a heel plant. **Escape** stops the preview.

To reproduce a specific camera, open [staff practice](http://127.0.0.1:11500/?practice=staff&lang=en), press **F4**, adjust the shot and export. Open that JSON in **Load F4** on either card. Copy the take to the other side and change just one field. **WAV** writes the original stereo sound at 48 kHz, 16 bits. The slider changes only what you hear in this tab. The page address preserves the two sets of controls. No local file contents, cast identifiers, game settings or save slots travel with it.

Com o servidor do Chronicle em execução, abra a [mesa de som](http://127.0.0.1:11500/Story/staff-audio.html?lang=pt). Compare o mesmo golpe no bastão e na manga. Em **Escolher dupla**, escolha **Lição completa** para ouvir a sequência de fora e do ponto de vista de quem luta. O canal esquerdo fica acima da linha central e o direito, abaixo. Os dois gráficos usam a mesma escala de tempo e volume. As linhas tracejadas marcam o contato, o golpe no ar ou a pisada. **Esc** interrompe a prévia.

Para testar a posição da câmera, abra o [treino de bastão](http://127.0.0.1:11500/?practice=staff&lang=pt), pressione **F4**, ajuste a cena e exporte. Use **Abrir F4** para ler o JSON local. Copie a cena para o outro lado e altere um ajuste de cada vez. **WAV** gera áudio estéreo a 48 kHz e 16 bits. O controle de volume só afeta a prévia nesta aba. O endereço da página guarda os ajustes das duas cenas. Os arquivos, o elenco e as partidas ficam de fora.

## What makes the difference

[The lesson](../Chronicle/Engine/lesson.mjs) decides when a blow lands, what it meets and whether it is in range. [The sound](../Chronicle/Engine/staff-voice.mjs) follows the same events in the game and the editor.

| Cue | Audible intention | Timing relative to the action |
| --- | --- | --- |
| `step` | A brief sole scrape, weight on the first foot, the other foot following. Reversing direction trades feet. | Heel plants at 48.7% and 98.5% of the 440 ms step at normal speed. |
| `lift` | The moving sleeve, a forward foot settling and the shaft accelerating. | A 320 or 600 ms wind-up. The foot settles at 258 or 532 ms. |
| `wood` | Two slightly different stocks vibrate together. The harder crossing just catches a metal edge. | The lesson emits this at contact. The second stock answers 0.45 ms after the first. |
| `linen` | Cloth muffles the stock. A short low pulse gives way to rubbing folds. | The longer contact suppresses the higher modes. |
| `air` | The stick passes the listener and loses speed. | The arc continues through the instant when contact would have happened. |

Only the step and wind-up stretch with movement speed. A slower view gives the animation time to complete without pitching down the impact. In the full lesson, the traveller steps in, taps the sleeve, presses into a block, catches Leon's next attack and answers. [The score](../Chronicle/Story/staff-score.mjs) runs the actual lesson at 100 ticks per second. At normal speed the four contacts occur at 0.76, 1.90, 4.44 and 5.42 s. Startup, pauses, page visibility, speaker hardware and district ambience are outside the exported take.

## What we measured and what we chose

The [practice poses](../Chronicle/Characters/drill.py) and [staff model](../Chronicle/Characters/props.py) supply the timing and scale. In the paired animation, the light crossing is about +494 and −431 mm from the two leading grips. The heavy crossing moves to +506 and −452 mm. The latter sits on the edge of the ferrule, close to a brass band at −457 mm. Only the heavy bind gets a brief high tick. The choice of ash, grip, decoration, technique and venue is an interpretation for the characters. These figures describe our models. They cannot establish how a lesson in Constantinople sounded in 1150.

For a starting point we treat each staff as a uniform cylindrical beam 1.60 m long and 32 mm across. We use a density of 680 kg/m³ and an elastic modulus of 12.31 GPa from [European ash, The Wood Database](https://www.wood-database.com/european-ash/). The bending frequencies and shapes come from the [free beam equations in Jim Woodhouse’s Euphonics](https://euphonics.org/3-2-1-bending-beams-and-free-free-modes/). We sample the shape at each impact and damp a mode more strongly if it moves a lot under the palms. The two stocks differ slightly. The first three nominal player frequencies are roughly 48, 131 and 257 Hz. Hands, taper, wood grain, humidity and fittings would change them in life.

A short impulse feeds 15 damped modes. The pressure envelope follows a [half-cycle contact pulse](https://euphonics.org/2-2-6-frequency-spectrum-of-a-hammer-tap/) with a longer pulse on cloth. [Modal percussion synthesis](https://euphonics.org/3-2-2-synthesising-percussion-sounds/) informed how we combine the voices. We chose the contact durations, two brief metal components, radiation weighting and two early wall returns by design. They are adjustable approximations. We first tried a common sharp impulse on wood and cloth. Their spectra were too similar. Lengthening the soft pulse and reducing its high noise made the two outcomes easier to separate in the analysis. There are no sampled recordings in this set.

## Integration and review

- Send `Sound.event` an object with `type: 'staff'`, `kind`, `actor` (`player` or `leon`), `heavy`, `first`, `gap` in metres, `wind` in seconds, `direction` for a step, and `pan` from −1 to +1. Project the attacker in the current camera. The sleeve belongs to the other partner. In first person use the shorter perceived distance to the player's own sleeve.
- [StaffSound](../Chronicle/Engine/staff-sound.mjs) lazily prepares the renderer. It sends at most three voices to the game master. A collision replaces a pending wind-up. An interrupted load, hidden tab, muted master or paused lesson retires pending cues. A late load over 90 ms drops that cue. There is no delayed hit on resume. Generic walking steps remain off during a lesson.
- [F4 export](../Chronicle/Interface/staff-lab.mjs) contains a version, 100 Hz timeline, projected position, pose stamps and stroke. The importer caps files at 128 KiB. It rebuilds each partner's motion before accepting the settings. Earlier files without a projection use an estimated side from the orbit angle. The card labels that estimate. Animation, assets and URLs from a file are never executed.
- A take at the same sample rate, camera, event order and settings uses the same synthesized samples. In play the audience may hear a different variant after an interrupted movement. Real-time frame scheduling, a moving camera and an audio device's own sample rate can alter the result.

From the project root, run these checks with the Chronicle virtual environment and Node available.

```powershell
Set-Location Constantinople1150\Chronicle
node.exe --test Tests/staff-sound.test.mjs Tests/measure.test.mjs Tests/loom-sound.test.mjs
Set-Location ..\..
.\.venv\Scripts\python.exe -B -X utf8 Constantinople1150\Chronicle\Tools\staff_sound.py --captures
```

The Node checks include all 48 F4 actor, target, weight, view and guard combinations, damaged input, first-person distance, source cleanup, amplitude and a sample-by-sample comparison of the lesson mix. The browser check accepts an optional `--take` path to an actual F4 export. It uses a fresh profile and an in-memory audio destination, exercises the two languages from 320 to 1440 px, and compares downloaded WAV bytes before and after muting the preview. Two exports from different revisions were checked, one with projected pan and one without. At 48 kHz the default A take peaked at 0.1629, the game impact at 24% at 0.0391. These are digital signal checks. Listening on ordinary speakers and headphones alongside street ambience remains a separate review.
