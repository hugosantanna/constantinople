# Walk inspector · Análise do passeio

Open `Develop.cmd WalkData` from the checkout root or choose [Walk inspector](http://127.0.0.1:11500/Tools/walk.html) on the running game server. The inspector reads local frame recordings from the packaged **Unreal** walk. The page needs no baked browser district. It keeps the CSV files in the current tab. The server has no route into the native checks folder.

1. Use [the development review](ChronicleMilestone.md#repeat-the-review) to record two runs of **the same route**, each with `-LiveTiming` and a different label. Keep the resolution, camera and sound flags together. Record cold and repeat walks separately.
2. Open `District/Checks/<label>/Saved/DistrictReview/<route>/frames.csv` as A. Add the other run as B or drop both files in order. Select **Slowest frame** and inspect the route marker. Click a different position on the map, pick a leg to enlarge it on the timeline, or move one sample with the arrows.
3. Recordings with camera fields also support **Largest pull-in** and **Closest view**. Look at the surrounding samples. Did the visitor turn? Did the body disappear? Did the frame time also change? A wall can cause a large, legitimate retraction. In a single frame the arm length can be small even when the final view has blended to the visitor’s eyes.
4. **Export JSON** saves a small numeric report. Share the two revisions, route and test settings alongside it. No paths or save data are included. Row numbers include the header, so row 2 is the first data sample.

For an offline comparison, run the following from `Constantinople1150/Chronicle` with two paths to the recordings. Open `Work/Chronicle/Walk/Market.html` in a modern browser. The file contains both complete numeric traces, the controls, the district seal and the two project fonts with their licences. Check it before sharing. Keep it out of Git.

```powershell
python -X utf8 Tools/walk_book.py $firstCSV $secondCSV --label Market
```

## Português

Use `Develop.cmd WalkData` ou abra a [análise do passeio](http://127.0.0.1:11500/Tools/walk.html?lang=pt). Grave o mesmo percurso duas vezes no jogo Unreal com `-LiveTiming` e nomes diferentes. Use **Abrir passeio** para escolher o primeiro `frames.csv` e **Comparar** para abrir o segundo. Os arquivos ficam na aba.

**Mais lento** localiza o maior intervalo entre quadros. **Maior aproximação** localiza a mudança mais brusca da distância da câmera. Confira a direção e a inclinação antes e depois da curva. Clique no mapa ou no gráfico, use as setas para avançar um quadro e escolha **Exportar JSON** para enviar um recorte junto com os nomes dos testes e as versões do jogo.

Use `walk_book.py` para reunir os dois passeios completos em uma página que funciona sem servidor. A página guarda as duas séries numéricas, as fontes com as licenças e o selo. Revise o arquivo antes de compartilhá-lo.

## Reading the traces

* The profile records positions in district metres, arm length and lateral offset in centimetres, angles in degrees and frame times in milliseconds. The arrow shows control yaw. It does not include the final shoulder correction. The diagram shows **+Y up**. Click the timeline to separate visits to the same position.
* The full interval follows `District/Tools/measure.py` for standard complete walks. Skip leg 0 and the final settling leg. FPS uses accumulated frame time. Percentiles interpolate between adjacent sorted measurements. A threshold of 33.33 ms uses the native cut of 33.3334 ms. The plot uses a log(1 + ms) scale only for timing series.
* Gold marks A. Coral shows frames over the selected budget. Mint marks arm reductions greater than 16 cm, following the native diagnostic cut. B is paired by the nearest position on the same leg with a small tie-break for progress. Check the separation. A similar position can have a different heading. Comparing unrelated walks cannot establish a regression.
* A camera transition may happen on an ordinary frame. A stall can occur with low thread counters because those readings are asynchronous. Confirm the cause with a trace before changing gameplay, drivers or engine settings. Missing camera fields in older recordings show dashes. No camera flags are inferred from old positions.
* Only the numeric, chronological Regia CSV format is supported. The reader limits each file to under 48 MiB and at most 320,000 rows. An invalid replacement keeps the last readable run visible. The selection and chart are local to the page.

From `Constantinople1150/Chronicle` check the reader and both translations with two actual runs. Keep each native `summary.json` alongside its CSV for the browser comparison.

```powershell
node --test Tests/walk-data.test.mjs
python -X utf8 Tools/walk_review.py $firstCSV $secondCSV --label TradePair
```
