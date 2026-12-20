# The Bronze Yard · hands, feet and weapon contact

Use [the native combat study](BronzeYard.md) to judge a pose at the instant it lands. The most useful comparison is often three frames before the strike, the first impact frame and three frames after it. A gap on recovery is natural. A wrist that jumps between those samples usually indicates a grip or animation transition problem.

## Rehearse a bash in F7

1. Equip **Warden** and select **Warden** as the trainer for a kite shield on each side. Enter **F7** from gear, pause with **Space** and go to the beginning with **Home**.
2. Use the arrows to select **Bash**, **Block**, an opening gap of **115 cm** and an orbit near **90°**. Use the opposite orbit to inspect the inside of the shield and the leading knee.
3. Advance to about frame **40** with **Shift + .** for twelve frames and **.** for one frame. Use **,** to reverse. [The study](../District/Source/Regia/YardStudio.cpp) queues the action at tick 12 of its 120 Hz replay. The 225 ms contact follows 27 simulation steps after the action starts. Look for the first registered impact. The opponent should yield after the bosses touch.
4. Repeat at **135 cm** and **155 cm**, then switch the reply to **Still**. Try an attacking buckler, round shield, staff and longsword. Choose **Duelist** to face a buckler, **Breaker** to face a longsword. Change equipment outside the study and reopen it. **S** records the settings and playhead. **L** replays them against the currently equipped kit.
5. On a two-handed shove, check whether the short grip stays behind the guard of the longsword. The longer wooden shafts permit a wider grip. Look through the gap between the two fists for the opposing boss. A kite point should clear the skirt when the wearer plants the forward foot.

The opening gap is measured between the two fighters' feet **before** the lunge. The [controller](../District/Source/Regia/YardTrainer.cpp) advances a melee bash by about 22 cm and enforces a 94 cm minimum distance. For stationary opponents away from walls the three suggested gaps should land at about 94, 113 and 133 cm. A 165 cm opening usually puts a stationary target beyond [the 137 cm bash reach](../District/Source/Regia/YardStrike.cpp). Use that as a miss comparison. The motion follows the gameplay decision. Mesh overlap by itself awards no damage.

## Check the axe and mace

Watch a light swing against a still Breaker with the guard down, then swap sides. On an exposed arm, look for the beard of the axe or a mace flange at the sleeve. A haft brushing the sleeve while the head passes behind it was an error in the original pose. The corrected grip draws the hand back and moves the broad axe outward near full extension. The change leaves shield poses, heavy strikes, damage and hit timing alone.

The pose comparison used the two fighter roles at 94, 113, 127 and 139 cm of separation at impact. These are distances **after** the lunge. All 16 exposed light strikes touched the cloth in that stationary check. The 240 heavy, guarded or shield-equipped controls kept their original bone and gear transforms. Moving and recoiling targets can still separate from the striking surface. The first HUD update can already show recoil, so check the preceding frame too.

## Compare the same swing from three angles

`Player` keeps the game's shoulder camera. `Ringside` shows both fighters from the weapon side, including their footing. `Contact` looks down toward the defender's sleeve at close range. The high camera returns to the side as the fighters move apart for archery. Both review cameras keep the visitor on the left. They run in the offscreen recorder only.

For a short inspection, record the first four weapons. Keep the native 30 Hz clock and compare the numbered frames around the first loss of health. The same cameras can follow a complete `Duel` or a `Guard` exercise. Give each angle its own group.

```powershell
$yard = '.\Constantinople1150\District\Tools\Yard.ps1'
$package = '.\Constantinople1150\DistrictBuildDevBasin\Windows'
foreach ($angle in 'Player', 'Ringside', 'Contact') {
    & $yard -Windows $package -Shot TestGear -Frames 240 -Step 1 -Clean -View $angle -Group "Observe$angle"
}
```

The recorder requires the game to acknowledge an alternate camera in `result.txt`. Compare the numbered action rows, health and range for each recording. The viewpoint affects stereo position and level. For a chaptered movie covering all weapons, use `.\Develop.cmd Film -Cut Armory -View Ringside -Name SideWeapons` with an imported editor build or add `-Windows` with a current package. A camera change always requires recording new frames.

## Check the moving camera

With the current editor module and district imported, run these commands from the repository root. The [film guide](BronzeYardFilm.md) covers setup and frame output.

```powershell
$yard = '.\Constantinople1150\District\Tools\Yard.ps1'
& $yard -Shot TestAI -Frames 210 -Step 1
& $yard -Shot Spell -Frames 240 -Step 1
```

- **TestAI** shows a sidestep around frames 48–54 and a sword against a two-handed guard around 79–82 in the reference take. Use the current event log to locate the actual parry if AI timing changes. Watch the pommel pass the helmet, the two blades meet, and the attacking hand recoil. In a live duel, press **Q** to check the other shoulder.
- **Spell** shows a blue draught around frame 207. The hand and bottle should tip together, with the neck at the lower lip. Look for the wrist clearing the chin on approach. The warmer side of the bottle should be visible beside the helmet.

## Reference measurements

These are sampled development measurements from the native [poses](../District/Source/Regia/YardPose.cpp) and [equipment](../District/Source/Regia/YardForge.cpp). The independent geometry check used the Wayfarer and Tavern skeletons. The built-in study provides visual review. It does not report millimetre clearances.

| Mark between feet | Right shoulder, original → revised | Left shoulder, original → revised |
| --- | ---: | ---: |
| 94 cm | 4.6° → 33.1° | 88.2° → 62.8° |
| 128 cm | 2.4° → 31.1° | 86.6° → 60.0° |
| 158 cm | 9.5° → 23.6° | 80.9° → 68.1° |

For the angle check, sample a Warden heavy cut against a fully raised Breaker guard. In [the settled gameplay view](../District/Source/Regia/Yard.cpp) at 16∶9, the eye is 257 cm behind the attacker, 184 cm to either side and 174 cm high. Aim at 49% of the distance between the fighters, 96 cm above ground. Use a horizontal field of view of 68°. Project the two `right` to `tip` socket lines into pixels. For their unit screen directions **u** and **v**, the acute angle is `acos(abs(dot(u,v)))`. This isolates blade alignment from camera lag, hit shake and foreground occlusion. The orbit in F7 uses a different lens and target.

For the surface check, sample the first bash contact against a held guard with no movement or impact impulse yet. Place the fighters face to face at 94, 106, 118, 129 and 137 cm. For each attacker role, test each of the three shields plus staff and longsword against each of the three defending shields. Transform the mesh vertices into one frame, cast rays parallel to the attack axis toward the opposite mesh and repeat in reverse. The smallest forward translation to close the gap across these 150 samples was approximately **0.3–1.9 mm**. Sampling vertices can miss an edge crossing. Also watch the forearms, moving cloth, oblique approaches and interrupted actions in play.

A steeper kite angle alone cleared the knee but let the two pointed rims overlap. Rolling the point outward kept the crest near the same height and freed the knee. A wider sword swing improved the silhouette but reached the arm limit too early. Bringing the hand across the center and keeping the pommel ahead of the brow produced the angles above.
