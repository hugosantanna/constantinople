# Vines Lane · ManganaHome

The player lives above a working bakery on Vines Lane in Mangana. The bed allows rest. In [Crypt Expedition](CryptExpedition.md) the upstairs chest holds secured treasure and weapons. The shop door opens onto the way to St George. The original Mese bakery and boat case keep their own locations.

## Entrances and saves

Launch the First Hill executable normally, or use -ManganaHome, to enter the loft. R returns to the loft while exploring. The resident profile uses Saved/ManganaHome. There is no story journal, mandatory boat arrival or spectral street patrol. Residents go home and shutters close at night. Use an explicit -GroveNight for the old haunted street study.

Use **CryptExpedition.cmd** for persistent loot. Press **I** upstairs to change gear. This mode opens the generated dungeon at the same threshold and takes you home after extraction or defeat. Its chest is stored separately from the street preferences.

For ordinary practice, follow [the walking route](StGeorge.md#getting-there) or press **Y** to reach the undercroft. **E** or gamepad **A** at the vault door opens [Bell Vault practice](BellVault.md). **B** on the keyboard leaves you where you entered. **Y** reverses the earlier shortcut. The practice kit and iron stay in the room. At the bed, **E** or gamepad **A** advances the [street week](StreetWeek.md) by one day.

The archived menu uses -Arrival to begin a case and -DistrictWalk alone to continue a case in its own FirstHill profile. Its temporary daylight tours use -DistrictWalk -NoYardSave. -BellVault still opens the combat prototype directly.

## Positions in the city

Use metres here, centimetres in Unreal. Spawn and door elevations are floor values. The bed and chest centres also use their floor elevation. Allow for the character capsule when placing a player.

| Target | X | Y | Z |
|---|---:|---:|---:|
| Upstairs spawn | 286.31708 | −398.36401 | −14.87600 |
| Bed | 286.24622 | −400.70936 | −14.87600 |
| Chest | 288.38091 | −399.28806 | −14.87600 |
| Door sill | 288.31052 | −400.81500 | −18.06200 |
| Vault approach | 314.36913 | −546.76700 | −24.40000 |
| Vault threshold | 309.26538 | −554.03378 | −24.40000 |

The starting yaw is 31.918 degrees, equivalent to −328.082 degrees in the generated header. Step back and left for the bed. To leave, follow the runner to the stairs. Descend toward the shop, walk around the counter and use the door. Turn left, pass the gardener and the widow, then turn right along the parapet. Beyond the arch, cross the orchard court and turn squarely into the lead-roofed porch before descending the south stair. The sampled route passes the two frontages about 15 m and 28 m into the walk. It measures 263.62 m from the bakery sill to the vault threshold, or 566.84 m for a round trip from the loft. These distances describe the game.

## Evidence and interpretation

This household, its address, hanging sign, occupants and furnishings are inventions for play (E). A home above a working bakery goes against a [tenth-century rule of the city](HISTORICAL_SOURCES.md#inside-the-bakery). The oven and work sequence follow the [existing shop study and its comparative sources](HISTORICAL_SOURCES.md#mese-and-bakery--18-december). They keep the form of that study. The later changes to the Mese shop were not made here. The three characters use the kneading and bread exchange performances from that study, with new positions and a smaller shop. No evidence places a bakery at this plot in 1150.

The [monastery of St George](https://www.thebyzantinelegacy.com/georgios-mangana) and the [Mangana palace and gardens](https://www.thebyzantinelegacy.com/palace-mangana) supply historical context. Constantine IX was buried at the monastery in 1055. The playable entrance now lies in the [invented southern approach](StGeorge.md) of the monastery study. The older grove remains accessible in the separate study. The [burial ground and underground chambers](ManganaGrove.md) are fictional. Keep them distinct from the imperial burials. [Vryonis, section 4](https://macedonia.kroraina.com/en/svp/svp_3.htm) identifies a stretch of bakers along the Mese farther west. Sources checked 20 December 2026. All geometry and activity here are original.

This First Hill overlay includes the shop, two neighbouring homes, the church, terraces and undercroft. Check [the moving doors](ManganaFronts.md) separately from the fixed collision geometry. The full city and the protected landmark register are unchanged.

## Reproduce the check

After a full district bake, run these commands from the project directory.

~~~powershell
python -B -X utf8 District/Tools/campaign.py
python -B -X utf8 District/Tools/campaign_integrity.py
python -B -X utf8 District/Tools/home_check.py
~~~

The geometry check reads the emitted visit paths and casts against the exported collision meshes. It checks the two neighbours and their order, the timing of the exchange and the height of the worktops. Review the hands and animation in Unreal. If the house moves, regenerate the native spawn with `home_check.py --headers` after the campaign bake, then recompile. Generated positions and the summary live in District/Checks/Campaign/ManganaHome.json and HomeCheck.json. HomeWalk and HomeDusk follow the shop, lane, stair and vault approach in both directions. They share the last approach with AbbeyDescent so the walk lines up with the porch between the two jambs. Only the first stop is a teleport. HomeViews is the separate photographic inspection.
