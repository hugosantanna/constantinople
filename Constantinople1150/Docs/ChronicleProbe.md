# Inspect the district · Examinar o bairro

Use a frozen view to answer three questions. Which object is this? How far is it from the wall? Does the reduced mesh change the outline?

## On screen

| Where | English | Português |
| --- | --- | --- |
| `Develop.cmd RPG` | **F3 → Camera → Inspect district** or **G** with the Camera tab open. | **F3 → Câmera → Examinar bairro** ou **G** com a aba Câmera aberta. |
| `Develop.cmd Grade` | **G** or the compass in **Light & lens**. It reads the working view, even in a comparison. | **G** ou a bússola em **Luz e lente**. A leitura usa a imagem em edição, mesmo durante a comparação. |
| `Develop.cmd Rehearse` | **G** or **District**. Try **Street** to see a wall behind a speaker. | **G** ou **Bairro**. Use **Cena** para ver a parede atrás da pessoa. |

Click a feature. The outline shows one triangle. Arrow keys move one source pixel. **Shift** moves twelve, **Home** centres the cursor. **Nearer / Farther** or **Page Up / Page Down** cycle through intersections along the ray. Click **Set point A** or press **Space** on the image, then choose another point or another layer to measure the straight distance and change in height. **Esc** returns to the previous view.

Clique numa superfície. O contorno marca um triângulo. Use as setas para avançar um pixel, **Shift** para avançar doze e **Home** para voltar ao centro. **Mais perto / Mais longe** ou **Page Up / Page Down** percorrem as interseções. Use **Marcar ponto A** ou aperte **Espaço** na imagem. Escolha outro ponto ou outra camada para medir a distância em linha reta e o desnível. **Esc** volta à tela anterior.

**Copy** and **Save JSON** include the district revision, ray, source row, triangle, material, position and optional measurement. No player identity, save file or image is included. Attach this point to a local review alongside the screenshot. Keep trial exports under `Work`.

## Inspect an export offline

In `Constantinople1150/Chronicle`, after preparing the district, run the following with the actual path of a saved point.

```powershell
node Tools/probe.mjs .\district-point.json
node Tools/probe.mjs --view Bread.Door 0.43 0.61
node Tools/probe.mjs --view Exchange.Houses --json
```

The first command checks point B against the original triangle. It rejects a different district revision or a changed level ID. On another detail level, it reports the nearest intersection of the **same material** along that ray and how many millimetres farther away it lies. A negative value means closer. If another layer occludes it, the front material is reported separately. On a missing match, inspect the silhouette before changing the mesh. A matching material may recur farther along the ray.

The other commands use a fixed first-person camera, 16∶9, a 61° vertical field of view and the authored direction of a route stop. Optional horizontal and vertical coordinates run from 0 to 1 from the top left. The camera stands 1.588 m above the navigation surface and uses full detail without streaming thresholds. This gives contributors a reproducible reference even without a running game. `--json` writes a record and comparison to standard output.

The CLI lists likely references from the local district generators and textile source. For example, `Domus_003` uses a numbered pattern in [dwellings.py](../District/Tools/dwellings.py). A `LimePatch` on its brickwork leads to [repair geometry](../District/Tools/envelope.py) and [finishes](../District/Tools/finishes.py). These text matches are search leads. Check the actual construction path before editing.

## What the reading means

- East, south, height and distance use district metres. The two horizontal axes match the in-game map. Distance is along the camera ray. An oblique view overstates the thickness of plaster compared with a perpendicular measurement.
- The browser reads the static geometry present when the image was taken. People, clothing, props held by actors and weather pass through the probe. A ray can hit a wall behind a person. Alpha cutouts, shader displacement and focus blur can put the apparent outline elsewhere. A loading warning means some geometry may still be absent.
- `instance` is the zero-based original row in the district model, even after culling compacts the displayed batch. Identical transforms can share an apparent location. The report gives the first row and a match count. `face` is local to this level, and level 0 is the full mesh. A triangle number can change after regeneration.
- Keep the dynamic import behind the author controls. A normal journey need not allocate a raycaster, retain instance arrays or load the overlay stylesheet. The probe never changes the campaign.

## Checks

Run `node --test Tests/district-ray.test.mjs` inside the Chronicle directory. The pack-specific check skips when the district is absent. For a browser review run `Constantinople1150/Chronicle/Tools/probe.py --captures` with the project interpreter from the repository root. Use `--only game`, `--only light` or `--only rehearsal` to isolate a host. Captures and measured points go to `Work/Story/QA/Probe`.

Development review on 19 December 2026 passed six Node tests, including an offline bakery survey and source lookup. Chrome checks passed in all three hosts with Light and again with `--profile high`. The checks covered a two-point measurement, JSON export and replay, keyboard exit, lazy loading and layout down to 320 px. They read the English camera tab and Portuguese lighting and rehearsal views. On one pavement sample the reduced surface was 18.44 mm farther along the ray. The sample explains why a designer checking foot contact should include the detail level.
