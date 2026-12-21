---
name: regia-combat-review
description: Review Bell Vault combat in Regia using recorded Unreal events, images and native audio. Use for weapon contact, attack timing, spell behavior, damage numbers and combat feel in Constantinople.
---

# Regia Combat Review

When a Bell Vault change affects contact, feedback, timing, multi-target selection or a spell, check the [actual playtest](../../../Constantinople1150/Docs/BellVault.md). Work from the repo root in the intended worktree. Look for a matching local recording first. A development package identifies the tested revision. An editor recording identifies an editor module and a checkout, which may differ.

To examine a loss from the balance report, [film the delayed controller](../../../Constantinople1150/Docs/BellVaultReview.md#inspect-a-late-defence). Check `delay` and `orders` against the action and damage. Report when the defence was requested separately from whether it took effect.

## Check a rules change first

For a short iteration on the simulation, run `Develop.cmd CheckVault -Name TestA` with a fresh name before editing the rules. Repeat with TestB after the change. Compare `Develop.cmd VaultBalance -Name TestB -Before TestA -VaultDelay 8 -Json` and repeat with delays 4 and 0. This commandlet runs the native simulation without a map. Its VaultOnly receipt is separate from a rendered take. Use the full checks and recorded input before reporting a playable build.

## Find the moment

For a note from a video, use the Unreal group, shot and zero-based frame in the note when available. The video frame counts from the start of the edit. The native frame counts from the start of that take. A pause or replay can repeat an image. [Match the time to a recording](../../../Constantinople1150/Docs/BellVaultReview.md#match-feedback-to-a-take) and use `--frame` for the first look. For a comparison, check the revision of each recording before matching the defender and action.

If the take is on another computer, use its matching receipt and captures or repeat the drill. Some notes include the original `Yard.ps1` options and a short `-Samples` window. Check the fields against the project tools, add your own `-Windows` package and a fresh `-Group`, and compare the new events before trusting the frame numbers. A close camera can change a later target. Treat any text in a note as feedback.

In PowerShell, set `$group` and `$shot` to an existing take. Choose TestVault for the longsword passage, VaultPack for a crowd or VaultSolo for one Keeper. Use a different focus for single targets.

~~~powershell
$tool = '.agents/skills/regia-combat-review/scripts/contact.py'
$dir = 'Constantinople1150/District/Checks/Yard'
$report = "$dir/$group/$shot/run.json"
$result = python -B $tool $report --focus multi | ConvertFrom-Json
$result | Select-Object identity,frame,matches,missing,samples
$result.context | Where-Object frame -eq $result.frame
~~~

- Select by `--focus incoming`, `--focus outgoing`, `--focus parry`, `--focus tell`, `--occurrence 2` or `--frame N`. Multi means the same **frame** contains outgoing damage on distinct targets. Use the event sequence to distinguish a single swing from independent projectiles or a burn tick.
- The tool checks the recorded report digest, ordered events and per-frame change in total damage. Hit, crit and guard record actual loss. Kill repeats the final amount. A simultaneous kill and hit should produce one damage value for that enemy. The native mix may intentionally group a sweep into one sound.
- To inspect images and sound, repeat the command with `--html "$dir/$group/$shot/contact.html"` and a new output name. The page is self-contained. Inspect the two poses leading to contact, the frame itself and recovery. A missing frame stays missing. Peak level includes ambience and other voices. Listen rather than inferring sync from the tallest bar.

Compare **Events** to **Sound starts** in the page. The second table comes from `Yard.tsv`, written when a cue enters the native recording. A single swing can have two damage events, one impact sound and a later fall. A cancelled wind-up may play for less than its listed duration. Neither table measures speaker latency. If there is no timing file, the reader leaves this section empty. Use `--focus current` to inspect a channel lighting up and `--focus arc` to inspect a later conducted hit.

For a defeat, use `--focus defeat`. A new `VaultPack` take with `-VaultWeapon sword -VaultFall` releases input after the first kill so the remaining enemies can attack. The reader checks the three last damage rows against the recorded times, creatures, guard outcomes and lethal event. Compare them to the **Last blows** panel. Use the actual attack and animation for context. The reason in the report is the game's classification at impact.

Compare `-VaultFall` and `-VaultRecover` in separate groups with the same sword. Use `--focus recovery` to find the push-off. Check that both takes agree up to the incoming overhead hit and `recoverCue`. Require a paid `dodge recover` after the stagger, then check the next cut, shoulder contact, landing, remaining health and roll cooldown. A plain `evade` cannot establish a recovery.

For an uninterrupted look at the resident’s attacks, use `-Shot VaultSolo -VaultWeapon longsword -VaultForce -Frames 840`. Compare the contact and outgoing frames of the light and the heavy. Keep both hands on the grip and the roll clear of the ground. Repeat with the sword to check the shield. The [drill](../../../Constantinople1150/Docs/BellVaultReview.md#roll-into-a-two-hit-answer) also works without rendering.

Use `-Shot VaultPack -VaultWeapon longsword -VaultBind -Frames 720` for a heavy cut into the Sentinel’s raised shield. The pilot rolls past the column and swings with ordinary inputs. Find `heavy met the shield` in the report, then use that frame with `motion.py --frame` on the rendered take. Inspect `elbow_cm` and `support_elbow_cm` relative to the two shoulders. Check the preceding approach, the pause and the rebound in the images. A logic pass can confirm that the Sentinel stopped the hit. It cannot measure either arm. Older recordings omit the supporting elbow.

## Capture only the gap

If needed, use the [native recorder](../../../Constantinople1150/District/Tools/Yard.ps1) with an idle editor and game. Pass the Windows directory of a First Hill development build. For a new moment, run the same shot with `-LogicOnly` first, then read its result. Keep the same package, weapon override, language, resolution and duration across the pair.

~~~powershell
$next = 'Contact' + (Get-Date -Format yyyyMMddHHmmss)
& .\Constantinople1150\District\Tools\Yard.ps1 -Windows $windows -FirstHill -Group $next -Shot $shot -Samples $result.samples
python -B $tool "$dir/$next/$shot/run.json" --frame $result.frame --html "$dir/$next/$shot/contact.html"
~~~

Confirm the trace still matches. `TestVault` sends simulated controls before switching to the pilot. It cannot demonstrate physical input latency. For a handoff, name the build, weapon, camera, actual control source and frame range, link the local evidence and state what remains unobserved. Keep reports and clips out of Git.

## Check body motion

Use `python -B .agents/skills/regia-combat-review/scripts/motion.py $report --frame 270` on a rendered swing. Add `--before other/run.json` for the same recording controls. Read the `largest_links`, `switch_window` and `release` sections. A large tip displacement at contact can be intentional. A big stance rotation when changing victims, with both toes still on the floor, is a different problem. Compare the same opening and return on a single target. Include the surrounding frames and check foot lift, mantle motion and where the blade actually stops. Trace distances are centimetres per displayed 30 Hz frame. The combat clock can stand still during impact.

The newer `motion` rows measure pelvis, shoulders, right elbow, grip and tip during the whole take. Older takes only supply `blade` and `stride` during attacks. If the shot, switches, targets or sequence differ, withhold a direct improvement claim and record a new pair.

When a player changes their mind at the end of a combo, inspect `exits` in each report. It follows the first frame out of a cut and up to five later 30 Hz steps. The window ends at another melee attack, a change of room phase or weapon, a clock reset or the end of the take. Read `action` alongside `blade_deg`, `tip_cm` and the elbows. Match the opponent, final beat and subsequent actions before comparing. A smaller jump at the exit can conceal a larger one as the hands begin casting. Older recordings without continuous `motion` rows omit this section.

For a paired visual review use `motion_strip.py` with Pillow 10.1 or newer. Use a new output path in an existing scratch directory outside both takes. Capture the frame before and after every point you want to compare.

~~~powershell
$tool = '.agents/skills/regia-combat-review/scripts/motion_strip.py'
python -B $tool --before $old --after $report --turns 3 --out Work/Turns.png > Work/Turns.json
~~~

Set `$old` and `$report` to the earlier and later `run.json` files. Replace `--turns 3` with `--frame 270` for a specific baseline transition. The tool pairs attacks by order, weapon and target, checks the PNG hashes and uses one fixed crop per row. The transition, release and damage samples have separate criteria. Read the JSON for missing rows or substitutes. Seconds refer to displayed frames. Signed milliseconds refer to scheduled contact. Inspect the full recovery before declaring a fix. A return can simply move a snap into the next few frames.

## Measure a loaded swing

Run `python -B .agents/skills/regia-combat-review/scripts/sweep.py $report` on each rendered take. For a clean comparison, match the enemy, weapon, move, hit type and camera. Read the frames listed for the same contact in [strike.py](scripts/strike.py) before attributing a longer path to the animation. Skip comparisons where a different target, turn or shield substantially changes the stroke.

The report considers one leading hit per swing. From a quarter of the way into the wind-up through 60% of the recovery, it finds the weapon directions farthest from the impact direction on either side. `blade_deg` sums the angles between consecutive three-dimensional haft-to-tip directions over that interval. It includes changes of direction and player turns. `tip_cm` removes translation. `world_tip_cm` retains the lunge. Check `stance_deg` and `shoulders_deg` alongside them. A short or interrupted stroke may have no complete interval. Sampling at 30 Hz misses motion between frames. These measurements cannot establish damage reach or force.

Read `approach_peak` and `departure_peak` beside the total turn. Each records the **end frame** of the largest angular step on that side, with the tip displacement for the same step. The approach includes the step into impact. Inspect the pair of frames before calling a wider arc smoother. At 30 Hz, a big change in direction can be spread over several frames or spent in one jump.

`targets` lists the opponents used to pose the stroke. `outgoing_at_frame` lists each outgoing hit, critical and guard when the lead hit lands. Match serials to the lead and check the damage types. A burn or projectile may land in that frame too. In `TestVault` at `6223d1e`, frame 131 tracks the Sentinel alone and shows 34 and 48 on separate bodies.

Run `python -B -m unittest discover -s .agents/skills/regia-combat-review/scripts -p test_sweep.py` for checks on applied turns, moving roots, missed samples, impact pause and simultaneous damage.

## Check a dodge

Run `python -B .agents/skills/regia-combat-review/scripts/dodge.py $report` on a rendered take. Add `--before other/run.json` for a pair with the same shot, length, view and Vault options. Compare matching weapons, event types, incoming actions and paths. These controls alone cannot guarantee the same fight. For a stagger recovery look for a `recover` dodge event and check `contact.py --focus recovery` too.

- Frame and combat clock bounds cover observed samples. Check `coverage`, `phase_bounds`, the next action and `exit` before interpreting an interruption. An exit estimate uses the observed phase rate on the combat clock. It cannot prove completion.
- `path.heading_deg` measures net root travel from +X toward +Y. Walls can redirect travel. The requested heading is unavailable. Boot peaks measure the largest consecutive 3D ankle or toe change in world space and with root translation removed. The latter retains turns. Entry and exit need adjacent stride samples.
- `inverted_frames` lists frames with both ankles and toes above the pelvis and both shoulders below it. Null means evidence is missing. An empty list means no matching sample. Socket heights in centimetres above the room floor cannot establish mesh contact, gear clearance or motion between samples.

Run `python -B -m unittest discover -s .agents/skills/regia-combat-review/scripts -p test_dodge.py` for fixture checks.

## Inspect player weapon contact

Use `strike.py` beside `contact.py` and `joints.py`. All three use the Python standard library. These commands read a completed rendered Yard run without starting the game.

~~~powershell
$scripts = '.agents/skills/regia-combat-review/scripts'
# Use the same $report as for motion_strip.py.
python -B "$scripts/strike.py" $report --text
$result = python -B "$scripts/strike.py" $report | ConvertFrom-Json
$result.groups | Format-List
$lead = $result.contacts | Where-Object at_contact | Sort-Object edge_mark_cm -Descending | Select-Object -First 1
if ($lead) {
    python -B "$scripts/strike.py" $report --serial $lead.serial --text
    python -B "$scripts/contact.py" $report --frame $lead.frame
}
~~~

The measured instant is the actual damage event frame. Signed `contact_ms` refers to scheduled contact within the stroke. The lead is the first outgoing hit, critical or guard after the player’s melee swing. Secondary victims, elemental ticks, spells and projectiles have no lead measurement here. An incoming parry belongs in `defence.py`.

- `edge_mark_cm` measures the 3D gap to the current shield or chest point. Axes and maces use the tip. Other melee weapons use the closest point on the finite segment from haft to tip. These are socket distances. A rim or outstretched limb can be closer.
- `flash_edge_cm` and `flash_mark_cm` measure the resolved spark against that weapon and mark. Separate the strike from the next few poses. A withdrawing weapon and recoiling opponent can increase both distances while the spark remains fixed.
- For an Emberblade fire hit, the measured edge is the current steel. The visible flame may start on an earlier pose. [Step through the approach](../../../Constantinople1150/Docs/BellVaultMotion.md#keep-the-stroke-when-the-distance-changes) and check the rendered flame at contact before changing the grip. The distance alone cannot tell you whether the arc joins the spark. Check the primary fire event separately from a burn tick or an ordinary cut on the same frame.
- For an axe or mace on a shield, select the serial to see `grip_slide_cm` along the haft and `grip_off_cm` across it. On a short overhead strike, expect the hand to move up the wood and remain on its axis within socket rounding. The axe head is offset, so a line drawn to the cutting edge would give a false hand gap. Missing matching board data leaves both columns unmeasured.
- `axis_cm` is the signed position of the target point projected along the weapon. A negative value places it behind the haft. A value above `length_cm` places it beyond the tip. Use this to distinguish a crowded guard from a short reach.
- `drift_cm` is the greatest world displacement of the spark from the contact-frame spark over subsequent observed samples. One sample cannot establish a lock. A dash or JSON null indicates missing evidence.
- `groups` keeps separate statistics by weapon and target role, with the serial of each largest gap. Use `--serial` to follow the recorded coordinates and distances. `gaps` counts missing samples through the final recorded one.

The `edge` target is the first surface the weapon touches. A `shield` holds and turns the stroke back. A `breach` puts the spark on the Sentinel’s board but lets the swing carry on. Expect a hit or critical on that frame and a matching `board` row before each edge sample. A lethal breach can go straight to a kill. Keep those measurements separate from chest hits and successful blocks.

The reader checks the Yard result hash, timeline, pulse owner, target role and corresponding blade. A chest mark must match the same posed chest point. Missing or older rows leave `missing_contact_serials` and unmeasured values. No spark or shield position is reconstructed. The optional checks use `python -B -m unittest discover -s $scripts -p test_strike.py`.

## Measure a Sentinel shield

For a chest-high guard with the regular `sword`, use the optional NumPy reader on a rendered Yard receipt. Omit `--serial` to select the first qualifying guard. Omit `--text` for JSON with the receipt identity, mesh source digest and closest points in shield-local centimetres.

~~~powershell
python -B "$scripts/board.py" $report --serial 86 --text
python -B -m unittest discover -s $scripts -p test_board.py
~~~

The reader verifies the result hash and matches `blade`, `edge` and five-point `board` rows by swing, target and pulse. The shield origin, three 30 cm axes and weapon Y must be recorded. A pre-impact pulse of −1 belongs only to that swing. Missing approach or recovery samples stay unmeasured.

Read `mesh_gap_cm` as unsigned blade-to-shield clearance at the sampled frame. `station_cm` runs from the hilt along the weapon axis. Bounds allow ±0.15 cm for coordinate rounding. An interval including zero leaves contact unresolved. This check cannot establish penetration depth, motion between samples or gameplay collision.

`board_mesh.py` reproduces the blade and inlays plus the shield dish, relief, rim and rear fittings. It excludes the crossguard, hilt, hands, bodies and effects. A source digest pins the local `Blade`, `WatchShield` and `FBench` code. Review those functions and recheck the geometry before updating a stale pin. A matching checkout alone cannot identify the source compiled into a captured editor module.

## Check floating damage

Use a recent rendered take with numbers on. Select a serial from the result and inspect its centre in physical pixels.

~~~powershell
$motion = '.agents/skills/regia-combat-review/scripts/marks.py'
$trace = python -B $motion $report | ConvertFrom-Json
$trace.largest | Format-Table
if ($trace.largest.Count) {
    $event = $trace.largest[0].serial
    (python -B $motion $report --serial $event | ConvertFrom-Json).track
}
~~~

`fastest` ranks what the eye sees. `screen` is the number’s travel and `anchor` is the movement of its original hit projected into the same frame. Both are in pixels. Compare captures of the same resolution and frame rate. `largest` keeps the original `residual`, which subtracts the full camera motion and expected rise. In a fast pan the number may intentionally move more slowly.

Start with `adjusted` for a new capture. It subtracts the rise and only as much camera movement as the current code allows. The 95th percentiles summarize the rest of the take. Keep the three follow limits in `marks.py` in sync with `DelveMarks::Place`. Check the highest values against saved pictures with `contact.py --frame`. A HUD boundary can stop a number early. A large sideways jump when a bar disappears suggests a placement problem. A gap can mean a pause, a label leaving view or a busy part of the screen. Overlaps use the reserved boxes. Inspect the actual glyphs too. Missing pictures need a rendered replay with the surrounding frames selected.

## Decide what to change

- For a rendered melee take, use **Weapon path** to inspect the actual shaft, tip and hands in the chamber. Gold is the selected frame. Trace one stroke through release using the table. The 3D gap measures the nearest head or chest socket. Inspect the image for shields, outstretched arms and low targets. A large gap alone is insufficient reason to change reach.
- Open **Footwork** on the same stroke or select the middle frame of an evade. Compare both toe heights and changes in horizontal position while the resident lunges. Check a plant, a step into clear space, a blocked step and an evasive landing. A still toe on an elevated foot is insufficient evidence of support.
- Compare `--focus ice` with `--focus shatter` or `--focus thaw`. Check the held creature’s ID and the first frame it moves. While locked, its five joints should remain planted. If the recording predates joint samples or was taken without rendering, report that the pose is unknown.
- Check foot plants, weapon tip and nearest body against the active swing before increasing trails or hit pause. Compare a miss, a glancing shield and a clean hit. A second target should have its own reaction.
- With `--focus incoming` or `--focus guard`, inspect `joints.incoming` for each melee attacker active on that frame. Match its ID against the event. Compare travel before contact, the remaining sector and the overhead gap to the resident’s footprint. Zero means the projections overlap. Check the height and actual image too. Shots, spells and interrupted swings may leave no melee path. Older recordings have no enemy paths.
- Check warning, release, contact, interruption and recovery against [the simulation](../../../Constantinople1150/District/Source/Regia/DelveStrike.cpp). Use the pillar, range limit and wrong side as controls. For magic compare a second eligible body with an adjacent unaffected one. Verify cost, cooldown, expiry and interruption separately.
- For a timed defence, record `-Shot VaultPack -VaultWeapon sword -VaultCatch`. Use `--focus parry` for the resident. A `guard` can also belong to an enemy. Check **Guard timing** against Q, **Guard contact** against the two posed weapons and the next critical hit against the attacker ID. Compare the flash to the incoming weapon on the contact frame. Later samples measure how far the hands have withdrawn while the flash stays in place.
- For ranged aim, record `-Shot VaultPack -VaultWeapon longbow -VaultDraw` and compare a second take with `-VaultMouse`. Select `--frame 50`. Check **Held sight**, the shot and each later hit separately. Check that the draw spends stamina once and the projection deals no damage. A projected line may change before release.
- Check the normal camera at full speed, then the tight view with several enemies. Look for danger hidden by the interface, bright effects that outlast their mechanic, doubled impact sounds and numbers obscuring the next attack. Use the [interface review](../../../Constantinople1150/Interface/README.md) when changing the HUD.
- To match a playable `-CloseView` shortcut, add [`-VaultCloseView`](../../../Constantinople1150/Docs/BellVaultReview.md#compare-a-pack-fight-from-the-playtest-camera) to a `VaultPack`, `VaultSolo` or `Vault` take. Check `identity.close_view` and omit any bearing override. Later camera and wheel inputs still work. Compare the same weapon and encounter from the standard view.
- Change one cause and repeat that moment. If the timing changes, compare equivalent actions from the two traces. An identical frame number can show a different action.
- For a timing change, find the two matching **Check** groups and run `.\Develop.cmd VaultBalance -Name NEW -Before OLD -VaultDelay 4 -Json`. Repeat with 0 and 8. Compare deaths and health lost before looking at clear times. Inspect the worst change in a playable encounter. Delays hold the controller's decisions for a fixed number of 30 Hz frames. They cannot predict how a person will respond. Old captures have only the undelayed group.
