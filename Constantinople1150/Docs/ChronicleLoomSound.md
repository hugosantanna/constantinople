# The loom by ear · O som do tear

The street repair follows the game's mute and volume controls. In the standalone [loom desk](http://127.0.0.1:11500/Story/loom.html?mode=repair&lang=en&ending=third), choose **Sound off** to turn on the local preview. The first good row for this example is 21. Try passing the shuttle with the button on the first row and dragging it back on the second. There is no time limit. Opening a saved row, looking for a hint, making a mistake and pressing Undo all stay quiet.

Na rua, o som do conserto segue os ajustes de áudio do jogo. Na [oficina do tear](http://127.0.0.1:11500/Story/loom.html?mode=repair&lang=pt&ending=third), toque em **Sem som** para ativar a prévia. Neste exemplo, comece pela carreira 21. Na primeira passagem, use o botão da lançadeira. Na segunda, arraste a lançadeira de volta. Não há limite de tempo. Retomar uma carreira, pedir uma dica, errar ou desfazer uma ação não dispara um novo som.

## Listening notes

- **Find.** Unpicking a row releases each row above it too. Choosing a different letter changes the number of little strokes.
- **Lift.** Twelve small groups come forward at slightly different times. The bar meets the frame.
- **Pass.** Twenty-four brief brushes travel in the shuttle’s direction with the same acceleration as the drawing. A drag release skips the part already travelled. There is a dull catch on the receiving side.
- **Beat.** The comb moves down and lands at the end of the stroke. The wood carries a short second contact. A few more threads settle on the final row.
- **Mark.** Lifting the last colour makes one small pluck. A red end and a pale one receive the same sound.

As passagens da lançadeira alternam os lados. O pente encosta na trama no fim do movimento. Na última carreira ainda se ouvem os fios assentando. Escolher a ponta vermelha ou a clara produz o mesmo som. Todas as dicas para jogar continuam visíveis com o som desligado.

## Implementation

[Repair actions](../Chronicle/Story/loom-action.mjs) call the optional `mountLoom` callback `onGesture({ verb, row, offset, still })` only when a move succeeds. Rows are zero-based. `offset` is the completed fraction of a pointer gesture. `still` follows the reduced-motion setting and gives a shorter, narrower take. Undo, a new exercise, a tab change inside the desk and teardown send `{ verb: 'stop' }`. Never count this callback as another saved move.

The game routes the cue through [LoomSound](../Chronicle/Engine/loom-sound.mjs) to the existing master. The standalone preview has a separate, optional context and a fixed gain of 0.28. Its toggle resets on reload. Neither route changes device settings. The sound module imports the [synthesizer](../Chronicle/Engine/loom-voice.mjs) only on an audible gesture. Slow requests, closed panels, hidden pages and muted inputs cannot start an old stroke.

The [shared stereo renderer](../Chronicle/Engine/foley.mjs) combines damped modes with short filtered noise and two weak early returns. Strength, pitch, timing and width are artistic choices for the enlarged teaching frame. All samples are original. The [material study](ChronicleLoom.md) describes the archaeological limits of the model. We have no period recordings or evidence for these particular resonances.

## QA

From a prepared shell at the project root run

```powershell
Set-Location Constantinople1150\Chronicle
node --test Tests/loom-sound.test.mjs
python -X utf8 Tools/loom_sound.py
```

The [signal tests](../Chronicle/Tests/loom-sound.test.mjs) exercise four rates from 8 to 96 kHz, full and shortened strokes, stereo travel, mono retention, release times, import cancellation and the peak ceiling of 0.23 per stroke. The [browser check](../Chronicle/Tools/loom_sound.py) supplies only an in-memory audio destination and exercises opt-in, gesture filtering, English and Portuguese, 320 px width and a silent reload. Its first run measured a 0.0644 peak on the preview output. These tests measure playback behaviour and signal levels. Listening on real speakers and headphones is still a separate review.
