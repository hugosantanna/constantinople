# Chapter I · Windows development playtest

**19 December 2026 · Regia in Unreal Engine 5.9**

[Playing The Bell Below](BellBelow.md) covers both save slots, the bakery, the crypt and the controls. Start with a new profile if you want to test the first conversation. In the development launcher **8** uses a separate campaign and continues it on later visits. The main profile stays available under **1** and **2**.

## Build under review

| Input | Tested version |
| --- | --- |
| Game and Windows package | `eb0bc3e57062d79719f4eb81cb79b0bc5d448036` |
| Shared main included | `1f2d43d8ef32453df83e45a224bb0696fe880504` |
| Hugo's Bosporus and palace branch included | `e31f383e3f59dc46cd633f30cdd955e5021e1ada` |
| Shipping executable SHA-256 | `2ecaff49a010936f1c362f4f96dc7f73e9b3cc1fbc0793a2d2d9868f7d33f4f1` |
| Original development ZIP SHA-256 | `b6549d2975f1c75aedd57b9302911e2c333b3c99678cedf77a83f15e7b59fa95` |

The working branch also carries later test code, film tools and documentation. Keep the game revision above when labeling this package. The game archive contains the packaged Windows tree, the development menu, a bilingual start note and a checksum list. The review films and illustrated guide travel separately. A clean extraction passed the file checks. No save data, footage or compiled content belongs in the source branch.

## From boat to street

The two 1080p **TestCampaign** runs used a single world each, simulated player inputs and a fixed clock of 30 ticks per second. Each started with an empty test profile, switched languages in the register, inspected all six callings and took the Duelist ashore. Both used the city map, walked to Anna, passed through the bakery entrance, purchased and ate one loaf, parried five blows in training and walked back to Anna. The three approaches took 52, 84 and 45 ticks from map landing to interaction.

| Test | English | Brazilian Portuguese |
| --- | --- | --- |
| Source | Local development package | Extracted ZIP |
| Bakery verdict and final choice | First and first | Second and second |
| Seal equipped and retained | Balance | Knot |
| HP after the nave, the aisle and the Keeper | 141.2 / 130.8 / 81.1 | 141.2 / 130.8 / 56.4 |
| Optional names recovered | 3 of 3 | 3 of 3 |
| Return to street, world frame | 4203 | 4234 |
| Campaign input checks | 21 passed | 21 passed |
| Rendered pause actions | 30 passed | 30 passed |

The driver pairs each language with one route to exercise both endings. Players choose independently. All eight story beats completed in both sessions. The state tests separately reopened six callings with two bakery verdicts from disk, including a worn seal and partially recovered names. They also exercised retries, old saves, a backup and a newer unsupported save.

A third run at 1280 × 720 started from the packaged Windows launcher, `Regia.exe`. The isolated arrival, complete English campaign and all 30 rendered pause actions passed there as well. The campaign reached the same frame 4203 return as the 1080p English run.

## Controls and time

All 30 actions passed at five viewport sizes. English used 1280 × 720, 1600 × 900 and 2560 × 1080. Portuguese used 1440 × 810 and 900 × 1050. On the narrow screen the key guide stacked the two sets of controls and the slider tracks moved below their labels. The ultrawide menu stayed centered. To exercise both layouts, use `-Shot TestPause -ThroughLauncher -Step 6` with the corresponding `-Width` and `-Height`, adding `-Portuguese` for the narrow run.

**TestPause** covered Esc on the street and controller Menu during a church fight. The world clock stopped during pause. The test restored defaults, returned to the street at the same checkpoint and opened the collection from equipment. In a separate training match it staged an axe, kept the active sword and resumed the same duel.

The test reloaded 105% mouse sensitivity with inverted Y and 125% keyboard and stick speed. Relative input of 2.2958 and 1.5305 produced yaw and pitch changes of 0.3254 and -0.1993 degrees. After restoring defaults the same input gave 0.3099 and 0.1898. The independent reader matched both observations. The headless variant skips one weapon selection that uses the rendered inventory.

## District and combat

- **JointWalk** passed all 56 ground routes in the palace, north, city, shore and quay groups. The recorded package hashes were unchanged at the end.
- **Valley** showed the daylight street, the doors closing at dusk and people returning after dawn. The night sample had four doors, no residents outside and 108 active undead in Upper Lykos. The ordinary city schedule remains independent. The household check also exercised 64 paths, including reversals and entering at night.
- **Check** completed 292 checks, all 108 trainer duels, 460 hunt checks, all 144 hunts, both courts and a duel rehearsal. These are deterministic tests. They establish that the encounters run to completion.
- **TheBell** recorded 3,600 continuous frames. The dry combat and crypt stems passed 138 audio event windows. Their combined estimated peak was -7.02 dBTP. This two-minute film starts at the bakery decision and includes an ending. Use the full campaign route to check the opening and the return to street control.
- **Controls and Daybreak** preserved all 456 pause frames and the 816 exterior frames from the valley check. Downsampled comparisons covered every exported frame. The measured stereo correlation for the exterior audio exceeded 0.999 away from the fades.
- **Build checks** verified 533 input files, 1,331 models, 66,461 placements and 307 residents. Editor and Shipping link checks each found 99 objects and zero conflicting layouts. Packaging reported zero errors and one warning about the legacy filesystem cache used for offline cooking.

## Follow-up balance study

The test-only build from `85334488331f0d942a1477eb15cca5c951f8bd5d` used the same cooked district. The extra measurements are available in a new **Check** built from that commit or later. See [how to regenerate the report](BellBelow.md#reviewing-controls-and-encounters).

The study ran 180 fights across six callings and three difficulties. Each room started fresh. The approach and light attack test cleared 18 of 18 rooms on Apprentice, 17 on Veteran and 15 on Master. All four losses were against the Keeper. The Lancer fell on Veteran and Master. The Warden and Sage also fell on Master. The rematch allowing a red flask and the first equipped attack spell cleared the Keeper in all 18 combinations. These are individual fixed-seed outcomes. Time to react, control feel and player win rates still need human playtests.

## Next hands-on review

Use [the repeatable Unreal checks](BellBelow.md#testing-in-unreal) with a fresh capture group. Before a release, try a physical mouse and controller at normal frame rates. Check the initial journal discovery, approach to the counter and timing of the parry prompt without a guide. Review the distant valley, the transition from a distant walker to a close character and cloth contact on fallen poses. The filmed inputs are scripted and the capture speed does not measure gameplay frame rate.
