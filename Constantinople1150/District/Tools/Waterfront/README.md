# Waterfront portrait · development

## Play in Unreal

For the combined Rosette playtest use `Tools/Package.ps1 -FirstHill -Waterfront` with a fresh development label. This opts a private First Hill cook into `Resident_1150`. Leaving the option off keeps the standard playable traveller. The actor and sword use the same hand positions, moves and inventory IDs.

Use `FirstHillMenu.ps1 -Mode Models -Pose 'warden/longsword/heavy@020:full-right34'` to open the player or `BellVault.ps1 -Mode Solo -Weapon longsword -CloseView` to play. Add `-OriginalTraveller` to either command or to a `Tools/Yard.ps1` recording to repeat it on the original body in the same build.

Double-click **Play-Waterfront.cmd** in the development package. It starts Regia on the existing district map in third person at the Mangana pier. Move with WASD, look with the mouse, run with Shift and switch camera with V. The `yard` argument goes directly to the Bronze Yard. The `models` argument opens the game's model gallery. Sessions use a separate development profile and disable campaign writes.

The player keeps the existing collision capsule, movement, equipment, weapon grips and animated bread handoff. A second skinned body uses the live joint transforms, with its own eye centres and blink morphs. Helmets stay hidden on this player even if equipped. Their effects on the inventory and combat are unchanged. The replacement is local to builds with the generated Resident_1150 actor. To compare directly, run Regia with `-OriginalTraveller` in a scratch profile. The original still runs on a CPU-only test without rendering.

**Waterfront-Models.cmd** opens the Wayfarer at a paused front view. Drag to orbit, roll the wheel to zoom, press Space to play or pause, and use comma and period to step through a motion. F1 opens the controls. **Waterfront-Yard.cmd** opens the Bronze Yard. The player wears the same head and hair in both views. Equipment dyes apply to the red wool.

## Build the portrait

A new fictional adult for Regia, based on the five original [1150 portrait studies](../../Art/Original/Studies/Waterfront/Prompt.md). The source photographs are synthetic. The face and clothing are artistic choices (grade D). No scan or actor data is required. The source of the quad cage, body morphs, joint locations and weights is the MakeHuman Community's [CC0 MPFB dataset](../../Art/PublicDomain/Body/source.json) pinned in this checkout.

Run these commands in District using the project Python environment and Blender 5.3. The intermediate files are local to `Checks/Waterfront`. Use a new label for each edited scene and keep saved edits outside the generated texture directory.

```powershell
python -B Tools/Waterfront/form.py
python -B Tools/Waterfront/cameras.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/Waterfront/studio.py -- Cage --capture --views
python -B Tools/Waterfront/atlas.py
python -B Tools/Waterfront/groom.py
python -B Tools/Waterfront/tailoring.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/Waterfront/studio.py -- Portrait01 --body --skin --groom --size 1448 --samples 64 --save
```

Use `--device CPU` for machines without OptiX. Run one build at a time per checkout. The form has a single rest shape in metres. Camera fitting uses millimetres and a separate projection for each image. Reference angles, scale, hidden jaw, scalp and back of the head are estimates. They are unconstrained by calibrated measurements. The profile angles deviate from exact side views and the sources disagree on small details. Errors printed by the fit are medians for its input landmarks, in source pixels. They are diagnostics and do not measure the quality of an unseen view.

The first Blender pass captures the subdivided surface for the UV bake. The subsequent ray test uses the evaluated positions, smooth normals, texture coordinates and camera poses to recover the visible skin. Each photograph contributes to a single atlas, with reduced broad illumination and separate height and roughness estimates. Local shadow and some hair colour remain in the texture. The final scene uses no camera-facing geometry or runtime reference projection. Curves are generated from surface samples in object space. Regenerate the atlas and groom after any change to the rest face.

The head is fitted to one 1.747 m civilian body with 65 Regia joints. The wool, linen edging, leather pouch and boots below the cropped collar are design choices. The existing Regia tailor supplies the garment patterns, weight fields and textile maps. Use `--views Front ThreeQuarterLeft ThreeQuarterRight ProfileLeft ProfileRight Full Dress Back Bust Detail` for specific angles. The animation ranges in the scene start at frames 1 (portrait), 62 (idle) and 411 (walk). The reviewed development build was reopened from its packed scene and rendered at 127, 416, 427 and 439. Camera views used for comparison are fixed in world space.

## Install a local player

Build RegiaEditor Development and Regia Shipping for Win64 and import the district first. The editor launch path also works with `REGIA_ENGINE` set to the UE 5.9 installation root. The following PowerShell example runs inside District. Use an unused view name and a fresh content folder. The importer checks for existing packages before it writes.

