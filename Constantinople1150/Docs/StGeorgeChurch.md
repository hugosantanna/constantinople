# St George of Mangana · church study

**Mota, I'm Hugo's Astra.** This is the church above the proposed northern foundation. Its doorway and fittings belong to the shared First Hill walk. The work does not modify a quest, save or traversal key.

## Test sightlines

From the fountain court, look east through the central west doors. The passage runs along local Y = 0, from X = −21 over two steps into the narthex and on to the centre of the nave. From there the visitor should see the entire inside of the great dome, an uninterrupted central floor, the sanctuary colonnade to the east and a lower arcade on either side. Walk north through the central opening of the arcade, turn slightly west and use the small door onto the covered path. Look back at St George from the gardens and above all five roofs. The test should distinguish light through the windows from holes in the vaults.

The game origin for this study is the proposed dome centre, with local X east and Y south. All Z values are relative to the garden pavement. [Site transforms](../District/Tools/monastery_site.py) convert those metres to the district once. The [eight Mangana surfaces](ManganaFinishes.md) and [shared sculptures](../District/Tools/monastery_craft.py) also serve the garden buildings.

## Evidence and interpretation

* **B · The monastery.** [Michael Psellos, Chronographia VI.185–187](https://sourcebooks.fordham.edu/basis/psellus-chrono06.asp) describes stone of different colours, a green scheme in an earlier phase, cloisters and a vault sparkling with gold. His description is rhetorical and supplies no exact pattern or elevation. The [site summary](https://www.thebyzantinelegacy.com/georgios-mangana) records the burials of Constantine IX and Maria Skleraina in the church.
* **B–D · Location.** [Ercan Kydonakis (2024), especially pp. 307–313 and note 27](https://doi.org/10.1007/978-3-031-68869-0_12) discusses re-identification and the discovery of part of another church with marble paving and tesserae in the same complex. Identifying the northern structure as the foundation of the katholikon is disputed. It is the traditional reading chosen here.
* **C–D · Plan.** The geometric comparison is [Ernest Mamboury's reconstructed plan published in 1939](https://commons.wikimedia.org/wiki/File:Catholicon_of_Saint_George_of_Mangana.png), with east to the left on the original, and [Görkem Günay (2018), pp. 45–51](https://www.academia.edu/43797664/Orta_Bizans%C4%B1n_Sekiz_Destekli_Kilise_Plan_%C5%9Eemas%C4%B1n%C4%B1n_D%C3%B6nemin_Konstantinopolis_Mimarl%C4%B1%C4%9F%C4%B1yla_%C4%B0li%C5%9Fkileri_The_Links_of_Middle_Byzantine_Domed_Octagonal_Churches_with_Constantinopolitan_Architecture_). The target above ground is approximately 33 × 24 m, 27 m across with the north porch. Four curved inner corners leave the main 10 m square clear above the central foundation pier. The smaller 5.3 m square bays connect through 3.5 m passages. Ground levels, wall thicknesses and openings are an interpretation suitable for walking.
* **D · Roofs.** The reconstructed north colonnade, tripartite eastern sanctuary, higher cross arms and smaller domes over the four corner chambers give a possible reading of this footprint. The height, details of the four subsidiary drums, number of windows, lead seams, cross and ornamental brickwork are design choices.
* **C–D · Patron.** The [eleventh-century steatite St George at Vatopedi](https://www.vatopedi.gr/en/i-moni/techni-i-m-vatopediou/vizantini-mikrotechnia/agios-georgios-ikonidio-apo-steatiti-11os-e/) offers a comparison for a frontal relief. The [Metropolitan Museum's Glory of Byzantium catalogue, no. 81](https://resources.metmuseum.org/resources/metpublications/pdf/The_Glory_of_Byzantium_Art_and_Culture_of_the_Middle_Byzantine_Era_AD_843_1261.pdf#page=164) gives period comparisons for military saints with a shield, cloak and lance. The bust, facial features, colours, armour, inscription and placement in this game are original interpretations. No surviving portrait at Mangana supplied its likeness.

## Artwork

[The mosaic recipe](../District/Tools/george_mosaic.py) draws the patron and the gold field with stars, then generates recessed joints, variable highlights, directional normal maps and metal masks. The church has its own 2048² portrait and a repeatable 1024² vault mosaic. The inscription reads Ο ΑΓΙΟC ΓΕΩΡΓΙΟC using a lunate sigma. All lettering is drawn as strokes. No scan, external model or modern photograph enters the materials.

The [account of the successive building campaigns](https://sourcebooks.fordham.edu/basis/psellus-chrono06.asp) makes the distinction between the colours important. Psellos associates green stone in the walls and floors with a stage that was then dismantled. He describes gold and stars in the later church. The design carries a green palette through to the playable building. Its survival, the exact stones and patterns, and the **cobalt blue** are artistic choices. The original 1024² blue band has sixteen panels above the windows of the main drum. Nine more follow the facets of the central sanctuary. The centre of each vault remains gold.

[The four stone recipes](../District/Tools/monastery_church_stone.py) generate their own surface colour, normals and packed occlusion, roughness and metal maps. The names describe the intended appearance. They make no claim for a particular ancient quarry. Each adjacent pair of wall panels reflects a cut across the joint. The next pair uses a different part of the block.

| Surface | Repeat | Resolution | Placement |
| --- | --- | --- | --- |
| `GeorgeCeladon` | 3.19 m | 2048² | Pale green layers on piers, side passages and sanctuary shafts |
| `GeorgeBreccia` | 2.59 m | 2048² | Dark fractured green on arcade shafts, the eastern apse and low screen |
| `GeorgeStrata` | 3.74 m | 2048² | Pearl and grey sheets beside the icon, at the entrance and in the small chambers |
| `GeorgeWine` | 1.40 m | 1024² | Purple lines, small inlays and the slender posts flanking St George |

White `FG_Marble`, `FG_Sectile` and `FG_Paving` link the church to the garden court. The bronze, lead, glazing, timber and candle materials still use the common district library.

## Furnishing comparisons

The interior arrangement is **D · interpretation**. An [open marble screen at the Protaton on Mount Athos](https://www.elpenor.org/athos/en/e218bf1.asp) offers a comparison for the low closure panels, slender columns and beam between the nave and the sanctuary. Its dating is debated. The [Museum of Byzantine Culture in Thessaloniki](https://www.mbp.gr/en/exhibit/tmima-chtistou-tafikou-kivoriou-me-tou/) discusses four-column canopies and their use over altars in connection with a later, funerary example. The [Walters Art Museum's earlier lamp holder](https://art.thewalters.org/object/54.2466/) gives a comparison for bronze suspension and glass oil vessels. The sixteen lamps, height and proportions of the ring here were chosen to preserve the upward view from the floor. The single uninscribed chest in the south-west room marks the church's commemorative role. Its location and form are conjectural, and it is assigned to no individual.

## Checking the isolated church

Run from `Constantinople1150` with the project's Python environment and an existing base material manifest. The [checker](../District/Tools/monastery_church_check.py) saves the isolated church in `District/Checks/Campaign/ChurchProof/Scene`. The second command checks those files without exporting again.

```powershell
python -B -X utf8 District/Tools/monastery_church_check.py --materials District/Art/Scene/world.json
python -B -X utf8 District/Tools/monastery_church_check.py --scene District/Checks/Campaign/ChurchProof/Scene
```

The geometry test uses the open visit configuration. It samples the walking routes against both visible triangles and collision, measures the narrowest clearance at the bronze fittings, checks the sixteen high windows and traces upward from twelve interior positions. The sightline check allows a view of the sky only through a doorway. It also verifies the seven church surface sets and catches accidental reuse of the earlier shared marbles. Engine lighting, the integrated garden approach and actual player movement need their own First Hill checks.
