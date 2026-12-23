# Reading the Bell Keeper

Look first at the lantern and the striking hand. A high lantern means the floor will answer. With the lantern down, watch the Keeper’s right wrist. Shoulder height means a crossing cut. Above the crown means a slam.

## Four commitments

At default speed without frost, contact and withdrawal take the following times in milliseconds of simulation. The second contact time applies after the Keeper reaches half life. Distances and heights are centimetres.

| Tell and rig | Contact | Withdrawal | Answer |
| --- | --- | --- | --- |
| Cut. The right hand sweeps wide. The side of the lip crosses at height 121. | 551 / 479. Crush in a 198 sector, ±58°. | 340. The elbow gathers the chain outside the knee. | Face the blow and guard or parry. Slip off the advertised line. |
| Slam. The wrist rises to 196 and the lip crests above the halo. The front boot plants before the drop. | 896 / 780. Crush in a 235 sector, ±116°. Lip height 132. | 495. An awakened slam may start the echo after 160. | Parry to cancel the follow-up. A held guard takes chip. A clean hit silences spells for 1.38 s. |
| Storm. Lamp pane rises from 136 to 203. The bell tips forward over the final 31% of the tell. | 1156 / 1005. Disc centred on the resident’s feet at commitment, radius 188 / 224. | 340. Awakening allows the echo after 160. | Move the centre of the resident beyond 222 / 258, or evade. |
| Echo. The arm lifts out of the outgoing pose over 178. The floor retains the earlier target. | 1091. Ring from 208 to 469. A slam anchors it about 148 ahead of the Keeper on clear ground. | 390. | Step inside 174 or beyond 503, evade, or interrupt. Neither floor attack can be blocked. |

During the slam the left boot rises 5.6 at 61% of the wind-up and lands by 84%. Both heels stay planted through the guarded impact. A parry releases the loaded shoulder into a 670 ms stagger and grants a 960 ms counter window. Guard windows are 174 ms with a kite, 215 with a buckler, 122 without a shield. The hero’s radius is 34. The simulation fixes the threat sector independently of the lip. An unguarded hit and miss share the attack curve. Contact pause distinguishes a clean hit.

## Read a resident’s swing

At default speed, apply these multipliers to the original weapon duration after the weapon speed and duration limits in `DelvePlayer.cpp`. Attack speed in F2 remains a separate percentage. Each new strike takes its own snapshot.

| Action | Duration factor | First contact | Pause on a landed blow |
| --- | --- | --- | --- |
| Light with a sword, ember blade, staff or spear | 1.12 | 38.4% | 32 ms |
| Light with an axe, mace or longsword | 1.15 | 38.4% | 32 ms |
| Third light | As above | 38.4% | 56 ms |
| Heavy melee | 1.17 | 51% | 72 ms |
| Melee counter | 1.065 on the quick answer | 38.4% or 51% | 81 ms |

Judge the gather, accelerating edge and recovery separately. A spear drives down its line. A broad cut winds from the rear leg, turns through the belt and ribs, then lets the point travel past the lead knee. A raised guard can turn it back early. A cleave spends one contact pause across all victims. The geometric trail has no effect on reach, target selection or damage. A miss still displaces air.

Keep the last hit in view as the reward appears. Verify that the steel, the wake and the spark stop together, then separate on recovery. The adaptive camera yields briefly along the cursor ray. The fixed Player view, active storm and echo warnings suppress this accent. Use the Off setting for trails to check the weapon itself.

For a roll, inspect the pushing toe at 17%, the near shoulder around 35%, the back near 49%, then the receiving boot by 75%. Record a clear aisle, a pier, a turn away from an attacker and a stagger recovery. Contact marks should stay put if the landing is cut short. Use a bow to check the case and free wrist, then a shield to check the covered arm.

### Keep the blade visible between impacts

