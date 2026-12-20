# Reading the Bell Keeper

Look first at the lantern and the striking hand. A high lantern means the floor will answer. With the lantern down, watch the Keeper’s right wrist. Shoulder height means a crossing cut. Above the crown means a slam.

## Four commitments

At default speed without frost, contact and withdrawal take the following times in milliseconds of simulation. The second contact time applies after the Keeper reaches half life. Distances and heights are centimetres.

| Tell and rig | Contact | Withdrawal | Answer |
| --- | --- | --- | --- |
| Cut. The right hand sweeps wide. The side of the lip crosses at height 121. | 510 / 444. Crush in a 198 sector, ±58°. | 340. The elbow gathers the chain outside the knee. | Face the blow and guard or parry. Slip off the advertised line. |
| Slam. The wrist rises to 196 and the lip crests above the halo. The front boot plants before the drop. | 830 / 722. Crush in a 235 sector, ±116°. Lip height 132. | 495. An awakened slam may start the echo after 160. | Parry to cancel the follow-up. A held guard takes chip. A clean hit silences spells for 1.38 s. |
| Storm. Lamp pane rises from 136 to 203. The bell tips forward over the final 31% of the tell. | 1070 / 931. Disc centred on the resident’s feet at commitment, radius 188 / 224. | 340. Awakening allows the echo after 160. | Move the centre of the resident beyond 222 / 258, or evade. |
| Echo. The arm lifts out of the outgoing pose over 178. The floor retains the earlier target. | 1010. Ring from 208 to 469. A slam anchors it about 148 ahead of the Keeper on clear ground. | 390. | Step inside 174 or beyond 503, evade, or interrupt. Neither floor attack can be blocked. |

During the slam the left boot rises 5.6 at 61% of the wind-up and lands by 84%. Both heels stay planted through the guarded impact. A parry releases the loaded shoulder into a 670 ms stagger and grants a 960 ms counter window. Guard windows are 174 ms with a kite, 215 with a buckler, 122 without a shield. The hero’s radius is 34. The simulation fixes the threat sector independently of the lip. An unguarded hit and miss share the attack curve. Contact pause distinguishes a clean hit.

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

## Rebuild a motion around a hit

1. Start with the current [fight trace](BellVaultReview.md#inspect-the-joints). Read the commitment, last steerable tick, scheduled contact and recovery from the game. Pin the first actual defender. A new cursor target during recovery must leave the struck body alone.
2. On the reference rig label foot plant, shoulder load, fastest hand travel, impact if known and first free recovery. A motion capture without a weapon cannot identify the precise contact. The [motion lab](../MotionLab/README.md) explains the five source landmarks and the separate game clock.
3. Compare the approaching, held and outgoing poses with the [paired frame tool](../../.agents/skills/regia-combat-review/SKILL.md). Include a miss and an interruption. Check the boot against the ground, both wrists against the grip and the weapon against the actual defender. Preserve the input window, reach, damage and clock when changing only the pose.
4. Stand at the entrance and beside each pier. Try two ways out of a storm, return inside the echo and check the lantern against the camera cutaway. Separate scenery that hides a warning from a collision that actually blocks a path.

## References and scope

[Meng To’s Rain Hollow study](https://github.com/MengTo/Skills/blob/b94a46da91b50358f961db38ad27c37ac10beb69/RAIN-HOLLOW.md) prompted this review. We used [Game Bosses](https://github.com/MengTo/Skills/blob/b94a46da91b50358f961db38ad27c37ac10beb69/agent-skills/game-development/game-bosses/SKILL.md) to map each tell to an answer and [Video to Animations](https://github.com/MengTo/Skills/blob/b94a46da91b50358f961db38ad27c37ac10beb69/agent-skills/game-development/video-to-animations/SKILL.md) to compare landmarks against our combat clock. The examples use another engine. Regia uses its own Unreal models, local motion training and native test recordings. No generated reference video is required.

The current Bell Vault is a single authored practice room. [Procedural Dungeons](https://github.com/MengTo/Skills/blob/b94a46da91b50358f961db38ad27c37ac10beb69/agent-skills/game-development/procedural-dungeons/SKILL.md) offers a useful future test. For each seed, retain the entrance, exits, encounter and camera settings. Walk a route with the real capsule through the same places the generator marked accessible, beat the guardian, reload and verify the reward is collected only once. The current rehearsal cannot verify procedural floors or permanent loot.
