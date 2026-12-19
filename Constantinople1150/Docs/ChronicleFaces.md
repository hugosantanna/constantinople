# Portrait studio

[Open Anna in soft daylight](http://127.0.0.1:11500/Characters/face.html?actor=anna&motion=talk&ref=plain) · [Ver Leão à luz de lamparina](http://127.0.0.1:11500/Characters/face.html?actor=leon&lang=pt&light=lamp&motion=talk&ref=base)

Run `Develop.cmd PrepareRPG` once after updating the cast, then `Develop.cmd Faces`. The cast workshop also has **Shape this face** on the Motion tab. Each portrait uses that actor's live game rig. Choose **Speech**, pause, then try these checks.

1. Choose **Neutral** on the left. A divider compares the actor's original head before these 14 controls with the current edit. **Baked** compares the version in the local game. Move the divider across the nose, mouth and cheeks during a line.
2. Pick a feature and enable **Pin**. Drag the small ring left or right, or focus the ring and use the arrow keys. Shift moves ten steps. A pin follows the closest sample of the posed surface where that control has the greatest effect. Drag elsewhere to orbit. Click a numeric value to zero just that feature.
3. Check **Front**, three quarters, **Profile** and **Other side**. Try the hard white side light for the lower lid and lamplight for the smile. **Blink** seeks to the next marked eye closure. Drag time through contact. **Details** shows the movement in the bind pose and the smallest local volume ratio.
4. **Undo** and **Redo** include changes to different actors. **Restore cast** restores just the selected actor. Leaving the tab discards unsaved changes. **Still** saves the rendered image without interface labels. **Files → Copy view link** includes the selected face, light angle, pose, sample time, split and camera. A teammate opens the link against the same revision and locally generated cast. The address points to their own loopback server.
5. **Files → Save recipe** writes a `faces.json` for all actors. A partial recipe with matching controls can update selected actors. **3D model · GLB** saves a rigged study of the selected actor at bind pose with the original animation tracks. It retains the baked local shading from the source. Review the existing [source credits and terms](../CREDITS.md) before reusing any asset elsewhere.

## Test a candidate without changing the game

Save the recipe as `Work/faces.json`. From a `Develop.cmd Shell` prompt, switch to `Constantinople1150/Chronicle`. Adjust the actor names to match the study. Keep the candidate and neutral output in separate ignored directories.

```powershell
python -X utf8 Characters/build.py --courier --only anna irene leon --faces ../../Work/faces.json --output ../../Work/Characters/Versions/FaceStudy
python -X utf8 Characters/build.py --courier --only anna irene leon --neutral-faces --output ../../Work/Characters/Versions/FaceReference
node Tools/face_parity.mjs ../../Work/Characters/Versions/FaceReference ../../Work/Characters/Versions/FaceStudy anna irene leon
python -X utf8 Tools/face_journey.py --library ../../Work/Characters/Versions/FaceStudy --actor anna --output ../../Work/Chronicle/Faces/Anna
node --test Tests/face-field.test.mjs
```

The offline build recalculates local shading and verifies the recipe. To adopt a study, review the intended changes in `Characters/faces.json`, rebake, run `python -X utf8 Characters/check.py --all-frames` and inspect motion in the game and workshop. Keep the generated files in `Work`. A saved GLB is for interchange. The build reads the recipe and the project's original sources.

## What to watch for

* The worker solves backwards from the fitted bind pose and keeps a neutral copy. Every edit starts there. Incrementally pushing the previous frame's vertices introduced a risk of accumulated error on undo.
* The browser and the offline build use the same control order, eye margin and lip contact strip. When that formula changes, update the field revision and rebuild the two test sets. Compare position, normal and round-trip errors before judging an image. The pose comparison uses one skeleton and one time sample for both halves.
* An earlier margin let the Stranger's eye appear through a closed lid at a grazing angle. A wide lip constraint kept the mouth shut but put the back teeth through the lip in extreme poses. Keep the eye contact loop at rest, restrict the common mouth displacement to the actual contact strip and test both at several angles.
* A local volume ratio below 0.34 rejects an edit before publication. A passing ratio alone cannot establish correct contact, recognisability or natural movement. Watch a full spoken line at normal speed as well as frame by frame.

On the first 12 fitted adults the browser matched the offline bind positions within 0.00013 mm. The largest Euclidean normal difference was below 0.000046. Returning to neutral also stayed within 0.00013 mm. Chrome studies of Anna, Leon and the traveller retained their 9, 39 and 52 animation clips respectively, with no issues from the Khronos glTF validator. These checks used the original motion sets and the second version of the facial field.

## Em português

Execute `Develop.cmd Faces`. Escolha uma pessoa, selecione **Fala** e arraste a divisória para comparar **Neutro** ou **Modelo** com a **Edição**. Ative **Pino**, escolha um traço e arraste o anel para os lados. Clique no valor para zerar só aquele ajuste. Veja a piscada de perfil e de frente antes de salvar.

Em **Arquivos**, **Salvar receita** guarda o elenco em JSON. **Modelo 3D · GLB** inclui o esqueleto, as texturas e as animações da pessoa selecionada. **Copiar link** compartilha o rosto, a pose, a câmera e a iluminação com quem já tem o mesmo projeto. A aba guarda as alterações até ser fechada. Para refazer as sombras, coloque a receita em `Work/faces.json` e use os comandos acima.
