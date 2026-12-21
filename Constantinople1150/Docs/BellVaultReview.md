# Reviewing a hit in the Bell Vault

Regia, Unreal First Hill. Start with the [playtest and control list](BellVault.md). For agents, the [combat review skill](../../.agents/skills/regia-combat-review/SKILL.md) contains the commands. The same [local reader](../../.agents/skills/regia-combat-review/scripts/contact.py) works from a terminal without an agent. It uses only the Python standard library. Keep each recording and generated page in its ignored checks folder.

## What to look for

**One input.** Look at the first pair of hounds in TestVault. Observe the turn before release, both reactions, the time of the sound and the next opportunity to dodge. Read the two floating values separately. Compare their sum against the change in the damage total. A critical hit should draw the eye without hiding the next warning. Try a spear against the same two positions. Check that only the selected body takes the first thrust.

**One decision.** Watch the Keeper with the sound off. Find the point where running past the attack, dodging or parrying is still possible. Try without reading the prompt. Repeat with sound on. Listen for the wind-up through a crowd and for the difference between a blocked strike and a hit. A printed event alone cannot show whether those cues reach the player.

**One recording.** The reader uses the native 30 fps film timeline. The fight runs at 120 Hz and can pause briefly on contact. Consecutive film frames can show the same combat time. Use the displayed action and target IDs to compare takes. Select the same impact in both versions, even if a speed change moves it to a later frame. Check the full-speed scene before trusting a still. A machine check cannot tell whether the move feels good.

## Roll into a two-hit answer

From the root, point `$windows` at the Windows directory of a current First Hill package. Use a new group for each take.

~~~powershell
$tools = 'Constantinople1150\District\Tools'
$group = 'Force' + (Get-Date -Format yyyyMMddHHmmss)
& "$tools\Yard.ps1" -Windows $windows -FirstHill -Group $group -Shot VaultSolo -VaultWeapon longsword -VaultForce -Frames 840 -Step 1 -Width 1280 -Height 720
~~~

For a quick control check replace `-Step 1 -Width 1280 -Height 720` with `-LogicOnly`. For an oblique view add `-VaultAngle Left` or `-VaultAngle Right` to a rendered take. Repeat with `-VaultWeapon sword`. Keep the same weapon and bearing when comparing revisions.

The rehearsal zooms in, approaches the Keeper and rolls diagonally after the first warning. It queues a light during the roll and a heavy after contact. Check the five `vault force` lines in order. The first two identify input and queueing. The opener line follows the light contact, when the heavy button is pressed. Read the actual damage from `event` rows. The heavy must land and the resident must return to idle before normal play resumes. Review at full speed first, then step through the hips, grip, heel catch and edge in slow motion.

To play the same starting angle yourself, use `BellVault.cmd -Mode Solo -Weapon longsword -CloseView` beside the Windows folder. Compare with a rendered `-VaultForce -VaultAngle Left` take. The shortcut loads just the camera, weapon and encounter. You control when to start, roll and attack.

Test the same view through the street entrance with `Tools/Yard.ps1 -Windows $windows -FirstHill -Shot TestVaultDoor -Group DoorClose -VaultCloseView -LogicOnly` from the district folder. Use a new group for a repeat. Check `door camera` at frames 85 and 202. Both entries must start at 22 degrees and 0.975 zoom. Repeat without `-VaultCloseView` for 0 degrees and 0.450 zoom. The street camera should return to its original direction after each exit.

## Compare a pack fight from the playtest camera

Use `BellVault.cmd -Mode Pack -Weapon axe -CloseView` to play. From the repo root, record the same starting view with the automated player.

~~~powershell
$group = 'AxeClose' + (Get-Date -Format yyyyMMddHHmmss)
& 'Constantinople1150\District\Tools\Yard.ps1' -Windows $windows -FirstHill -Group $group -Shot VaultPack -VaultWeapon axe -VaultCloseView -Frames 570 -Width 1280 -Height 720
~~~

Check `vaultStartCamera yaw=22.0 zoom=0.975` in the report and `identity.close_view` in the contact reader. The same flag works on `Vault` and `VaultSolo`. `TestVault` always uses standard controls. Leave out `-VaultAngle` when matching the shortcut. An explicit angle overrides the initial bearing on the first frame. The rehearsal can still turn or zoom during the fight. The force drill already zooms in on the ready screen, so keep its original command for comparisons.

Make a second take without `-VaultCloseView`. Compare the actual damage events, then look at the hands, weapon head, trail and next warning from both angles. Check that you can locate the attacker even when the camera is close.

