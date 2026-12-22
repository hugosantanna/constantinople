# Iron in the Bronze Yard

This is an opt-in First Hill development study for Unreal Regia on `codex/iron-polish`. Launch with `-RegiaIronPolish`, or select [iron-polish](style.json) in the atlas. Use `-RegiaIron` to see the original in the same build. No save migration is needed.

## What to try

- In `inventory` move down and right to the leaf spear. The actor tries it on. The main-hand well and the inventory check still show the sword. In `weapon-comparison` check physical hit, stamina, reach, block and the name of the shield the spear would stow. Start bout uses the worn sword until you equip the spear.
- Use V or RT to move between an item and its slot. In `shield-blocked` choose a one-handed weapon with Enter or A. Equip it to return to the same shield, then choose whether to equip the shield. Escape or B backs out of the weapon choice.
- Toggle Owned and Merchant with Q or LT. The pointer can inspect another cell without moving the selection. Follow `inventory-merchant`, `inventory-purchased`, `inventory-poor`, `inventory-empty-market` and `inventory-sale`. Buying a lamellar coat for 108 leaves mail on the fighter and 52 coins. A separate, confirmed sale returns 64. A second click on Buy must do neither.
- In `spell-swap` check both destinations. In `talent-prerequisite`, `talent-no-points` and `talent-reset` follow the checks and locks. A disabled command has no shortcut. In `combat-class-preview` E or X applies the class. F or Y starts with the current class. In `combat-target-setup` and `combat-drill-setup` check that only active rules appear.
- Watch `combat-guard-break` for one recovery indicator, the damage and the stamina reading. At pause the active row resumes. At results the default starts a new bout. In `equipment-next-bout` compare the active weapon with the pending change after returning to the paused fight.

## Source and references

The interaction lives in `YardMenu.cpp` and `Yard.cpp`. The menu and comparison are drawn by `YardMenuDraw.cpp`, `IronArmoury.inl` and `FolioLessons.inl`. See `IronArena.inl`, `IronHUD.cpp`, `FolioBout.inl` and `YardHUD.cpp` for the bout. The original equipment art, courtyard and fighter are shared. The charge and parry formulas live beside the item and fighter data. Both the HUD and the combat simulation use them.

Two OpenGame concept references informed the study. The [carved gear grid](https://opengame.io/gui?set=gallowsglass-reliquary&screen=carved-stone-tetris-gear-and-backpack-grid) suggested recessed wells. The [hoplite inventory](https://opengame.io/gui?set=oars-of-the-bronze-coast&screen=bronze-age-hoplite-inventory-and-gear-overlay) suggested keeping the gear beside the visible body. The [equipment manual](https://www.fromsoftware.jp/manual/eldenring/ps5/mainmenu1.html) informed the distinction between an item's base value and the character's total. The [Xbox navigation guidance](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112) informed the shared focus and activation path. No reference artwork is included.

The study pairs [Source Serif 4](https://github.com/adobe-fonts/source-serif) Medium with Source Sans 3 Medium and Semibold. The original files and OFL licences are in `District/Art/Reference/Fonts`. Run `District/Tools/font_sources.py` to verify their upstream versions and `verify.py` to check the input manifest.
