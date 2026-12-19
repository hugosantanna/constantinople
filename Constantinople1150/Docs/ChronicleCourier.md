# The Third Knock on foot

Start the [Chronicle district](../Chronicle/) with `Develop.cmd RPG`. If the cast predates the folding and throwing animations, run `Develop.cmd PrepareRPG` first. The playable chapter follows [The Overturned Table](ChronicleTable.md). It runs in the browser district. The Unreal walk has its own build.

## Two short playtests

- [Irene to the Milion at dawn](http://127.0.0.1:11500/?practice=letter&to=milion&plan=decoy&hour=dawn) gives the runner two linen decoys. The prior exchange ended with the two cords.
- [Amanhecer no poço](http://127.0.0.1:11500/?practice=letter&to=well&plan=plain&round=2&build=scribe&hour=dawn&lang=pt) começa na segunda carta, sem iscas. O escriba chega mais cedo se correr, mas os vigias ouvem os passos.

In both rehearsals, **Esc** opens a restart for the same street. The rehearsal uses a disposable campaign with no storage medium. Quitting it returns to the title. The ordinary game still has three slots and a previous version of each. A campaign resumed during a delivery returns to Irene’s decision with the earlier rewards intact.

| Action | Keyboard | Controller | Touch |
| --- | --- | --- | --- |
| Walk with help at bends | Hold W + F | Left stick and west button | Stick and Guide |
| Sprint | Shift | Click left stick | Push past the edge |
| Distract | E | South button | Decoy |
| Check the letter | Q | East button | Letter |
| Guard | X or right mouse button | Left trigger | Guard |
| Change view | V | North button | Eye |
| Map or journal | M or J | Back or D-pad up | Journal, then Map |

Watch the warm line grow when a lookout notices your pace. Pause a few paces away to let suspicion fall. Up close, the raised hand gives away what comes next. Move quickly around a bend, put somebody between you or brace. A timed defence spends less stamina than an early block. The letter can tear when your hands are down or you have no strength left. You can return to Irene for a fresh attempt. Nobody dies.

**PT-BR** · Segure **W + F** para seguir a rua. Ande sem pressa, pare longe do vigia ou deixe alguém passar entre vocês. Corra com **Shift**, jogue uma isca com **E** e veja a costura com **Q**. Se o vigia tentar pegar a carta, use **X** para defender. Se ela rasgar, volte a Irene. No ensaio, **Esc** permite recomeçar. Os jogos salvos ficam intactos.

See [the chapter notes](ChronicleKnock.md) for the family history, rewards, alternate endings, sources and fictional details.

When all three replies have been paid, the journal offers the [street loom](ChronicleLoom.md). You can still approach Irene for neighbourhood letters. The strip will wait on the roller.

## Authoring a run

Start with `/?practice=letter` and add the settings below. Rehearsals rebuild earlier decisions through the story APIs. They accept bounded IDs, never serialized saves. Changing the plan leaves each gate in place. Changing the round or the table settlement changes patrol timing.

| Parameter | Accepted choices |
| --- | --- |
| `to` | `milion`, `well` |
| `plan` | `decoy`, `plain`, `relay`. The rehearsal with `ending=name` uses the two decoys if asked for a relay. |
| `round` | `1`, `2`, `3`. Earlier letters visit the traveller then Zoe, with private replies. |
| `ending` | `cords`, `hired`, `name`, `escort`, `knots`, `oven`, `pail` |
| `build` | `runner`, `porter`, `scribe` |
| `view` | `first`, `third` |
| `hour` | `dawn`, `day`, `dusk`, `night` |
| `lang` | `en`, `pt` |

The camera looks across the palms during the handoff. When the path to the final mark is blocked the pair can cut back to the street. Watch the stitching from the visitor’s side. The straight side view hid it edge-on. A short bounce centred between the two faces keeps Irene legible in courtyard shade. The traveller stands on the paving opposite the Milion marker.

### The reaching hand

Lookouts can reach the courier from behind. The following camera once put a blue hood between the lens and the defence. For those 90 ticks, use a clear side of the pavement and light the faces just above the sleeves. The direction of travel returns unchanged. In first person, stay over the shoulders and match the arm rig to the eyes.

The lookout starts the reach 82 cm from the courier. At 420 ms a late guard turns the wrist, an early guard absorbs it and an empty guard loses the letter. At that instant switch to the appropriate `catch_*` clip in both rigs. Start the turned lookout’s stagger on the same tick. Restarting it at release snapped the hand back. On a loss let the arm withdraw while the player recoils. Keep movement locked only for the existing encounter interval.

Check pursuit at and above the 100 Hz simulation rate. A test for arrival only before moving let the fastest displays slip through every time. The final approach also tests the remaining distance and the sightline after moving. At 24 through 240 frames per second the plain well sprint with the porter needed two guards in the original street study. Walking without a guard cost the scribe the letter at every rate. The exact route can change as the crowd changes.

### At the gallery

Come to the well with an intact note. The visitor walks the last few metres to the line below Zoe. During the walk the knot has an empty place waiting at the end of the cord. One second into the handoff, the letter passes to that exact point. Zoe draws it up 3.23 metres in eight strokes. The motion of each wrist supplies the sound timing. At 4.65 seconds she lets go of the cord. The final pose connects to the start of her reading. Press **E** to call up for a reply. She keeps the letter if you wait or reload.

Set **Camera movement** to zero for the fixed wide shot. The moving shot rises with the letter and comes round the rail once the courier is below frame. Mirroring the entire shot put the cord over Zoe’s eyes on the left shoulder. The two takes now share a final angle. On a blocked approach or an older character library a direct cut still permits a reply. The usual well mark returns when the conversation is complete.

The street uses the district ground in metres. `Engine/letter-road.mjs` samples by distance along each surveyed path. `Engine/courier.mjs` steps the encounter at 100 Hz, while walking, collisions and stamina use the same campaign input as the rest of the game. Each patrol sees passing bodies and corners. The visibility check uses the walkable grid at street level. Thin props and openings at eye height can differ from it.

The throw begins at the player’s measured hand socket at 420 ms. The arm camera blends into the shared ballistic path over 105 ms. The decoy can hit a wall, drop to the ground and draw one nearby observer away. A successful delivery enables the reply. That reply commits the reward. A load or a second click cannot grant another one.

## Lookout map

Run `Develop.cmd Courier` or open [the lookout map](http://127.0.0.1:11500/?practice=letter&desk=1) with the game server running. During a letter rehearsal press F4 or click the rehearsal badge to pause on a live trace. Use **Resume** to return to that exact run. The main campaign keeps its own rules.

The mint ring shows the courier. The gold diamond is the destination. Lookouts I to III have fields of view clipped to the survey. The fans show potential sight, including at night. The individual meters also account for the people in between and for noise. A hidden person can still be heard. A sprint can be heard outside a lookout’s view. The street runs left to right on the map, with a five metre scale.

1. Choose the road, which letter, who carries it and what happened at the table. Try the porter at night on the well road with two decoys.
2. **Simulate** compares walking with a guard, a sprint, using decoys or walking unguarded. Each preview runs the real movement and stamina rules with 30 inputs per second. Select a signal, throw or reach to see the moment on the map. Drag the time slider to either side. Select **Your run** to compare your own passage.
3. Change daylight range, vision angle, hearing, pursuit speed, time out of sight or decoy range. **Game values** restores all six. **Play these settings** begins a fresh rehearsal. **Copy run** gives a link to the starting conditions. A collaborator needs the same local source and district. No save data travels in the link.
4. **Export** saves the displayed trace as JSON with the starting choices, rules, road, patrol, outcome, events and observations. The positions are in district metres and headings are in radians. The vision slider shows a full angle in degrees. The exported `cone` is its half angle in radians. The trace samples every 100 ms plus the final tick. Long attempts keep a moving window of up to 1,201 samples and 160 events. Earlier events outside the visible window cannot be selected.

Outcomes can change with footwork, frame timing and passers-by. Simulation pauses your run and uses a fresh campaign. The editor keeps at most six recent previews while open. It never writes to the campaign or draft slots. To compare just the choices and rewards, open [Two Replies](http://127.0.0.1:11500/Story/knock-lab.html).

## Checks

From `Constantinople1150/Chronicle` run the following after preparing the district and cast.

```powershell
node --test Tests/courier.test.mjs Tests/letter-trace.test.mjs Tests/knock.test.mjs Tests/knock-label.test.mjs
python -B -X utf8 Tools/field_desk.py
python -B -X utf8 Tools/dispatch.py --profile high --hour dawn --require-cast
python -B -X utf8 Tools/dispatch.py --to well --round 2 --build scribe --lang pt --width 390 --height 844 --output ../../Work/Chronicle/Post/Phone
python -B -X utf8 Tools/letter_blocking.py --framing
python -B -X utf8 Tools/letter_blocking.py --steady --output ../../Work/Chronicle/Post/Fixed
python -B -X utf8 Tools/letter_blocking.py --part turn --width 390 --height 844 --profile light --framing --output ../../Work/Chronicle/Post/Turn
python -B -X utf8 Tools/letter_blocking.py --part block --view first --hour dawn --framing --output ../../Work/Chronicle/Post/Guard
python -B -X utf8 Tools/letter_blocking.py --part lost --hour dusk --weather rain --side left --framing --output ../../Work/Chronicle/Post/Loss
python -B -X utf8 Tools/post_audio.py --require-gallery --capture
```

The tests make real decisions, sweep the decoy into a wall, measure contact, walk both streets, guard, lose the note, reload and accept one reply. The browser pass uses a private Chrome profile, opens and restarts an actual rehearsal and compares the original and backup slots. Inspect the resulting images under `Work/Chronicle/Post`. A quick route does not replace a complete playthrough from Anna.

The offline sound pass renders six seconds of folding, dropping, blocking and tearing mixed with a street footfall and rain. It saves `Work/Chronicle/Sound/letters-in-rain.wav` and the isolated lift in `the-gallery.wav`. The opening, panning, peak and end-of-cue checks use the same game audio graph. It never requests a microphone or changes device volume.