The pilot points at a creature’s feet. The ray can hit a different silhouette when two archers overlap. In an Emberblade test, both cameras showed a fire hit on archer 8 at frame 283. By 294 the close take had switched to archer 5. Use the same starting view, weapon and input settings for timing comparisons. Match the target and event before comparing poses.

## Stop the longsword on a shield

The offscreen drill uses the same inputs as a player. It rolls toward the waiting Sentinel beside the south column, closes and aims one heavy attack. The rest of the pack keeps moving. Let the swing leave the shield before judging how much of the recovery should be visible.

~~~powershell
$tools = 'Constantinople1150\District\Tools'
$group = 'Bind' + (Get-Date -Format yyyyMMddHHmmss)
& "$tools\Yard.ps1" -Windows $windows -FirstHill -Group $group -Shot VaultPack -VaultWeapon longsword -VaultBind -Frames 720 -Step 1 -Width 1280 -Height 720
$report = "Constantinople1150\District\Checks\Yard\$group\VaultPack\run.json"
$review = '.agents\skills\regia-combat-review\scripts'
python -B "$review\motion.py" $report --frame 69
python -B "$review\strike.py" $report --serial 6
python -B "$review\sweep.py" $report
~~~

In this revision the first blocked hit is frame 69, pulse 6. Look for `heavy met the shield` and the matching `event` row before using those numbers on another build. Use a separate `-LogicOnly` run to check that the Sentinel stopped the attack. Only a rendered take records the poses.

1. Compare the wind-up, stop, rebound and next guard at normal speed. Watch the leading elbow and the hand at the pommel. During the pause the flash stays where the sword first met the shield.
2. Read `elbow_cm` and `support_elbow_cm` relative to each shoulder. Fast motion at release is expected. A sudden reversal while the blade barely moves deserves inspection. Older takes have no second elbow measurement.
3. Compare the first `edge_mark_cm` and `flash_edge_cm` and review those images. These distances use the weapon axis and the intended mark. They cannot prove clearance across the entire shield.
4. Repeat the Keeper drill and inspect an ordinary cleave. Check that giving the arms more space at a shield left the free swing, damage and queued inputs intact.

For a reproduction, keep the camera and controls fixed. The reference take on `22a907c` held 14 damage at frame 69 but the lead elbow jumped 38.56 cm from 80 to 81. The hilt moved only 4.40 cm. A fixed pole loses its direction when the wrist, shoulder and pole line up. Carrying the elbow direction around the shoulder avoids that flip. Pulling the two hands apart to meet the target would also move them off the shaft.

For a late guard change, load the same overhead until the shield actually stops it. Keep the body behind the hilt using distance to the defender’s feet. The shield can travel much farther than a foot in one step. An earlier experiment used the shield point for the hips and visibly snapped the whole torso forward when the guard came down.

### Step inside the axe head

Record a second Pack take with the axe. Repeat with the mace. In a free fight, get close to a Sentinel with its shield up and start an overhead strike. Watch where the palm goes as the head comes down.

~~~powershell
$weapon = 'axe'
$group = $weapon + (Get-Date -Format yyyyMMddHHmmss)
& "$tools\Yard.ps1" -Windows $windows -FirstHill -Group $group -Shot VaultPack -VaultWeapon $weapon -Frames 570 -Step 1 -Width 1280 -Height 720
$report = "Constantinople1150\District\Checks\Yard\$group\VaultPack\run.json"
$hits = python -B "$review\strike.py" $report | ConvertFrom-Json
$hits.contacts | Where-Object { $_.target -in 'shield','breach' } | ForEach-Object {
    python -B "$review\strike.py" $report --serial $_.serial --text
}
~~~

- A held block turns the weapon back. A breach can carry it through the board and kill the defender. Check where the spark starts, even if the shield drops on the next frame.
- Watch the first grip change during the lift. The butt should emerge behind the hand as the head gets closer to the wrist. The hand can travel up to 28 cm along the wood, at most 5.5 cm per 30 Hz combat step. Hit pause stops that travel.
- Follow the hand through the next action, including a cancelled blow. On the axe, measuring against the straight line to the bit falsely reports a hand off the shaft. Use the recorded side axis. Extending the same slide to quick horizontal cuts caused an abrupt elbow turn in the first test. Keep those cuts as a control.

## Inspect a late defence

