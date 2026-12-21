# Through the bronze leaves

Leave the Senate, cross the square and walk south through both pairs of bronze doors. On the far side of the Chalke, look under the covered walk for the guard room with shields. Continue through the arch to the garden. Walk between the pool and the arbour, climb three shallow steps and pass through the five-arched front of the hall. Four more steps lead to the throne platform. Retrace the route through the garden and guard court to the square.

This original visit ends in the **upper palace**. The locations of the rooms, the view through the gate and the route taken by a visitor are interpretations. See [the evidence for the upper palace](HISTORICAL_SOURCES.md#inside-the-upper-palace--19-december-2026) and [the limits of the earlier walk](EasternWalk.md#through-the-gate). The [First Hill expansion](EastGardens.md) continues through the lower palace to the harbour.

## How the branches meet

The eight **PalaceFlight** views compare the two releases at the original positions, including an identical camera by day and at dusk. On First Hill, **UpperPalaceViews** adds forty cameras for the Tribunal, Nineteen Couches, Onopous and Daphne. Keep these sets separate so the original gate inspection and the palace survey both remain reproducible.

On 19 December 2026, opening the gate on the household survey exposed 2,859 reachable boundary cells. Walking past the back wall led onto the unbuilt base plane. A temporary waiting court closed that gap on the Bronze Yard branch. Its office, tree and seats were invented for the game. Early films show this version.

[Hugo’s upper palace](../District/Tools/upper.py) now occupies the site. It owns the paving, walls, rooms and planted courts. The earlier `GateCourt` stage has been removed. Bringing it back would block the onward walk. [The crossing tests](../District/Tools/porter_court.py) add cameras and a second lighting pass at the end of the street build. They add no geometry.

## Reproduce the checks

From the district folder with the project Python active, run a fresh bake with `Tools/Run.ps1 Bake`. A local `Southern` checkpoint can be reused if its inputs are unchanged. A `Blocks` checkpoint from the earlier court predates the new palace and its floor survey.

```powershell
python -X utf8 Tools/palacewalk.py
python -X utf8 Tools/headcheck.py
python -X utf8 Tools/shorecheck.py
python -X utf8 Tools/footcheck.py
python -X utf8 ../verify.py --scene
& ./Tools/JointWalk.ps1 -Suite Palace -ListOnly
```

`GateCrossing` and `GateLamps` each plan 109.04 m through the doors and back. `Enclosure` and `EnclosureDusk` share 49 stops including the start, with 48 walking legs and a planned 454.15 m round trip from the church to the throne. Only the first stop places the visitor. The [packaged walks](EastVisit.md#reach-and-return) recorded 451.54 m by day and 450.95 m at dusk.

After importing and packaging, run `Tools/JointWalk.ps1 -Windows <distribution> -Suite Palace` with the Windows directory of the tested build. The suite checks the longer route at eye level by day and over the shoulder at dusk. For rendered views repeat with `Tools/PackagedTest.ps1`, adding `-Shoulder` for the chase camera. Inspect the return under the bronze leaves, both stair flights, camera clearance and the side room. The optional [Court shot](BronzeYardFilm.md) checks paving on its last frame.
