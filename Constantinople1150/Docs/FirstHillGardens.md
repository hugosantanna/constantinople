# Ivy, pots and vines on First Hill

The street survey adds 108 planted groups in the campaign cut. Look up from
the working pier, pass through the sea gate and follow the road uphill to
Vines Lane. A grape trellis and two different pots frame the left corner of
the bakery. Further along, ivy catches on the lip of the monastery gate.
The densest growth is on the disused wing, visible across the arcade and at
the shuttered store. The church, south arcade entrance and working gates
stay legible. Small planted groups also appear at the dyed cloth court, near
the well, along the headland garden walls, on both quays and at selected
Fig Court, Porters, Dyers and Cypress houses.

## Evidence

Robert Rodgers lists ivy, iris and roses in his [table for book XI of the
Geoponika](https://www.attalus.org/armenian/Rodgers_2002_Geoponica.pdf#page=11).
[The study of cultivation in Istanbul Unbound](https://e-book.fwf.ac.at/api/object/o%3A2136/download#page=40)
discusses vineyards, pleasure gardens and food production in Constantinople.
[A letter of John Tzetzes discussed in Eat, Drink, and Be Merry](https://pure.royalholloway.ac.uk/files/1216350/HarrisEatDrink.pdf#page=81)
describes sending a plant with soil in a pot or basket. That evidence
concerns transport. The painted household pots, individual species at
each address, season, trellis construction and density of ivy are artistic
choices (D). The neglected wing belongs to campaign fiction (E).

## Shared pieces

Call `first_hill_garden.build(world)` after architecture and registration of
the Mangana vine material, before joining the campaign actors. Eight art
models and four proxies share the campaign's existing surfaces. The meshes
use folded leaves, woody forks and small weight differences from stem to
leaf tip. Pots and grape boxes alone use low foot-level collision proxies.

Helpers take a `mason.Frame`, local metres and degrees. A positive Y normal
faces out of a wall. `pot(p,x,y,z,kind)` takes `rose`, `iris` or `herbs`.
`vine(p,x,y,z,yaw,scale,kind)` takes `ivy` or `grape`. The foot sits at
grade. `overgrown(p,x,y,z,yaw,scale,variant)` places a hanging runner at
the top lip. Variants 0, 1 and 2 each need about 5.2 m of wall width and
3.9 m of vertical drop at scale 1. Reserve 0.46 m in front of the coping
and 0.22 m behind it. Shared helpers used by separate sites do not count
toward the 108 groups above.

## Checks

From District, run `python -B Tools/first_hill_garden_check.py --scene Checks/Campaign/Scene`
after the campaign bake. This checks signed art, proxy pairing, the city
cut, packed pedestrian routes, donkey approach and bakery door sweeps.
Clearance numbers for routes measure horizontal distance to the centreline
from the visible planter bounds. Walk the street in game to check wind,
lighting, character motion and streaming.
