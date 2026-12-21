# The Bell Vault

Unreal First Hill development playtest. One fixed chamber, eleven weapons, three ways to fight. The supernatural chamber and its occupants are fictional. They have no bearing on the reconstruction of the city or on the archived case.

For the house, generated floors and persistent equipment, see [Crypt Expedition](CryptExpedition.md). This page covers the practice controls.

## First run

Open **BellVault.cmd** beside the packaged Windows folder. Choose the longsword with Right twice. Press **F** to begin. Let the two hounds close, then sweep across both. Step out of the next red sector or time **Q** just before contact. After the fifth enemy, walk to the stairs on the left and press **F** for one iron. On the next run try the bell on the right. The Keeper faces you with whatever health, mana and flasks you have left. Win for two iron or lose the stake.

For the longer route, start **BellVault.cmd -FromHome**. Walk downstairs, go past the counter and use **E** at the shop door. Turn left onto [Vines Lane](ManganaHome.md). Pass the gardener and the widow, turn right along the parapet and go through the arch. Take the south stair at [St George](StGeorge.md#getting-there). To skip the walk, **Y** takes you to the underground approach. Walk forward until the distance changes to **E / A**. Press **E** or gamepad **A** to practice. Keyboard **B** or Pause → Return leaves you where you entered. **R** on the street takes you home. **Y** reverses the shortcut.

Practice loads a temporary kit. The reported iron and equipment do not carry into the city. The launcher uses a private profile per invocation. There is no persistent loot, generated floor or mandatory quest in this test.

Back upstairs, step back and left from the starting view. Near the bed, **E** or gamepad **A** lets you sleep until the next morning of [the street week](StreetWeek.md). Check the day shown on the prompt. The vault landing uses the same controls for the descent. Practising alone leaves the weekday unchanged.

### Try the roll and cleave from the recording

Run `BellVault.cmd -Mode Solo -Weapon longsword -CloseView`. The camera opens on **Left diagonal** at the usual pitch with five steps of zoom. Press **F**. Approach the Keeper, watch for the red circle to settle and roll diagonally toward the free side. Tap a light attack as the boots come down. When the light cut lands, aim at the Keeper and press the right mouse button for the heavy follow-up. Watch the hips, blade and first flinch. Try the same inputs with the sword. The game waits for your own inputs throughout.

Use the wheel to widen the frame and **F2** to change the angle. Omit `-CloseView` to open with the standard camera. The same options work after `Develop.cmd Vault` with `-VaultMode` and `-VaultWeapon`.

### Compare the weight of a strike

Start the Keeper duel with a longsword. Let the shoulders open before the heavy hit, watch where the blade stops, then check how quickly you can steer the next action. Repeat against a shield in Pack. For a timing comparison, press **F2** and set **Attack speed** to 115%. Try the light cut at its earlier speed. Leave **Pause on impact** alone. In that panel **R** restores the defaults. For the next pass change only **Weapon trails**. On a miss you should see the arc without a hit flash.

At 100% speed the new light cut takes 15% longer with a longsword, axe or mace and 12% longer with other melee weapons than at `1551dcb`. Heavy cuts take 17% longer and quick counters take 6.5% longer. The ranged release clock is unchanged. During a Vault fight the resident moves about 6% more slowly, enemies move 7% more slowly and attack warnings last 8% longer. Street travel keeps its own pace.

### Arrive by water

On a build with the riding routes, use `BellVault.cmd -FromPier -Weapon longsword`. Watch the crossing or skip it with **E** or **Space**. Approach the grey donkey and press **E** to ride home. Hold **Shift** to trot. Steering takes over from the automatic route. **F** follows the road again when you are near it. **Space** brakes. Press **E** to dismount where there is room. Once on foot, use **Y** for the underground approach and **E** at the vault. The bakery is a landmark on the ride home.

For the track alone, use `BellVault.cmd -RideTrial`. Press **E** to mount, then hold **W** or follow the route with **F**. Choose only one of `-FromHome`, `-FromPier` and `-RideTrial` per visit.

### When the bell cracks

At half health the Keeper starts ringing twice. The first blow is a slam or a storm on a marked spot. On the return, move into the blue centre, get beyond the red rim or put a column between your feet and the point of impact. Watch the circle around your boots. If it pulses red, part of your body is still in danger. The second toll passes through a raised shield. A timed parry against the original slam or a poise break during the cast can stop it entirely.

### Use the water

In **Pack**, choose the frost staff. Aim **Thunderhead** (2 on this kit) at the edge of the left channel as the hounds close. Watch the current run towards the archer. The other side stays quiet unless the blast reaches it too. Try **Spark** with a bow, this time striking an enemy whose feet are in the water. Shooting across the channel has no effect on it.

The channels carry the resident's lightning for 1.3 seconds. An enemy crossing the lit section during that time takes a reduced shock. Each spell can hit a given enemy once, including the first impact and any chain. A pillar can interrupt the connection. Dry paving is safe from the travelling current. A direct spell can still hit there. In this prototype the Keeper's storm only threatens its marked area.

### Ice and embers

With the **Staff of rime**, strike the same foe twice while the staff still has mana. Or aim **Hoarfrost** straight at an attacker to interrupt its wind-up. The shard chills nearby bodies. Only the direct hit freezes them in place. The blue strip below the victim’s health drains in 0.9 seconds. Land a heavy strike in that window for 35% more damage and six mana back per frozen foe. The cost of an enchanted swing still applies. Ice cannot lock that enemy again for 3.2 seconds from the first freeze. The Keeper can be slowed but resists the lock.

Watch for **Shatter** on the heavy control. Press **right mouse** or **RB** once as soon as the ice appears. You can queue it through the impact pause of a light strike or the recovery of a spell. The highlight checks the selected target, clear reach, stamina and the remaining time to contact, including the speed setting. If **Heavy** returns while the foe is still blue, you have time to move or guard but a fresh heavy would land too late. Another target, incoming damage or movement can still spoil the blow.

Try **Firebrand** or the **Ember blade** on a target that will survive the first hit. Small flames and an orange strip show the remaining burn. A fresh hit renews the burn without postponing the next tick. Burn ticks leave the combo unchanged.

With the **Ember blade**, aim at that burning enemy and press **right mouse** or **RB** when the heavy control says **Flare**. A fresh cut costs eight mana. The follow-up costs heavy stamina and works even with an empty mana bar. The earlier you strike, the more of the remaining burn you can spend at once. If the enemy is also frozen, Shatter takes priority. Wait for a safe opening. Once the heavy swing commits, you cannot raise the shield until after contact.

Try this in **Pack**. Catch a hound near the front of the group. The heavy can hit others in its arc, then leap to the two nearest enemies beyond the blade. The cinders weaken over the last metre of their three-metre reach. They stop at stone, never hit a sword victim twice and cannot spread another burn. Watch for the two curved sparks, even if the hound dies on the first impact.

### Choose a line of fire

Start in **Pack**. Move sideways until the hounds come between you and a slower enemy. Hold **Shift** to plant your feet, aim at the farthest body and use **right mouse** or **RB**. The weapon card previews its technique.

**Tap** for a quick release. **Hold** to draw and take aim. The pale dashes follow the weapon as you turn and strafe. A circle shows the first point where the shaft would meet a body. A gold bar marks a braced shield. Each guide ends at stone, at the end of the weapon’s range or where the shot would stop. The sight updates as enemies move. A target can still sidestep the shot after it leaves the string.

Release to fire when the blue meter fills. An earlier release finishes the normal draw first. Hold **Q** or **LT** to lower the weapon, or dodge out of the draw. Committing to the technique costs stamina once, even if you cancel. Stamina recovery waits until you lower the weapon. Guarding during a crossbow reload interrupts the winding motion. It starts over when you lower your guard.

| Weapon | Technique | Try it against |
| --- | --- | --- |
| Recurve bow | **Volley** spreads five arrows. Each can hit a different target or catch the same foe up close. | Hounds approaching abreast |
| Longbow | **Pierce** follows one line through up to three bodies. Each pass retains 72% of the previous power. A front-facing raised shield stops the shaft. | Three enemies in single file |
| Crossbow | **Breach** sends one heavy bolt. A square hit can break a sentinel’s raised shield. Leave room to reload. | The first sentinel facing you |

Quick shots with any bow stop on the first target. Both shots stop at stone. Watch the archer’s red line. When the archer or a flying shaft leaves the view and its path would hit you, a warning at the edge points back towards it. A step sideways or a column can clear the warning. Blocking the line makes the warning disappear even when the archer is still drawing.

The hound and ferryman move into their long attacks before contact. Their direction is fixed as soon as the warning appears. Sidestep the narrowing sector or step back past its front.

### Catch a blow and strike back

Face the attacker. The small gold shield beside you closes as an attack approaches. When the **Q** or **LT** symbol appears, press and hold guard through contact. The raised shield replaces the key. It takes a timed press to parry. An early guard can still reduce damage, at a cost in stamina. Arrows use their actual direction of flight. The Keeper’s floor attacks require movement or a dodge.

After a parry, **release Q or LT**. While the shield is up the green ring says **Release**. Lower it and the ring shows the light attack. Either a light or heavy strike earns the counter bonus. Start your strike before the green strip under your weapon runs out. You have 0.96 seconds. A fresh incoming attack takes priority beside the resident. If an enemy has raised its own shield, step around it or break its guard before committing to a long wind-up.

Try this in **Pack** with the sword. Parry the first hound, release guard and press **right mouse** or **RB** as the others enter the sweep. Watch for one large gold number with stars and smaller gold numbers for the other critical hits. Each belongs to a different target. A red loss beside your shoulder shows damage that got through. A parry stops one attack and leaves you vulnerable to the next.

Try one tap as the longsword hits. A landed melee attack remembers one follow-up through the remaining recovery. A later tap replaces it. A guard, stagger or roll can interrupt it. A miss keeps the ordinary 210 ms buffer. Holding the button still repeats attacks.

## Controls

| Action | Keyboard and mouse | Gamepad |
|---|---|---|
| Change encounter before a fight | Tab | D-pad down |
| Cycle weapons | Left and Right arrows | LB and RB |
| Start, retry or use the bell or stairs | F or Enter | Y |
| Move | WASD, click or hold on the ground | Left stick |
| Aim and strike | Click a foe to pursue and hit. Hold to repeat. Shift plants your feet. | Right stick and RT |
| Heavy strike or ranged technique | Right mouse. Hold to aim a bow or crossbow. | RB. Hold to aim. |
| Guard or time a parry | Q | LT |
| Roll in the direction held | Space | A |
| Three spells | 1, 2, 3 | D-pad left, up, right |
| Drink a healing draught | R | X |
| View and zoom | C and the mouse wheel | R3 for angle |
| Controls and tuning | F1 and F2 | View and L3 |
| Pause | Esc | Menu |
| Return to the street | B | Pause menu |
| Portuguese or English, sound | P and M | Use keyboard |

The right stick keeps the exact line through a body even if another enemy is closer. A narrow miss can pull towards a visible target. Set aim assistance to zero in **F2** for manual shots. When you queue a dodge during a swing you can let go of the movement key before the dodge begins. A counter pressed just before you release guard stays queued for up to 210 ms. Holding guard past a break keeps your weapon down until the guard recovers or you release the button.

### Roll through a swing

Hold a direction and tap **Space** or **A**. With no direction held, roll along your aim. On open ground the roll covers 2.55 metres in 0.58 seconds. The first 0.335 seconds are protected. Time the shoulder to cross the incoming weapon, then land somewhere clear. A pier can shorten the roll. You can pass through a crowd.

Once the shoulder has passed under you, tap a light or heavy attack. The input waits for your feet to land. Try rolling across the Keeper’s mace and cutting back toward the exposed flank. A roll costs 17 stamina, or 12 with Slip, and needs 0.76 seconds to recharge from the push.

### Escape a stagger

When a hit knocks you off balance, look for **Space** or **A** beside your character. Choose an open side with WASD or the left stick and tap once. You can queue the roll during the first 150 ms of recoil. The prompt turns green if a tap is waiting. Your feet push off as the shoulders recover. The recovery roll has the same stamina cost, cooldown and brief protection as a normal dodge. Without enough stamina or with a dodge on cooldown, you have to ride out the stagger.

## Compare one change at a time

1. **Solo** starts against a fresh Keeper. Try a shield and a two-handed weapon against the same wind-up. Strike immediately after a timed parry. Record whether you can tell a block, a parry and a guard break apart without reading the text.
2. **Pack** starts against eight moving enemies. Compare a spear thrust at maximum range with a staff sweep surrounded by hounds. With a bow, strafe around a pillar and fire a volley. Hits must stop at stone.
3. **Passage** tests the cost of a second fight. Once with each of the three camera angles, check whether the next threat, targeted body, floating damage and escape route are visible at the same time.
4. **F2** pauses play. Try zero impact pause, then restore it with R. Change camera shake separately. Adjust warning time, damage or aim assistance for another run. Switch floating numbers between all, critical and incoming, and off. Changes last until you leave. Capture the sliders with your feedback.
5. **Combat HUD** starts on Compact. Hover over a spell to see its name. Switch to Detailed for persistent names, time and extra control hints. Try both in the same fight.
6. **Combat camera** starts on Adaptive. A fighter at arm’s length shortens the lead in melee. Turning to the other shoulder leaves the room steadier. The view eases out as you pull away from the Keeper. In a crowd, hold a bow or crossbow to look farther along the line of fire. A quick tap keeps your usual framing. Select Player to keep the view centred on the resident as you aim.
   For a clearer view of the weapon hand, try **Left diagonal** or **Right diagonal**. These two views keep adaptive framing and turn the view by 22 degrees. The room turns while the action is paused. W and forward on the left stick still move up the screen. Aim with the right stick or point at the body you want. C and the wheel control pitch and zoom in all four views. R in the panel resets all combat settings.
7. **Player outline in crowds** changes the strength of the silhouette when something blocks the camera. Test the lowest angle with the Keeper between you and the lens. Blue traces the covered parts of the body and gear. A warm edge points forward. Try 0 and 100 on the same swing. The default is 80.
8. **Weapon trails** starts on Full. The bright line follows the moving edge. A landed blow lights the leading edge briefly. On a heavy hit, watch for a fan of sparks travelling with the blade at the first point of contact. Compare a clean hit with a block and a miss. Soft keeps a shorter, finer stroke. Off leaves the basic impact sparks and incoming warnings visible. The Player camera stays steady on outgoing contact. Set camera shake to zero to turn off camera kicks.

On defeat, **Last blows** lists the last three attacks that cost health in order, with the fatal one highlighted. It shows the loss after armour and blocking, capped at the remaining life. The advice comes from the actual state at impact. A flank, a late block, a break from low stamina and a strike during wind-up call for different responses. Press F1 or View to check the bindings. A retry clears this history.

Report the package revision, weapon, mode, input device, view and one repeatable moment. A useful observation names what you tried, what happened and which cue you needed earlier. Separate readable feedback from changes to the actual damage.

## Measured playtest

### Drive through the cut

The First Hill Windows development package at `f31d56774cd0148898204fe542804d146203bf72` includes the Fig Court work through `b684a63`. Its game executable has SHA-256 prefix `6255cfe72afd4fed`. Start with the [roll and cleave](#try-the-roll-and-cleave-from-the-recording) at default tuning. The longsword pilot rolled on frame 50, queued a light cut on 60 and landed for 40 on 75. The heavy followed for 70 on 105. The blade traced a 219° arc with 113° of shoulder turn. Recovery finished on 122. These are displayed frames at 30 Hz, starting at zero.

The [dodge check](../../.agents/skills/regia-combat-review/SKILL.md#check-a-dodge) found all 17 pairs of body and stride samples for that roll. On frames 56–58 both boots passed above the pelvis while both shoulders passed below. In a separate `-VaultRecover` take with the sword, the resident rolled out of a stagger on 216 and inverted on 223–224.

Use `VaultPack` at the standard angle for these [paired contacts](BellVaultMotion.md#keep-the-stroke-when-the-distance-changes). Compare against the same input in `6223d1e`. Chest marks sit inside the body. A change in distance to a mark describes the pose. Check the edge and spark on the visible surface as well.

| Weapon and frame | What to watch | Change in the recording |
| --- | --- | --- |
| Staff 126 | Both hands turning the shaft into a rising shield | The largest step between consecutive poses in 116–133 fell from 107.7° to 51.0°. The cut dealt 6 through the guard and 16 to a second enemy. |
| Axe 257 | The hand slides along the wood as the Sentinel comes close. | The gap between head and chest mark fell from 38.6 to 11.3 cm. The spark moved from 20.6 cm off the weapon to the edge. |
| Mace 491 | The hip follows the running step toward an archer. | The gap between head and chest mark fell from 27.9 to 11.6 cm. The spark moved from 9.9 cm off the weapon to the edge. |
| Sword 463 with `-VaultCatch` | The trailing leg extends as the point reaches forward. | The gap between edge and chest mark fell from 44.0 to 22.6 cm. The spark still sits 4.6 cm off the weapon, down from 26.0 cm. |
| Emberblade 283 | The blade passes the archer before the fire blooms. | Both hits deal 26. A strand now runs from the swept edge to the confirmed spark while the hand carries on. |

The two builds matched for 11,610 recorded states, 778 player orders and 1,659 events across 17 rehearsals. The five paired contacts above account for 3,000 of those states. The remaining drills cover the Keeper, Passage, a breaking shield, a stagger, a fall, a counter, a spear, a frost staff, a bow, a longbow and a crossbow. Keep the [close view](BellVaultReview.md#compare-a-pack-fight-from-the-playtest-camera) as a separate pass. Changing the cursor projection can change the next target. In the 1080p Emberblade run at 142, fire dealt 50 to the first target and ordinary cuts dealt 25 and 12 to the others.

The native tests passed 1,431 combat checks, 53 sweep checks and 59 audio checks. With no extra delay and with four frames of delay, the pilot won all 33 fights at each setting. At eight frames it lost three, the same spear and longsword cases as before. These are scripted results. Check by hand whether the landing gives enough time to aim, whether a shield obscures the axe in a crowd and whether the staff's quick finish after a parry reads clearly.

The package passed 21 checks with rendering disabled, including entry from the street, all three close starts, both languages on the pause screen and both archived campaign starts. It completed 25 ground walks with 574 stops over 3,615.76 m, including [Fig Court and the cellars](FigCourt.md#checks). The door test received all 12 inputs. The return to the cistern loaded and unloaded the reservoir twice. Distances and stops matched the previous package. Some background counters varied, including 64 homecomings on the cistern approach after 63 in the previous run. The seven riding and walking trials matched throughout, including a 77.299 s ride home and two controller trials in Portuguese.

The image pass covered 58 day and dusk views of Fig Court, the workshops and the harbour street, plus 32 views from the ride home and the Hippodrome trial. The racecourse run reached 894.657 m. The timings matched the earlier build. On the terrace and at the bend there is still sparse scenery beyond the parapet. At the home stop a passer-by can cross the view of the mount. The approach from the undercroft reached the landing on frame 78 and entered practice on 85.

### Clear the shield and carry into the next action

The First Hill Windows development package at `6223d1e986eb96aba47fd5d3a4f3d70cadc62051` includes Fig Court through `e19a7de`. The game executable has SHA-256 prefix `1f8b1bf8274802ef`. Rehearse at 30 Hz with the default tuning. Compare the same zero-based frame in the earlier `10158e4` development package. Frame counts below include impact pause.

| Drill | What to watch | Change in the packaged recording |
| --- | --- | --- |
| `VaultSolo -VaultWeapon longsword -VaultForce -VaultAngle Left` | Time the diagonal roll, land the light and load a heavy from the hips. | The light and heavy still dealt 40 and 70 at 75 and 105. Blade travel through the heavy stayed at 219° with 113° of shoulder turn. |
| `VaultSolo -VaultWeapon sword -VaultCatch` | Follow the quick finish at 195. | The largest blade turn on the approach fell from 85.7° to 63.2°. The full [measured swing](../../.agents/skills/regia-combat-review/SKILL.md#measure-a-loaded-swing) grew from 163° to 174°. The hit still dealt 39. |
| `VaultPack -VaultWeapon longsword -VaultBind` | Compare the stop at 69 with the breaking shield at 304. | The blade now catches the board on the way through. At 304 the change in weapon angle fell from 76.5° to 19.9°. The supporting elbow moved 12.1 cm relative to the shoulder, down from 46.9 cm. Listen for a single crack. Only frames 304–327 of the stereo capture changed. |
| `TestVault` | At 131 follow both damage numbers. At 233 watch the transition to a spell. | The cut still dealt 34 to the Sentinel and 48 to the Ferryman. On the way out of a later cut, the blade turned 28.3° in the step to 233, down from 87.4°. |

The two packages matched across all four sequences for 3,360 recorded combat states, 184 player orders and 332 events. Use [the axe and mace drills](BellVaultMotion.md#change-the-grip-before-the-shield-rises) for the separate problem of a shield appearing late. A paused image can show whether the axe head reaches the shield. Step through the preceding lift to check how the hand gets there.

All 1,431 native combat checks passed. The 99 scripted outcomes matched `10158e4` across eleven weapons, three modes and three input delays. All 33 runs ended in victory at zero delay and again with four frames added. At eight frames (267 ms), the pilot lost Passage with a spear and Pack with a spear or longsword. Keep these as stress cases when changing timing. A scripted win rate cannot tell us whether a person enjoyed the fight.

The 13 extra `VaultPack` drills sampled the image every 12 frames and recorded sockets at 30 Hz. These include a late guard on the staff return at 124–126 and an Ember blade cut that changes targets at 283. The consecutive frames reveal a jump on the return and a fire hit beyond the drawn edge. Keep the staff’s second hand on the shaft and check the distance between the burning edge and the struck archer.

The same package completed 23 walking routes (531 stops, 3,464.38 m) and the door test, plus [FigWalk and CellarWalk](FigCourt.md#checks). The 58 day and evening views cover Fig Court, the harbour street and its workshops. The seven approach and riding trials passed. The return by boat and mount kept the earlier ride timing. In `RideHome`, watch for trees and buildings behind the parapet at `11_Terrace` and `12_Bend`. The Portuguese track rehearsal reached the end of the 894.66 m circuit. The interface review covered 28 states in English and Brazilian Portuguese at 1600 × 900. All controls here were simulated.

### Carry the blade or stop on the shield

On 20 December 2026 the First Hill Windows development build at `10158e4c2ed35c515a43d0146bcc4a669780a7d6` included harbour and stable work through `d52faca`. The game executable has SHA-256 prefix `49289ea5c4d7`. For both [close exchanges](BellVaultReview.md#exercise-the-bindings), run at 30 fps with normal tuning. Frame numbers here start at zero.

| Moment | Earlier take | Packaged take |
| --- | --- | --- |
| Longsword after the diagonal roll, `VaultSolo -VaultWeapon longsword -VaultForce -VaultAngle Left` | At `0d083c9`, 187° of blade travel including 56° beyond impact. The shoulders turned 100°. | At frame 105 the heavy landed for 70. The blade travelled 219° including 87° past contact. The shoulders turned 113°. The incoming swing matched. The first changed sample was 108. |
| Longsword against the Sentinel, `VaultPack -VaultWeapon longsword -VaultBind` | Editor at `22a907c`, module `0c06f66b2e40`. The blade travelled 115° and the shoulders turned 43°. The right elbow jumped 38.56 cm on the rebound. | At 69 the guard took 14 and held for two more frames. The blade travelled 138° and the shoulders turned 79°. The largest recoil step of the right elbow was 5.65 cm. |

Use the [swing window](../../.agents/skills/regia-combat-review/SKILL.md#measure-a-loaded-swing) for angular travel. The recoil measurement is relative to the shoulder through frame 86. The two fists remained 25.5 cm apart within 0.01 cm. The flash sat on the weapon axis at contact. The measured shield landmark was 1.19 cm away from that line. Check the actual surface in the image as well.

All 1,422 native combat checks passed. The 99 scripted encounter results matched `0d083c9` at all three input delays. The close duel retained all 17 orders, 46 events and 840 combat states. The shield test matched 57 orders, 107 events and 720 states after ignoring capitalisation of Unreal names. These checks do not measure how easy the timing is to learn.

### Roll and cleave

On 20 December 2026 the First Hill development package at `0d083c9d7033e26cd0b087107c59fa6d0123c156` included the quay stable from `059990e`. Compare the preceding combat package at `1551dcb3615139e3ac3e2ae446ff2b30bb85195c`. Each recording used the packaged Windows game, normal tuning, a simulated controller, 1280 × 720 and 30 displayed frames per second. Match actions using [the combat review skill](../../.agents/skills/regia-combat-review/SKILL.md). A new position or opponent can change the swing.

| Moment | Earlier take | Roll and cleave |
| --- | --- | --- |
| TestVault, third cut across the sentinel and a second target | Frame 125. The weapon turned 137° and the shoulders 58°. | Frame 131. The weapon turned 201° and the shoulders 122°. Both takes dealt 34 and 48 and reached 194 total damage. |
| VaultSolo with sword and `-VaultCatch`, first heavy counter | Frame 146. The blade turned 145° and its tip covered 308 cm relative to the moving player. | Frame 150. The blade turned 186° and its tip covered 378 cm. Each counter dealt 68. |
| TestVault, escape from the Keeper's circle | Frames 374–383. The right shoulder stayed above 120 cm. | Frames 377–393. The socket reached 10.73 cm. Both feet came above the pelvis with shoulders below it at 383–385. The first answering cut landed at 402. |
| TestVault, last blow | Frame 557 | Frame 617. The resident won two iron with 74.1 life remaining. |

These are sampled changes in direction. They include player turns and say little about a spear thrust. Check the [measurement window](../../.agents/skills/regia-combat-review/SKILL.md#measure-a-loaded-swing), toe positions and full-speed images. The first frame of each of 19 primary longsword contacts placed the locked flash within 0.01 cm of the measured weapon axis at the recorded precision. That check does not cover secondary victims or the full blade surface.

For the close view use `VaultSolo -VaultWeapon longsword -VaultForce -VaultAngle Left`. At 50 the resident rolled diagonally and at 60 buffered a cut. It landed at 75 for 40. The heavy struck at 105 for 70. The sword version at default angle landed the second hit at 92. In a separate `VaultPack -VaultWeapon sword -VaultRecover` take, the resident took 25 from a slam at 210, requested the roll at 214, began at 216, evaded the hound at 219 and blocked the ferryman at 239. The earlier recovery escaped a different attack. Do not present these two recoveries as a matched scene.

**Balance.** All 1,417 native Vault checks passed. With the same automated player and all eleven kits, every encounter ended in victory at zero and four frames of added input delay. Median elapsed combat time across matched victories, including hit pauses, rose 13% in Passage, 16% in Pack and 18% in Solo at zero delay. Median damage taken rose by 15 and 19 in Passage and Pack respectively. Solo's median change was zero. Review damage before moving the speed controls.

At eight frames of delay, 30 of 33 trials ended in victory. The Passage spear guard arrived two frames after the fatal Keeper slam. The Pack spear took a finishing slam during a light attack, with guard arriving a frame late. In Pack the longsword was flanked, interrupted while drinking, then hit in the wind-up. Its final guard arrived two frames late. The scripted pilot sees an earlier state of the fight. A player can choose to defend sooner. Test this with people before changing the guard window.

### Counter and draw

First Hill Windows development build `dd10a1d847f5b4b42ad4a6d0ff85bafdaf9be6c5` includes city work through `4a1c9c9`. The 140 native objects and 250 inputs matched the compiler records in both targets. The packaged game passed 614 vault checks. The following are recorded inputs at 30 frames per second.

| Test | What the recording shows |
|---|---|
| Passage, longsword | Frame 125 dealt 34 and 48, raising total damage from 112 to 194. The sentinel inflicted 12 through guard at 144. At 160 there were 92 ms left to catch an arrow. The stairs opened at 282, the bell rang at 315 and the Keeper fell at 557. The resident finished with two iron. |
| Pack, shield | At 63 the shield caught one hound. At 72 a second hound dealt 11. The counter hit three for 56 each at 77. The longsword caught the same attack and killed the same three at 81. |
| Solo, Keeper | After a parry at 133 the sword answered at 146 for 68. The longsword answered at 150 for 106. Repeat with the same inputs before comparing a change in recovery, reach or damage. |
| Pack, longbow | The shot at 54 struck three bodies at 56, 61 and 72 for 56, 37 and 47. Values include defence, weaknesses, critical hits and remaining health. Each body counts once. |

With immediate decisions the automated player won 33 out of 33 combinations. Median fight time was 15.03 s in Passage, 9.15 s in Solo and 11.30 s in Pack. With decisions delayed four frames the same player won all 33 again. At eight frames it lost Pack with axe, mace and ember blade. Delaying every decision simulates one specific handicap. These trials cannot measure human response time or controller latency.

The loft, practice door, return, map and sleep passed 18 steps. The pause and archived case passed in both languages. The [interface journey](../Interface/README.md#share-a-bilingual-bell-vault-run) covers 28 stops in each language at 1600 × 900.

The door rehearsal passed all 11 steps with seven routed actions. Two passes agreed. Four steps use movement, waiting or time of day. Seventeen additional routes passed without rendering, totalling 464 stops and 3,296 m. They included both church starts, the home and burial chambers by day and night, the cistern approach and two return visits. The largest reported floor deviation was 14.37 cm on the home and abbey routes. Camera clearance and frame rate need separate rendered walks.

### Earlier comparison

The First Hill Windows development package at `cbc7c444ec56590de98769e7b4dcd4c4571e0507` includes the St George south wing, the second toll, the resident's three blows, ice and conducting water. This is a baseline for comparison. Later work on the quay, church entry points and enemy movement has its own checks.

- The packaged **Check** passed 275 vault checks. One automated player completed all 33 weapon and encounter combinations. Median combat time was 15.20 s in Passage, 9.15 s in Solo and 10.87 s in Pack. The simulation excludes impact pauses and the walk to the bell. Different targeting or timing by a person can change the result.
- In **TestVault**, frame 125 dealt 34 and 48 with one swing. Total damage rose from 112 to 194 and one enemy staggered. The player took the bell at 319 and won with six kills and two iron at 561. In **VaultPack** the first shatter came at 109. A second target took 18 from that blow. The **VaultSolo** recurve bow run ended at frame 283.
- **TestVaultDoor** covered 18 checks from the loft to practice and back, including the pause menu, map and sleep. Both languages passed **TestPause** and the older First Hill case. The [interface journey](../Interface/README.md#share-a-bilingual-bell-vault-run) captured 27 stages per language at 1600 × 900.
- Thirteen ground tests passed with rendering off. They covered HomeWalk, HomeDusk, AbbeyDescent, SouthRange, GardenWalk, VintageCycle, PressWalk, CryptWalk, CryptNight, GroveHours, WardWalk, CisternWalk and CisternReturn. **CheckDoors** passed separately in the editor with eleven entrances. The packaged door collision test was added later.

The trials use fixed time, simulated input and automated decisions. Remaining playtest questions include physical mouse and pad responsiveness, readable threats at tight zoom and whether the reward justifies risking the second fight. Keep iron and profile changes temporary for this comparison.

## Contributor checks

### Check the combat rules without loading a map

With the Windows editor toolchain installed, give each attempt a new name. From the root of your worktree run

~~~bat
Develop.cmd CheckVault -Name GuardA
Develop.cmd VaultBalance -Name GuardA -VaultDelay 8
~~~

Edit the weapon, opponent or timing, then compare with the same delay.

~~~bat
Develop.cmd CheckVault -Name GuardB
Develop.cmd VaultBalance -Name GuardB -Before GuardA -VaultDelay 8 -Json
~~~

The command builds and verifies the editor module and runs the native `FDelve::Verify` suite in a commandlet. It includes 11 weapons in three encounters with decision delays of 0, 4 and 8 frames. The report and module digest live under `District/Checks/Yard/GuardA/VaultOnly`. The balance tool requires a matching name and report digest for this shorter run. Without a name it still reads the latest full Yard check.

Search the native report for `flare mode=` to audit crowd spacing. Modes 0, 1 and 2 are Passage, Solo and Pack. `fuel` is the stored raw fire damage and `spread` counts additional victims. `near` and `next` are approximate distances in centimetres to the first two bodies with a clear path beyond the swing, sampled at the end of that input step. A missing body reads -1. A moving enemy may have changed position slightly since contact.

The first comparison reproduced all 99 trial rows and the totals of a First Hill development editor run. The commandlet does not load a district. Use **CheckYard**, a rendered combat take and the packaged walks for work on inputs, sound playback, rigging, map integration and presentation. A failed commandlet leaves its log for inspection. Do not reuse the same run name.

### Review the combined game

For a frame-by-frame review with the recorded audio, see [Reviewing a hit](BellVaultReview.md) and the [Regia combat review skill](../../.agents/skills/regia-combat-review/SKILL.md).

From a checkout with a First Hill development package, pass its Windows directory to the launcher or rehearsal. Add -NoOpen for the command preview. The checks use fresh output groups.

~~~powershell
.\Develop.cmd Vault -Windows $windows -VaultMode Solo -VaultWeapon bow
.\Develop.cmd Vault -Windows $windows -FromHome -VaultMode Pack -VaultWeapon froststaff -Portuguese
$yard = '.\Constantinople1150\District\Tools\Yard.ps1'
$group = 'Vault' + (Get-Date -Format yyyyMMddHHmmss)
& $yard -Windows $windows -FirstHill -Group $group -Shot Check
& $yard -Windows $windows -FirstHill -Group $group -Shot TestVaultDoor -LogicOnly
& $yard -Windows $windows -FirstHill -Group $group -Shot TestVault -Samples 0_20_58_97_144_160_313_425_680
& $yard -Windows $windows -FirstHill -Group $group -Shot VaultPack -VaultWeapon sword -VaultCatch -Samples 55_58_61_63_65_68_69_77_79_86
.\Develop.cmd VaultBalance -Name $group
.\Develop.cmd VaultBalance -Name $group -VaultDelay 4
.\Develop.cmd VaultBalance -Name $group -VaultDelay 8 -Json
~~~

- **Check** runs [native mechanics and equipment tests](../District/Source/Regia/DelveCheck.cpp). Compare two groups with VaultBalance -Name NEW -Before OLD. Finish times come from an automated player and only compare those scenarios.
- **VaultDelay** selects a second or third run of all 33 fights. The controller's inputs arrive four or eight frames late at 30 Hz, about 133 or 267 ms. The same delay applies to aim, movement, defence and the choice at the bell. Damage taken counts blocked damage that still costs health and ignores subsequent healing. Times compare wins only. Damage includes every run. Compare at the same delay and replay the worst losses before retuning. This tests how forgiving the controls are in a fixed scenario. It gives no estimate of hardware latency or player skill. Older reports support zero delay only.
- **TestVaultDoor** sends simulated keys through the live resident, combat and pause controllers. Repeat with -Night and -Portuguese in a fresh group. Use HomeWalk and HomeDusk for the full walking route. Physical mouse capture, gamepad hardware and subjective timing still need a person.
- **Spacing** in the JSON report counts 30 Hz controller frames in combat, including impact pauses. A frame is packed when three or more living enemies have their feet within 1.35 m of the resident. The peak records the most enemies inside that distance. The streak counts the longest uninterrupted stretch of packed frames. Pairs count incoming hits within six frames of the previous hit, including blocked hits that cost health. Use these to choose a passage to watch. Only a rendered take can show whether scenery, bodies or text obscure an attack.
- To review shoulder input and the sight, use `Tools/Yard.ps1 -FirstHill -Shot VaultPack -Group AimReview -VaultWeapon longbow -VaultDraw` from the District folder. Supply a new group for each run. Try `bow` or `crossbow` as well. The take holds RB, steers across the pack, releases and returns to normal play. A `sight` row records frame, path count, projected body contacts, shields and draw fraction. Look for a charged sight at frame 50 and a single release by 55. Compare actual hits to the changing positions after release.
- Add `-VaultMouse` for a right-button take with a scripted screen position. It uses Unreal’s live screen-to-world projection. A `parryCue` row gives the frame, attacker ID, seconds until contact, remaining parry window, whether the timing is open and whether guard is already raised. A change of direction, a dodge or an interruption can invalidate the prediction.
- For an alternate view run `Tools/Yard.ps1 -FirstHill -Shot VaultSolo -Group KeeperLeft -VaultWeapon sword -VaultCatch -VaultAngle Left`. Repeat with `-Group KeeperRight -VaultAngle Right`. Compare the overhead at 133, escape at 243 and return at 333. Check both the weapon and the resident’s boots. The `vaultAngle` line records the chosen side. Scripted world orders keep their original heading. A scripted mouse pixel points at a different part of the floor after a camera turn.
- **VaultCatch** reads the previous frame’s parry cue, sends Q and overlaps a heavy press with guard. The run must register a parry and a critical counter on the same attacker. The [contact review](BellVaultReview.md#exercise-the-bindings) measures the flash against the shield or weapons in a rendered take.
- Run `Tools/Yard.ps1 -Shot VaultPack -FirstHill -VaultWeapon sword -VaultFall` with your usual engine or Windows arguments. After the first kill it stops attacking. Check the report with `contact.py --focus defeat`. The panel should agree with the last three incoming contacts. A kill event repeats the final damage and never gets its own row.
- In a different group, replace `-VaultFall` with `-VaultRecover`. Compare the runs through the overhead hit with `contact.py --focus recovery`. At low health D and Space queue a lateral roll during the stagger. The new take should escape the next cut, spend stamina, land outside protection and survive the following attack. Watch the foot plant at the end of the roll.
- Use [the shoulder roll and counter drill](BellVaultReview.md#roll-into-a-two-hit-answer) for a close look at the resident’s movement. It uses the same controller and game clock as a free fight.
- Add `-VaultNoOutline` on a second rendered `VaultSolo` sword take with `-VaultCatch`. Compare frames 155, 333 and 410. Check visible armour, the overlap during the second toll and the top view. Compare event and input rows before judging appearance. The `M_VaultOutline` post-process material comes from `Tools/vault_outline.py` during the standard First Hill import. It uses custom depth on the posed resident and worn meshes. Without a fresh import the game logs a warning and combat can still run.
- **TestVault** selects a loadout and checks the UI using simulated input. After the start, [the automated player](../District/Source/Regia/DelveWalk.cpp) attacks and chooses the bell. VaultSolo and VaultPack are separate runs. See [the interface journey](../Interface/journeys.json) for the review frames and [fixture notes](../Interface/system.json) for the supplied input.
- [Player](../District/Source/Regia/DelvePlayer.cpp), [targeting](../District/Source/Regia/DelveMotion.cpp), [opponents](../District/Source/Regia/DelveEnemies.cpp) and [contact](../District/Source/Regia/DelveStrike.cpp) use one simulation at 120 Hz. The HUD, effects, audio and recorder consume the same events. Change the gameplay first, then check that the warning, animation, damage and sound agree.
