# Construction and sources

The walking district uses original procedural architecture, animation, clothing, utensils, street layouts, sound design and scene assembly. The [historical notes](Docs/HISTORICAL_SOURCES.md) distinguish measured evidence, later sources, comparisons and proposals. The exact homes, occupations, people and choreography illustrate possibilities. The [earlier study](../AD_562.md) has its own source record.

## Architecture and surfaces

- [South aisle](SouthAisleBay/Source/), [aisle end vaults](AisleVaults/Source/), [nave arcade](NaveArcade/Source/), [suspended lights](Furnishings/Lighting/Source/) and the [stone library](Library/) contain editable construction scripts. The district uses the pinned [exports](District/Art/Shared/) so these studies can develop independently. The central aisle export is from an earlier pass of the bay. The four end compartments share one original vault by reflection and rotation. The transverse returns and decorative scheme use analogy. [Additional stones](Library/marbles2.py) generate the cool grey marble, purple-veined marble and porphyry surfaces.
- [Poly Haven](https://polyhaven.com/license) provided CC0 texture scans and vegetation models. Read the source.json files under [PublicDomain](District/Art/PublicDomain/) for the individual artist, asset, scale and license records. The four mosaic references in Apse, Imperial, RoyalLunette and Vestibule have their own photographer and rights records.
- [Chalkites](District/Art/Original/Prompts.md) is a new interpretation made with the built-in image generation tool. The painted subject is a hypothesis for the Chalke gate.
- The church uses [new colour plates](District/Art/Original/Prompts/) created with OpenAI image generation. The [six-winged figures](District/Art/Original/Prompts.md) have a separate record. [Mosaic studies and earlier credits](District/Art/Inlays/README.md) give the public records, credits and terms of reuse. See the [gallery](Docs/Galleries.md), [bishop portraits](Docs/Tympana.md) and [sanctuary](Docs/HISTORICAL_SOURCES.md#the-apse-arch-and-dome-in-the-district-reconstruction) for evidence and interpretations.
- The [Cleveland Museum of Art](District/Art/Reference/Cleveland/manifest.txt) supplied open-access book artwork and [silk references](District/Art/Reference/Silk/manifest.txt). Vessel studies use the [Metropolitan Museum of Art open-access collection](District/Art/Reference/Vessels/manifest.txt). The individual records identify the objects and images.

## Residents, audio and type

- [MakeHuman / MPFB](District/Art/PublicDomain/Body/source.json) core geometry, rig, weights and targets, and [skin texture sources](District/Art/PublicDomain/Body/Portraits.json) are CC0 assets. The accompanying [license text](District/Art/PublicDomain/Body/LICENSE.md) distinguishes the data from the upstream software. The walkers use new garments and poses.
- The [Freesound list](District/Art/Reference/Sound/manifest.txt) identifies CC0 recordings, authors and original pages. The audio tools mix and filter these and generate additional sounds for the district. Bakery sounds are synthesized.
- The guide uses Source Sans 3 and Cormorant Garamond. Each family includes its [SIL Open Font License and original hashes](District/Art/Reference/Fonts/).

## Terrain and browser study

The city study combines modern [SRTM terrain tiles](https://registry.opendata.aws/terrain-tiles/), [Wikidata coordinates](City/Research/sites-wikidata.json) and conjectural changes to the land and coastline. They are guides to scale and position. The browser viewer includes [Three.js and its license](City/THREE-LICENSE.txt).

The Unreal Engine installation is separate. Engine binaries, engine content, local logs and private survey images are excluded. Source-specific credits and licenses apply to their respective material.

## Windows 88

The lower exedra arcade adapts the project’s original nave arcade to a curved plan. The new passage, narthex vaults and additional stones are original work contributed to the project. Their editable generators are in AisleVaults, NarthexVaults, SouthAisleBay, Library and District/Tools. The six-winged figure is an AI-generated interpretation. The horse is original geometry. The rider and hands use the CC0 adult base from the public-domain body set credited above.

W. R. Lethaby and Harold Swainson, [The Church of Sancta Sophia, Constantinople](https://www.gutenberg.org/files/66302/66302-h/66302-h.htm), 1894, supplies the architectural reference and the comparative forms in [Fig. 14](https://www.gutenberg.org/files/66302/66302-h/66302-h.htm#f14). The case, feast-day display and materials are interpretive.
