# Rebuilding the woodland sheets

The five A2 drawings use editable SVG paths and live labels. Print at 100%. The PNG companions are 2376 × 1680 previews. Keep revisions in separate folders.

## Reproduction

Run `python -B Build.py` from a copy of this folder. The tested environment uses Python 3.10.11, NumPy 1.26.0, SciPy 1.15.3, Playwright 1.51.0 and installed Chrome with Georgia and Arial. Another Chromium executable can be selected through `CHROMIUM_PATH`. Rendering is local and uses the CPU. No 3D tool is involved.

## Portable controls

* `Coppice.json` and `Coppice.csv` hold the original chord-parameter natural cubic and its campaign station samples. `Layout.py` interpolates sampled U,V by station, uses the right vectors from `CrossSlopes.csv`, and interpolates levels between station and offset samples. `GroveTrees.csv` holds existing route vegetation.
* `RidgeRoad.json` and `RidgeRoad.csv` preserve the pack alignment. The first six controls define the junction from U 217, V −657 to U 237, V −651. Additional controls retain the natural tangent for the continuation.
* `WoodsGround.csv` is the 2 m campaign grid. `WoodsPreserve.csv` holds the wider existing inventory. The main lanes and village paths take priority over the painted path proxy. The wider planting uses interpolated heights. Crown radii are plan allowances. Existing stem radii and root zones need on-site review.
* `Spec.json` sets the primary section, planted anchors and village targets. `Grove.json` sets the branching footpaths, summit route, plot boundaries, figs, woodland groups and rocky gaps. `Layout.py` and `Grove.py` distribute the rest with fixed seeds. `Sections.py` defines the proposed finished crossfall and stone detail. Update its dimension labels and assertions whenever the design changes.
* `Tables.py` exports `Planting.csv`, `GrovePaths.csv`, `RockyGaps.json`, `Protection.csv`, `Bank.csv` and `Section-A.csv`. In the bank table a run of 0 indicates a gap. In the planting table, ground U,V and crown U,V can differ. Keep the two flagged crowns on the V ≥ −688.5 side. A stool counts as one regrowth group. The backwood rows can be grouped by stand at distance.
* `Atlas.py` and `Botany.py` supply native vector marks. `Route.py`, `Sections.py` and `Village.py` draw the sheets. `Render.py` checks label bounds and produces the previews. `Verify.py` writes the numeric checks. Rebuild after changing the inputs and inspect the exported drawings at full size.

W05 shows selected village landmarks for orientation. The Spring Lane drawings govern the buildings and interior paths.
