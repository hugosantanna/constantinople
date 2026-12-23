# Gulls at Boukoleon

Four daytime gulls follow the fishing and boat lanes of the First Hill harbour. Two pass the existing [seabird calls](../District/Source/Regia/EastSounds.cpp), while the higher pair cross the outer moles. The western bird briefly balances on the cedar post at local (−80.44, 37, 1.61). The existing calls remain the only sound sources.

**C · Modern analogy.** The [EMBLAS Black Sea guide, p. 58](https://emblasproject.org/wp-content/uploads/2020/08/Secrets-of-the-Black-Sea.pdf#page=58) describes yellow-legged gulls around Istanbul's fishing boats. The model uses the [CIESM field guide](https://ciesm.org/seabird-guide/yellow-legged-gull/) for scale, mantle colour, dark tips, white spots and bill. [Harvey and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC6364660/) informed the change in wing shape during gliding.

**D · Interpretation.** The four individuals, exact paths and landing are artistic choices for this 1150 scene. No medieval species count is implied. All geometry and pigment patterns are original. Consulted 21 December 2026. No imported imagery or sound.

## Repeatable checks

From `District/Tools`, run `python -B east_seabirds_check.py` for an isolated mesh bake and a numerical sweep of the control points. Add `--scene ../Checks/Campaign/Scene` to check imported-source tags and the western pile in an assembled scene. The source checks cannot verify engine animation or fades.

In First Hill daylight, check `REGIA EastSeabirds complete=1` under `-BoukoleonTest`. A close camera at game XYZ (−0.109, 816.210, −31.59) facing (3.707, 819.707, −32.415) sees the western landing between 4.96 and 6.53 seconds on the harbour clock, then every 56.52 seconds. Watch for planted soles, independent wing tips, a banking exit and clear passage above the skiff. From the imperial landing, look towards (61, 763, −24.51) for the channel crossing.

Move between 101 and 131 m from a gull to check the distance fade. The four dusk fades end at different times. Check that no gull remains at night or below the hill and that returning by day restores complete moving birds. There are six shared mesh parts, one material, no collision and no saved state.