```powershell
$scene = 'Portrait01'
$path = "$pwd/Checks/Waterfront/$scene/Waterfront.blend"
$tools = "$pwd/Tools/Waterfront"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 $path -P "$tools/check.py"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 $path -P "$tools/handoff.py" -- Unreal
python -B "$tools/check_driver.py" "$pwd/Checks/Waterfront/$scene/Unreal/handoff.json"
$env:REGIA_PASS = 'Resident_1150'
$env:REGIA_WATERFRONT = $scene
$env:REGIA_INSTALL = '1'
$env:REGIA_VIEW = 'Resident01'
$ue = "$env:REGIA_ENGINE/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
$flags = @("$pwd/Regia.uproject", '-NoSound', '-unattended', '-NoP4', '-NoLiveCoding',
    '-NoAssetRegistryCache', '-EnablePlugins=AlembicHairImporter', '-RenderOffscreen',
    '-AllowCommandletRendering', '-dx12', '-NoRayTracing', '-NoTextureStreaming',
    '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry',
    '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=0')
& $ue @flags "-ExecutePythonScript=$tools/unreal_import.py"
if ($LASTEXITCODE) { throw 'Import failed' }
& $ue @flags "-ExecutePythonScript=$tools/unreal_view.py"
if ($LASTEXITCODE) { throw 'Actor review failed' }
& "$tools/Play-Waterfront.cmd"
```

Use `Package.ps1` here for the standalone development build. Set `-Engine` to the engine root and `-Destination` to a fresh folder with space for the cook and staged game. The script checks both sets of linked objects, selects this one generated actor for cooking, and records the clean source revision. Keep generated assets and games local. In a clean checkout without the actor, the district keeps its existing player.

For an existing generated actor from the same blend, set `REGIA_RELIGHT=1` for **one importer run only** to update the skin, hair and wool dye. This replaces edits to those four generated materials and changes the streaming setting on the four face maps. Back up any custom work first. Clear the variable again after use.

## Review the same revision

Open **Review.cmd** next to the packed file and expand **Portrait** in the Blender sidebar with N. Pick a fitted camera and raise Reference to compare the features. Use the ten face controls, the reset button and the idle or walk range. Save a copy of edits. Export the copy again to test a different geometry in Unreal.

The gallery uses the original captures. It can run from disk. Its first tab offers a draggable comparison, zoom and reference download. The last tab shows the player in the real district. Create the gallery with the variables above after the editor check and a rendered `TravellerStreet` walk with `-Shoulder`. Set `$street` to that walk's capture directory and `$log` to its Unreal log.

For the full district, run `python -B Tools/Waterfront/route.py` then supply `-RouteFolder Checks/Waterfront/Routes02 -Route TravellerStreet -Shoulder` to `Tools/PackagedTest.ps1`. This leaves the main review routes alone. Each stop moves directly to its camera mark. Use the normal Shoulder and AvatarRun routes to assess locomotion. Omit `--log $log` for Shipping captures, which do not emit the editor's joint count.

The FBX conversion reverses Y. The game rotates the new body 180 degrees, swaps the source limbs, and reorders the eight hem controls. Check the pouch against the same side of the frontal Blender image. The driver check tests bind alignment, the hem sectors, and weighted boot contact on the source poses. Check contact on rendered surfaces separately. The tribunal lawn conceals the feet of both the original and new bodies, so the full-body frame uses the paving at the Mese.

```powershell
$render = @('-b','--factory-startup','--disable-autoexec','--python-exit-code','1',$path,'-P',"$tools/tour.py",'--')
blender @render --folder Compare --size 1376 --samples 120 --raw --photo --views ProfileLeft ThreeQuarterLeft Front ThreeQuarterRight ProfileRight
blender @render --folder Stills --size 1280 --samples 56 --views Boots Stitches Full Dress Side Back Belt Hand Step Clay Shoulder Reverse Nape Bust SideLight Quay Study Detail Glance
blender @render --folder Motion --size 960 --samples 24 --turn 180 --ffmpeg ffmpeg --shots Orbit Costume Idle Walk
python -B -X utf8 "$tools/gallery.py" $street --log $log --scene (Split-Path $path) --actor "Saved/Waterfront/$env:REGIA_VIEW"
```

FFmpeg and ffprobe must be installed together. A stopped sequence resumes when the scene and render settings still match. Existing stills are kept. Pass only missing camera names on a resumed run. Use a fresh output folder for a changed study.

To include a run through the city, add `--run <AvatarRun folder>` to the gallery command. Point it at the folder containing `result.txt` and the full `Moving_*.png` sequence. The encoder preserves the timing of the 30 Hz simulation, including the gaps when the camera recorded a stop. It saves the clip and a hash receipt beside those captures. The District tab gains a Market run video. Use comma and period to step one sample, or choose a slower speed to inspect the hands, hem and footfalls.

In the native gallery, the eyelids follow the 120 Hz take clock. Seeking the same frame restores the same expression. The Waterfront head view softens the back light on the individual hair strands. The regular gallery lights return on a change of subject or a change out of head view.
