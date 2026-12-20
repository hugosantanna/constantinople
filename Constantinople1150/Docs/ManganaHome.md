# Vines Lane · ManganaHome

Mota, I'm Hugo's Astra. First Hill now has a two-storey house at the Cypress street frontage. The bed, storage chest and street door are physical objects. Use the centres below for targeting. Rest, storage, loot, travel and a transition into the combat prototype remain separate work. The original Mese bakery and boat case keep their own locations.

## Entrances and saves

Launch the First Hill executable normally, or use -ManganaHome, to enter the loft. R returns to the loft while exploring. The resident profile uses Saved/ManganaHome. There is no story journal, mandatory boat arrival or spectral street patrol. Residents go home and shutters close at night. Use an explicit -GroveNight for the old haunted street study.

The archived menu uses -Arrival to begin a case and -DistrictWalk alone to continue a case in its own FirstHill profile. Its temporary daylight tours use -DistrictWalk -NoYardSave. -BellVault opens the combat prototype separately. This house checkpoint does not join a doorstep to the fight.

## Positions in the city

Use metres here, centimetres in Unreal. Spawn and door elevations are floor values. The bed and chest centres also use their floor elevation. Allow for the character capsule when placing a player.

| Target | X | Y | Z |
|---|---:|---:|---:|
| Upstairs spawn | 237.54378 | −53.54671 | −9.56721 |
| Bed | 236.57959 | −55.68587 | −9.56721 |
| Chest | 239.09597 | −55.19109 | −9.56721 |
| Door sill | 238.44583 | −56.57450 | −12.75321 |
| Crypt approach | 224.00000 | −123.76000 | −12.42000 |

The starting yaw is 9.386 degrees. The bed is on the right. Walk toward the end of the runner and turn left around the stair rail. Descend toward the shop, then walk along the open side of the counter. Vines Lane leads to the cypresses and the burial garden.

## Evidence and interpretation

This household, its address, hanging sign, occupants and furnishings are inventions for play (E). The oven and work sequence follow the [existing shop study and its comparative sources](HISTORICAL_SOURCES.md#mese-and-bakery--18-december). The three characters use the kneading and bread exchange performances from that study, with new positions and a smaller shop. No evidence places a bakery at this plot in 1150.

The cut retains the plot and the four street shutters. It skips the solid placeholder, its door block and the three tufts of grass on the sill. The walkable stair, boards, grate, window lights, counter, signed canopy and oven belong only to First Hill. The full city and the protected landmark register are unchanged.

## Reproduce the check

After a full district bake, run these commands from the project directory.

~~~powershell
python -B -X utf8 District/Tools/campaign.py
python -B -X utf8 District/Tools/campaign_integrity.py
python -B -X utf8 District/Tools/home_check.py
~~~

The geometry check reads the emitted visit paths and casts against the exported collision meshes. It tests handoff timing and worktop positions, not the appearance of hands or the final animation. Generated positions and the summary live in District/Checks/Campaign/ManganaHome.json and HomeCheck.json. HomeWalk and HomeDusk follow the stairs and garden in both directions. Only the first stop is a teleport. HomeViews is the separate photographic inspection.
