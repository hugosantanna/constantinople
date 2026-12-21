# Character and animation review

Launch the native development build with `-RegiaModels -NoYardSave` and a separate Unreal user directory. Use the **Review Models** shortcut when the package supplies one. The same switch works on First Hill and Hagia Sophia. The initial subject is the Warden. The gallery never needs the resident’s equipment or story files. Language, camera and loadout changes last for this visit.

## First review

For a face study in the **portrait development build**, press **Left** once from the Warden to see the Wayfarer in street clothes. This is the playable body without the combat kit. The street rig stores Run in the slot other residents use for Talk. Press **F** twice for the head, then **C** for the front, three-quarter and profile views. These are stage angles. A character can still turn their head. The three lights stay on the same sides of the stage at named angles. A free orbit brings the lights with the camera.

Na versão de desenvolvimento, pressione **Esquerda** a partir do primeiro modelo para ver o Viajante sem a armadura. Pressione **F** duas vezes para ver a cabeça e **C** para alternar entre os ângulos fixos. Use **Shift+C** para voltar.

1. Pause with **Space**. Drag the playhead to a triangle. Comma and period move one sample in either direction. The counter is zero-based at 120 samples per second. A triangle records an actual release, contact or incoming hit. Spells can release before the projectile lands.
2. Press **F** to inspect the grip, then again for the head. On a fighter, the next two presses show the off hand and **Both hands**. Press **F** again for the full view. The paused sample stays fixed. Drag the stage to orbit, use the wheel to zoom and **R** to reframe. Checking the side and reverse angles helps expose a loose hand or an edge passing through a shoulder.
3. Open **M**, select a clip and press **Home** to replay. Compare the real dungeon roll and heavy cut with the Bronze Yard attacks. When paused, changing a motion selects its first contact or a representative sample if there is no contact.
4. Press **1** to try another weapon on the active class or trainer. The equipment rules run on a copy of the class kit. A two-handed weapon frees the shield arm. Press **F8** to inspect the weapon alone, then **F8** or **Escape** to return to the same take.
5. Press **Tab** for the cast. Select a creature or an awakened guardian. For the city actors, the available tracks come from the current map. Click a list row to choose it. Escape backs out of the list. At the main stage Escape opens a separate exit prompt.

### Controls

| Action | Keyboard and pointer | Controller |
| --- | --- | --- |
| Change subject | Left and Right, actor arrows or Tab | D-pad Left and Right |
| Change motion | Up and Down, clip arrows or M | D-pad Up and Down |
| Change human weapon | Q and E or 1 | Flick left stick up or down |
| Pause and resume | Space, Enter or the play button | A |
| One sample back and forward | Comma and period, step buttons | LB and RB |
| Replay from zero | Home | X |
| Cycle speed from one eighth to normal | V | Y |
| Orbit and tilt | Drag, or A and D plus W and S | Right stick |
| Zoom | Wheel or square brackets | LT and RT |
| Cycle full view and detail | F or focus button | Right stick click |
| Next or previous fixed angle | C, Shift+C or angle button | Flick left stick sideways |
| Equipment gallery | F8 or Gear | View |
| Language | P or EN / PT | Left stick click |
| Help | F1 | Menu |
| Back | Escape or right mouse button | B |

Na versão em português, **Tab** abre os modelos e **M** mostra as ações disponíveis. Pause com **Espaço** e avance ou volte um quadro com ponto ou vírgula. **F** aproxima a câmera e **F8** abre os itens. Anote o código ao lado da linha do tempo, inclusive o número depois de **#**.

### Reopen a sample

The First Hill development launcher accepts the printed code after `-Pose`. Include the weapon for a fighter or trainer. Copy the number beside **#**. Use the same revision and map when reviewing a note.

```powershell
.\Play-Development.cmd -Mode Models -Iron -Pose "warden/axe/heavy #118"
.\Play-Development.cmd -Mode Models -Iron -Pose "warden/longsword/heavy #020:hands-right34"
.\Play-Development.cmd -Mode Models -Iron -Pose "keeper/toll #290"
.\Play-Development.cmd -Mode Models -Iron -Pose "city-cloth/talk #237"
.\Play-Development.cmd -Mode Models -Iron -Pose "wayfarer/idle #000:head-right34"
```

The equivalent native argument is `-RegiaPose=warden/axe/heavy@118` alongside `-RegiaModels`. Plain addresses open paused in a fresh full-body view. The optional suffix saves a named view such as `:head-front`. Targets are `full`, `grip`, `head` and, for fighters only, `off` and `hands`. The grip view includes the full weapon. Both hands follows the midpoint between the palms. Directions are `front`, `right34`, `right`, `back`, `left` and `left34`. Free orbit, tilt and zoom drop the suffix. Change actors to compare at the same named angle. Press **R** for the original framing. If an address is unavailable in this build, the stage displays a warning and opens the default Warden take. A bad address never resolves to a nearby frame.

### What to report

Record the build revision, map, displayed code, view and observation. For example, a report about an off-hand gap should say which side of the actor was visible and which adjacent samples show the gap. The code contains the actor, held weapon where applicable, motion and simulation sample. The image filename uses the outer capture tick, a different clock. The log pairs these two identifiers.