Scrub the [counter and shield rehearsals](BellVaultReview.md#exercise-the-bindings) at 30 fps. Read the `event`, `blade`, `edge` and `motion` rows in the same take. Inspect both hands before changing the trail.

| Situation | What to look for | How to preserve it |
| --- | --- | --- |
| A parry leads straight into the third light strike. | See the blade rise out of the blue ring and descend through the centre of the next flash. | Move the lift earlier for a quick one-handed finish. Apply the same timing to the hand leaving guard. Keep the value and slope at both ends of the original attack. Moving only the middle of the attack shortened the visible wind-up. |
| A shield holds, breaks or drops. | A block turns the weapon back. A break still meets the board and carries on. A lowered shield leaves the body exposed. | Read the first target’s resolved contact. Looking for a separate `break` event misses a lethal blow. A shield caught later in the sweep cannot change the first contact. |
| A spell replaces a held follow-up. | Follow the hilt from the last frame of the loaded cut until the free hand opens for the spell. | Inspect the six `exits` samples in [motion.py](../../.agents/skills/regia-combat-review/scripts/motion.py). A smooth first tick can hide a jump on the next one. Keep ordinary releases from drifting toward an unused follow-up. |

At **Full** trails, watch the bright metal fragments. Their initial direction comes from the weapon's measured velocity at the spark. A quick critical cut throws a shorter fan than a heavy blow. A stationary edge or a gap in the pose history should produce no additional spray. The blue parry flash stays bright through hit pause, then gives way to the rim and flying sparks. Read this in motion and check the next red floor warning. One bright still can hide a buried hand.

## Watch the shield

Run the [guard rehearsal](BellVaultReview.md#exercise-the-bindings) with `-Shot VaultSolo -VaultWeapon sword -VaultCatch`. Inspect the Keeper’s striking lip, the shield boss and the first links of the chain at normal speed and in single frames. These observations use First Hill in Unreal with the standard automated inputs at 30 fps. The editor runs used work in progress on `f7f6430` and `332c43e`. The module SHA-256 prefixes were `ab948934dca9` and `b9609a944c68`. The correction is in `66115f9`. Frame numbers can move with control or tuning changes.

| Frame | Look for | What the comparison showed |
| --- | --- | --- |
| 108, 133–135 | Read the preparation, catch the slam and hold both weapons still during the contact pause. | At 133–134 the lip and shield coincide at height 124.10 while the clock holds at 8.450 s. The earlier take only has joint evidence for 133. |
| 182–183 | Catch the cut. | The guard meets the lip again. Check the other hand and the lantern through the rebound. |
| 292, 303, 327 | Read the ring, then hold a guard into the next slam. | The slam costs four life. The gap between the lip and shield at the catch fell from 5.2 to 0 cm. |
| 329, 332 | Watch for a pass through the resident while the Keeper gathers the chain. | At 329 the old lip was 8.3 cm from the resident’s centre in plan. The new clearance to the centre is 65.9 cm and remains 57.7 cm at 332. |
| 333, 365 | Keep the outgoing pose on the first frame of the echo. | The second toll keeps the earlier ground target. Check the disc and ring separately. |
| 421 | Allow a clean cut through. | This one costs 34 life. The earlier parries should have cost none. |

These checks use posed sockets. They do not measure the entire swept surface of the bell. Also try a moving shield, a fast turn by the pier and a bare blade. Keep the full-speed clip and the unmodified images. Matching the two sockets is only useful if the shoulders, grip and follow-through still read from the play camera.

## Test which part of a weapon landed

A successful roll can end facing away from the next attacker. Carry the outgoing grip through that turn, let the planted heel turn last, then steer the blade through the posed defender. Rotate the palms around the shaft after solving reach. Rotating the entire weapon with the wrist moves a good hit off its target.

For a close guard the sentinel draws the board back and the resident folds the striking arm. A blade binds on the near engraving, a two-handed grip on the other side, an axe or mace on the outer field. A blow that bypasses guard still tracks the body. Anchor the spark once on the damage frame. Following the joint afterwards makes a parry look like a stream of fire sliding down the shield.

Read [strike.py](../../.agents/skills/regia-combat-review/SKILL.md#inspect-player-weapon-contact) alongside the original frames. In the sword rehearsal, group `VaultWeightD` used editor module `71bbdc12543d`. Group `VaultWeightE2` used `fd1bf5f40cba`. These are SHA-256 prefixes of development builds. Compare the same player orders, events and counters before looking at the images.

| Take at `ec80dbe` | Primary hits | Median blade to mark | Largest gap | Largest spark to blade gap |
| --- | ---: | ---: | ---: | ---: |
| VaultSolo, Keeper chest | 24 | 3.54 cm | 6.85 cm | 0.01 cm |
| VaultPack, enemy chest | 24 | 5.14 cm | 13.99 cm | 0.01 cm |
| VaultPack, close guard | 1 | 2.72 cm | 2.72 cm | 0.00 cm |
| TestVault, longsword to chest | 19 | 4.99 cm | 9.29 cm | 0.01 cm |

In VaultPack, inspect serial 86 at frames 305–307. On frame 306 the earlier sword was 40.93 cm from the projecting boss and the flash was 22.92 cm off the blade. The revised target is a point on the dished face, so the two distances measure different landmarks. The flash-to-blade comparison uses the same method throughout. The followed sparks stayed in place through the sampled rebound. A socket gap alone cannot establish a mesh miss. Frame 480 is a useful counterexample where the chest centre lies beyond the tip.

For the warning mix, listen to frames 80–98. A finishing stroke can trigger both a vocal impact and a death cry from one hound. Keep the first cue, the fall and the following archer's draw. The same hound still cries out if the killing hit carried no voice. The single-opponent control should sound identical.

### Follow the blade over the dish

The point check missed a defect. The blade nearly reached the engraving at frame 306 but crossed the enamel and rear plank. The two older recordings give a paired estimate of about 5.7 cm of sword inside the dish along the blade. The tip had already cleared the shield by 307.

The revised close cut aims along a tangent to the raised decoration, clear of the projecting centre. The grip comes back while the sentinel raises the board. The rebound keeps the orientation from impact. In a rendered fight, `board` rows give the frame, leading serial (−1 before damage), defender, shield origin and three points 30 cm along its local axes. The final point lies 30 cm along the weapon’s local Y axis. Combine it with the same frame’s `blade` row to recover roll. Group by stroke as well as target. The approach starting at 313 belongs to a new swing.

In `VaultWeightF` (`fe8ce25c4184`) the recorded transforms and reconstructed sword and board triangles gave minimum separations of 3.20, 1.24, 0.26 and 15.65 cm at frames 304–307. Allow 0.15 cm for pose rounding. The closest point at 306 is on the upper ornament 32.46 cm along the blade. The spark-to-axis gap reads zero. The 1,066 event, control, cue and combat rows matched `VaultWeightE2`. This is evidence for one sword bind at 30 Hz. Check other angles, weapon heads and longer reaches separately.

### Change the grip before the shield rises

Use the [axe drill](BellVaultReview.md#step-inside-the-axe-head). Check the same two heavy attacks on a Sentinel. In the second attack the board first appeared with only 15.2 ms left before contact. Pulling the whole arm back at that instant left a 17.18 cm gap. Sliding the grip during the lift closed the gap in the rig test, but the hand jumped when the shield came up. The resident now draws the elbow in on approach, leaving room to meet either surface. The hand slides up the wood and the butt moves behind the palm. Keep the full length of the weapon.

The earlier and revised editor takes used modules with SHA-256 prefixes `558fc25690b6` and `99136891aebd`. Both used `VaultPack -VaultWeapon axe`, the same 75 orders, 105 events and 570 combat states. These distances come from the sockets at 30 Hz.

| Shield breach | Axe head to shield mark | Largest step of the right hand | Palm travel up the wood at contact |
| --- | ---: | ---: | ---: |
| Pulse 47, frame 180 | 8.16 → 1.45 cm | 40.49 → 19.93 cm | 13.12 cm |
| Pulse 74, frame 290 | 24.47 → 1.53 cm | 50.94 → 24.93 cm | 27.83 cm |

Measure adjacent hand positions in world space from ten frames before contact through four afterwards. The palm stayed within 0.01 cm of the shaft axis on both contact frames. In the second strike the spark moved from 6.47 cm off the axe head to the head itself. Neither spark drifted in the recorded follow-through. The regular light mace block on frame 221 stayed at 1.47 cm from its mark.

Recheck the last possible guard at 24, 30 and 60 Hz. A shield that first appears on the exact contact frame can still force a large step. Look for a visible jump, especially on a turn. The two recordings show late warnings. They cannot establish smooth contact at every angle or frame rate.

### Keep the stroke when the distance changes

Read the movement at game speed from the [same starting angle](BellVaultReview.md#compare-a-pack-fight-from-the-playtest-camera) first. For each frame of a strike, check the active defender and the surface the weapon actually met. The following cases all use `VaultPack` at 30 Hz.

* **Staff against a late guard.** On a return cut, read the shield when the motion starts. If it starts low, ease the grip and hips into a position where either a body or a raised shield is within reach. Test the block at frame 126 and the approach near 274. Treating a shield that was already raised as a new threat made the hips jump as it came down.
* **Shortening the axe and mace grip.** Slide the wood behind the palm as the head comes inside the usual arc. Preserve that hand position through a flinch. Applying the slide again on the first interrupted pose made the elbow snap. Check the axe against the Sentinel at 257 and the mace against a hound at 59.
* **One-handed cuts on a retreating foe.** Let the rear leg drive the hip, then lean into the cut and let the hand follow. Only use the extra lean on a forward approach beyond the usual stance. The feet still obey the collision solver. Check the sword on the archer at frame 463 of `-VaultCatch`, then the mace at 491. A chest mark sits inside the armour. Driving a hand until the weapon reaches the centre of every body can spoil the posture.
* **Glancing fire.** At 283 the Emberblade is already travelling past archer 8. The visible spark can be far from the current tip. Anchor the flame on the recent swept edge and let it run to the confirmed fire contact. Freeze both ends during the impact pause. If the root follows the hand, the flame can pull back toward the attacker. Check the last millisecond of the taper at a low angle because a twisting rim can fold through the core.

The fire uses up to 78 ms of tip history and fades in 108 ms of action time. **Soft** keeps the fine strand. **Off** drops the sweep. Test ordinary steel, a near touch, a guard, a second target, a miss and an intervening pier. None should produce a new flame. The effect has no damage, input, camera or sound event of its own.

## Rebuild a motion around a hit

1. Start with the current [fight trace](BellVaultReview.md#inspect-the-joints). Read the commitment, last steerable tick, scheduled contact and recovery from the game. Pin the first actual defender. A new cursor target during recovery must leave the struck body alone.
2. On the reference rig label foot plant, shoulder load, fastest hand travel, impact if known and first free recovery. A motion capture without a weapon cannot identify the precise contact. The [motion lab](../MotionLab/README.md) explains the five source landmarks and the separate game clock.
3. Compare the approaching, held and outgoing poses with the [paired frame tool](../../.agents/skills/regia-combat-review/SKILL.md). Include a miss and an interruption. Check the boot against the ground, both wrists against the grip and the weapon against the actual defender. Preserve the input window, reach, damage and clock when changing only the pose.
4. Stand at the entrance and beside each pier. Try two ways out of a storm, return inside the echo and check the lantern against the camera cutaway. Separate scenery that hides a warning from a collision that actually blocks a path.

## References and scope

[Meng To’s Rain Hollow study](https://github.com/MengTo/Skills/blob/b94a46da91b50358f961db38ad27c37ac10beb69/RAIN-HOLLOW.md) prompted this review. We used [Game Bosses](https://github.com/MengTo/Skills/blob/b94a46da91b50358f961db38ad27c37ac10beb69/agent-skills/game-development/game-bosses/SKILL.md) to map each tell to an answer and [Video to Animations](https://github.com/MengTo/Skills/blob/b94a46da91b50358f961db38ad27c37ac10beb69/agent-skills/game-development/video-to-animations/SKILL.md) to compare landmarks against our combat clock. The examples use another engine. Regia uses its own Unreal models, local motion training and native test recordings. No generated reference video is required.

The current Bell Vault is a single authored practice room. [Procedural Dungeons](https://github.com/MengTo/Skills/blob/b94a46da91b50358f961db38ad27c37ac10beb69/agent-skills/game-development/procedural-dungeons/SKILL.md) offers a useful future test. For each seed, retain the entrance, exits, encounter and camera settings. Walk a route with the real capsule through the same places the generator marked accessible, beat the guardian, reload and verify the reward is collected only once. The current rehearsal cannot verify procedural floors or permanent loot.
