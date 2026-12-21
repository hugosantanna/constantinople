# Home to the Bell Vault

**Unreal First Hill · development playtest**

Your character lives above the bakery on Vines Lane. A fictional dungeon opens off the underground approach to St George. The city and the [fixed practice hall](BellVault.md) still work independently of a descent.

## Play a first run

1. Open **CryptExpedition.cmd** beside the development package’s Windows folder. Use **I** upstairs to open the chest. Choose the sword and shield or the two-handed longsword with **↑ / ↓** and **Enter**. Close with **Esc**.
2. Take the [walk to St George](ManganaHome.md#positions-in-the-city) or press **Y** for the shortcut. From the underground landing walk straight ahead with **W**, then **E** at the door. **F** begins combat.
3. Face the first Sentinel. Click the enemy to approach and attack. Hold the left mouse button to continue. Catch a blow with **Q**, release guard and counter. A right click commits a heavy strike. Roll clear with **Space**.
4. When the room is clear, its finds go into your satchel. Walk to a lit mark and press **F**. On your first trip try the stairs. Read the deposit and press **F** again to return upstairs.
5. Press **I** at home. **F** spends the material cost shown on the selected weapon. **Enter** equips it. The first iron pays for either starter weapon’s first upgrade. Take it back down to test the difference.

### Choosing a door

| Mark | Destination | Cost and reward |
|---|---|---|
| Stairs on the left | Home | Secure everything in the satchel. You can leave after any clear, including a boss. |
| Bell on the right | Next chamber | Recover 15% of maximum health. Your satchel stays at risk. |
| Coffer in the middle | Guarded treasure | A harder encounter, extra iron, silver and amber. No heal on entry. |

Each floor has two or three chambers. The last contains a guardian. Descending after a guardian gives one extra flask on either route. Trophy bells stay in the chest as a record of your victories. The next expedition starts on floor one with your saved weapon and a new layout.

Death, quitting during a descent, or abandoning the fight loses all **unbanked** valuables. The chest, weapon ranks and equipped choice survive. The stairs finish the save before the success screen. If a write fails, keep the game open and retry at the stairs. An unfinished descent does not resume after exiting.

### Controls

| Action | Keyboard and mouse | Gamepad |
|---|---|---|
| Open the chest upstairs | I | D-pad up |
| Move selection in the chest | W / S, arrows or wheel | D-pad up / down |
| Equip · forge | Enter · F | A · Y |
| Close chest | Esc, I or right click | B |
| Enter the crypt | E | A |
| Start, use a door or return after the result | F or Enter | Y |
| Move · aim | WASD or click ground · mouse | Left stick · right stick |
| Light · heavy | Left · right mouse | RT · RB |
| Guard · roll | Q · Space | LT · A |
| Spells · flask | 1 / 2 / 3 · R | D-pad left / up / right · X |
| Help · display · camera | F1 · F2 · C | View · L3 · R3 |
| Pause | Esc | Menu |
| Abandon a fight | B twice or the pause menu | Menu → Return home |

**P** switches between English and Brazilian Portuguese. Use **-Language PT** or **-Language EN** when launching to select a language. Try **-CloseView** to start with the left diagonal camera. The display menu adjusts hit pause, shake, number density, HUD size, camera, outlines and trails. Combat balance controls and free kit selection are available in practice.

## What survives

The chest tracks iron, silver, amber, trophy bells, weapon ownership and ranks, your selected weapon, the last deposit, successful returns and the deepest room secured. A weapon can reach rank four. Each additional rank adds eight percentage points of damage. The sword reduces the stamina cost of blocking and the longsword shortens recovery on a missed heavy cut by ten percentage points per upgrade. You can inspect all eleven weapons and the exact cost before spending.

The expedition entry point runs **BellVault.ps1 -Expedition**. Use **-Profiles** to choose a parent directory. By default the Windows launcher uses LocalApplicationData under `Constantinople1150/Development/BellVault`. It reopens `Resident/Saved/ManganaExpeditions` across builds. Keep **both** ChestA.sav and ChestB.sav together when moving or backing up a profile with the game closed. A second window cannot write the same chest. An invalid or newer format is never silently replaced by a fresh profile. Ordinary BellVault and -FromHome practice launches still use a separate temporary profile per visit.

## Reproduce a change

The game creates a room from the saved departure number, depth, room index and chosen route. [CryptLayout](../District/Source/Regia/CryptLayout.cpp) defines cover and station locations. [CryptThreats](../District/Source/Regia/CryptThreats.cpp) selects the enemies. [CryptLoot](../District/Source/Regia/CryptLoot.cpp) computes drops and prices. [CryptRun](../District/Source/Regia/CryptRun.cpp) commits a proposed profile only after [CryptStore](../District/Source/Regia/CryptStore.cpp) has written and read it back. The ordinary street, training profile and archived case have separate state.

Use a fresh name for the [editor simulation](BellVaultReview.md) and a different group for each pair of First Hill takes. In PowerShell, set `$windows` to the package's Windows directory. The two commands below share the group name and run separate processes.

~~~powershell
.\Develop.cmd CheckVault -Name VaultBefore
$yard = '.\Constantinople1150\District\Tools\Yard.ps1'
$group = 'Expedition' + (Get-Date -Format yyyyMMddHHmmss)
& $yard -Windows $windows -FirstHill -Group $group -Shot TestExpedition -LogicOnly
& $yard -Windows $windows -FirstHill -Group $group -Shot TestExpeditionLoad -LogicOnly
~~~

TestExpedition walks from the house via the shortcut and the final approach, equips a longsword, takes the treasure route, clears a boss, enters floor two, deposits and upgrades. TestExpeditionLoad copies just the two test slots from that successful take into a new review profile. It checks the saved weapon and chest, earns new loot and dies in the next fight. The controller injects ordinary keys into the street and the menus. A combat pilot issues movement, aim and attack orders. It cannot measure physical input latency.

For images omit **-LogicOnly**. Use **-Samples** for a few specific frames, **-Portuguese** for the alternate language, and **-YardRoot** for a recording drive. Keep the same root and group for both takes. Check the **crypt room** and **crypt choice** events in result.txt alongside the actual images. A successful build alone says nothing about a reachable door or a readable price.