## What drives the gallery

- [The sampler](../District/Source/Regia/YardModels.cpp) uses six Yard class kits, Leon’s trainer body, the eight quarry in [YardHunt](../District/Source/Regia/YardHunt.cpp), the awakened Keeper and Lion, and the three [crypt dead](../District/Source/Regia/CryptMotion.cpp) skins. Changing weapons asks the [equipment rules](../District/Source/Regia/YardProfile.cpp) for each candidate.
- Human **Vault cleave**, **Vault combo** and **Vault roll** use the live Bell Vault player input and footwork against a practice target. The Keeper’s double toll, Ferryman’s hook and cut, and Sentinel’s rush and double blow use [the expedition brain](../District/Source/Regia/DelveEnemies.cpp). The guardians reuse the game’s creature meshes. Second-phase sequences supply the appropriate health threshold. The inspection stage shows a single subject, without the other combatant, hit effects, sound or ordinary floor geometry.
- [The review stage](../District/Source/Regia/YardModelsStage.cpp) drives existing poseable bodies, forged gear and creature parts under local light cards. It caches rig history every four simulation samples and solves the requested intermediate pose from the preceding saved state. This keeps planted feet and cloth consistent across repeated seeks. The neutral backdrop, light and orbit are presentation choices.
- City roles come from the cooked passer rigs. A role appears once, with the clips actually decoded on that map. The gallery samples those skeletal tracks directly. Street navigation, scene props, speaking partners and ambient procedural gestures remain in their world scenes.
- [Input](../District/Source/Regia/YardModelsControl.cpp) and [painting](../District/Source/Regia/YardModelsDraw.cpp) use the same [rectangles](../District/Source/Regia/YardModelsUI.h). The isolated gear viewer is the existing [44-piece turntable](../District/Source/Regia/YardShowcase.cpp). Normal equipment access keeps its reward restrictions.

## Checking a package

From `Constantinople1150/Interface`, use the map and style shipped by the development build. Replace `$windows` and `$variant` with its packaged Windows directory and registered style ID.

```powershell
python -B atlas.py check --map first-hill --json
python -B atlas.py plan --map first-hill --journey model-review
python -B atlas.py capture --windows $windows --map first-hill --shot TestModels --variant $variant --lang en pt-BR
python -B atlas.py capture --windows $windows --map first-hill --shot TestModels --variant $variant --lang pt-BR --size 960 1080
python -B sourcebook.py --map first-hill --journey model-review --out Models
```

Repeat for `district` with the corresponding package. [TestModels](../District/Source/Regia/YardModelsWalk.cpp) runs for 600 outer ticks. Pre-roll checks the live cast, including the available city costumes. The first 480 ticks show 40 takes and check that their sample addresses reopen. Each take lasts 12 ticks. Inspect tick 3 for the earlier pose and tick 7 for the marked pose, then add 12 for the next take. The final 120 ticks exercise the controller, language switch, pointer seek, detailed grip, equipment turntable and return paths. Check the result for any `FAILED` line, the final `PASS 599 model controls` and `complete=1`.

| Capture ticks | Expected subject |
| --- | --- |
| 0–83 | Six fighters and Leon |
| 84–179 | Eight hunt creatures |
| 180–203 | Awakened Keeper and Lion |
| 204–239 | Three crypt dead skins |
| 240–287 | Four expedition boss sequences |
| 288–323 | Three available city tracks |
| 324–455 | Eleven weapon fittings on the Warden |
| 456–479 | Dungeon roll and Lion awakening |
| 480–599 | Controls and transitions |

For the Wayfarer compare ticks 482, 488 and 493. Check the upper ear rim, beard roots and lid contact with the globe. Tick 548 shows the named grip view. Use the updated launcher with this development build. Older builds do not understand the camera suffix.

A catalogue check validates names, owners and sample indices. Inspect the actual rendered images in both languages. Check pointer edges and physical controller comfort separately from the simulated input. Keep recordings, resident files and personal feedback local.

## Reference decisions

The [character creation study](https://opengame.io/gui?set=cathedral-stair-duel&screen=knight-character-creation) keeps camera choices near the model. The [outfit showcase](https://opengame.io/gui?set=crownstage-arena&screen=contestant-outfit-showcase) keeps a label next to each view. Here the angle control sits at the edge of the stage, and the selected angle travels with the take code. Both studies informed layout only.

The [OpenGame reference practice](../Interface/References.md) applies to this screen. The [object inspection study](https://opengame.io/gui?set=the-geometry-of-sleep&screen=object-inspect) suggested making the working detail reachable from the whole. The [weapon inspection study](https://opengame.io/gui?set=rivet-rodeo&screen=inventory-weapon-inspect) suggested reserving open space around a moving edge. The [Bellgrave options](https://opengame.io/gui?set=bellgrave-hunt&screen=gameplay-options) and [skill tree](https://opengame.io/gui?set=bellgrave-hunt&screen=skill-tree) suggested a single active control and a restrained dark field. Regia uses its own stage, game meshes, fonts and controls. Keep third-party images out of the package and repository.
