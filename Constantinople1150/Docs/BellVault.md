# The Bell Vault

Unreal First Hill development playtest. One fixed chamber, eleven weapons, three ways to fight. The supernatural chamber and its occupants are fictional. They have no bearing on the reconstruction of the city or on the archived case.

## First run

Open **BellVault.cmd** beside the packaged Windows folder. Choose the longsword with Right twice. Press **F** to begin. Let the two hounds close, then sweep across both. Step out of the next red sector or time **Q** just before contact. After the fifth enemy, walk to the stairs on the left and press **F** for one iron. On the next run try the bell on the right. The Keeper faces you with whatever health, mana and flasks you have left. Win for two iron or lose the stake.

For the longer route, start **BellVault.cmd -FromHome**. Walk downstairs and out past the counter. The [Vines Lane route](ManganaHome.md) passes two houses and runs through the cypresses to the burial garden. **Y** is a shortcut to the grove. Walk forward until the distance changes to the **E / A** prompt. Press **E** or gamepad **A** to practice, then keyboard **B** or Pause → Return to leave. Use **R** on the street for home. **Y** also reverses the grove shortcut if you used it.

Practice loads a temporary kit. The reported iron and equipment do not carry into the city. The launcher uses a private profile per invocation. There is no persistent loot, generated floor or mandatory quest in this test.

Back upstairs, step back and left from the starting view. Near the bed, **E** or gamepad **A** lets you sleep until the next morning of [the street week](StreetWeek.md). Check the day shown on the prompt. The porch uses the same controls for the descent. Practising alone leaves the weekday unchanged.

### When the bell cracks

At half health the Keeper starts ringing twice. The first blow is a slam or a storm on a marked spot. On the return, move into the blue centre, get beyond the red rim or put a column between your feet and the point of impact. Watch the circle around your boots. If it pulses red, part of your body is still in danger. The second toll passes through a raised shield. A timed parry against the original slam or a poise break during the cast can stop it entirely.

### Use the water

In **Pack**, choose the frost staff. Aim **Thunderhead** (2 on this kit) at the edge of the left channel as the hounds close. Watch the current run towards the archer. The other side stays quiet unless the blast reaches it too. Try **Spark** with a bow, this time striking an enemy whose feet are in the water. Shooting across the channel has no effect on it.

The channels carry the resident's lightning for 1.3 seconds. An enemy crossing the lit section during that time takes a reduced shock. Each spell can hit a given enemy once, including the first impact and any chain. A pillar can interrupt the connection. Dry paving is safe from the travelling current. A direct spell can still hit there. In this prototype the Keeper's storm only threatens its marked area.

## Controls

| Action | Keyboard and mouse | Gamepad |
|---|---|---|
| Change encounter before a fight | Tab | D-pad down |
| Cycle weapons | Left and Right arrows | LB and RB |
| Start, retry or use the bell or stairs | F or Enter | Y |
| Move | WASD, click or hold on the ground | Left stick |
| Aim and strike | Click a foe to pursue and hit. Hold to repeat. Shift plants your feet. | Right stick and RT |
| Heavy sweep, thrust or volley | Right mouse | RB |
| Guard or time a parry | Q | LT |
| Evade | Space | A |
| Three spells | 1, 2, 3 | D-pad left, up, right |
| Drink a healing draught | R | X |
| View and zoom | C and the mouse wheel | R3 for angle |
| Controls and tuning | F1 and F2 | View and L3 |
| Pause | Esc | Menu |
| Return to the street | B | Pause menu |
| Portuguese or English, sound | P and M | Use keyboard |

## Compare one change at a time

1. **Solo** starts against a fresh Keeper. Try a shield and a two-handed weapon against the same wind-up. Strike immediately after a timed parry. Record whether you can tell a block, a parry and a guard break apart without reading the text.
2. **Pack** starts against eight moving enemies. Compare a spear thrust at maximum range with a staff sweep surrounded by hounds. With a bow, strafe around a pillar and fire a volley. Hits must stop at stone.
3. **Passage** tests the cost of a second fight. Once with each of the three camera angles, check whether the next threat, targeted body, floating damage and escape route are visible at the same time.
4. **F2** pauses play. Try zero impact pause, then restore it with R. Change camera shake separately. Adjust warning time, damage or aim assistance for another run. Switch floating numbers between all, critical and incoming, and off. Changes last until you leave. Capture the sliders with your feedback.
5. **Combat HUD** starts on Compact. Hover over a spell to see its name. Switch to Detailed for persistent names, time and extra control hints. Try both in the same fight.
6. **Duel camera** starts on Both fighters. As you pull away from the Keeper, the camera eases out to show both of you. Try a dodge, then move back in. Select Player to follow your own movement and aim throughout. C and the wheel still control the viewing angle and zoom.

Report the package revision, weapon, mode, input device, view and one repeatable moment. A useful observation names what you tried, what happened and which cue you needed earlier. Separate readable feedback from changes to the actual damage.

## Contributor checks

For a frame-by-frame review with the recorded audio, see [Reviewing a hit](BellVaultReview.md) and the [Regia combat review skill](../../.agents/skills/regia-combat-review/SKILL.md).

From a checkout with a First Hill development package, pass its Windows directory to the launcher or rehearsal. Add -NoOpen for the command preview. The checks use fresh output groups.

~~~powershell
.\Develop.cmd Vault -Windows $windows -VaultMode Solo -VaultWeapon bow
.\Develop.cmd Vault -Windows $windows -FromHome -VaultMode Pack -VaultWeapon froststaff -Portuguese
$yard = '.\Constantinople1150\District\Tools\Yard.ps1'
$group = 'Vault' + (Get-Date -Format yyyyMMddHHmmss)
& $yard -Windows $windows -FirstHill -Group $group -Shot Check
& $yard -Windows $windows -FirstHill -Group $group -Shot TestVaultDoor -LogicOnly
& $yard -Windows $windows -FirstHill -Group $group -Shot TestVault -Samples 0_20_58_97_142_313_425_680
.\Develop.cmd VaultBalance -Name $group
~~~

- **Check** runs [native mechanics and equipment tests](../District/Source/Regia/DelveCheck.cpp). Compare two groups with VaultBalance -Name NEW -Before OLD. Finish times come from an automated player and only compare those scenarios.
- **TestVaultDoor** sends simulated keys through the live resident, combat and pause controllers. Repeat with -Night and -Portuguese in a fresh group. Use HomeWalk and HomeDusk for the full walking route. Physical mouse capture, gamepad hardware and subjective timing still need a person.
- **TestVault** selects a loadout and checks the UI using simulated input. After the start, [the automated player](../District/Source/Regia/DelveWalk.cpp) attacks and chooses the bell. VaultSolo and VaultPack are separate runs. See [the interface journey](../Interface/journeys.json) for the review frames and [fixture notes](../Interface/system.json) for the supplied input.
- [Player](../District/Source/Regia/DelvePlayer.cpp), [targeting](../District/Source/Regia/DelveMotion.cpp), [opponents](../District/Source/Regia/DelveEnemies.cpp) and [contact](../District/Source/Regia/DelveStrike.cpp) use one simulation at 120 Hz. The HUD, effects, audio and recorder consume the same events. Change the gameplay first, then check that the warning, animation, damage and sound agree.
