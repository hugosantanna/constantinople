# Replaying an interface state

A rehearsal records ordinary input on the Unreal player controller and checks the resulting game state. Each run uses a fresh offscreen Yard profile. These cases begin on foot. For the skiff, a local archive fixture or an existing combat sequence, use the named shots in [system.json](../system.json).

| Recipe | What to examine |
| --- | --- |
| [trial](trial.json) | Walk to the well, ask about the thread, buy a loaf, show the receipt and follow the trainer’s instructions. |
| [street](street.json) | Inspect street panels and the bakery, change preferences and return to exploration. |
| [drills](drills.json) | Review the hunt, pause a countdown, plan the next bout and try to use a health draught at full health. |
| [flight](flight.json) | Check the flight controls, capture a local photograph and try to land where the walker cannot stand. |

From the [Interface directory](../README.md), use the package directory in `$windows`.

```powershell
python -B atlas.py check
python -B atlas.py plan --shot Steps-trial
python -B atlas.py capture --windows $windows --variant regia --lang en pt-BR --shot Steps-trial
python -B atlas.py build --edition Trial --source
```

## Add a route

1. Pick a short, lower-case ID and copy the shape of an existing recipe. Match the filename, without `.json`, to `id`. Give the route a descriptive title. Use at most 3,600 ticks at 30 Hz. The first tick is zero.
2. Each `keys` row is `[start, Unreal key name, duration]`. Omit underscores in controller names because they separate rows. For example, `Gamepad_DPad_Right` becomes `GamepadDPadRight`. One tick is a tap. A key releases at `start + duration`. Allow that release to finish before reusing the key. Different keys can overlap. Order by start tick. At most 192 presses, including at most one single-tick F12 photograph, can be encoded.
3. Each `checks` row is `[tick, native predicate]`. Wait until all keys have been released. Observe state after every important transition. Up to 64 checks can run. The [native vocabulary](../../District/Source/Regia/InterfaceSteps.cpp) is authoritative. Add new observations there when necessary and rebuild the package.
4. Add the screen to the appropriate [area](../Screens) with an empty shot and no named stop. Map its ID in `screens` to a tick with an observation. The [compiler](../steps.py) joins the two. The encoded payload must fit 3,800 characters. Split a longer passage.
5. Run both languages. Compare the screenshot to the intended behaviour. A correct predicate can still produce clipped text, a hidden marker or poor focus. Screens from an older input sequence are rejected when the recipe digest changes.

## Read the evidence

The runner records the requested view, style, recipe identity, player process result, native observations and sampled image hashes. A JSON input sequence uses the native shot `TestSteps`. Start with `District/Checks/Yard/<group>/TestSteps/run.json`, then inspect the nested `result.txt` and captured PNGs. The reusable take uses the recipe name, for example `Work/Interface/Takes/<group>/Steps-trial/take.json` at the repository root. An interruption can leave an incomplete group. Use `--resume` to replay missing routes in new groups.

Keep the input and observed outcome together. If an approach misses a moving witness, inspect that frame and the previous successful state. Recheck district coordinates with the other contributor before changing the route. Keep validation strict even when an observation is awkward to reproduce.
