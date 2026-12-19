# District cameras and the live scene

The comparison starts on the Mese at `WalkFilm.Road`. Look along the pavers to the Milion, then enter the bakery. The awning, the arch, the dark gutter and the lit counter should stay in the same places when changing quality or time of day. A reader standing inside should see the hands kneading dough, the marks in the crust and the oven mouth without turning the street white.

## Make a comparison

Use [the checkout environment](../../DEVELOPMENT.md). Prepare the district and start the [local service](../Chronicle/README.md). These links use the same named cameras as the district bake.

- [Approach at dawn](http://127.0.0.1:11500/Tools/views.html?view=WalkFilm.Road&hour=dawn)
- [Oven by lamplight](http://127.0.0.1:11500/Tools/views.html?view=Bread.Inside&hour=night)
- [Drying lines in the weaver’s yard](http://127.0.0.1:11500/Tools/views.html?view=Weavers.Yard&hour=day)
- [Stalls, reduced settings](http://127.0.0.1:11500/Tools/views.html?view=Exchange.Stalls&profile=light)

The command below launches a temporary service and Chrome. It writes lossless frames below `Work/Chronicle/Views`. Copy aside any baseline before repeating the same camera, profile and hour.

```powershell
. .\Develop.ps1 Shell
Set-Location Constantinople1150\Chronicle
node Tools/check_pack.mjs
node --test Tests/ground.test.mjs
python -X utf8 Tools/views.py --profile high --hour dawn WalkFilm.Road Bread.Door Bread.Inside Exchange.Stalls Weavers.Yard
```

The cold start includes shader compilation and image decoding. Later views share the in-memory cache. The printed triangle count for visible instances excludes the shadow pass. The rendered count includes that pass. The memory number estimates vertex and index buffers, excluding textures, the browser, the driver and render targets. Report GPU, dimensions, camera, profile and hour with a comparison. Draw counts alone cannot establish frame rate.

## Source contracts

- Run `Develop.cmd Geometry` when district sources change. The live scene reads the resulting `world.json`, binary models, textures, review stops and `Checks/MapAll.npz`. It never writes over the original art. Run `PrepareRPG` again to refresh the browser cache.
- Keep metres and the district axes throughout gameplay. At the render boundary, exchange Y and Z. This reverses the Unreal winding once. A second triangle reversal breaks the normals on the lit side.
- `Tools/pack.mjs` hashes source and recipe. Each level preserves the mesh bounds, vertex tint, UVs and original material index. A corner on the narthex paving can be shared by two materials. Split that vertex before simplification or a second finish can bleed through the first.
- `Tools/prepare.py` groups surface maps into layers and traces sky visibility at four elevations against structural meshes. The renderer uses those values for reflected light and adaptation from street to shop. A single exposure that preserved the sunlit pavers left the bread racks almost black.
- The browser reconstructs camera colour and lighting independently. The base material, placement and camera data come from the district. Glass, mosaic relief, shadows, local lighting and foliage are approximations. Do not approve historical art or a packaged Unreal release from this view alone.
- `Engine/ground.mjs` keeps the surveyed walkable cells and their actual heights. Routes search at wider intervals first. Each edge and movement step uses the original grid. The surface describes accessible ground at one elevation per cell. It cannot validate galleries or stacked paths.
- The `light` setting uses distant meshes, smaller colour maps, two local lights and direct rendering. `high` and `study` use normal and material maps, full geometry nearby and an HDR finish with contact shading when the GPU supports floating-point render targets. Use `study` to inspect surfaces, then check the walking view at the other settings.

Tests and evidence for the [cast](ChronicleCharacters.md), [duels](ChronicleSystems.md) and the original [release checks](QUALITY_CONTROL.md) complement these fixed views.
