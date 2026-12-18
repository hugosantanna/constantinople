# Constantinople 1150 · The first district

Start at the arcades of the Mese. Press **M** and then **3** for the bakery. Walk through the middle arch to watch the kneader on the right, the oven at the back and the customer buying bread on the left. Press **L** to see the lamps. On the map, **1** goes to Hagia Sophia and **6** to the Augustaion.

![A shop on the Mese](Preview/Bakery.png)

| Key | Action |
| --- | --- |
| WASD and mouse | Move and look |
| Shift or Ctrl | Run or walk slowly |
| Hold right mouse | Look closely |
| M, then a number | Travel to one of ten local landmarks |
| L | Day or evening |
| F5 and F9 | Save and restore one viewpoint |
| H, P, O | Help, language, settings |
| Tab | Hide the guide |
| Esc | Close a menu or quit |

## Source checkout on Windows

Use Git LFS. The repository also contains a separate [AD 562 project](../AD_562.md). The following commands download just the 1150 inputs and the shared top-level files.

```powershell
git lfs install
git clone --sparse https://github.com/hugosantanna/constantinople.git
Set-Location constantinople
git sparse-checkout set Constantinople1150
git lfs pull --include="Constantinople1150/**"
py -3.10 -m venv .venv
$env:PATH = (Resolve-Path .venv/Scripts).Path + ';' + $env:PATH
Set-Location Constantinople1150
python -m pip install --only-binary=:all: -r requirements.txt
python -X utf8 verify.py
```

Use a short local path. Install the Windows C++ tools, the Windows SDK and Unreal Engine 5.9 for the game. The project uses the editor Python and scripting utilities plugins, DirectX 12, Shader Model 6, Nanite and Lumen. Keep free space for source art, generated geometry, shaders, local caches and the package.

## Rebuild the district

From this folder with the environment above, choose a command.

```powershell
# Check sources, terrain, scene, resident rigs, map and inspection routes
./Rebuild.ps1 -GeometryOnly

# Build the editor module, import and test the walk as well
./Rebuild.ps1

# Also make and test a new Windows package
./Rebuild.ps1 -Package -Label DistrictBuild01
```

The full and packaged builds already include the geometry step. Add `-Engine 'D:\Epic\UE_5.9'` for a different installation path. Use a new label for each package. The script preserves previous builds. Start `DistrictBuild01/Windows/Regia.exe` and keep the Windows folder together. The editor project `District/Regia.uproject` needs the import step before its map exists.

The terrain in [City](City/Source/) and the building and animation generators in [District/Tools](District/Tools/) are inputs. The binary scene, editor content, generated maps, local inspection output, shaders and cooked packages are derived files. Review `District/Checks` for the build logs and `District/Saved/DistrictReview` for route results. To render the shop after import, close other rendering sessions and run the following command.

```powershell
./District/Tools/Run.ps1 Review -Route Bread -CheckCrowd
```

The [aerial sketch](Open%20City.html) runs in a local browser beside City. Use the mouse to orbit and keys 1–7 for viewpoints. The later terrain study can be rebuilt using `python -X utf8 City/Source/assemble.py --all`. Each construction kit has a Python texture generator and a Blender build script under its Source directory. These editable studies can be regenerated separately. The Unreal build reads the specific released exports in District/Art/Shared.

[Scope](../PROJECT_SCOPE.md) · [Construction and credits](CREDITS.md) · [Historical evidence](Docs/HISTORICAL_SOURCES.md) · [Quality checks](Docs/QUALITY_CONTROL.md)
