# First Hill traveller study

This optional local casting uses the same playable visitor on foot and in the saddle. The indigo tunic, madder cloak, turned linen, belt purse and small chased clasp are a design interpretation, grade E. The new garment preserves the original 247 joints. The waist is 8.7% narrower across and 11.5% shallower at the belt, tapering to the existing silhouette at the upper chest, wrists and hem. Only the player wears it. Porters keep their usual clothing and faces.

## Preparing the local player

Follow [the resident portrait notes](RESIDENT_PORTRAITS.md) for a consented, assembled actor with a working face rig and collar fit. Keep identifying data, the actor, the face textures, animation clips, local settings and captures outside version control. The district bake creates a separate complete costume and the inspection route. It never reads the private character library.

1. Bake First Hill normally. Compile the editor module before importing. In the shell used for the local First Hill import, set `$env:REGIA_TRIAL_COSTUME='1'`. Remove this setting after the import. The standard import omits the extra skeletal mesh.
2. Use a separate local development worktree. Put a private `Saved/TrialPortrait.ini` under the district folder with the following settings under `[District.Portraits]`.
3. Start the First Hill map with the editor's `-game -TrialPortrait` flags and use the third-person camera. An ordinary session or `-SimpleCrowd` shows the stock traveller. The local mount is confined to the editor's game process. For an independently prepared private cook, include the approved packages in the cook and provide the same three traveller keys in the private game settings.

| Setting | Value |
| --- | --- |
| `Library` | Absolute path to an existing private Content directory containing MetaHumans and Bakehouse. An installed subtree in the development project takes precedence. Omit this key for an already installed set. |
| `TravellerClass` | Long package path of the assembled actor blueprint under `/Game/`, without an object or class suffix. |
| `TravellerFinishes` | Long directory path containing the six fitted face material instances for LOD 0 through 7. |
| `TravellerMotion` | Long package path of the local facial clip. The quiet interval from 4.84 to 7.17 seconds contains a small eye movement and blink. |

The existing face mesh retains its original head shape, rig, eyes, skin textures and grooms. The fitted instances follow the head socket and taper the bottom of the neck into the moving shoulder frame. A modest post-bake colour adjustment applies only to the player's material instances, with matching wrist tints. The upper tunic is tucked under a separate linen facing. The generated head, hair and eyes keep rendering until the whole replacement can draw. Close torch and bread views use the neck visibility of the visitor's pose. The resident portrait requests and clothing have independent settings.

The fitted visitor's diffuse fill follows the camera around the shoulders. The held torch uses a finite radial falloff to keep the cheek readable at close range. Its brightness curve meets the standard torch at 2 m and 4 m, with less spill beyond 4 m. Review ByLamp and walk the dark road with the torch before accepting a new fit.

The first editor game run may have to compress several large textures. The optional launch setting `-ini:Engine:[SystemSettings]:Editor.AsyncAssetCompilationMaxMemoryUsage=4,[SystemSettings]:Editor.AsyncTextureCompilationMaxConcurrency=1` limits the number of concurrent texture tasks and gives the asynchronous asset builder a 4 GiB working budget. This applies to asset compilation only. It preserves texture resolution and the close hair and face detail.

## Checking the result

From the district folder use `python -B -X utf8 Tools/traveller_trial_check.py --base-only` to test the fit against the complete city. After the campaign bake, omit `--base-only` to compare the actual First Hill files. The check covers the original motion bind, hand and head separation, unchanged boot and wrist positions, the waist measurement, and winding of the extra surfaces at all four levels.

Use a fresh temporary profile for the rendered inspection. Supply the baked `Saved/DistrictReview/TravellerStudy.json` in the inspection profile. Run the First Hill map with `-game -TrialPortrait -Shoulder -RegiaTest=TravellerStudy -RenderOffscreen` and the usual deterministic inspection flags. This route uses fixed review lighting. Keep the first captures separate, then repeat with `-SimpleCrowd` for the standard character. To test asynchronous loading during a street walk, add `-StreamPortraits` to a shoulder route with the private casting enabled.

Repeat with `-RegiaTest=TravellerStreet` and the corresponding route file. The longer lens frames the player in the Tribunal, along the Mese and by the exchange. Court, Stoa and OpenStreet compare the face under direct morning light. Conversation is at 1.38 m and Standing at 3.89 m. Check the return to shade at Milion. The portrait lenses and focal distances belong only to the review routes.

Pass `--log` and the engine log path to the check. Use `--photos` for a different capture folder, `--street` for TravellerStreet and `--stock` for the standard run. The checker expects seven distinct frames and ground contact at each stop. In a fitted run it also checks the closest level, groom components, six face finishes and a facial motion track.

Review the images at full resolution. Inspect the hairline, irises, lashes and stubble in Front and Quarter. Use Profile and Yoke for the jaw, neck seam and garment junction. Check Coat and Mantle for the silhouette, hands and boot contact. Compare ByLamp with daylight. Verify a walk, a mounting transition and a switch between eye and shoulder views in game. A successful geometry test alone cannot establish likeness, animation quality or the absence of visible seams.