Use the [balance report](BellVault.md#contributor-checks) to find the loadout that changed. Record an automated fight with the same weapon, mode and delay. A 16:9 take at 30 Hz matches the test viewport. Choose a new group for each attempt.

~~~powershell
$group = 'Late' + (Get-Date -Format yyyyMMddHHmmss)
$tools = '.\Constantinople1150\District\Tools'
& "$tools\Yard.ps1" -Windows $windows -FirstHill -Group $group -Shot VaultPack -VaultWeapon spear -VaultDelay 8 -Frames 1380 -Width 1280 -Height 720 -Step 30
$run = ".\Constantinople1150\District\Checks\Yard\$group\VaultPack\run.json"
python -B .agents/skills/regia-combat-review/scripts/contact.py $run --focus incoming
~~~

Delayed films keep the camera fixed at its starting angle. The table shows changes to the automated player's requests, including presses that arrive during another move. Read each row with the action, hit and guard events. An input sent on a frame does not prove the player could defend on that frame. Verify the encounter result against the original trial. Use the reader's `samples` value with `-Samples` in place of `-Step` to capture a specific impact.

## Exercise the bindings

Use a new group and a development package containing the relevant input test. These are simulated events with scripted aim. Read the actual control edges in the report. To test a shield and a two-handed weapon, repeat the same run with the longsword.

~~~powershell
$group = 'Counter' + (Get-Date -Format yyyyMMddHHmmss)
$tools = '.\Constantinople1150\District\Tools'
& "$tools\Yard.ps1" -Windows $windows -FirstHill -Group $group -Shot VaultPack -VaultWeapon sword -VaultCatch -Width 1280 -Height 720 -Step 1
$folder = ".\Constantinople1150\District\Checks\Yard\$group\VaultPack"
python -B .agents/skills/regia-combat-review/scripts/contact.py "$folder/run.json" --focus parry --html "$folder/parry.html"
~~~

In **Guard timing**, look for a warning and then an open window. An enemy entering the line late can skip the warning. The rehearsal raises Q on the next frame. The remaining window then counts down against arrival. A successful parry costs no health and opens a counter. Read the heavy press and guard release against the actual critical strike. Deflecting an arrow can leave the archer well out of reach.

In **Guard contact**, inspect the first sample. The origin is the simulation point at chest height. For a sword, compare the two distances from the flash to each weapon. For a shield, the boss is the centre of the guard. A stationary flash should have zero drift even when the arms recoil. A distance to the attacking weapon is unavailable for arrows. A guard against two simultaneous strikes may show only the most recent pose.

To compare a release from a gamepad and a mouse, use the same pack shot with `-VaultWeapon longbow -VaultDraw` and repeat in a second group with `-VaultMouse`. Choose frame 50. The **Held sight** table counts trajectories, predicted contacts and trajectories crossing a guard. Check which enemies actually took damage in the subsequent frames. Keep the same resolution and compare the frame of release as well as the final health changes.

Read **Tip travel** on the exact parry frame. It joins the last attack sample to the defender's contact trace by attacker ID. A large jump can mean the stagger replaced the striking pose one frame too soon. Compare the approach, the pause, and the end of the recoil at normal speed. Fast weapons can move a long way between frames even with continuous motion.

## Inspect the joints

For an annotated parry and held guard see [Reading the Bell Keeper](BellVaultMotion.md). The [motion lab](../MotionLab/README.md) gives the local training procedure and its limits.

The rendered film test writes local centimetres to the same checked result as the combat events. The [motion reader](../../.agents/skills/regia-combat-review/scripts/joints.py) groups weapon poses by their start on the simulation clock. In the **Weapon path** drawing, the resident’s feet and the victim’s footprint are fixed at the selected frame. Check the photographs to see where they were before and after the blow. Use the table to distinguish a tip that flies over the head from a short stroke that reaches the shield.

For an ice lock, check the first and last frozen frames and the change in position of the feet, chest, eyes and both hands. These are the actual joints used by the effects. A natural thaw and a heavy shatter should both release the pose. Check the next warning for a full wind-up. A burn should travel with a moving victim. Missing pose evidence, including in a headless run, cannot establish that a pose is still.

### Check the attacker too

Use `--focus incoming` for the hit and `--focus guard` for a guarded blow. In a newer rendered take each hostile melee action has its own path. Compare travel from the first visible pose against the remaining sector and the distance between the two fighters. At impact inspect both the plan view and actual frame. The canine or pole can pass over the footprint without touching the chest. The action can also be interrupted before a pose is drawn.

The **Source** column uses the participants recorded when each fight starts. The weapon column describes a profile. For example the hound uses the axe profile for damage and its own jaw and tooth sounds. An old take without participant rows can only identify that source by number. Effects and sounds can continue after a foe falls.

## Visual study

The linked [gameplay excerpt](https://x.com/Phavorism/status/2134289311159992364) shows [Meng To's Alderford](https://x.com/MengTo/status/2134258391199690925). Times are approximate within the 90-second clip. These are observations and experiments for our own chamber. No footage, models or runtime code from the reference are needed.

| Moment | Observation | Experiment in Regia | Failure to look for |
|---|---|---|---|
| Opening bridge | A small warm figure moves against cooler water and irregular silhouettes. | Compare the hero at three pitches with a quieter frame edge and less permanent text. | The resident disappears behind scenery or overlays near the edge. |
| 0:19 | A bolt makes the water legible for longer than the flash. | Give the vault two shallow, visibly separate channels. Check the landing, the wet area, its neighbour and the dry gap. | A dry target takes a secondary hit or the same target is paid twice. |
| 0:28 | The initial fire burst leaves a much smaller flame while the next swing plays. | Let the largest flash decay quickly, then keep small embers on the burning victim. | Embers look dangerous after the last tick or hide an approaching tell. |
| 1:08 | The icy outline preserves the monster's pose after the flash. | Compare a slow against a short frost lock, including the return to motion. | The character resumes attacking while it still looks locked. |

The [VFX contact notes](https://github.com/MengTo/Skills/blob/main/agent-skills/game-development/game-vfx/references/contact.md) and [surface notes](https://github.com/MengTo/Skills/blob/main/agent-skills/game-development/game-vfx/references/surfaces.md) informed the choice of controls. The [rigging notes](https://github.com/MengTo/Skills/blob/main/agent-skills/game-development/character-rig/references/motion.md) suggest watching planted feet and equipment under motion. Use the [realism review](https://github.com/MengTo/Skills/blob/main/agent-skills/game-development/aaa-realism-persistence/SKILL.md) as a reminder to repeat the comparison under ordinary play conditions.

## Match feedback to a take

The 36-second *Combat at Game Speed* and the last 36 seconds of *From the Quay to the Bell Vault* use the same [Windows development build](BellVault.md#drive-through-the-cut) at `f31d567`. The source takes below are separate recordings at 1920 × 1080 and 30 fps with default tuning and simulated input. Every range includes both endpoints. Count from zero. In the one-minute edit, subtract 720 before looking up a combat frame.

| Video frames | Native recording | Native frames | Moment to check |
| --- | --- | --- | --- |
| 0–173 | Longsword, `VaultSolo`, `-VaultForce -VaultAngle Left` | 21–194 | Roll on 50, light on 75, heavy on 105 |
| 174–323 | `TestVault` | 81–230 | Two targets on 131 |
| 324–434 | Staff, `VaultPack` | 72–182 | A rising shield on 126 |
| 435–557 | Axe, `VaultPack` | 204–326 | Inside the Sentinel’s guard on 257 |
| 558–668 | Mace, `VaultPack` | 420–530 | The second archer on 491 |
| 669–755 | Sword, `VaultPack`, `-VaultCatch` | 429–515 | Long step on 463 |
| 756–869 | Emberblade, `VaultPack` | 105–218 | Fire and two ordinary cuts on 142 |
| 870–977 | Same Emberblade take | 249–356 | Glancing fire on 283 |
| 978–1079 | Same `TestVault` take | 549–650 | Victory on 617 |

For this edit use 840 frames for Solo, 1,080 for TestVault, 720 for the sword and 570 for the other Pack recordings. Use `-VaultCloseView` for every Pack take. To recover the native frame, add the offset from the start of the row to the native start. At 30.0 seconds in the shorter edit, video frame 900 is 30 frames into the glancing blow, so inspect 279 and step forward four frames to the hit. The split-screen replays have their own clocks. Use the frame number printed above each side.

The longer edit opens with fixed views of the quay, workshops and Fig Court. The well changes from daylight to dusk in a cut between `FigViews` and `FigDusk` at `TheWell`. The approach at video frames 657–719 comes from frames 21–83 of `TestVaultDoor -Night -Mix`. Each scene has its own game audio. These are separately recorded locations. To test whether the walk connects, use the [route from home](BellVault.md#first-run).

## Record a decision

Name the package revision, input source, weapon, encounter, language, camera, tuning and the first frame where the result differs. Include what you could actually see or hear, the proposed change and the observation that would make you undo it. Record which neighbouring case still works. Keep the previous recording so another contributor can disagree using the same evidence.
