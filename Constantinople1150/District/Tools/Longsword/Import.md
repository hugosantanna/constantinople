# Rosette · Unreal Engine 5.9

Choose **SM_Rosette_Regia** for the existing hand positions. Choose **SM_Rosette_Reference** for the shorter grip in the original images. Both meshes share one 4K material. Only the Regia version supports the 25.5 cm hand spacing.

## Import with Python

1. Extract this folder with its subfolders intact, preferably under the project's `Checks/RosetteUE/Delivery` directory. Enable Python Editor Script Plugin and Editor Scripting Utilities. Regia already enables both.
2. With the editor closed, set `$editor` to the path to `UnrealEditor-Cmd.exe` and `$project` to the full path to your .uproject. From this extracted folder run the following in PowerShell.

```powershell
$script = (Resolve-Path .\unreal_import.py).Path
$flags = @('-unattended','-nullrhi','-NoSound','-NoP4','-NoSplash','-DisablePlugins=AndroidFileServer,ModelContextProtocol',
           '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=0,[ConsoleVariables]:Interchange.FeatureFlags.Import.PNG=0')
& $editor $project "-ExecutePythonScript=$script" @flags
```

3. Find `ROSETTE SUCCESS` in the project log. Open **Content → Arms → Rosette** and inspect either mesh in the Static Mesh Editor. The graph compiles in the rendered editor. The importer leaves maps and equipment code alone.

A nonempty destination is protected. Use `$env:REGIA_ROSETTE_PACKAGE='/Game/Arms/RosetteReview'` to try another folder. Set `$env:REGIA_ROSETTE_VERIFY='1'` before repeating the command for a read-only check, then run `Remove-Item Env:REGIA_ROSETTE_VERIFY` to return to import mode. The Procedural Mesh Component plugin enables extra vertex checks.

The importer copies the authored geometry of each lower detail level from a temporary mesh, then removes that temporary mesh. To update a detail level later, use its original FBX in the Static Mesh Editor. The archive includes those source files.

## Manual import

Import the unsuffixed FBX as a static mesh. Use file units, scale 1, convert scene and units, import normals and tangents, generate lightmap UVs and disable automatic collision, Nanite and material import. Import the two matching suffixed files into LOD 1 and 2. Enable **Allow CPU Access**. Regia’s equipment turntable reads the first detail level to centre and frame the actual vertices.

Assign a single opaque, default-lit material. Use BaseColor as sRGB, NormalDX as Normalmap with the green flip off, and ORM as Masks with sRGB off. Connect red to ambient occlusion, green to roughness and blue to metallic. `Rosette.json` lists socket locations in local centimetres, mesh bounds and the SHA-256 values of the source files.

The right palm is the origin. The point is +105.2 cm along Z, cutting edges are on ±Y and flats face ±X. Keep the existing animation roll at runtime. The three detail levels have 14,288, 4,696 and 1,560 triangles.

## Using the Regia project

Run the supplied importer for a playable checkout. It installs the sockets, material and source identifiers checked during packaging. The `longsword` equipment entry loads `/Game/Arms/Rosette/SM_Rosette_Regia` in combat and in the armoury. The right grip, left grip and tip must be at 0, −25.5 and +105.2 cm on local Z. Leave mesh collision disabled so the existing combat sweep controls hits. `Play-Longsword.cmd` starts a practice fight beside the First Hill development launcher.
