# Below the Hippodrome

Follow the lower workshops uphill from Marmara. At the bend by the middle vineyard the fruit carrier turns off the lane. Their trail passes the sorting board and leads between two rows of grapes to a shaded timber bower. Beyond the vines, an open strip of ground follows the Hippodrome towards the Sphendone.

All positions are First Hill district metres. The work belongs to the campaign surface. It leaves the surveyed outline, street levels, Daphne, lower vaults and full city unchanged.

| Place | Centre X, Y | What to inspect |
| --- | --- | --- |
| Middle vineyard | −60.2, 571.7 | Vine canes tied to poles, hand sorting, the picker turning under the bower |
| Western pocket | −108.6, 641.1 | A carrying pole, one loaded pannier, one empty and a bucket |
| Lower rows | −52.2, 652.6 | Open sightlines from the service stair over the grapes |
| Stand wall | −122, 605 | Low thorn, silvery foliage and tall broken groups of cypress |
| Curve of the stands | −126, 656 | Grass and seed heads thin out beside a clear walking strip |

## Evidence and interpretation

**C. Comparable practice.** Brigitte Pitarakis discusses the Stoudios vineyard in Psamathia and the cypresses, flowers and grass described for the twelfth-century Pantokrator. These are comparisons from other sites in the capital. See [Cultivating Paradise, chapter 1 of Istanbul Unbound](https://e-book.fwf.ac.at/api/object/o%3A2136/download#page=32), especially the discussion of monastic gardens.

**D. Local design.** The cultivated pockets, varieties, positions, trellises, baskets and walking line are proposed for play. The few silvery, olive-like tree groups are an artistic choice. The city’s climate limits inferences from Mediterranean plant lists, as Alessandra Ricci discusses in her [study of the land walls and their surroundings](https://ejournals.epublishing.ekt.gr/index.php/deltion/article/download/18479/16376/44959#page=11), pp. 133–134. No site-specific vineyard, olive crop, wall planting or 1150 harvest is claimed here.

**E. Daily activity.** The carrier and their destination are invented. The workshop module owns the person and schedule. The fixed picking stance and return use [PICKING](../District/Tools/east_westwood_vines.py). There is no new narrative, trigger or dungeon transition.

Original procedural work dated 21 December 2026. The models reuse project materials and the existing grove and St George grape plants. All new attachments use district-local branch coordinates. The historical studies supply context only. No third-party meshes, textures or illustrations were imported.

## Integration and inspection

Call [east_westwood.build(world)](../District/Tools/east_westwood.py) after the western grove. Three workshop pads retain a 1.05 m planting margin. All five routes have 3.15 m reservations on either side. Only the worn surface of the fruit picker’s path joins the eastern lane. It tapers under the lane’s existing finish. Turf roots sample the native relief, including the actual diagonal inside each cell. Only trunks, solid work pieces and trellises get new collision.

The sea terraces have a separate correction. Nearby players see detailed fig and shade foliage within 64 m. Lightweight inner crowns remain out to the matching trunk range. Seven cultivated oaks have their own upper boughs. The wild city's originals remain unchanged. The two lightweight tree models of the neighbouring grove carry to 465 m to hold the skyline from the loggias.

Use the existing **Loggias** view for the distant silhouette. The module provides **WestwoodGrapes**, **WestwoodArbour**, **WestwoodSorting**, **WestwoodYoke** and **WestwoodStands** in its camera table.

After a campaign bake, run this from the District directory with the project Python.

```powershell
python -B -X utf8 .\Tools\east_westwood_check.py
```

The same checker ran on isolated campaign geometry. It counted 120 trees, 48 grape plants, 385 meadow patches, 143 thorn groups and 114 fitted crowns. The five workshop centre lines were at least 6.49 m from new colliders. The strip by the stands retained 2.77 m of lateral clearance. The grape aisle measured 2.10 m to either side and the last picking stance retained 1.05 m. The bower had 3.50 m or more of overhead clearance. These figures concern the added planting geometry.

The 28 new models total about 12.8 MB before cooking. At the Loggias eye the affected groups fell from 17.16 million source triangles in range to 6.36 million, including the new slope. At the bower the corresponding totals were 13.48 million and 6.89 million. Extending the upper grove also places about 266,000 extra source triangles in range at the Hagia Sophia origin. These counts precede view direction, occlusion and Nanite reduction. Check frame time and foliage transitions in the integrated build.
