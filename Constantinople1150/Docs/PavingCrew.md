# A paving crew by the masons’ court

The repair sits on the existing `BasilicaApron` lane between the Milion and the western approach to the Augustaion in the city model. For the arrangement of the surrounding landmarks see [Hendrik Dey, The Afterlife of the Roman City, chapter 3, figure 3.4](https://www.cambridge.org/core/books/afterlife-of-the-roman-city/ceremonial-armatures-porticated-streets-and-their-architectural-appendages/B7B8BA35A54CEBFA45B63071F940B55D). That map treats late antiquity. The side lane, job, materials, methods, tools and crew in 1150 are an artistic reconstruction.

## The scene

From the Milion, look for the lever braced on a block. The damaged end has a broken flag and two slabs held up on timber chocks. Follow the line past the loose bedding, where rake furrows give way to smooth sand. The new pale stones sit just proud of the sand. A bronze-shod straightedge rests across them. Waiting stock, a square and a blue cover ride on the handbarrow under the evening lamp.

`District/Tools/paving_crew.py` exposes `build()` for the stage after Shore and before quarters. Origin in church metres is `(-114, 99, -0.427)`. The existing surface remains intact. Low relief and dark shoulders make the bed read as a shallow recess. A separate collision mesh covers the lifted flags, tools that project into walking space, pails, barrow, posts, stock and taller rubble. Small chips, cloth and the string line are visual details.

## Animation

Read `WORKERS` and `CONTACTS` directly. Coordinates are in metres with yaw 0° along +X and 90° along +Y. Worker Z is the original collision floor before sole adjustment. Both strikes land 60 cm forward of the worker origin.

| Role | World XYZ | Yaw | Tool contact XYZ |
| --- | --- | --- | --- |
| tamp | −112.76, 99.35, −0.426 | 180° | −113.36, 99.35, −0.408 |
| fit | −115.22, 98.18, −0.426 | 0° | −114.62, 98.18, −0.363 |
| check | −112.77, 96.62, −0.426 | 135° | Sight down the line |

## Checks

Run `python -B District/Tools/paving_crew.py` from `Constantinople1150` with the project environment and cooked geometry. The check overlays a fresh mesh in memory, probes footing and contact surfaces, traces both close-ups, and checks walking clearance against Neighbours and other ground inspections.

In the pre-integration city the nearest resident route was Artisan at 4.851 m from the art bounds. The nearest ground inspection was Stones/Arch at 4.962 m. The 28.6 cm radius around the camera path saw at most 5.1 cm of level change. The patch had 8,165 visible triangles plus 332 collision triangles, with existing lamp meshes instanced separately. Two independent builds from Shore produced identical mesh and route bytes.

Use the `PavingCrew` route after integration. Check hand and tool contact at Sand and Joint, walk around both ends, then inspect the lamp at AfterWork. The static probe cannot validate moving characters or runtime lighting.
