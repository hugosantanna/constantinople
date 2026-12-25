# Construction and sources

The walking district uses original procedural architecture, animation, clothing, utensils, street layouts, sound design and scene assembly. The [historical notes](Docs/HISTORICAL_SOURCES.md) distinguish measured evidence, later sources, comparisons and proposals. The exact homes, occupations, people and choreography illustrate possibilities.

## Architecture and surfaces

- The [First Hill metalwork](Docs/FirstHillRelief.md) includes eight engraved channels redrawn from W. R. Lethaby and Harold Swainson, [The Church of Sancta Sophia, Constantinople (1894), fig. 69](https://www.gutenberg.org/files/66302/66302-h/images/p271.png), public domain. The bronze castings, silver fill, wear and surface maps are built by the project.

- [South aisle](SouthAisleBay/Source/), [aisle end vaults](AisleVaults/Source/), [nave arcade](NaveArcade/Source/), [suspended lights](Furnishings/Lighting/Source/) and the [stone library](Library/) contain editable construction scripts. The district uses the pinned [exports](District/Art/Shared/) so these studies can develop independently. The central aisle export is from an earlier pass of the bay. The four end compartments share one original vault by reflection and rotation. The transverse returns and decorative scheme use analogy. [Additional stones](Library/marbles2.py) generate the cool grey marble, purple-veined marble and porphyry surfaces.
- [Poly Haven](https://polyhaven.com/license) provided CC0 texture scans and vegetation models. Read the source.json files under [PublicDomain](District/Art/PublicDomain/) for the individual artist, asset, scale and license records. The four mosaic references in Apse, Imperial, RoyalLunette and Vestibule have their own photographer and rights records.
- The [bakery on the Mese](Docs/HISTORICAL_SOURCES.md#inside-the-bakery) was rebuilt in December 2026 with original procedural geometry and textures. The [scripts whose names begin with mese_](District/Tools/) build them. Where a texture starts from a scan, such as the pine bark on the firewood or the rough wood of the table tops, the scan is one of the Poly Haven files above. No photograph, museum image or scanned model was added. The new inputs are four recordings listed under [audio](#residents-audio-and-type): a fire, a distant market, a horse on cobblestone and cooling bread.
- The [Chalkites](District/Art/Original/Chalkites.png?raw=true) above the Chalke gate is an interpretation of a possible subject and setting.
- We used OpenAI image generation for the gate image and the church paintings. [Mosaic studies and earlier credits](District/Art/Inlays/README.md) give the public records, credits and terms of reuse. Research notes cover [gallery measurements](Docs/Galleries.md), [the evidence for the bishops](Docs/Tympana.md) and [the sanctuary and dome](Docs/HISTORICAL_SOURCES.md#the-apse-arch-and-dome-in-the-district-reconstruction).

### Finished mosaic artwork

| Location | Open the painting |
| --- | --- |
| Southwest vestibule and Imperial Door | [Justinian and Constantine](District/Art/Original/Vestibule.png?raw=true) · [Imperial portraits](District/Art/Original/Emperors.png?raw=true) · [Portrait source notes](District/Art/Original/Prompts/Emperors.md) · [Emperor before Christ](District/Art/Original/RoyalLunette.png?raw=true) |
| Apse and arch | [Virgin and Child](District/Art/Original/Theotokos.png?raw=true) · [Gabriel](District/Art/Original/Gabriel.png?raw=true) · [Michael](District/Art/Original/ArchangelMichael.png?raw=true) |
| Dome and pendentives | [Christ Pantokrator](District/Art/Original/Pantokrator.png?raw=true) · [Six-winged figure](District/Art/Original/Hexapterygon.png?raw=true) |
| Window walls | [North wall](District/Art/Original/NorthWitnesses.png?raw=true) · [Patriarchs](District/Art/Original/Patriarchs.png?raw=true) · [Alexandrian bishops](District/Art/Original/Alexandrians.png?raw=true) · [South wall](District/Art/Original/SouthWitnesses.png?raw=true) · [Southern bishops](District/Art/Original/SouthernBishops.png?raw=true) |
| Ornament | [Silver vine on blue glass](District/Art/Original/SilverVine.png?raw=true) |

### Materials and objects

- The [Cleveland Museum of Art](District/Art/Reference/Cleveland/manifest.txt) supplied open-access book artwork and [silk references](District/Art/Reference/Silk/manifest.txt). Vessel studies use the [Metropolitan Museum of Art open-access collection](District/Art/Reference/Vessels/manifest.txt). The individual records identify the objects and images.

## Residents, audio and type

- The Bell Vault's [movement studies](MotionLab/README.md) use [CMU Graphics Lab Motion Capture Database](https://mocap.cs.cmu.edu/) data. NSF EIA-0196217 funded the database. We used the [BVH conversion mirrored by una-dinosauria](https://github.com/una-dinosauria/cmu-mocap/tree/09a07f54f3bbb58797325f009282d0b2048a2871) for reference poses in offline training. Regia ships six sets of fitted controls alongside the original character rig, weapons and choreography. The source trials are separate.

- The [Mangana grove and public square](Docs/ManganaGrove.md) use original meshes, costumes, motions and procedural materials. [Grove effects](District/Tools/grove_sound.py) synthesize the door latch, footsteps, practice swords, breeze and vault ambience.
- The two fictional speakers have [original English and Brazilian Portuguese dialogue](District/Tools/agora_voice.py). The 52 development clips were synthesized locally with [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) and [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx), using bm_george, bm_fable, pm_santa and pm_alex. The recipe verifies the model and voice file digests. The build carries the mixed speech and animation timings. Voice models, inference software and comparison imagery stay outside the package.
- [MakeHuman / MPFB](District/Art/PublicDomain/Body/source.json) core geometry, rig, weights and targets, and [skin texture sources](District/Art/PublicDomain/Body/Portraits.json) are CC0 assets. The accompanying [license text](District/Art/PublicDomain/Body/LICENSE.md) distinguishes the data from the upstream software. The walkers use new garments and poses.
- The [list of recordings](District/Art/Reference/Sound/manifest.txt) identifies CC0 recordings, authors and original pages. The audio tools mix and filter these and generate additional sounds for the district. The fire of the bread oven is a loop of one of these recordings, [FIRE - 2](https://freesound.org/people/SamuelGremaud/sounds/459392/) by SamuelGremaud. The street heard inside the bakery is made from [Souk ambience far away with slight wind and donkey](https://freesound.org/people/felix.blume/sounds/779853/) by felix.blume, [Horse on Cobblestone](https://archive.org/details/Red_Library_Animals_Horses_3) from the Red Library of film sounds (CC0) and the recorded steps on paving. The crackle of the cooling loaves is a loop of [Bread Crackling Cooling Fresh from Oven](https://freesound.org/people/Erbsland-Music/sounds/623368/) by Erbsland-Music. The kneading is made from [Kneading Bread](https://freesound.org/people/PrincessGrace/sounds/323769/) by PrincessGrace. The other sounds of the bakers at work are synthesized.
- The guide uses Source Sans 3 and Cormorant Garamond. Each family includes its [SIL Open Font License and original hashes](District/Art/Reference/Fonts/).

## Terrain and browser study

The city study combines modern [SRTM terrain tiles](https://registry.opendata.aws/terrain-tiles/), [Wikidata coordinates](City/Research/sites-wikidata.json) and conjectural changes to the land and coastline. They are guides to scale and position. The browser viewer includes [Three.js and its license](City/THREE-LICENSE.txt).

The Unreal Engine installation is separate. Engine binaries, engine content, local logs and private survey images are excluded. Source-specific credits and licenses apply to their respective material.

## Windows 88

The lower exedra arcade adapts the project’s original nave arcade to a curved plan. The new passage, narthex vaults and additional stones are original work contributed to the project. Their editable generators are in AisleVaults, NarthexVaults, SouthAisleBay, Library and District/Tools. The six-winged figure is an AI-generated interpretation. The horse is original geometry. The rider and hands use the CC0 adult base from the public-domain body set credited above.

W. R. Lethaby and Harold Swainson, [The Church of Sancta Sophia, Constantinople](https://www.gutenberg.org/files/66302/66302-h/66302-h.htm), 1894, supplies the architectural reference and the comparative forms in [Fig. 14](https://www.gutenberg.org/files/66302/66302-h/66302-h.htm#f14). The case, feast-day display and materials are interpretive.

## Photographs in the project README

We use the following 1,280-pixel versions from Wikimedia Commons for comparison. Both files are reproduced as supplied by Commons, without further edits. The [Creative Commons Attribution-ShareAlike 4.0 International license](https://creativecommons.org/licenses/by-sa/4.0/) applies to each photograph. The images alongside them are renders of the project’s own reconstruction.

- [*2. Southwestern entrance mosaic, Hagia Sophia, 10th century CE. Istanbul, Turkey.jpg*](https://commons.wikimedia.org/wiki/File:2._Southwestern_entrance_mosaic,_Hagia_Sophia,_10th_century_CE._Istanbul,_Turkey.jpg) by [Osama Shukir Muhammed Amin FRCP(Glasg)](https://commons.wikimedia.org/wiki/User:Neuroforever), 26 April 2018. [Photograph in this repository](Preview/Offering2018.jpg).
- [*Hagia Sophia 2013-03-17y.jpg*](https://commons.wikimedia.org/wiki/File:Hagia_Sophia_2013-03-17y.jpg) by [Rabe!](https://commons.wikimedia.org/wiki/User:Rabe!), 17 March 2013. [Photograph in this repository](Preview/NorthWall2013.jpg).
