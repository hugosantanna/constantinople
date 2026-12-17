# Hagia Sophia · Constantinople, AD 562

This is an artistic reconstruction of Justinian’s Great Church after the second dedication. The raised dome gives the church its late-Justinian silhouette. The model omits the minarets, Ottoman furnishings, modern additions and later figural mosaics.

## Explore

**Hagia Sophia.html** opens a local gallery of nine 2240 × 1400 renders. Keep the Preview folder beside it. Use the arrow keys, the thumbnails or keys 1–9 to switch views. Press F or click the large image for full screen.

**Explore Hagia Sophia.cmd** launches the separate Unreal Engine 5.9 preview on Windows. It starts inside the imperial entrance facing the sanctuary. Move the mouse to look, use W A S D to fly, E to rise and Q to descend. Use Alt+F4 to leave. The first launch may take a few minutes to build shaders. The launcher opens the gallery if the editor or level is unavailable.

The number row is configured for the following views in the gallery and for approximate camera positions in the Unreal preview.

| Key | View |
| --- | --- |
| 1 | Nave from the imperial doors |
| 2 | Western approach |
| 3 | Atrium fountain |
| 4 | Imperial threshold |
| 5 | Upper gallery |
| 6 | Dome over the lamps |
| 7 | Ambo and sanctuary |
| 8 | Eastern apse |
| 9 | Full precinct |

The Unreal map uses free flight with building collisions disabled. Use the center doors for a continuous route from the courtyard through the two entrance halls. The main aisle leads up to the ambo. Turn to either side to pass it. The map uses real-time light and open windows, so it looks different from the Cycles gallery. The gallery stairs, adjoining patriarchal buildings, city and interior of the access towers are outside this study.

## Model files

- **Hagia Sophia.blend** is the editable Blender 5.3.1 scene with the nine cameras, Cycles lighting, 36 packed maps, simulated daylight glazing and a separate studio floor. In Blender the oversize studio floor can be hidden for orbiting. Select a camera in the Outliner and press Ctrl+Numpad 0 to look through it.
- **Hagia Sophia.glb** is the portable textured model in metres. It contains 14 named mesh groups, 26 materials and 1,371,334 triangles. The Cycles-only glazing, lights, presentation plane and cameras are excluded. The gardens and display base are separate from the architecture. This is a visual model with intersecting architectural shells and decorative layers. It is unsuitable for structural analysis or direct solid printing.
- **Unreal/Sophia.uproject** opens the preview map in UE 5.9. The level is stored in Content/GreatChurch.umap. The 14 static meshes are kept at full detail for thin ornament. The project uses the installed editor, DirectX 12 and Lumen. No changes to Vila Valqueire are required.
- **Textures** holds 12 sets of 1024 × 1024 PNG maps. Suffixes c, n and r denote sRGB base color, OpenGL tangent-space normal and linear roughness. The source axes in Blender are Z up and +Y toward the apse. The nave floor beneath the dome is the origin. The exterior cross reaches 59.77 m in the model.

## Interpretation and evidence

The [Charles University Hagia Sophia Project](https://ukar.ff.cuni.cz/cs/veda-a-vyzkum/projekty/ukoncene/hagia-sophia-project/) distinguishes the 537 church from the rebuilt dome of 562. The model uses the approximate 31 m span and 56 m height reported by Volker Hoffmann and Nikolaos Theocharis in [Hagia Sophia 3D, Edition Topoi, 2016](https://repository.edition-topoi.org/collection/HASO/overview), DOI 10.17171/2-6. The Bern record lists CC BY-NC-SA 3.0 DE for the survey. Its catalogue and dimensions were consulted. No survey mesh was downloaded, traced or incorporated.

The [British School at Athens](https://digital.bsa.ac.uk/results.php?irn=1463&locality-irn=5069) describes the side aisles, galleries and western fountain court. [Archnet](https://www.archnet.org/sites/1989) describes the narthexes and colored stone. The [sixth-century daylight study](https://www.larsgrobe.de/sites/larsgrobe.de/files/Noback_HagiaSophiaDaylightingNoCover_IHSS-2020.pdf) informed the open wall screens and reflective materials. The lighting is staged for legibility.

The cross and geometric decoration draw on [Smarthistory’s account of the original mosaics](https://smarthistory.org/middle-byzantine-mosaics-hagia-sophia/). The ambo with two opposing flights, the green passage and the sanctuary screen interpret [Paul the Silentiary in Lethaby and Swainson](https://www.gutenberg.org/files/66302/old/66302-h/66302-h.htm) and the [Foundation of the Hellenic World](https://www.ime.gr/chronos/projects/justinian/en/journey/j1d.html).

The model approximates the subsidiary vaults, window divisions, buttresses, access towers, exterior finishes, floor and liturgical furniture. The ornamental patterns, lamp placement, fountain details, garden layout, cypresses and olive trees are artistic choices. The platform is a display base.

## Material sources

Three [Poly Haven CC0](https://polyhaven.com/license) materials came from the existing Arcozelo source library. These are [Painted Plaster Wall](https://polyhaven.com/a/painted_plaster_wall) by Amal Kumar, [Roof 09](https://polyhaven.com/a/roof_09) by Rob Tuytel and [Bark Brown 02](https://polyhaven.com/a/bark_brown_02) by Rob Tuytel. Source/surfaces.py reduces the original maps to 1K, converts the DirectX normals and adapts the plaster color. The stone, masonry, turf, lead and mosaic maps are generated locally. The garden meshes were grown procedurally from a fixed seed.

## Rebuilding in a separate copy

The delivered files are ready to open. These optional scripts replace generated outputs. Run the Blender scripts in a separate background process.

1. To recreate the maps, run Source/surfaces.py with Python, NumPy, SciPy and Pillow. It looks for the original Poly Haven maps under the sibling valqueire/native/Arcozelo/SourceAssets/Textures folder. Skip this step to use the included textures.
2. Run `blender -b --factory-startup -P Source/sophia.py -- save export Nave West Atrium Threshold Gallery Dome Sanctuary East Overview`. Add `draft` to make quick tests. The generator reads garden.py, joins.py, details.py and finish.py.
3. Run `blender -b --factory-startup -P Source/validate.py` to check the packed project and reimport the GLB. Source/verified.json records the results.
4. To recreate the Unreal scene in an empty copy of the preview project, open /Engine/Maps/Entry and run Source/unreal_scene.py through Execute Python Script, then Source/unreal_detail.py and Source/unreal_stage.py. The first script refuses to overwrite the existing GreatChurch level. The second script rebuilds the imported meshes at full resolution. The third adds the display surface.



