# Constantinople in late AD 562

## Open the fountain

Double-click **Install Desktop Shortcuts.cmd** once to copy the four links from **Shortcuts** to your Windows desktop. Existing links with the same name are preserved. If you move this project, run Source/shortcuts.ps1 with the LocalOnly switch to regenerate the links and replace the outdated copies manually.

- **Hagia Sophia - Fountain** starts the Unreal scene at the basin. The same launcher is **Fountain.cmd**.
- **Constantinople - Explore** starts in the square. Press **F** in Unreal for the full fountain, or **G** to inspect the streams at water level. Restart a running preview to load the new level.
- **Constantinople - Gallery** opens the offline tour. Select **Fountain film** and choose the [Unreal fountain](Preview/Fountain-Unreal.mp4), [Unreal water level](Preview/Fountain-Close.mp4) or [Blender view](Preview/Fountain.mp4). F in the gallery is full screen.
- **Constantinople - Blender** opens **Phiale.blend**. Hover over the viewport and press Space to play the 96 frames. The original Augustaion.blend and main GLB remain static.

The [Unreal view](Preview/Fountain-Unreal.png) uses Single Layer Water for the basin and translucent refractive materials for the jets. The spouts use a launch speed of 1.765 m/s horizontally and 1.09 m/s upward. Gravity accelerates the flow as the jets fall, thinning them before breakup. Droplets follow separate ballistic paths. The captured clips use the stereo water loop. Unreal uses a mono source with distance attenuation.

The basin uses a precomputed four-second simulation. Source/waves.py solves a damped wave equation on a 512 by 512 grid at 144 steps per second. The stone rim and pedestal reflect waves from the twelve impacts and scattered spray. Rays projected through the disturbed surface create moving light patterns on the bed. The game interpolates 64 snapshots for displacement, normals and light. The pressure changes, spray and sheet breakup are procedural. The recording shows a steady supply of water with a fixed mean level. Flying through it does not displace the water. The fountain fittings and flow rates are artistic choices.

## Inspect the architecture

Choose **Details** in the gallery or use these keys in the gallery and the Unreal game. You can move freely from each camera in Unreal. Press **F** to return to the fountain. In the gallery, use the arrow keys to change detail and Escape to return to the tour.

| Key | Location | Feature |
| --- | --- | --- |
| J | [Sanctuary canopy](Preview/Detail-Canopy.png) | Square roof above the four supporting arches |
| K | [Eastern half-dome](Preview/Detail-Vault.png) | Three openings through the mosaic band into the smaller vaults |
| L | [West tower](Preview/Detail-Tower.png) | Paired windows with brick surrounds and an uninterrupted cornice |
| M | [Atrium roof](Preview/Detail-Roof.png) | Two tiled slopes meeting under a diagonal cap |

These repairs follow the geometry of the reconstruction. The trim, roof details and window fittings are interpretive.

## Visit the first district

Open [Constantinople.html](Constantinople.html) for ten local views. Select **Enter Hagia Sophia** or press **7** to visit the new vaults. In views 7–9, select **Compare** or press **B** and drag the slider. The left side hides the new details. Both sides use the same lighting and camera. Use the arrow keys, select a thumbnail or press F for full screen. In view 0 the dropdown locates 13 reference sites. The pin shows the approximate position of the selected site. The western cut across the land is the limit of this study.

Open **Constantinople - Explore** on the desktop or **Explore Constantinople.cmd** in this folder for free flight with Unreal Engine 5.9. The first load can take several minutes to compile shaders. Click inside the window and use the mouse and WASD to fly, E to rise and Q to descend. Use Alt+F4 to exit. The number row recalls the following views. The Unreal cameras use real-time lighting and perspective. See the in-engine captures of [the Augustaion](Preview/Unreal.png) and [the inner narthex](Preview/Unreal-Narthex.png). The gallery uses Blender Cycles with a separate lighting setup for the monument and an orthographic terrain view.

| Key | View | Key | View |
| --- | --- | --- | --- |
| 1 | South side of the square | 6 | Portico |
| 2 | Aerial view of the precinct | 7 | Hagia Sophia, inner narthex |
| 3 | Column | 8 | Carved capital |
| 4 | Bronze horse and rider | 9 | Nave |
| 5 | Senate porch | 0 | Peninsula |

Open **Phiale.blend** for the animated scene. **Augustaion.glb** carries the static geometry, materials and embedded textures. It omits the Cycles glazing, cameras and lights. The Unreal level is **/Game/Basilica/Augustaion** in **Unreal/Constantinople.uproject**. It has no collision barriers. This makes it possible to inspect the masonry and the upper galleries. The original [Hagia Sophia project](../HagiaSophia/README.md) remains separate.

## What to trust

**Hagia Sophia** anchors the model. The detailed reconstruction covers the church, atrium, Augustaion, imperial column and the western porch of the Senate. Beyond these, the land is a planning surface. The palace, Hippodrome, other churches, walls, harbors, streets and houses still need to be built.

