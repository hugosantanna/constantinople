---
name: regia-art-review
description: Critique how Constantinople 1150 looks and keep the art board. Use to review a Blender model, Unreal import, street, landmark or environment pass before Hugo is asked to approve it, to compare before and after views, to judge why a view does not look like a finished game, or to show whose turn it is on each asset. Works with the `art` skill. Not for combat, interface or character animation review.
---

# Regia art review

This skill is the critic and the board. The `art` skill still owns the order of work, the approval record and Hugo's three decisions. A review here is advice that comes **before** his decision. It never counts as approval.

## Who does what

Astra is Codex. Astra directs, draws, imports and keeps the board. Claude models and blends. Each reviews the other's work, never their own.

| Stage | Made by | Reviewed by | A serious fault goes to |
| --- | --- | --- | --- |
| `drawings` | Astra, through a drawing helper | Claude | Astra |
| `model` | Claude, Blender from the command line | Astra | Claude, or Astra when the drawing is wrong |
| `import` | Astra, Unreal | Claude | Astra |
| `world` | A second Claude, blending | Astra | The second Claude |
| `baseline` | Anyone | Anyone else | Nobody yet. It sets the starting point |

If the right reviewer is unavailable, say so and leave the review open. Do not swap in the maker.

## Review one piece of work

Run the scripts with the project environment, `Git/.venv/Scripts/python.exe`. Keep critiques out of Git, in `critique/<stage>-<round>` inside the asset's review folder. Use a new folder for each round.

1. **Get repeatable views.** Record position, pitch, yaw, lens, sun or clock, and build. Include one player-height approach. For `import` and `world`, use the same cameras as the earlier views. A flattering aerial cannot replace the walk.
2. **Prepare them.** `study.py sheet IMAGE OUT` writes a sheet with grey, three-value and squint versions, plus nine crops at native pixels. `study.py pair BEFORE AFTER OUT.jpg` lines up a change. Open the sheet **and** the crops. A 4K frame shrunk to fit hides most faults.
3. **Look before reading.** Write what you see first. Then read the maker's notes, the brief and the approved drawings.
4. **Judge.** Follow [the rubric](references/rubric.md) in its order, from the squint to the surface. [What studios do](references/studio-lessons.html) gives the reasons and sources.
5. **Write it down.** `critique.py new FOLDER --asset … --stage … --maker … --reviewer … --views …` creates `critique.json`. Fill every field. Each finding needs a box on the picture, what you see, a fix the owner can carry out, and the view that will prove it. Leave a score `null` when you could not judge it, and say why.
6. **Check it.** `critique.py check FOLDER` validates the file and writes the marked-up page.
7. **Attach it.** Submit the stage in the `art` skill with `--critique FOLDER`. Its helper refuses a review of another stage, a maker reviewing their own work, or an open blocker or high finding. Do not edit an attached review. Start a new round.

| Result | Meaning | Next |
| --- | --- | --- |
| `RETURN` | A blocker or high finding is open | Goes to the earliest owner. After a fix, start a new round with the same cameras |
| `INCOMPLETE` | Something was not judged, or an Unreal stage has no frame time | Finish the test |
| `READY FOR HUGO` | Nothing serious is open | Show him the pictures and the smaller findings, then ask through the `art` skill |
| `BASELINE` | Starting point recorded | Use the findings to write the brief |

Findings decide the result. Scores show the distance to the project target of 9. An unsupported 9 is worse than an honest 5. If two rounds fail on the same finding, stop and bring Hugo the pictures and the choices.

## Keep the board

`board.py ROOT … --out board.html` reads every `review.json` and `critique.json` below the roots and changes none of them. Astra rebuilds it when resuming, after each handoff and before asking Hugo anything, then shows it to him. Pass the folder that holds the current asset reviews. Add `--verify` before an import or delivery to hash every recorded file. Keep the board outside Git because it links to local files.

## Ground rules

- One finished corner comes before a wider area. Take a street of 60 to 100 m through every stage, get Hugo's approval, then reuse its kit.
- Protect what works. Every critique names what the next pass must keep.
- Hugo wants curves, wear and personality. Clean boxes and machine-perfect edges count as unfinished.
- Hold Hagia Sophia and its precinct to dated evidence. The rest of the city may be invented if it is plausible.
- Compare with other games for craft only. Never copy their assets or layouts.
- Check that nobody is using the GPU before capturing. Never close another person's game or editor.
- Say which views, times of day and routes you did not see.
