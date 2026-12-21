# Working households of the East gardens

**First Hill, circa 1150 · Residential lanes and garden courts**

Start at the western end of the upper lane. The first shop sells herbs. At the next turn, a carrier takes samples past the room where stones are sorted to a covered studio with a half-finished vine pattern. Farther down, a fruit sorter and a clerk occupy different ends of the same supply run. Walk under the portico to find the other end. Return at dusk to see the covers descend and the watch light its torches.

*East gardens* is a production name. The [district brief](EastGardens.md) uses Elysium as a direction for the light, colour and repose of the palace gardens. These lanes show the hands that tend them.

## What the visitor can reach

The campaign uses all 106 addresses in the East gardens section of the [city study](Quarters.md). The study keeps its original buildings, street survey and planted lots. The overlay keeps the house footprints, storey counts and street axes. A replacement room has a new level floor and a centred door on the same street-facing wall. Private doors keep the former off-centre positions.

| Addresses | What happens on the ground |
| --- | --- |
| 19 workrooms | The street latch opens onto a furnished ground floor. The upper rooms belong to the household and have no playable stairs. |
| 11 counters | Staff face the lane from behind the worktop. The night cover lowers across the goods. These are ambient encounters with no transaction menu. |
| 66 private houses | Visitors can reach the thresholds. The doors stay closed. Two face the unpaved common margin where the palace approach meets the block. |
| 10 garden courts | Flanking beds, ties, fruit trees, stone edging and workbenches leave room down the middle. The two well plots keep a well. |

Five open places fill gaps between those addresses. Each has an entrance from a secondary lane. The following coordinates are district metres, with Z measured at the terrain centre before the thin paving layer.

| Place | X | Y | Ground Z | Look for |
| --- | ---: | ---: | ---: | --- |
| Covered studio | 320.50 | 388.00 | −28.57 | Two tessera samples, one with a broken edge, pots of colour and woven samples |
| Fruit portico | 312.10 | 512.30 | −30.79 | Green piers, fruit trays, tied dockets and the return walk through the orchard |
| Nursery | 254.10 | 534.10 | −29.17 | Rows of flowering herbs, cuttings on a trestle, a vine roof and a water carrier |
| Water court | 227.00 | 562.00 | −29.07 | A low well with a bucket, windlass and bench |
| Drying shade | 242.00 | 613.50 | −31.00 | Fruit laid out under vines beside the basket makers' lane |

The 38 supplementary walks total about 1,545 m of centreline. That excludes the inherited streets and individual door spurs. The soil follows the same triangle diagonals as the relief. The turns and repeated returns protect the original street heads. Two private western doors have a tested approach over bare ground. Short return walls, household screens, trees and pots break the view between neighbouring plots while leaving the turn back to the street visible.

## People and hours

The 68 new ambient appointments include 30 moving people. Twenty-two daytime trips and eight continuing watch walks retrace their actual bends and pause at both ends. The city study's incidental road walkers use a separate stream. The day count includes the eight watch walks. Native street hours hide the other sixty residents at dusk. There is no invented work or holiday calendar.

The pairing of shop and street follows [the harbour experiment](HarbourStreet.md). The watch uses the existing brand equipment and has no hostile behaviour. The street clock controls 48 shutter leaves, 11 weighted blinds, 33 threshold wicks and 19 interior glows. Dusk closes the shutters and covers. The room glow goes out late while the door lamp drops to its low setting. The visitor can still work a domestic latch. The produce, ripening colours and flowering herbs represent an artistic seasonal snapshot. No growing simulation runs here.

## Evidence and limits

