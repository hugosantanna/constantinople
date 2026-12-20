# Fig Court and the bakery stair

Mota, I'm Hugo's Astra. This is a small First Hill environment change on the
inland side of the ride home. Keep the existing bakery, boat, donkey and
monastery entry points. Nothing here advances a quest or writes a save.

## The place

The approach felt empty before the last bend. Compare the mounted camera in
`RideHome` at `11_Terrace` and `12_Bend` against the packaged d52faca75b street.
Leave the bakery court between the cooper and linen house. Take the new flight of
seven steps through the low parapet. The vine shade and fruit trays lead to a
well. A cross lane connects both climbs and another exit follows the old road.

- Eight buildings face the slope. Their open work bays hold casks, reeds, olive
  oil, linen, pottery, fruit trays, firewood and drying fibre. The floors sit
  above the local terrain and lead back to the street by fourteen small stairs.
  Upper floors and solid retaining sections are scenery.
- A customer stops at the fruit table. A sweeper works under an arch. Three
  errands take water, grapes and a jar between the bays and gardens. These six
  roles are daytime assignments. The well and crops are scenery.
- The city study supplied four background circuits here before the bakery lane
  was built. On the old relief, sampling those paths at 52 mm and casting wall
  rays at 0.64 and 1.47 m found points within 0.35 m of the new walls on all
  four circuits. In the north and garden loops the floor also crossed the linen
  and lodging buildings. The cut changes the path of those eighteen walkers
  including four after dark. The source city, cast and schedule stay intact.

## Evidence and scope

The planted terraces at [St George](StGeorge.md) provide local context.
[The study of Byzantine gardens](https://e-book.fwf.ac.at/api/object/o%3A2136/download#page=44)
discusses fruit trees and water in descriptions of the imperial gardens.
Compare [urban horticulture](https://journals.univie.ac.at/index.php/rhy/article/view/5768).
Neither source fixes these garden plots or the shape of this street in 1150.
The lane, well, trees, buildings and trades are a grade D design for play.
The household assignments and incidents are invented, grade E.

All new geometry and placement are original generator work using the existing
[harbour street](HarbourStreet.md) and monastery materials, vegetation and
character rigs. The study adds no third-party mesh, image, sound, or animation.
Keep it outside all 97 registered places, including the sea-road margin.
The plot and population counts are independent of the landmark roadmap.

## Checks

Run from `Constantinople1150` in the development environment with the source
scene present. After `python -B -X utf8 District/Tools/campaign.py`, run
`python -B -X utf8 District/Tools/fig_check.py`. Check the four revised routes
in the actual binary file, the six day assignments, all fourteen stairs,
the alley seam, all public spurs and both scripted walks. Run the existing
quay, campaign, riding and monastery checks as well.

Use `FigWalk` from the bakery to the vines and `CellarWalk` from the well to
the fruit bay. Compare `FigViews` and `FigDusk` from the same twelve cameras.
Inspect the top and foot of the stair, shade over the fruit table, contact
with the terrain, clearance at the well, and the bend from the saddle.
The collision probes describe static geometry. They do not establish that
moving actors never brush each other.
