# Waterfront portrait · development

## Play in Unreal

For the combined Rosette playtest use `Tools/Package.ps1 -FirstHill -Waterfront` with a fresh development label. This opts a private First Hill cook into `Resident_1150`. Leaving the option off keeps the standard playable traveller. The actor and sword use the same hand positions, moves and inventory IDs.

Use `FirstHillMenu.ps1 -Mode Models -Pose 'warden/longsword/heavy@020:full-right34'` to open the player or `BellVault.ps1 -Mode Solo -Weapon longsword -CloseView` to play. Add `-OriginalTraveller` to either command or to a `Tools/Yard.ps1` recording to repeat it on the original body in the same build.

Double-click **Play-Waterfront.cmd** in the development package. It starts Regia on the existing district map in third person at the Mangana pier. Move with WASD, look with the mouse, run with Shift and switch camera with V. The `yard` argument goes directly to the Bronze Yard. The `models` argument opens the game's model gallery. Sessions use a separate development profile and disable campaign writes.

The player keeps the existing collision capsule, movement, equipment, weapon grips and animated bread handoff. A second skinned body uses the live joint transforms, with its own eye centres and blink morphs. Helmets stay hidden on this player even if equipped. Their effects on the inventory and combat are unchanged. The replacement is local to builds with the generated Resident_1150 actor. To compare directly, run Regia with `-OriginalTraveller` in a scratch profile. The original still runs on a CPU-only test without rendering.

**Waterfront-Models.cmd** opens the Wayfarer at a paused front view. Drag to orbit, roll the wheel to zoom, press Space to play or pause, and use comma and period to step through a motion. F1 opens the controls. **Waterfront-Yard.cmd** opens the Bronze Yard. The player wears the same head and hair in both views. Equipment dyes apply to the red wool.

## Build the portrait

This fictional adult for Regia is based on five original [portrait studies](../../Art/Original/Studies/Waterfront/Prompt.md) and ten [body and clothing studies](../../Art/Original/Studies/Waterfront/Body/Prompt.md). The body log contains the full prompts, reference lineage, period evidence and limits. See the [reusable character skill](../../../../.agents/skills/regia-character/SKILL.md) for the fitting sequence and common mistakes. The source photographs are synthetic. The face and clothing are artistic choices (grade D). No scan or actor data is required. The source of the quad cage, body morphs, joint locations and weights is the MakeHuman Community's [CC0 MPFB dataset](../../Art/PublicDomain/Body/source.json) pinned in this checkout.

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

The head is fitted to one 1.747 m civilian body with 65 Regia joints. The Regia tailor supplies the underlying patterns and weight fields. The Waterfront cut uses a wool tunic over linen, a belt and pouch, hose and soft ankle shoes. The attached head and hands meet the clothing under the neckline and cuffs. This is a clothed character. The reference with a bare forearm guides the wrist. There is no removable outfit or separate rolled-sleeve state. Use `--views Front ThreeQuarterLeft ThreeQuarterRight ProfileLeft ProfileRight Full Dress Back Bust Detail` for specific angles. The animation ranges in the scene start at frames 1 (portrait), 62 (idle) and 411 (walk). The reviewed development build was reopened from its packed scene and rendered at 127, 416, 427 and 439. Camera views used for comparison are fixed in world space.

## Fit a new body on the same rig

Keep the portrait inputs in place and run `tailoring.py` to redress the body. Start with the same focal length for the front, side and rear silhouettes. Compare the collar height, belt, knuckles, knee and shoe opening as fractions of total stature. The photos disagree in head size and some seams. Keep the head and the floor contact from the approved rig.

