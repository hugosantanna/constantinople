# The Blue Knot · O nó azul

A playable side story in [Regia](../District/Regia.uproject), set on the same walk as the [Bronze Yard](BronzeYard.md). The baker, the watch, both witnesses, the missing sack and both seals belong to an invented incident. The date is approximately 1150. The case is optional. You can finish the existing district walk without opening it.

## A first playthrough

The city walk can stand alone. In the [Chapter I campaign](BellBelow.md) either bakery verdict unlocks the trip to Saint Thekla’s. Open **Tab** after the verdict to continue. The **J** shortcut now opens the campaign book once the case is resolved. Choose the bakery entry to review its outcome.

1. On foot, with empty hands, press **J** to read the linen note. Press **Enter** to accept. Close with **J** or **Esc**. A controller uses **right shoulder + left stick click** and **A**.
2. In daylight, use **M** then **0** for the well. Look to the left, approach Anna or Leontios and press **E** to greet the person. Choose the question about the thread. You can also accept the note directly from the witness and then ask about the thread. The **!** above the speaker marks an opening lead and **?** marks a return. Closing a conversation without asking leaves the lead open.
3. **M** then **3** takes you near the bakery. Walk under the middle arch, turn to the seller on the left, press **E** and choose the one-coin loaf. Finish the interaction. A loaf bought earlier during this walk also counts, even if you have spent your last coin. The training purse cannot pay for food.
4. Choose **B**, **4**, then a duel or a defensive drill. **F** starts. Win the match at any difficulty or complete five successful defences in the drill. Target practice has no opponent and cannot settle this question. Press **B** to return to the street.
5. Return to either witness at the well and ask about Leon’s seal. In **J**, choose **1** or **2**, use the arrows or click a branch. Clicking only highlights the branch. Press **Enter** to examine the choice and **Enter** again to commit. **Esc** backs out of the confirmation. You can wear the resulting seal in the **Neck** slot in the yard.

When a destination is tracked, **M** opens the map on it. **Enter** travels there. In a conversation, use the arrow keys and **Enter**, a number **1–4**, or click the reply. **Esc** leaves and **P** changes language. Other people on the street have short greetings. Thekla and Kosmas also have their own stories.

## Playing with a controller

Hold **RB** and click the left stick (**L3**) to open the journal with controller directions. **A** accepts the case. **B** closes the journal. Use **View** to open the street map, choose a stop with the D-pad and travel with **A**.

| Step | What to do |
| --- | --- |
| Witnesses | Choose **Lane by the well** (**Rua do poço**) in daylight. Look left and use **A** to speak. Choose the thread question with the D-pad and **A**. |
| Receipt | Choose **Mese bakery** (**Padaria da Mese**). Go under the central arch and use **A** at the seller on the left. Choose the loaf. |
| Trial | Click **L3** with empty hands. From Equipment, press **LB** for Training and **Y** to begin the chosen bout. Click **L3** to go back to the street. |
| Verdict | Ask either witness about Leon’s seal. Open the journal, highlight a branch with the D-pad and press **A** to review it. Press **B** to reconsider, or **A** again to seal the decision. |
| Reward | Click **L3** and select **Neck** (**Pescoço**) in Equipment. Highlight the seal, click **R3** to inspect it and press **X** to equip it. |

## Writing and evidence

The puzzle turns on two different questions. How much bread does a coin buy, and who received the missing sack? A change in the price of grain can explain the first. It cannot account for a missing delivery. The double knot gives the visitor a reason to examine Leon's shield strap, while a nonlethal drill lets a player who dislikes duels uncover the same confession.

Gilbert Dagron discusses variation in the weight of loaves sold at a given price in his [Collège de France lecture report on Constantinople and its bread supply](https://www.college-de-france.fr/sites/default/files/media/document/2023-06/1995-1996_dagron.pdf#page=5). The [discussion of bakers in the Book of the Eparch, chapter 18](https://journals.univie.ac.at/index.php/rhy/article/download/5768/5705/12165#page=5) supplies a useful earlier parallel. The [University of Bologna's treatment of this text](https://www.unibo.it/en/study/course-units-transferable-skills-moocs/course-unit-catalogue/course-unit/2015/384132) puts that regulation in the tenth century. Its application to a particular stall in 1150 remains uncertain.

Use evidence grade **E** for this case. The price, ration size, waxed thread, accounting procedure, salary deduction and shield knot are dramatic inventions. The interface uses a generic coin. The English and Brazilian Portuguese text is original. The narration appears in the journal after existing street actions. No actor has been given invented recorded testimony.

## Consequences for designers

| Decision | Closing image in the journal | Item effect while equipped |
| --- | --- | --- |
| Record Leon’s name | The baker is cleared. Leon loses pay and his post on the bread watch. People still queue at the wall. | Balance seal gives 12 poise and reduces guard cost by 15%. |
| Take up Anna's collection | The neighbours owe the baker. Leon joins their queue to pay his share. Twelve threads hang at the well. | Knot seal gives 2 more mana and 3 more stamina per second during recovery. |

After the case closes, return to the bread counter to see the copper balance or to the well to see the twelve ties. [The physical evidence](../District/Source/Regia/YardJournalTrace.cpp) uses the same street frame as the bakery and well. The remaining consequences are narrated. Each choice grants one permanent, unsellable item. The endings are mutually exclusive within a journal. The profile can remember an equipped seal, but only a completed journal grants ownership.

## Regression checks

- Run `Develop.cmd CheckYard` in a prepared checkout. [Journal tests](../District/Source/Regia/YardJournal.cpp) cover the initial refusal of an unrelated greeting, both witnesses, the last coin, both training solutions, double confirmation and reopening the ending in the other language.
- From the repository root run `.\Constantinople1150\District\Tools\Yard.ps1 -Shot TestKnot -Frames 1190 -Step 30`. Add `-Portuguese` for the alternative ending and `-Windows` with the absolute directory containing `Regia.exe` to use a package. Use a new group for each run. The route stages the visitor at the relevant stops, calls the game's interaction and combat code, then attempts to equip the earned seal. Check the receipt, trial, meeting, confirmation and equipment lines in `result.txt`.
- `TestVisit` drives the player controller from the street into and out of the yard, then opens, accepts and closes the case. A staged shot of an ending is insufficient evidence that the controls or transitions work.
- For a manual input check, open the journal with **RB + L3** at each step and check the controller directions in both languages. At the verdict, click a branch and verify the case stays open. Press **A** once, cancel with **B** and check the other branch before committing on a disposable profile.
- The current journal lives at `Saved/HagiaSophia/BlueKnot.json` under the active user directory. A malformed or unsupported file is preserved. `-NoYardSave` disables personal progress for both the yard and the case. Keep review profiles independent of real players.
