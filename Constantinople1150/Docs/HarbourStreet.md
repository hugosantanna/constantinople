# First Hill · The climb from the harbour

The player walks or rides uphill from the postern to the family bakery. The two diagonal grades used to read as a causeway between low guard walls. The change is confined to First Hill. The source city, shore gate, riding path, monastery and imperial plots retain their coordinates.

## What to look for

- Turn uphill through the rope seller and a cooper fitting an iron hoop to a cask. Between the sailcloth and scales, take the short steps to the freight yard. Weighing cloth and carrying oil should look like work happening behind the frontage.
- On the next incline, follow the carrier from the water trough up the steps to a dye court. Take the stair along the rear wall onto its drying gallery. Return to the street through the ground floor of the arched house. Cross back to the second court by the trough.
- At closing time the cloth blinds descend over the counters. The upper shutters turn in pairs. A watchman moves along the back of the cloth shops after the daytime traders have gone. Reversing the clock reopens the frontage. Check the surrounding route on foot and with the donkey.
- This is a neighbourhood study with 21 plots, eight furnished ground floors behind working doors, eight staffed counters, a cooper's work bay, three smaller houses with closed street fronts and a passage house. The upper storeys of the street houses are scenic. Only the drying gallery is accessible upstairs here. No new quest state.

## Evidence and original work

**D** for an illustrative domestic block around 1150. **E** for these individual addresses, errands, occupants, palette and hours. The game needs a link between the pier and the bakery. Neither the path nor the placement of each household is an archaeological claim. The street and gate in the register are grade D design areas. All other registered buffers remain excluded, including the palace and sea walls. Check room plans and the actual fabric separately. These tests cannot establish the accuracy of a building.

The fragmentary evidence for housing in the capital is discussed by [Ken Dark, 2004](https://www.sciencedirect.com/science/article/pii/S0304418104000120). [Byzantine domestic architecture](https://exploringbyzantium.gr/EKBMM/Page?id=36&lang=en&level=1&name=ypomeleti&sub=530&template=accessible) provides broader analogies for shared walls, mixed masonry and timber, upper rooms and yards. The project supplies all the models, materials and people. The new walls, roofs, shops, fittings, collision and paths are generated in metres from editable project sources. No downloaded game art, photographs or scans.

Two production references informed the method. [Corentin Marquet's Mirage kit](https://mystylaise.artstation.com/projects/QXkNol) shows how a family of architectural parts supports traversal. [Michał Janiszewski on Novigrad](https://80.lv/articles/world-building-of-witcher-3) describes decisions about occupants and accessible rooms before detailed art. Here each plot has its own width, floor, opening, trade, neighbours and roof treatment. Build around the street and its pedestrian routes. Avoid repeating complete buildings.

## Reproduce

From the project root after the district source bake, run the following in the project Python environment.

```powershell
python -B -X utf8 District/Tools/campaign.py
python -B -X utf8 District/Tools/quay_check.py
python -B -X utf8 District/Tools/campaign_integrity.py
python -B -X utf8 District/Tools/hinged_doors_check.py --scene District/Checks/Campaign/Scene/world.json
python -B -X utf8 District/Tools/riding_check.py
```

Use the same eye, field of view, lighting and resolution in `ShoreStreet` and `ShoreDusk` on both versions. Inspect the nearer `ShopViews` and `ShopDusk` cameras. Walk `MarketWalk`, `YardWalk`, `LoftWalk`, `WinderWalk` and `CheckDoors` in the imported game. Recheck `RideHome`, `FastRide`, `WalkToBakery`, `RunToBakery` and `StableRide` with PackagedRide.ps1. Keep the day and night photographs outside version control.

The baseline is the mounted approach at `40cceae`. At each of 629 samples from 57 to 189 m along that path, cast horizontally to both sides 3 m above the pavement. A sample is open when *neither* side hits collision within 12 m. The original has 84.0 m open. This measures gaps in the physical street. It says nothing about population, visibility through a window, traffic, frame rate or the historical population density.