| Part | Source changes and inspection |
| --- | --- |
| Hands | Fit the digit landmarks in `hand_surface.py` to the two plates. The projection rejects image borders and transfers detail into UV space. The nail selection depends on the source topology. Recheck the thumb, palm creases and the skin between digits before accepting it. |
| Wool and linen | Adjust the cut and turn in `cloth.py`. The yoke, waist and cuff have their own profiles. Keep the hem controls and the independent linen lip. A hard edge in vertex colour needs two rows of vertices. |
| Belt and bag | `leatherwork.py` wraps the compressed waist. Weight the bag and its stitching to the cloth underneath. Test the pouch against the skirt as well as the thumb. It can clear the hand and still vanish into a moving thigh. |
| Feet | `footwear.py` retains the walking support rows and foot weights. Check the side view on paving, including the toe rocker and the hose inside the turned lip. |
| Materials | `fibre.py` makes four periodic tile sets. Keep dimensions in metres. Only colour is sRGB. Normals use DirectX green. The packed channels contain occlusion, roughness and exposed fibre. The wardrobe dye should change only the madder wool. |

A body save writes the fitted arrays and texture receipts to `Inputs` beside the blend. Keep that folder with the scene. Run these checks on that saved set. The contact screen checks both hands against the belt and bag at 8 mm. A positive candidate needs review. The Blender test uses triangle intersections between the animated tunic, hose and hanging bag. The keeper intentionally loops around the belt. The tests sample the source tracks, so also review a running turn and a fight on the live player.

```powershell
$inputs = 'Checks/Waterfront/Portrait01/Inputs'
python -B -X utf8 Tools/Waterfront/check_fit.py $inputs
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/Waterfront/check_layers.py -- $inputs
```

## Test the actual street movement

The saved Blender Walk is a studio cycle. Regia samples a different wait, walk and run for the player. The studio cycle missed a calf through the tunic. The first fix cleared the legs but still let the hand cross the purse when leaving the idle gesture. Test all three pairs independently.

With the district Python and a C++17 compiler, create the fitted samples beside a fresh dressed scene. The first command reads the original Wayfarer tracks. For an independent repeat use `--tracks "$inputs/tracks.npz"` in place of `--save-tracks` and choose another output path. The solver compiles in a temporary directory. These files stay in the study.

```powershell
$tools = 'Tools/Waterfront'
$inputs = 'Checks/Waterfront/Portrait01/Inputs'
python -B -X utf8 "$tools/street_motion.py" $inputs "$inputs/street.npz" --save-tracks "$inputs/tracks.npz"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$tools/check_layers.py" -- $inputs --motion "$inputs/street.npz"
```

The 921 samples include idle, both strides, half steps, three walk to run blends and five departures from rest for each stride. Run the generator with `--unfitted` and a different output name to test the original 96 walking and running keys. On this outfit the original must show contacts. The Blender check tests intersections on weighted geometry. It does not measure tension, motion blur, screen visibility or the final subdivided skin.

To test all four fitted loops in Unreal, use the original packed scene with `Inputs/street.npz` and a fresh `Street` output folder. With `$path` pointing to the scene and `$tools` to this directory, run these commands before the importer.

```powershell
blender -b --factory-startup --disable-autoexec --python-exit-code 1 $path -P "$tools/street_export.py" -- Street
if ($LASTEXITCODE) { throw 'Street export failed' }
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$tools/check_street_fbx.py" -- "$(Split-Path $path)/Street"
if ($LASTEXITCODE) { throw 'Street reimport failed' }
$env:REGIA_STREET_TAKES = '1'
```

Set `REGIA_INSTALL=0` and a new `REGIA_PASS` for an in-memory test and stop after `unreal_import.py`. Confirm all seven durations and the scene hash in the JSON receipt. Clear `REGIA_STREET_TAKES` for a standard three-clip import. A successful in-memory test leaves the installed actor and packaged game unchanged.

Opening `Review.cmd` with `Inputs/street.npz` present adds an in-memory Game motion row with Idle, Walk, Jog and Run. Open the Portrait tab, choose Full, Side or Back and press Space. Jog uses the midpoint blend. Save a copy before editing keys. The panel leaves the approved source file on disk unchanged. In the motion gallery the optional Run clip plays the 48 keys at 30 fps for inspection. The District clip uses game time.