The new details in Blender collection 11 include the nine groin vaults of the inner narthex, colored stone wall panels, geometric gold mosaics, bronze fittings at the imperial threshold and relief on the nave and gallery capitals. [Archnet describes the vaulted bays and finishes](https://www.archnet.org/sites/1989?media_content_id=127569). [Smarthistory discusses the carving of the capitals](https://smarthistory.org/hagia-sophia-istanbul/). The leaves, scrolls, rosettes, fittings and [mosaic ornament](https://www.metmuseum.org/essays/glass-ornaments-in-late-antiquity-and-early-islam-ca-500-1000) are new interpretations. No Ravenna portraits were added. For the original assumptions, Poly Haven material credits and role of the Bern survey, see the church project notes above.

**The Augustaion** in collection 04 uses a regularized enclosure about 81 by 70 m across, including the porticoes. The clear space measures about 69 by 58 m. The [alternative reconstructions discussed by Luke Lavan, Appendix 3](https://brill.com/display/book/9789004423824/BP000033.pdf#page=14) inform the scale, pier spacing and monument footprint. The orientation, offsets, gates, roof details, paving and precise relationship to the church remain hypotheses. North and south here describe sides in the local church frame.

**The Senate** in collection 05 is limited to the monumental entrance. [Procopius, Buildings I.10](https://penelope.uchicago.edu/Thayer/E/Roman/texts/Procopius/buildings/1C%2A.html) describes a vaulted porch with four columns forward and two at the wall. The roof sculptures are schematic. The same chapter describes imperial imagery at the Chalke, a separate palace entrance still to be modeled.

**The monument** in collections 06 and 07 follows [Procopius, Buildings I.2](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Procopius/Buildings/1B%2A.html) for its seven steps, metal sheathing, garlands, east-facing horse, raised left forefoot, imperial dress, right arm and cross-topped globe. The model places the base northwest of the court center. The bottom step measures 12.4 m square and the bronze stands on a platform at 43.2 m. The group above adds roughly 7.5 m. The overall silhouette, portrait, height, materials and location involve considerable inference. Compare the [review of the reconstruction by Boeck](https://bmcr.brynmawr.edu/2022/2022.02.42/) and [discussion of uncertainty in the dimensions](https://ejournals.uni-muenster.de/byzrev/article/download/4762/4855#page=3).

## Terrain and city plan

Collections 08 and 09 contain a hand-drawn shoreline, a 15 m relief grid colored in 5 m bands and a working water plane. The 15 m interval describes mesh spacing only. The hills and Lycus depression are schematic. The coast around Yenikapı is particularly uncertain. The straight western edge is inland. These layers are suitable for studying orientation and scale. Replace them with controlled elevations and dated shoreline evidence before laying out streets and harbor works.

The local Blender axes use metres east and north from the church, with the nave floor at zero. The trial sea level is −32 m and the square is at −0.63 m. These choices give a first comparison with [palace terrace elevations](https://assets.cambridge.org/97810096/75529/excerpt/9781009675529_excerpt.pdf#page=7). Additional background includes [peninsula geography](https://academic.oup.com/edited-volume/29470/chapter-abstract/247162965), [the Lycus and harbors](https://books.ub.uni-heidelberg.de/propylaeum/catalog/view/911/1531/96875#page=3) and [shoreline change at Yenikapı](https://www.cambridge.org/core/journals/quaternary-research/article/abs/holocene-coastal-change-in-the-ancient-harbor-of-yenikapiistanbul-and-its-impact-on-cultural-history/52CBDB5238F249256BA07B045812C1C6).

**Constantinople 562.blend** is the earlier church and gazetteer study used to generate this scene. See the original [planning notes](Planning%20notes.md), sites.csv, Site references.geojson and Trial shore.geojson for control points and limitations. The next useful alignment check is the route from the Milion to the palace threshold and the Hippodrome.

## Rebuild

Work in a copy if you have made manual edits. Run the following from this directory with Blender 5.3 on the path. The first command replaces the working Blender and GLB files. The second renders the ten stills. The third renders the three comparison images. The fourth rebuilds the browser tour from the sibling HagiaSophia template. Regeneration needs the original church study and project.

```powershell
blender -b --factory-startup --python-exit-code 1 -P Source/district.py -- save export
blender -b --factory-startup --python-exit-code 1 -P Source/render.py
blender -b --factory-startup --python-exit-code 1 -P Source/baseline.py
python Source/gallery.py
```

Source/unreal_city.py is a first-import script for a fresh copy of the Unreal project with an empty Content directory and startup level /Engine/Maps/Entry. It imports the GLB, reads Source/cameras.json and saves the level. It reuses assets under /Game/City if present and refuses to replace an existing level. Update the number keys in DefaultInput.ini if you change the cameras.
