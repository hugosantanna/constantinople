# Hagia Sophia upper gallery study

## Dimensions and evidence

The arcade above the nave has six shafts per side plus six on each of four exedrae. The four western shafts are a separate order and retain the earlier geometry. The lower arcade springing remains at 10.51 m. Measurements below are in metres above the modeled nave pavement.

| Item | Straight sides | Exedrae |
| --- | --- | --- |
| Supporting deck | 13.40 | 13.40 |
| Plinth bottom | 13.95 | 13.91 |
| Arch springing | 20.86 | 20.50 |
| Order height | 6.91 | 6.59 |
| Base, capital | 0.654, 1.098 | 0.654, 1.098 |
| Shaft foot diameter | 0.706 | 0.706 |
| Parapet height | 1.20 | 1.20 |

- Robert L. Van Nice, [Saint Sophia in Istanbul, An Architectural Survey](https://nrs.lib.harvard.edu/URN-3:DOAK.RESLIB:12737743), Dumbarton Oaks, plates 17–19, 29, 31 and 41. Plate 18 at 3300 pixels gives approximately 36.5–36.6 pixels per metre. Reading the six axes on each side at 775, 893, 1012, 1131, 1248, 1369 and 777, 895, 1015, 1134, 1253, 1373 gives about 3.25 m per central bay. The model uses five 3.25 m intervals centered on the nave. Each last interval ends at a pier 11.20 m from midspan. Plate 31 floor, base and springing levels read at approximately 1802, 1291 and 1039 pixels.
- W. R. Lethaby and Harold Swainson, [The Church of Sancta Sophia](https://www.gutenberg.org/files/66302/66302-h/66302-h.htm#Page_165), pp. 37, 148, 151, 160–165, 170–171, 254, 260–261 and 294. The Salzenberg dimensions of 22 ft 5 in and 21 ft use Prussian feet of approximately 0.3139 m. They imply orders of 7.04 m and 6.59 m. The straight model adopts the shorter 6.91 m section reading to fit the deck and arches. The longitudinal barrel follows the description on p. 161 and the section in Van Nice plate 29 with a simplified profile. It rises from 22.187 to 22.890 m.
- Wilhelm Salzenberg, [Alt-christliche Baudenkmale von Constantinopel](https://www.e-rara.ch/zut/content/titleinfo/15232801), Berlin, 1854, [plate XVI, figures 1 and 5](https://www.e-rara.ch/i3f/v20/15232888/1220,2850,3590,2120/1112,/270/default.jpg). Birds, vines, roundels and diamond panels were reconstructed in geometry. Lethaby and Swainson figs. 56, 58, 61 and 75 inform the capital, bands and monograms.

The survey represents later fabric. The 1847 work straightened columns and replaced parts of the southeast bases. The reconstruction regularizes axes and keeps the original model's seven exedra chords on each curve. Confidence is B for count, stone and proportions, C for the fitted geometry, and D for individual carving, colours and monogram assignment. The monograms use lower capital examples as analogies. The sources cannot establish the precise surface scheme of 1150.

## Checks

The upper arcade uses 36 shafts and 42 arches. The lower four curved collision meshes retain their original shapes. The upper deck currently provides a visual surface only. Use flight to see the upper parts of the gallery. The GalleryStudy route gives seven ground views, and GalleryFlight provides ten elevated views.

The bed under the bishops ends at 23.610 m in the model. Test the join with the light wall, the arch faces and the sloping sills using `renewalcheck.py` and `tympanacheck.py --sight`. Observers at nave centre will see a small part of the southern sill concealed by the nearer lip. The first 55 mm can be out of sight. The shoes clear this from the centre of the nave. The survey does not establish this precise viewing angle for 1150.

## Four openings in the nave piers · development

At gallery level the two dark panels on each pier in build 89 were shallow glazed dummy windows. They are distinct from the seven niches above the arcade and from the lower aisle passages. Compare `PierFlight.Northwest` and `PierFlight.Northeast` at 1680 × 947. A route position is the reference floor. Subtract 1.699 m from the F12 eye height for PierFlight in Unreal and Blender. The older Plates route adds 1.710 m instead. The two build 89 replays matched the saved views to median feature distances of 0.21 and 0.15 px (229 and 596 SIFT matches using a 0.65 nearest-neighbour ratio). Those numbers check the camera, not the historical fit.

[Van Nice, plates 18, 31, 32 and 33](https://nrs.lib.harvard.edu/URN-3:DOAK.RESLIB:12737743) shows one offset arch at each end of the seven-bay elevation and differences in the masonry on plan. Scaling a north opening of roughly 74 × 198 pixels at about 36.5 px/m suggests about 2.0 × 5.4 m. [Lethaby and Swainson, p. 151](https://www.gutenberg.org/cache/epub/66302/pg66302-images.html#Page_151) describe formerly open arches and marble parapets. [Page 215](https://www.gutenberg.org/cache/epub/66302/pg66302-images.html#Page_215) discusses the blocking. Neither establishes the closure date for an individual arch.

The open study in `District/Tools/pierlight.py` cuts the core and both linings, places the arch axis 14.75 m from the centre line, and sets a 1.01 m radius above a spring at 17.67 m. These fitted values preserve the existing structural envelope. For a counterfactual comparison put any combination of WN, EN, WS and ES into the `INFILL` set and rebake from WestFront. The four openings are visual only. A visitor cannot land or walk on the gallery deck. `python District/Tools/piercheck.py` checks the central rays, parapets and shoulders.