`Source/Regia/WaterfrontHem.h` uses knee and ankle vectors in the pelvis frame. The front panel clears the raised thigh. The lower leg lifts the trailing panels. The free hand moves around the purse during the transition from rest. Keep these corrections on the optional fitted player. Leave the original joints, item sockets, held poses and combat poses alone. Refit clearances for a different cut or bag position.

After packaging, run a rendered `AvatarRun` with shoulder view and a fresh test label. The dressed model records its fitted local transforms after foot placement to `Waterfront.csv` alongside the screenshots. This recording is limited to that route. Check the successful walk receipt and replay every sample. Inspect the actual screenshots where the hem crosses a shin, the fingers pass the purse and the camera comes close.

```powershell
$run = 'Checks/BodyRun/Saved/DistrictReview/AvatarRun'
python -B -X utf8 "$tools/street_motion.py" $inputs "$run/fitted.npz" --capture "$run/Waterfront.csv"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$tools/check_layers.py" -- $inputs --motion "$run/fitted.npz"
```

## Keep the approved face

Keep the previous packed scene before changing the clothes. Compare the two files after `check.py` and before export. This example assumes an approved scene named Portrait01 and a dressed revision named Portrait02.

```powershell
$old = "$pwd/Checks/Waterfront/Portrait01/Waterfront.blend"
$new = "$pwd/Checks/Waterfront/Portrait02/Waterfront.blend"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 $new -P Tools/Waterfront/check_identity.py -- $old
```

The check compares the rest cage, facial shape keys, eyes, skin images, UVs and all eight groups of hair curves. It writes `identity.json` beside the new scene on success. For this head the only permitted movement of the cage is behind the beard and below the scalp, at least 66 mm behind and 86 mm below the eye midpoint. The neck adjustment runs only when dressing the body. Re-measure these bounds and name a new baseline when working on a different head.

Inspect the side profile from the ear to the shoulder. A neck that bulges over the rear facing is easy to miss from the front. Compare cloth depth above the belt as well as width. Move the yoke and the sleeve crown together. Check a rear camera at game distance. If hair colour seems to change, compare it under the district lights and under a reversed studio rig before editing its material. A shadowless fill aimed through the head can brighten dark hair.

## Review a fitting before export

A single Blender still is enough to open the comparison. For a quick body pass render `Full Side Back` with `studio.py --views` in a fresh study. Use `tour.py` for close-ups in its `Stills` directory. Matched portrait comparisons come from `Compare`.

```powershell
python -B -X utf8 Tools/Waterfront/gallery.py --fitting --scene Checks/Waterfront/Portrait02
```

