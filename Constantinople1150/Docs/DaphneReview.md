# Beneath Daphne · Windows review

[Play from home](DaphnePlaytest.md#play-from-home) · [Combat and exits](CryptExpedition.md#controls) · [The 12-screen interface walk](../Interface/Implementation.md#first-hill)

The Windows playtest **E** used Regia First Hill at `0e1cea926da5934ba33b09c6684b44dbf9557709`. It includes main through `607a4cb77439b52f1fab3b0d449e0ec8497ad1eb` and palace work through `e047650b76002dcc5d5bbd2bf1da0d9549a0cf34`, plus the dry approach to the handwheel from `8bbd3aa`. The executable uses the same cooked city as playtest D at `2a602e11f1a635fafbd2ba01c963204c36cb2b82`. Five container hashes and the scene and map hashes matched. E adds a gold path through the open passages and keeps the name of the chosen landmark on the first combat map. Later palace work, including the Nineteen Couches hall, is outside this build.

## What to try

1. Leave the loft on foot and follow the bearings to St George. Compare this with **J** at home. The palace shortcut leaves you at a staircase. The inset shows the open passages in street map orientation. The triangle follows your camera. The outlined diamond is the destination.
2. Step away from the winch halfway through and return. Take a detour at the fork. Check whether the highlighted path leads back. Press **Tab** at the fight. The first room should have the name you picked. Later rooms use their own themes.
3. Take a guardian weapon home on one run. On another, carry a new drop through the bell into the next fight. Only the finds still in your satchel are at risk. After a safe return, close and reopen the game. Check the gear, ranks and resources in the chest.

For feedback, include the route, seed if fixed, weapon, floor, language and the first decision that felt unclear. Keep private saves out of the repository.

## Observed in the package

The rehearsals used simulated inputs and disposable residents. The return tests used the same save between launches. A new departure always starts on floor one.

| Walk | Observed result |
|---|---|
| West, 1150 | Watchers, one sentinel. Stored 1 iron and 2 silver. |
| South, 1151 | Coffer, three enemies. Stored 2 iron, 4 silver and 1 amber. |
| Reload and lose | Both choices retained the deposit and lost the next satchel. Abandoning a fresh southern trip stored nothing. |
| St George on foot | Stored 4 iron, 9 silver, 2 amber and 1 bell. The upgrade spent one iron. A defeat on the next trip kept the rank-two longsword, equipped staff and remaining materials. Repeated at dusk and with the close camera. |
| Four floors | Ten chambers, 19 kills. The Keeper, Sentinel, Ferryman and Sentinel dropped the bearded axe, longbow, Ember blade and Staff of rime. All four reached the chest with 16 iron, 42 silver, 4 amber and 4 bells. |
| [Four direct upgrades](CryptUpgrade.md#four-guardians-and-a-palace-defeat) | Each earlier build banked and upgraded the longsword. E reopened both slots, forged and equipped the Staff of rime and kept both weapons through defeat. All four residents still held 1 iron, 6 silver, 1 amber and 1 bell. |

The four source revisions for the upgrade checks were A `eb3a21aaafda882736c8f3ec633f8060d3a6b133`, B `f5ef91207fb1b9956cb6b6f139ebf50871ead5d5`, C `26a70ab94c81a6f0767c84ead0201bca40eeefe7` and D as above. Corresponding slots matched byte for byte across all four starting profiles and again across all four results. This checks one fixed sequence per older build. It gives no guarantee for damaged saves.

The city is fixed. The winch puzzle and combat encounters are fictional. Combat uses separate seeded chambers. Individual plans can reappear. Three guardians rotate and enemy strength rises through floor ten. The player can continue after that. Defeat, quitting mid-run or abandoning it loses unbanked loot. An unfinished descent does not resume on restart.

## Checks

* Verified the editor and game source and layout checks, 593 input files, 1,431 Bell Vault checks, 246 expedition checks and 92 audio checks. Layout coverage included 8,192 floors, 12 plans and 174 routes. Encounter coverage included 782 rooms, six patrols and three guardians. The palace survey checked 2,874 positions against collision geometry and again against visible masonry.
* Checked 16 packaged city routes including the loft, St George, the palace and reservoir, the garden handwheel, the eastern rooms, all 44 entrances with 46 moving leaves and the 20 counter pairs at different hours. Build D’s private cook remains pending because the earlier inspection expected 25 entrances. The passing check here belongs to E.
* Captured 12 interface states in English and Brazilian Portuguese in Regia, Cobalt and Porphyry at 1600 × 900. Checked a Portuguese night run at 1152 × 864 and English system type at 1920 × 810. The offline gallery passed seven viewport sizes. Native tests used simulated keyboard and gamepad inputs. Physical controller feel and live pointer comfort still need a human pass.


## How much does the pilot matter?

Eight departures, 11 weapons, ranks one and four and two routes gave 352 starts per test. The bell route always chose healing. The coffer route always took the tougher group. Both attempted to deposit only after the tenth guardian. No run restarted after a death. These are headless Unreal simulations of St George's combat path. A person can take the stairs much earlier.

| Delay at 30 Hz | Baseline, bell | Baseline, coffer | Baseline, all | Without retreat | Earlier guard |
|---|---:|---:|---:|---:|---:|
| None | 175/176 | 104/176 | 279/352 | 224/352 | 220/352 |
| 4 frames | 168/176 | 63/176 | 231/352 | 180/352 | 254/352 |
| 8 frames | 52/176 | 30/176 | 82/352 | 5/352 | 229/352 |

* **Distance.** The baseline backs away inside 306 cm with a bow, longbow or crossbow. With four frames of delay it banked 96 of 96 bow runs. Removing that retreat reduced the count to 45. All 256 other weapon runs were identical. This held for the other delays too, where the bow totals changed from 95 to 40 and 78 to 1. The pilot could still dodge area attacks.
* **Guard.** Blocking after 40% of a melee warning instead of 72% gained 41 deposits and lost 18 at four frames. At eight frames it gained 152 and lost five. With no added delay it gained four and lost 63. The arc test stayed in place.
* **Player check.** Try the same seed with sword and shield. Compare a held guard against a late parry. With a bow, compare retreating in an open aisle with retreating near a column. Record which warning you could read, whether the pointer stayed on the intended enemy and where you decided to bank. The artificial delay only affects fight inputs. These results leave player balance and the packaged controls unchanged.

The three original batches of 352 departures used E’s source. All 21,703 baseline room records were reproduced at `386d0baab7cc8c55029370404036cb61714b1ffd`. The nine batches at that revision covered 65,163 rooms. Each departure cleared the first guardian and ended in a deposit or a defeat. No fight or exit stalled. Shared rooms matched in enemy rolls, layout, treasure and boss flags. Each experiment used the same editor module. The [paired comparison](CryptExpedition.md#measure-a-balance-change) at `780833e8e7f9e1cafd5f9c1857a5020a8e7df578` matched an independent count on all nine receipts.

The editor and Windows game targets passed the combined source and layout checks after the commandlet change. At `7632fcd0b6c9d0ef83bfbb3f5d4aeb54e74a6bab`, the default offline check included 36 passing suites with no skips, including 32 tests of crypt balance, chest receipts, guardians and palace routes. These changes after E are for testing. The launcher still uses the verified E executable.

### Repeat the comparison

From the checkout root in PowerShell, set `$engine` to the local Unreal installation. Give the group names a fresh prefix if you repeat these runs.

~~~powershell
$check = '.\Constantinople1150\District\Tools\CheckVault.ps1'
$read = '.\Constantinople1150\District\Tools\crypt_balance.py'
$trial = @{ Engine=$engine; CryptBalance=$true; CryptFirstSeed=1; CryptSeeds=8; CryptFloors=10; CryptWeapons='all' }
foreach ($delay in 0,4,8) {
    $base = "CounterBaseline$delay"
    & $check @trial -Name $base -CryptDelay $delay
    foreach ($pilot in 'NoKite','EarlyGuard') {
        $name = "Counter$pilot$delay"
        & $check @trial -Name $name -CryptDelay $delay -CryptPilot $pilot
        python -B -X utf8 $read --name $name --against $base
    }
}
~~~
