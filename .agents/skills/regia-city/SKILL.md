---
name: regia-city
description: Plan and finish a whole place in Constantinople 1150, such as a street, square, market or district, to the density and care of Novigrad in The Witcher 3. Use when Hugo wants an area to feel like a real lived-in city, asks what to build next in a district, or wants a finished street spread wider. It decides the place, then sends each piece to the `art` skill and each view to `regia-art-review`. Not for a single prop or building, combat, quests or dungeons.
---

# Regia city

`art` makes one thing. `regia-art-review` judges one view. This skill decides the **place**: who lives there, how it is laid out, what repeats and what never does.

Astra directs, draws and works in Unreal. Claude models in Blender and blends. Nobody reviews their own work. Each new piece still follows the owner's sequence in `AGENTS.md`.

## What “Witcher 3 level” means here

Judge it on a walk, never from the air. A finished stretch passes when all of these are true at player height:

1. You can tell who lives here and how rich they are with the labels off.
2. Every view ends on something. No bare ground, blank wall or straight line into nothing.
3. No repeat catches your eye. Neighbouring houses differ in outline, front and use.
4. Ground, wall bases, wear and goods show what people did this morning.
5. It holds in shade, at dusk and at night.
6. All ten review scores are 8 or more, no high finding is open, and the frame time is recorded.

Full detail goes where people walk. Give the rest of the city honest skyline work. Say so plainly when Hugo asks for more area than one pass can finish. Study Novigrad for method only. Never copy its models, layout or signs.

## Seven steps for one place

Keep `place.json` in the place's review folder, outside Git. `place.py new FOLDER --name NAME` starts it. `place.py check FOLDER` says which step is next and stops work that runs ahead. [How Novigrad was built](references/novigrad.md) gives the reasons.

1. **Story.** Who lives here, how rich, three trades, what arrives, what leaves, what changed since the street was new, and the one thing a visitor remembers. Use the project's evidence grades and mark inventions.
2. **Bones.** Old routes, plots, slopes, water and landmarks come first. List walking views and what each one ends on. Mark busy, ordinary and quiet stretches. Give the walker a turn, opening, landmark or change of trade at least every 60 m.
3. **Grey walk.** Astra blocks it out in Unreal in plain grey, at true size, with the light and a few people for scale. Walk it. Fix dull views now, while a house is still a box. **Hugo approves the grey walk.**
4. **One corner.** Finish 60 to 100 m completely, through `art` and `regia-art-review`. **Hugo approves it while walking in the game.** Nothing spreads before that.
5. **Kit.** List what made the corner work: house fronts, roof edges, ground, wall bases, marks, prop groups, planting and lamps. Each piece needs at least two states. Fix a repeat at its source, so every street gains from the repair.
6. **Spread.** Reuse the pieces and change the arrangement by hand at the places people stop. Leave quiet stretches quiet. Review the same cameras plus a new one per 60 m.
7. **Life and cost.** People with a reason to be there, loads, animals, sound, closing time and lamps. Then measure frame time on the same walk before and after.

Do not start a second place while the first corner waits for Hugo.

## Rules for difference

These are our working rules, not studio figures. Change them when a walk proves them wrong.

- **Houses.** Neighbours differ in at least three of width, height, roof edge, front material, opening, use and age. Turn a house for a reason: a slope, a shared wall, a path.
- **Age.** Most buildings are worn and a few are freshly repaired. Keep one clear repair story per block.
- **Prop groups.** Build them around a job. Three to seven objects at different heights, with one that breaks the pattern. Then leave space.
- **Marks.** No recognisable crack, chip or stain twice in one view. Check that a texture does not lock to the height of the wall.
- **People.** No two matching outfits in one view. Most people carry, sell, mend, wait or talk.
- **Wealth.** Change paving, drains, paint, cloth, goods and sound together. Changing only the house models is not enough.
- **Light.** Look at the shaded side first. Leave some dark between lamps.

## Use what exists

Read the place's own document before planning. `Quarters.md` holds the street and plot plan, `Housefronts.md` and `households.json` the houses, `StreetDress.md` the people, `HarbourStreet.md` a worked example, and `CityAudit.md` the checks. Extend their generators. Never place a second system over them.

Keep the project's limits: Hagia Sophia and its precinct follow dated evidence, sacred objects get no physics, places carry their historical names, and other contributors' areas stay untouched. Check that the GPU is free before capturing.

## Tell Hugo

Show pictures from the walk with one clear question. Say what is finished, what is only skyline, and what nobody has checked. He makes two decisions per place, the grey walk and the finished corner, besides his usual three for each new `art` piece.