Open `Fitting.html` next to the blend. It lists the available views and works offline. Press C to cycle the comparison modes. At 2× or 3× zoom, drag either pane to move both. Run the command again after rendering more views. A named image in `Stills` takes precedence over an earlier quick render beside the blend. Use a new folder for a different fit so an earlier view cannot stand in for a new render.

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
$env:REGIA_BODY_VIEWS = '1'
Remove-Item Env:REGIA_RELIGHT -ErrorAction SilentlyContinue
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
$captures = "Saved/Waterfront/$env:REGIA_VIEW"
if (!(Test-Path "$captures/poses.json") -or @(Get-ChildItem $captures -Filter '*.png').Count -ne 14) {
    throw 'Missing actor captures'
}
& "$tools/Play-Waterfront.cmd"
```

For a separate audition choose any unused actor label and stop after the view checks. Only the generated `Resident_1150` actor is connected to the player in this branch. Preserve an existing actor before importing a replacement into that slot.

Use `Package.ps1` here for the standalone development build. Set `-Engine` to the engine root and `-Destination` to a fresh folder with space for the cook and staged game. For a separate scratch drive, pass `-CookFolder` with an unused directory outside the game folder. Allow about 4.5 GiB for the raw cook and 3 GiB for the game, plus free space for shader caches. The script checks both sets of linked objects, selects this one generated actor for cooking, and records the clean source revision. Keep generated assets and games local. In a clean checkout without the actor, the district keeps its existing player.

For an existing generated actor from the same blend, set `REGIA_RELIGHT=1` for **one importer run only** to update the skin, hair and wool dye. This replaces edits to those four generated materials and changes the streaming setting on the four face maps. Back up any custom work first. Clear the variable again after use.

## Review the same revision

Open **Review.cmd** next to the packed file and expand **Portrait** in the Blender sidebar with N. Pick a fitted camera and raise Reference to compare the features. The five face cameras are fitted individually. Full, Side and Back provide approximate silhouette overlays. Knuckles and Palm open the hand in its rest pose. Select a take to return to animation. The wool, leather and hose sliders change the actual vertex colours. Use Reset garment tones to undo them. The ten face controls preview shape keys. Save a copy for variations. For a persistent change in likeness, move the approved change into the rest shape and rebake the affected assets. The scene test requires neutral face controls and the handoff clears temporary pose values.

The gallery uses the original captures. It can run from disk. Body opens with twelve side-by-side comparisons. Pan and zoom the two images together. C cycles between reference, comparison and model. Likeness retains the face wipe. The open hand and walking frames are independent poses, so compare shape and details rather than pixel alignment. The last tab shows the player in the real district. Create the gallery with the variables above after the editor check and a rendered `TravellerStreet` walk with `-Shoulder`. Set `$street` to that walk's capture directory and `$log` to its Unreal log.

For the full district, run `python -B Tools/Waterfront/route.py` then supply `-RouteFolder Checks/Waterfront/Routes02 -Route TravellerStreet -Shoulder` to `Tools/PackagedTest.ps1`. This leaves the main review routes alone. Each stop moves directly to its camera mark. Use the normal Shoulder and AvatarRun routes to assess locomotion. Omit `--log $log` for Shipping captures, which do not emit the editor's joint count.

The FBX conversion reverses Y. The game rotates the new body 180 degrees, swaps the source limbs, and reorders the eight hem controls. Check the pouch against the same side of the frontal Blender image. The driver check tests bind alignment, the hem sectors, and weighted boot contact on the source poses. Check contact on rendered surfaces separately. The tribunal lawn conceals the feet of both the original and new bodies, so the full-body frame uses the paving at the Mese.

```powershell
$render = @('-b','--factory-startup','--disable-autoexec','--python-exit-code','1',$path,'-P',"$tools/tour.py",'--')
blender @render --folder Compare --size 1376 --samples 120 --raw --photo --views ProfileLeft ThreeQuarterLeft Front ThreeQuarterRight ProfileRight
blender @render --folder Stills --size 1280 --samples 56 --views Boots Stitches Full Dress Side Back Belt Hand Step Sleeve Knuckles Palm Clay Shoulder Reverse Nape Bust SideLight Quay Study Detail Glance
blender @render --folder Motion --size 960 --samples 24 --turn 180 --ffmpeg ffmpeg --shots Orbit Costume Idle Walk
python -B -X utf8 "$tools/gallery.py" $street --log $log --scene (Split-Path $path) --actor "Saved/Waterfront/$env:REGIA_VIEW"
```

Add `Run` after `Walk` in the shots list to include the slow game stride when fitted street poses are present. FFmpeg and ffprobe must be installed together. A stopped sequence resumes when the scene and render settings still match. Existing stills are kept. Pass only missing camera names on a resumed run. Use a fresh output folder for a changed study.

To include a run through the city, add `--run <AvatarRun folder>` to the gallery command. Point it at the folder containing `result.txt` and the full `Moving_*.png` sequence. The encoder preserves the timing of the 30 Hz simulation, including the gaps when the camera recorded a stop. It saves the clip and a hash receipt beside those captures. The District tab gains a Market run video. Use comma and period to step one sample, or choose a slower speed to inspect the hands, hem and footfalls.

In the native gallery, the eyelids follow the 120 Hz take clock. Seeking the same frame restores the same expression. The Waterfront head view softens the back light on the individual hair strands. The regular gallery lights return on a change of subject or a change out of head view.
