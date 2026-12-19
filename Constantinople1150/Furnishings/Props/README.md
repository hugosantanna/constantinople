# Everyday objects

The build uses 29 original secular objects in `../../District/Art/Shared/Props`. Each GLB has a single local origin at the base and one or more separate UCX hulls. Transforms are in metres. Use the bounding box, mass and estimated centre of gravity from `props.json` when placing objects. The break thresholds in `District/Tools/wares.py` are play tuning. Sacred objects are excluded from this system.

## Rebuilding the master

Use the project Python environment. From this directory run the following commands, substituting the installed Blender executable if necessary. Use a clean checkout to preserve any personal edits to the master.

```powershell
python ../Lighting/Source/make_textures.py
python Source/make_textures.py
blender --background --factory-startup --python Source/build_props.py
```

The last command writes export copies in this directory. Add `-- render` to inspect the arrangement. Verify the fresh hull counts and materials before replacing the inputs in `District/Art/Shared/Props`. Update their manifest entries together. Normal scene generation reads those tracked exports directly.

The sounds in `District/Tools/market_sounds.py` use original synthesis. Impacts on wood, metal, pottery, food, cloth and wicker have different envelopes. The game handles contact speed, distance and gain.
