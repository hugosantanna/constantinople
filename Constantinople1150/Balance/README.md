# Balance

Open [index.html](index.html) in a browser. It shows what the combat systems contain and what every number is set to. It needs no server, install or connection.

The page is read from the C++ in [District/Source/Regia](../District/Source/Regia). Each number carries the file and line it came from. Nothing here feeds back into the game.

## What is where

| Page | Data | Covers |
| --- | --- | --- |
| Talents | [talents.json](data/talents.json) | The three trees, requirements, and what each talent does in each mode |
| Callings | [callings.json](data/callings.json) | The six starting builds and their full attributes |
| Gear and seals | [gear.json](data/gear.json) | Weapons, shields, armour and seals, with price or how to earn them |
| Spells | [spells.json](data/spells.json) | Cost, cooldown, strength and effect |
| Buffs and debuffs | [effects.json](data/effects.json) | Every status effect, who it lands on and for how long |
| Creatures | [creatures.json](data/creatures.json) | Base numbers, weaknesses, second phases |
| Expedition | [expedition.json](data/expedition.json) | Doors, scaling by floor, patrols, guardians, finds, what changes between runs |
| Progression | [progression.json](data/progression.json) | Coins, weapon ranks and their cost |
| Chapter I | [chapter.json](data/chapter.json) | The three story fights |
| Matchups | [matchups.json](data/matchups.json) | Hits to kill and hits to fall, for every weapon, rank and floor |
| All rules | [rules.json](data/rules.json), [difficulty.json](data/difficulty.json) | Combat constants and difficulty levels |
| Overview | [watch.json](data/watch.json) | Oddities found by comparing the tables |

The game has two sets of fight rules. **Training** is the Bronze Yard, the hunts and Chapter I. **Vault** is the Bell Vault and its expeditions. They share kits, items, spells and creatures, but handle damage, guarding and status effects separately. The page always says which one a number belongs to.

## Propose a change

1. Select any number with a dotted underline and enter a new value and a reason.
2. Open **Drafts** and choose **Copy as Markdown**.
3. Paste it into an issue or pull request.

Drafts stay in your browser. They do not change the game.

## Change a number

1. Edit the C++ at the line the page shows.
2. Run `python build.py` in this folder. It uses only the Python standard library and finishes in seconds.
3. Read the diff of `data/`. It shows what else moved.
4. Commit the C++, `data/` and `index.html` together.

```
python build.py                                  # rebuild the data and the page
python build.py --check                          # fail if they no longer match the C++
python build.py --against origin/main            # list balance changes since a revision
python build.py --against origin/main --markdown # the same as a table for a pull request
python balance_test.py                           # check the reader, the arithmetic and the page
```

If `data/` or `index.html` conflicts in a merge, resolve the C++ first and run `python build.py` again. Do not merge the generated files by hand.

## When the build stops

`Balance page not built` names a rule that no longer looks the way the reader expects. Someone changed the shape of that code, not just a number. Update the matching pattern in [training.py](training.py) or [vault.py](vault.py). The build stops so the page never shows an old number as current.

A new item, talent, spell or creature in an existing table appears by itself. A new kind of rule needs a line in one of those two files. The page layout is in [page.html.in](page.html.in), and `index.html` is always overwritten.

## What it cannot tell you

Matchups are arithmetic: clean hits on one target, with no dodging, guarding or healing. They show how far apart two choices are, not how a fight feels. To measure real fights, use the native checks from the repository root:

- `Develop.cmd Balance`, `HuntBalance` and `Strikes` for training
- `Develop.cmd VaultBalance` and [CheckVault.ps1](../District/Tools/CheckVault.ps1) `-CryptBalance` for the vault
- [chapter_balance.py](../District/Tools/chapter_balance.py) for Chapter I

The design notes are in [BronzeYard](../Docs/BronzeYard.md), [Hunts](../Docs/Hunts.md), [BellVault](../Docs/BellVault.md), [CryptExpedition](../Docs/CryptExpedition.md) and [BellBelow](../Docs/BellBelow.md).
