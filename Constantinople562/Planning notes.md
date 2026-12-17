# Constantinople · late AD 562

Open **Constantinople 562.blend** in Blender. The view looks down on the Great Church with north at the top. Press Home in the 3D viewport to see all thirteen reference points, including the Golden Gate. Hide collection 02 for an unobstructed view of the church. The original HagiaSophia project and its Unreal map are independent of this file.

## What this file establishes

Hagia Sophia is the only building modeled so far. The architectural study includes its western court. The freestanding display platform, imaginary garden, studio plane, presentation lights and simulated glazing are excluded. The court inlays, fountain, roof details, marble patterns, furnishing designs and lamps still need historical review. This model can establish approximate scale, but its wall lines do not establish adjacent streets.

The working date follows the dome rebuilding in [the Charles University project](https://ukar.ff.cuni.cz/cs/veda-a-vyzkum/projekty/ukoncene/hagia-sophia-project/). The apse points 123.5° clockwise from true north following [the published light study](https://sonar.rero.ch/documents/318840/files/Manipolare_la_luce.pdf#page=50). The sanctuary mosaics from Ravenna are excluded. [Smarthistory](https://smarthistory.org/middle-byzantine-mosaics-hagia-sophia/) describes the early decoration and later additions.

The local origin is the nave floor under the dome. X increases east and Y north, in metres. The model is assigned the approximate public coordinate of Hagia Sophia. The surface heights of the rest of the city remain unknown here. Empty circles are location markers with a fixed display radius. None describes a footprint. All markers lie at zero for convenience.

**sites.csv** records the modern point sources and their uses. **Site references.geojson** contains the same points in longitude, latitude order with local east and north offsets. Computation uses a tangent plane on the WGS84 ellipsoid. Decimal precision is for reproducibility only. Several positions are rounded public locators, and even a surviving site can have different ancient and modern extents. The two Hippodrome objects offer a way to check the orientation of the central barrier. The Milion and Basilica Cistern points are too close and too approximate to resolve a street edge from them.

## First district

1. Register a measured church plan and archaeological remains to independent survey points. Check the entrance, apse and Hippodrome axis before accepting a common alignment. Record residual errors. Establish a common vertical datum for the church floor, ancient pavement and excavated levels.
2. Work outward from the south side of the church. Compare the [central Constantinople plan](https://www.cambridge.org/core/books/afterlife-of-the-roman-city/ceremonial-armatures-porticated-streets-and-their-architectural-appendages/B7B8BA35A54CEBFA45B63071F940B55D) with the [archaeological discussion of the palace terraces](https://assets.cambridge.org/97810096/75529/excerpt/9781009675529_excerpt.pdf). Draw alternative edges of the Augustaion separately wherever uncertainty changes the street layout.
3. Place the Senate House, column and colonnades only as far as the evidence allows. [Procopius, Buildings I.2](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Procopius/Buildings/1B%2A.html) describes the stepped base, metal-clad shaft and east-facing bronze horse. His text constrains the design more closely than the precise position.
4. Study the Chalke and palace threshold alongside the Baths of Zeuxippos and the approach to the Hippodrome. [Buildings I.10](https://penelope.uchicago.edu/Thayer/E/Roman/texts/Procopius/buildings/1C%2A.html) places the emperor, empress and military victories in the palace entrance decoration. A new composition based on the description would be an interpretation. The original arrangement of individual figures is lost.
5. Check an eye-level route from the Milion to the square and the palace threshold for grade, wall intersections, access and sightlines. Preserve any uncertain access restrictions as separate hypotheses.

## City coverage

Build a terrain and water layer early. Reconstruct the sixth-century shorelines of the Golden Horn and Marmara, the valleys, harbor basins and wall circuits before committing to dense blocks. Keep the modern shoreline separate. Extend the Mese to the Forum of Constantine, then the western routes, forums and gates. Link the aqueduct, reservoirs, cisterns and baths as a system. Work on churches, houses, workshops, markets, quays and smaller streets district by district. Track settlements across the Golden Horn and the Bosphorus separately from the walled peninsula.

For each feature record a date range, evidence for location, evidence for appearance, sources and alternatives. Keep measured remains, features attested only in texts, and illustrative infill independently switchable. Where the location is lost, keep a research entry. Where only the general building type is known, use clearly marked representative buildings for a populated view. A visually complete city will need many such reconstructions.

## Regeneration

Use a copy of this directory if editing the Blender file by hand. Running `blender -b --factory-startup --python-exit-code 1 -P layout.py` replaces the generated blend and GeoJSON using sites.csv and the sibling HagiaSophia/Hagia Sophia.blend. The saved city file itself is self-contained.
