# Vines Lane · ManganaHome

First Hill now has a two-storey house at the Cypress street frontage. The bed, storage chest and street door are physical objects. Use the centres below for targeting. Rest, storage and permanent loot remain separate work. The original Mese bakery and boat case keep their own locations.

## Entrances and saves

Launch the First Hill executable normally, or use -ManganaHome, to enter the loft. R returns to the loft while exploring. The resident profile uses Saved/ManganaHome. There is no story journal, mandatory boat arrival or spectral street patrol. Residents go home and shutters close at night. Use an explicit -GroveNight for the old haunted street study.

Walk to the burial garden, or use **Y** to approach the grove. **E** or gamepad **A** on the porch opens [Bell Vault practice](BellVault.md). **B** on the keyboard leaves you where you entered. **Y** reverses the earlier shortcut. The practice kit and iron stay in the room.

The archived menu uses -Arrival to begin a case and -DistrictWalk alone to continue a case in its own FirstHill profile. Its temporary daylight tours use -DistrictWalk -NoYardSave. -BellVault still opens the combat prototype directly.

## Positions in the city

Use metres here, centimetres in Unreal. Spawn and door elevations are floor values. The bed and chest centres also use their floor elevation. Allow for the character capsule when placing a player.

| Target | X | Y | Z |
|---|---:|---:|---:|
| Upstairs spawn | 262.61270 | −43.25298 | −12.37982 |
| Bed | 261.02409 | −44.97983 | −12.37982 |
| Chest | 263.56829 | −45.30241 | −12.37982 |
| Door sill | 262.51568 | −46.41080 | −15.56582 |
| Crypt approach | 224.00000 | −123.76000 | −12.42000 |

The starting yaw is −8.964 degrees. The bed is on the right. Walk toward the end of the runner and turn left around the stair rail. Descend toward the shop, then walk along the open side of the counter. Turn left as you leave. Follow the bend past two occupied houses before the cypresses. The sampled route passes their front doors about 12 m and 29 m into the walk. It measures 127.08 m from the bakery sill to the crypt threshold, or 293.75 m for a round trip from the loft. These distances describe the game.

## Evidence and interpretation

This household, its address, hanging sign, occupants and furnishings are inventions for play (E). The oven and work sequence follow the [existing shop study and its comparative sources](HISTORICAL_SOURCES.md#mese-and-bakery--18-december). The three characters use the kneading and bread exchange performances from that study, with new positions and a smaller shop. No evidence places a bakery at this plot in 1150.

The [monastery of St George](https://www.thebyzantinelegacy.com/georgios-mangana) and the [Mangana palace and gardens](https://www.thebyzantinelegacy.com/palace-mangana) supply historical context. Constantine IX was buried at the monastery in 1055. The game entrance stands approximately 490 m southwest of the project’s tentative St George marker, outside the monastic reservation. The [burial ground and underground chambers](ManganaGrove.md) are fictional. Keep them distinct from the imperial burials. [Vryonis, section 4](https://macedonia.kroraina.com/en/svp/svp_3.htm) identifies a stretch of bakers along the Mese farther west. Sources checked 20 December 2026. All geometry and activity here are original.

The cut turns one court plot (currently 8, zero-based) toward Vines Lane. The two neighbours on plots 309 and 308 have their own doors, oil lights and daytime residents. Locate each house by its surveyed position. The walkable stair, boards, grate, window lights, counter, signed canopy and oven belong only to First Hill. The full city and the protected landmark register are unchanged.

## Reproduce the check

After a full district bake, run these commands from the project directory.

~~~powershell
python -B -X utf8 District/Tools/campaign.py
python -B -X utf8 District/Tools/campaign_integrity.py
python -B -X utf8 District/Tools/home_check.py
~~~

The geometry check reads the emitted visit paths and casts against the exported collision meshes. It checks the two neighbours and their order, the timing of the exchange and the height of the worktops. Review the hands and animation in Unreal. If the house moves, regenerate the native spawn with `home_check.py --headers` after the campaign bake, then recompile. Generated positions and the summary live in District/Checks/Campaign/ManganaHome.json and HomeCheck.json. HomeWalk and HomeDusk follow the stairs and garden in both directions. Only the first stop is a teleport. HomeViews is the separate photographic inspection.
