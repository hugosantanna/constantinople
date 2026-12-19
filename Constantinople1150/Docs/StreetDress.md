# Street dress and expression

Development study for the Mese, the craftsmen's lane and the market. Start at merchant distance, move within a metre of the faces, then follow them across the paving. A visitor should recognize a different silhouette, a different trade and a different reaction before reading a label.

## Evidence and interpretation

* **B** for a range of long and short working tunics. Anna Muthesius, [Textiles and Dress in Byzantium, p. 165](https://www.austriaca.at/0xc1aa5576_0x00178c52.pdf#page=7), discusses the artisan and agricultural workers in Marcianus gr. Z 479. **C** for separating the fitted lower sleeve from a broader outer sleeve on selected residents. The [district clothing references](HISTORICAL_SOURCES.md) give the wider background on tunics, leg coverings, mantles, veils and belts.
* **C** for the use of silk roundels and interlocking ornament as design references on finer clothes. Compare the eleventh-century paired griffins in the [Middle Byzantine secular art survey](https://smarthistory.org/middle-byzantine-secular-art/) and the twelfth-century Byzantine [Basilisk silk in Cleveland, 1974.99](https://www.clevelandart.org/art/1974.99). **D** for the invented eight-petal rosette and the narrower wool and leather borders. The museum objects do not establish the scale, price or precise placement of a particular merchant's trim.
* **D** for all named residents, their colouring, coiffures, rest expressions, garment cuts, proportions, widths of bands, hardware, brooches, tied sashes, wallets, boots and gestures. These choices are artistic and the dimensions are design controls in metres. The broad range of postures and appearances serves an exploratory city around 1150.
* Reference images were consulted for context only. The trim, twill, leather grain, hair maps and pattern masks are generated in [costume.py](../District/Tools/costume.py). The clothed figures continue to use the [credited CC0 anatomy and cropped complexion inputs](../CREDITS.md). There are no new external art inputs, changes to the protected precinct, local fitted actors, messages or real-person scans.

## Data and production

[tailor.py](../District/Tools/tailor.py) fits the sleeves and tunic, with knee clearance, belts and attendant trim driven by the same skin weights. The named slots `Iris`, `Lock` and `PortraitHead_*` remain available for local head substitution. Ordinary adult skin uses a separate `_Street_Near` name so the existing Unreal importer preserves the expression UVs. The bakery retains its dedicated face shader parameters and animation. The child's scalp and eyes retain their own scale. No extra street bones or sections are required.

Kirtle, SkinHide, Threadband and Tresses are shared across the district. Their channel order follows the existing importer, with colour in sRGB, tangent normals in DirectX convention, and ambient occlusion, roughness and metalness in RGB mask channels. [ensemble.street_recipe](../District/Tools/ensemble.py) invalidates stale mesh and motion caches for the street, lane, bakery and square. `SourceFiles.json` covers external binary inputs. Its existing source hashes remain applicable to the generated charts.

[motion.py](../District/Tools/motion.py) limits the new rest poses and conversational movements to the twenty standard models and the lane's adult residents. The population order, clip format, routes and walking speed stay unchanged. The four worker action tracks, seated figures and running children keep their own animation controls.

## Review

Run from `Constantinople1150/District` in the project Python environment.

```powershell
python -X utf8 ../verify.py
python -X utf8 Tools/costumecheck.py --levels
python -X utf8 Tools/character_review.py Street --freeze
& $Blender --background --factory-startup --disable-autoexec --threads 1 --python-exit-code 2 --python Tools/character_review.py -- Street --views body eyes belt --width 1184 --samples 4
```

The renderer reads the packed positions, normals, eight quantized influences, face coordinates, colours and UVs. It writes a reproducible review to `Checks/StreetDress/Street/`. `--freeze` retains the comparison charts with the posed geometry. Use a distinct label for each variation. Useful choices include `--clip Talk --phase .274`, `--clip Walk --phase .13 --lod 1` or `--cast Baker Seller Gardener Guest`. Give Blender `--angle 145` to see the back.

Inspect wrist and cuff joins, shoulder coverage, cloth edges above the knees, brows and gaze, the area behind the jaw and the ends of the moustache. Check the wearer from the side as well as straight ahead. The automated radial test samples hose above the highest point of the hem. It cannot establish dynamic clearance of every sleeve, hand, cape or ankle.

The staged light and Blender approximations of the skin and cloth shaders are aids to art review. Use the combined development bake and game for verification of Unreal lighting, motion, performance and native interactions. Run `gripcheck.py`, `woolcheck.py`, the square checks and the packaged ResidentDetail, MarketShoulder, BreadTrade and WellGreetings routes. Preserve the active and fallback launchers throughout these checks.
