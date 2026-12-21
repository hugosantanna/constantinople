# Porphyra · chamber of the Purple

Follow the wind rose towards Boukoleon's east terrace. The side door opens onto a working linen room and a stair of two flights. A narrow strip of purple stone beside the handrail leads upstairs. The sea first comes into view through the bedroom door.

## What survives in writing

**A · Anna Komnene's account.** [Alexiad III.1](https://sourcebooks.fordham.edu/basis/AnnaComnena-Alexiad03.asp) identifies Boukoleon by the harbour's sculpted bull and lion. In [VI.8](https://sourcebooks.fordham.edu/basis/AnnaComnena-Alexiad06.asp) Anna recalls her birth in the room reserved for imperial mothers. [VII.2](https://sourcebooks.fordham.edu/basis/AnnaComnena-Alexiad07.asp) describes a square building, a pyramidal roof and a view over sea and harbour. White flecks break up the purple stone of the pavement and wall panels. Anna says earlier emperors brought the stone from Rome.

**B · Stone.** Imperial porphyry is a close material match. [Oxford's Corsi specimen 784](https://www.oum.ox.ac.uk/corsi/stones/view/784) shows purple Egyptian igneous stone with white feldspar crystals. Anna's transport story leaves the origin of individual slabs open. The model uses the palace's speckled porphyry on walls and floor.

**C · Comparisons.** The geometric inlay takes its cue from Middle Byzantine pavements, including the Pantokrator in Constantinople, discussed by [Dimitrios Liakos, p. 120](https://greeceatvenice.culture.gr/wp-content/uploads/2011/03/Nicos_Alexiou_The_End.pdf#page=120). A [sixth-century lamp holder at Dumbarton Oaks](https://museum.doaks.org/objects-1/info/36419) suggests the openwork bronze ring and three suspension points. Both designs here are original.

**D · Reconstruction.** The exact site remains uncertain. [Janin, p. 121](https://djvu.online/file/ZwsaGp4VNPolV) even suggests the Sophian harbour. [Westbrook's discussion of Boukoleon](https://www.scribd.com/document/449385478/Westbrook-Nigel-Bruce-2013) reports Mango's association with this waterfront and competing readings of the Pharos terrace. This location east of the imperial stair is a design choice. The 10.84 m cube, service storey, lead roof, three sea arches, twelve-petal pavement, canopy, empty cradle and furnishings are interpretations for the 1150 scene.

## Integration

[`east_porphyra.build(world)`](../District/Tools/east_porphyra.py) adds geometry and six lamps. The court centre is (32.30, 694.10, −18.20) m. The chamber floor is at −11.91 m. `walks()` joins `ReadingRoom[0]` to the sea windows over 60.07 m. `CAMERAS` includes twelve standing views. `RESIDENTS` suggests a guard outside and a linen keeper below. Placement of people belongs to the palace population pass.

CPU checks against the campaign scene covered 12,769 support points, 12,121 floor and headroom samples and 364,800 horizontal rays. The checks found no prior geometry crossing the new envelope above the terrace. The sea is visible from the bed, doorway and sill. Engine testing remains separate.
