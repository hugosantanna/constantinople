# Through the bronze leaves

Walk south from the Senate porch into the Chalke. Pass under the mosaic and continue through the bronze doors. At the small tree, bear left toward the porter's shuttered door under the tiled arcade. Turn around to see the gate from inside the precinct. The waiting court is the current end of this walk on the Bronze Yard development branch.

## What is conjecture

**E · invented for this game.** The location, paving, office, tree, seats and connections of this particular waiting court are speculative. The porter's range is an exterior with a sheltered approach. Its door stays closed. The court does not establish a historical plan or complete the Great Palace. See the [historical notes on the Chalke and the Great Palace](HISTORICAL_SOURCES.md#the-houses-of-officials-the-chalke-and-the-great-palace--19-december-2026) for the limits of the evidence. All geometry uses the existing district generators and [credited materials](../CREDITS.md).

## How the branches meet

On 19 December 2026 the open Chalke from the palace branch and the headland survey from the household branch exposed 2,859 reachable boundary cells behind the gate. The connected area included a thin strip directly outside the back wall that led to the unbuilt base plane. The new side walls meet the gate piers. The paving starts at Y 154.034 m, flush with the existing PalaceAvenue, and the arcade closes the far side.

[porter_court.py](../District/Tools/porter_court.py) is its own `GateCourt` stage after `Blocks` in [world.py](../District/Tools/world.py). When continuing the palace, review that stage and its tests with the adjoining precinct. A palace extension may replace the court or open a route through the range. Do not place a second set of buildings across it. Retain the crossing and a verified return path.

## Reproduce the checks

From the district folder with the project Python active, run a fresh bake with `Tools/Run.ps1 Bake`. Use a matching local `Blocks` checkpoint only if all earlier stages and their inputs are unchanged. Run the following after the bake.

```powershell
python -X utf8 Tools/headcheck.py
python -X utf8 Tools/footcheck.py
python -X utf8 ../verify.py --scene
```

The combined survey now reports zero exposed edge cells at 9.6 cm resolution. Each of `GateCrossing` and `GateLamps` samples 93.40 m at 1,964 stations with a maximum 8.8 cm change in height. Each route starts at the same gate approach and uses a single placement. These are generator results. Repeat both walks with `Tools/PackagedTest.ps1` after importing and packaging. Check the entrance, clearance of the arcade post and the return at eye level. Add the optional `Court` shot to the [Unreal film](BronzeYardFilm.md) to inspect the new approach. Its final frame also probes for paving beyond the former boundary.