| Grade | Basis | Use in this district |
| --- | --- | --- |
| B | K. R. Dark, [Houses, streets and shops in Byzantine Constantinople](https://www.sciencedirect.com/science/article/pii/S0304418104000120), 2004 | Houses and residential blocks are documented. The evidence cannot locate each domestic street, shop or household here. |
| B–C | Brigitte Pitarakis, [Cultivating Paradise](https://e-book.fwf.ac.at/api/object/o%3A2136/download#page=43), pp. 27–28 | Earlier palace terraces and the ceremonial use of flowers, trellises and decorated carts support the visual vocabulary. The documented Mesokepion lay within the palace. These ten household courts make no claim to be that garden. |
| C | [Exploring the Byzantine World, Houses](https://exploringbyzantium.gr/EKBMM/Page?id=36&lang=en&level=1&name=ypomeleti&sub=530&template=accessible) and the regional comparisons in [Quarters](Quarters.md) | Shared yards, stone, timber, brick, domestic storage and mixed storey heights guide the building types. |
| D | [Garden props and their sources](../District/Tools/ambience_east.py) and the existing East material family | The timber roofs, painted joinery, aprons, sample boards, planting arrangements and carts are reconstructions. All three rose carts and four wreath trellises remain. Two carts and one trellis move to nearby clear margins to make way for foot traffic. |
| E | Campaign design | The specific businesses, families, supplies for court, positions, plants, appointments, hours and all new passages are invented. The studio and the harvesting route imply work, without evidence for a particular workshop on these sites. |

## Integration and tests

[The overlay](../District/Tools/east_households.py) runs in two stages. Call `prepare(world)` after the campaign instance cut and before the private shell blockers. It matches the original model and full pose of 30 houses, their 23 separate joinery pieces and ten garden plots. The survey seed order is checked before replacing anything. Call `build(world,street)` after the quay registers its hinges and blinds, before the roster and street activity are exported. No additional actor type is required.

The generated `Checks/Campaign/EastHouseholds.json` records the addresses, routes, resident tasks, shifted floral pieces and street equipment. Distances in this file are metres. The roster writer converts them once to centimetres. `east_households.walks()` supplies ten named connections for the combined palace audit.

After a First Hill bake, run from `District` with the project environment active.

```powershell
python -B Tools/east_households_checks.py --scene Checks/Campaign/Scene
python -B Tools/check_hill_routes.py Checks/Campaign/Scene --hill
```

[The local checker](../District/Tools/east_households_checks.py) reads the packed visits, matches watch equipment, and samples collision under the door swing, along the ramp into each room, around every approach and through all ten crossings and 38 links. The unmodified city-scale house blockers must stay absent from all 19 open interiors. Check activity around the bakery and other existing appointments with the second command.

Use `EastHomes` for 14 street views, `EastHours` for day, evening and reopening from the same five positions, and `EastDoors` for the 19 latches. Compare `EastRooms/Bench19` with `EastBenches/Trade19` for a wide view and a closer look past the ceramic painter. Both sets use the same 19 address numbers. Inspect the door swing and the worker’s hands in the running game, including a return at dusk.

## Reading a workshop from the threshold

The stock on the back table tells you who works here. Watch a colour sample become a design in another room. Find stones beside an upright cutter, then look for an unfinished vine panel above it. At the scales, six small boards show different strengths of the pigments under them. In the next craft room, reed brushes and a row of painted dishes show where the colour goes. These arrangements are fictional and the room numbers are production addresses.

| Address group | Distinguishing features |
| --- | --- |
| [1, 2, 19, 22, 82](../District/Tools/east_crafts.py) | Stone and glass strips, pigments, ceramic blanks, hanging oil lamps and stoppered jars |
| [9, 33, 48, 54, 61, 70, 76, 87](../District/Tools/east_garden_work.py) | Wrapped roots, drying fruit, pruning blades, honey, fig weights, nursery trellises, seed boxes and a sorting sieve |
| [11, 16, 30, 45, 52, 72](../District/Tools/east_loom_work.py) | Wick lengths, drapes, basket liners, a canopy edge, carrying slings and sacks |

The East household passes its own stock into the shared carpenter’s frame. The quayside keeps its original default goods. The new pieces use the existing trim meshes and materials. `east_households_checks.py` checks each display against the rear beam and the worker’s aisle, compares local vertex positions and checks the exported trim faces.
