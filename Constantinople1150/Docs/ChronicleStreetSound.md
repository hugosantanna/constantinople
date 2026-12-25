# Round the corner · Depois da esquina

**Find the opening by ear.** Open [the listening map](http://127.0.0.1:11500/Story/listening.html?lang=en&walk=bread) after starting Chronicle. Select **Voices on the Mese**, then **Listen** and **Walk**. At the counter, turn your head and switch between **Surveyed corners** and **Direct only**. Try **Solo**, then listen to the oven from the same spot. The stone and wood around you have changed what reaches your ears from the street. You can still hear the fire over the low counter.

**Encontre a abertura pelo som.** Com o Chronicle em execução, abra o [mapa sonoro](http://127.0.0.1:11500/Story/listening.html?lang=pt&walk=bread). Selecione **Vozes da Mese**, **Ouvir** e **Caminhar**. No balcão, mude o giro da cabeça e alterne entre **Esquinas mapeadas** e **Som direto**. Experimente **Isolar** e depois ouça o fogo do forno sem sair do lugar. As paredes abafam as vozes. O fogo continua nítido por cima do balcão.

| Walk · Trajeto | Point to compare · O que comparar |
| --- | --- |
| [Bakery · Padaria](http://127.0.0.1:11500/Story/listening.html?walk=bread&m=15&lang=en) | The opening is to one side of the straight line to the voices. A abertura desvia o som das vozes da rua. |
| [Exchange · Praça](http://127.0.0.1:11500/Story/listening.html?walk=square&lang=pt) | The crowd becomes clearer around the bend. As vozes ficam mais nítidas depois da esquina. |
| [Well · Poço](http://127.0.0.1:11500/Story/listening.html?walk=well&lang=en) | Wind remains quiet even beyond earshot of the spout. O vento continua abafado dentro da casa mesmo depois que a bica deixa de ser ouvida. |
| [Basin · Fonte](http://127.0.0.1:11500/Story/listening.html?walk=basin&lang=pt) | Follow the water across the middle of the stereo image. Ouça a água passar de um lado para o outro. |

The desk starts silent. Select a numbered stop, click the map or graph, or use arrow keys on the distance slider. The aqua ring is the listener. The wedge shows where you face. The gold dotted line points toward the arriving sound. The pale path uses the same floor and obstacle checks as the game. Dark stripes show where a person cannot walk. Map brightness suggests the reach of the selected sound. The two curves show linear gain on the same scale. The number in dB is the relative gain of the selected loop before the master. **Escape** stops both motion and audio. The address preserves the position and settings without turning the sound on.

O mapa começa em silêncio. Escolha uma parada numerada, clique no mapa ou no gráfico, ou use as setas na barra de distância. O anel azul marca o ouvinte. O leque indica para onde ele olha. O traço dourado aponta de onde chega o som. A linha clara segue um caminho possível no jogo. As áreas hachuradas bloqueiam a passagem de uma pessoa. A cor dá uma ideia do alcance do som escolhido. As duas curvas mostram o ganho linear na mesma escala. O valor em dB indica o ganho relativo antes do volume geral. **Esc** interrompe o movimento e o áudio. O endereço preserva o ponto e os ajustes e sempre abre em silêncio.

## From placed stone to a stereo pair

The old radial mix changed the whole outdoor sound in one step inside a 3.6 m circle around the counter. The **Direct only** control retains its range, direction and indoor gain for comparison. One tempting replacement was a straight line through [Ground](../Chronicle/Engine/ground.mjs). That survey has shoulder clearance and stops at the counter and courtyard basin. It also puts both the fire and fountain outside navigable space. Applying it to sound cuts off clear paths over those surfaces.

[The bake](../Chronicle/Tools/street_sound.py) uses the district's [placed-mesh rays](../District/Tools/sight.py). It adds an optional `acoustics` entry in [prepare.py](../Chronicle/Tools/prepare.py).

1. For each of five local sources, cast short horizontal segments at 1.04, 1.49 and 1.84 m above a representative local floor. Two crossings close an edge. Treat foliage, narrow ornaments and cutout cards as porous. Sample overhead cover and wall proximity in 12 directions. Keep each patch independent to bound peak memory.
2. On a 19.2 cm grid, find the shortest open route from the source. Diagonals and longer moves require all the intervening grid squares to be open. For the courtyard water, start at 16 positions in a ring around the central stone. Subtract the cost on the same unobstructed grid so a slanted open street incurs no false obstruction. Follow up to seven predecessor steps toward the source for an arrival direction. Diffuse only across open edges.
3. Store four bytes per point. Two encode horizontal direction, one holds the square root of extra path length capped at 16 m, and the last holds six bits of enclosure and two edge flags. Each field includes a small interpolation margin. A zero direction byte marks an unreachable cell. The final one-metre grid combines the two low sky exposures to carry room tone beyond every loop radius.
4. [The game](../Chronicle/Engine/street-sound.mjs) reads this file after unmute. It interpolates only between connected samples. The game projects the arriving direction into stereo, narrows it at close range and attenuates treble as the path bends. An awning can also contribute through the weather system's local shelter. The dry desk omits that weather input. Pause keeps the earlier 44% ambience level. At night the voice loops retain 7% of daytime gain.
5. Automation runs on the existing 90 ms ambience cadence. The low-pass frequency, stereo pan and gain settle with time constants of 95, 120 and 180 ms. A stationary listener sends no redundant changes. The current master still owns the level. Old packs, missing bytes or stale metadata use a smooth fallback at the bakery door. A missing field cannot block a walk.

A narrow gap can favour lower frequencies, as illustrated in [Simon Fraser University's handbook entry on diffraction](https://www.sfu.ca/sonic-studio-webdav/handbook/Diffraction.html). Keeping arrival direction separate from level was informed by [Raghuvanshi and Snyder on precomputed directional sound](https://www.microsoft.com/en-us/research/wp-content/uploads/2018/10/paramd.pdf). Our implementation is a small horizontal path model. It does not solve a wave field, follow echoes between façades, classify the material of every wall, or track moving occluders. Its frequency, range and room curves are design choices. The survey reflects the game reconstruction. The audible results are an interpretation of street life in 1150.

## Sound credits

This work reuses seven local loops. [The hearth generator](../District/Tools/hearth_sounds.py) makes the oven's loop from a single recording of a fire. [The district audio recipe](../District/Tools/acoustics.py) synthesizes the breeze and evening layers and edits the other sounds. The [reference manifest](../District/Art/Reference/Sound/manifest.txt) records [SamuelGremaud's crowd](https://freesound.org/people/SamuelGremaud/sounds/545756/) and [fire](https://freesound.org/people/SamuelGremaud/sounds/459392/), [jhumbucker's fountain](https://freesound.org/people/jhumbucker/sounds/193784/) and [Nox_Sound's small fountain](https://freesound.org/people/Nox_Sound/sounds/676173/) as CC0. The hearth generator also makes two loops that only the Unreal game plays: the street heard inside the bakery, from [felix.blume's distant souk](https://freesound.org/people/felix.blume/sounds/779853/), a [horse on cobblestone](https://archive.org/details/Red_Library_Animals_Horses_3) and the recorded steps; and loaves cooling on their rack, from [Erbsland-Music's bread](https://freesound.org/people/Erbsland-Music/sounds/623368/). The two kneading sounds, which this work plays for a blow in a scuffle, are made from [PrincessGrace's dough](https://freesound.org/people/PrincessGrace/sounds/323769/). These recordings are CC0 as well. No external sound is fetched during play.

## Reproduce and inspect

Run the usual `Develop.cmd PrepareRPG` first. An isolated development bake of this district took 23 s cold, under 1 ms to find again and about 0.50 MB compressed. Changes to the acoustic recipe, ray helper, district source or sky field invalidate the cache. Avoid committing generated maps.

```powershell
Set-Location Constantinople1150\Chronicle
node.exe --test Tests/street-sound.test.mjs Tests/staff-sound.test.mjs Tests/intervention.test.mjs
Set-Location ..\..
.\.venv\Scripts\python.exe -B -X utf8 Constantinople1150\Chronicle\Tools\listening.py --captures
```

The CSV contains distance along the walk, district X and Y, facing in radians, enclosure, estimated extra metres, source gain, filter cutoff, stereo pan and the earlier gain and pan. Samples are at most 8 cm apart. In the tested reconstruction, voices at `Bread.Other` took about 0.97 m extra and arrived roughly 34° off the straight bearing. The detour at `Exchange.ToWest` was about 3.09 m. The oven stayed clear at `Bread.Sale`.

Node checks cover paths, interpolation, room continuity, malformed input, old packs and mute. The browser test checks a slit in a synthetic wall, all four real walks, both languages, 320–1440 px layouts, CSV and an older-pack fallback. It replaces the audio destination with an in-memory graph before navigation. With the earlier, synthesized oven loop, measured two-second peaks were 0.0459 at the solo oven preview and 0.0601 at the bakery with the game's seven loops at 30% master. These verify the signal path. A listening pass on real speakers and headphones is still useful.
