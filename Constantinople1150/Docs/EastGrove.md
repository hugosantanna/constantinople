# Western palace grove

In First Hill, leave Daphne through the garden opening and walk under the vines. Continue to the fig baskets for the Sigma and south garden, or turn west into the old arcade. At its broken end the workers have strapped two blocks to a sledge. Take the woodland path down to the bronze bird and return by the lower flight.

## Historical limits

**B · Setting.** The Great Palace occupied a terraced slope beside the Hippodrome, descending from the First Hill toward the Marmara. The surviving archaeology covers only part of this ground. See Alfredo Calahorra Bartolomé, [The Great Palace, pp. 1–4](https://assets.cambridge.org/97810096/75529/excerpt/9781009675529_excerpt.pdf#page=1).

**C · Garden parallels.** The historical Mesokepion lay between the Nea and the polo ground. See Tasos Tanoulas, [Architecture and rhetoric, pp. 333–334, especially note 51](https://cyathens.org/wp-content/uploads/2020/06/Byzantium-Matures.pdf#page=23). The evidence for bronze cocks, goats and rams concerns the fountains of the Nea’s western atrium. See [Contadini and colleagues, note 49](https://vcg.isti.cnr.it/activities/griffin/papers/contadini_griffin_2002.pdf#page=8). This western grove remains unnamed. Its arcade, planted courts and bird spout draw on those two distinct comparisons.

**D · Interpretation.** The heron, fountain shelter, broken arcade, salvage work, paths, lamps, gardens, planting and every gate on this walk are original scenery for the 1150 setting. The repair stages carry no proposed dates. The grove supplies no evidence of a specific ancient building, ruin or incident here.

## Gate handoff

District metres use positive Y toward the south. Widths describe requested connections.

| Join | X | Y | Z | Width |
| --- | ---: | ---: | ---: | ---: |
| Daphne south | −12.5 | 372 | −0.76 | 4.2 m between rail ends |
| Peristyle west | 25 | 410 | −4.15 | 6 m |
| Sigma west | 22 | 504 | −8.25 | 5 m |
| South garden | 0 | 511.5 | −9.40 | 5 m |

The west trail reaches native ground at (−99, 430), on the grass outside the Hippodrome. Its walls and gates stay unchanged. The bird court is centred at (−61.493, 455.477, −3.416). A small service flight by the trough returns players to the lower court from the narrow strip north of the Sigma.

## Integration and checks

Call [`east_grove.build(world)`](../District/Tools/east_grove.py) after shared palace and garden surfaces are registered. The module leaves the original terrain and underground rooms alone. `walks()` returns 33 connected centre lines in district metres. `RESIDENTS` gives eight optional patrols and occupations for the population pass. `CAMERAS` gives 15 inspection views, each with eye, target and horizontal field of view. No characters or quests spawn here.

CPU checks on the campaign meshes sampled the 25 stair links and 15 woodland paths along with the four gates, inspection views and eight resident paths. All 172,510 samples passed against visible geometry and collision. All 53,094 sampled terrace points had support. The maximum measured difference between art and collision on these walks was 0.18 m at a stair. A separate check included the new opening in the existing Daphne rail. Its continuous clear width measured 4.08 m with 2.49 m headroom.

A 0.22 m grid with a 0.48 m clearance margin found four distinct areas on the original slope. Every area reaches a path back to the terraces. Test the complete neighbouring courts, player movement, lighting and performance in the integrated game.
