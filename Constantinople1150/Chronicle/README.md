# Chronicle

An experimental, local action RPG and authoring workspace set in the existing district around 1150. The packaged Unreal walk and its launcher stay independent. This branch is in development.

## Play the development build

In a prepared checkout, run `Develop.cmd RPG` from the repository root. Choose a background, walk to the bakery and see who claims a twelfth loaf. Anna can show you an object. Turn it over before taking either side. A second investigation follows at the well. The people, their claims and the outcomes are fiction. No remote game service or account is needed.

After any ending, return to the district. The journal names the person who has news from a ship. In [The Crooked Mast](../Docs/ChronicleQuay.md), follow a clerk on foot or read his copy with the stranger. The walk needs no extra control keys. Keep 8 to 14 metres behind him, watch where he looks and use the journal to pause or leave the trail. The written inquiry is untimed. Both can uncover the same evidence.

After the agreement, return to Zoe’s gallery for [The Empty Basket](../Docs/ChronicleBasket.md). Choose who gets paid for a sample at her counting board or test the grip by carrying bread to the scales. You want the seller to notice the work on the outward trip. On the way home, a curious neighbour can change the bargain. **F** follows the public path. Take the other side of the well to approach quietly. Each journey slot remembers the last agreement.

Visit Menas by the wagon after Zoe settles the price. In [The Overturned Table](../Docs/ChronicleTable.md) a crowd has gathered over two purses. Stand between the men, run down a witness or find a way for the owner to get the money back quietly. The [route in English and Portuguese](../Docs/ChronicleTable.md) includes a short path through the earlier chapters.

Return to Irene after the exchange. Carry three replies in [The Third Knock](../Docs/ChronicleKnock.md), then repair [a household band](../Docs/ChronicleLoom.md) on the street loom. What you hang there can change two neighbours' stories in [The Last Lamp](../Docs/ChronicleHouseholds.md).

After the third reply, ask Zoe at the well why Martha is short a cup of water. In [The Second Handle](../Docs/ChronicleWater.md), compare the sounds of two handles, lift the jar over a basin and decide who should make up the shortfall. [Practise from the well](http://127.0.0.1:11500/?practice=water&at=offer&hour=day) without changing a saved journey.

At the stalls, ask Leon to lend you a staff for [The long measure](../Docs/ChronicleMeasure.md). A tap to the sleeve earns a point. Return the staff through the pause menu or play to three. You can also [start the lesson directly](http://127.0.0.1:11500/?practice=staff) without a save.

| Goal | Control |
| --- | --- |
| Walk, run and look | W A S D, hold Shift, drag the view or use arrow keys |
| Follow the current route and speak | F, then E. A movement key leaves the route. |
| Inspect evidence or answer | Use the indicated action, click a line or press its number |
| Open the pack, character, journal or map | I, K, J, M |
| Record a city observation or read the notebook | R. Open City notes from the map for a detour. |
| Draw a weapon or change perspective | Q, V |
| Spar with Leon | Z or left click for a quick attack, C for a heavy strike, X or right click to guard, Space to dodge |
| Borrow a staff | W and S change distance. Z touches, C presses, X parries. E plays a set. |
| Change the hour or interface language | L, P |
| Tune camera, lighting and combat | F3. Choose Light → Compare lighting for a side-by-side view. |
| Change the weather or freeze a shower | F3 → Sky. Choose Compare weather to pin a reference. |
| Hide the display, review controls or pause | F6, H, Escape |

The map offers a walk and a direct visit. Both use the district ground survey. A duel is an agreed exercise with an end and a way to yield. Three local journey slots keep a previous copy for recovery. A second tab changing the same slot pauses writes from the older tab.

Open **K → Apprenticeships** to study the porters’ road, practice yard or workbench. Your background opens one school. Work in the district can open the other two. After 50 XP, choose one of two specialities in your school. Each has a drawback. Try the quick counter, then compare it with the heavy counter in Leon’s yard. Leave your school to change paths outside combat. A first-purchase discount stays spent.

Open your character with **K** or your pack with **I** and choose **Try an outfit**. Turn the traveller, try a different cloak and tunic, then compare reach, protection and carrying capacity. Only items in the pack are available. Wear the outfit to save it, or use Escape to discard the preview. At the market you can inspect clothing on the traveller before buying. The colours are fictional choices. The [patterns and fitting checks](../Docs/ChronicleCharacters.md#fitting-the-traveller) cover the world and first-person models.

## Work with the same assets as the game

* [Water study](http://127.0.0.1:11500/?practice=water&at=lift&desk=1&hour=day) lets you light a [glazed jar and cup](../Docs/ChronicleVessels.md), inspect the seam, export the models and measure each drop. **F4** opens it from a `Develop.cmd Water` rehearsal. [Story and sound](http://127.0.0.1:11500/Story/water-lab.html) follows the consequences of the same lift.

* [Staff contact](http://127.0.0.1:11500/?practice=staff&desk=1) stops a swing at the crossing. Compare the sleeve and guard, change the camera and light, or step by 10 ms. Use **F4** in the lesson started with `Develop.cmd Staff`.
* [Walk inspector](http://127.0.0.1:11500/Tools/walk.html) plots Unreal frame times and camera movement on the route. [Record two native walks](../Docs/ChronicleWalk.md) and drop both files on the page.
* [Round the corner](http://127.0.0.1:11500/Story/listening.html) follows street voices around a doorway. [Compare the sound](../Docs/ChronicleStreetSound.md) over the bakery counter and across the basin, or export a walk as CSV.

Use the same server for these pages. Append `?lang=pt` to open a page in Brazilian Portuguese.

* [Cast workshop](http://127.0.0.1:11500/workshop.html) uses the game's GLBs, poses and attachment points. Select an action and prop. Pause on the contact or offer marker, then step a frame at a time. **Copy pose link** records the model, action, object, time and camera preset. The recipient needs the same local build. Custom rotations and trial colours stay on the current machine.
* [Faces](http://127.0.0.1:11500/Characters/face.html?actor=anna&motion=talk&ref=plain) lets you shape a talking portrait, inspect a blink and [export the actor](../Docs/ChronicleFaces.md) with the rig, motion clips and textures. Use `Develop.cmd Faces` or **Shape this face** in the workshop.
* [Dialogue rehearsal](http://127.0.0.1:11500/Tools/rehearsal.html?node=oven&t=2.07) plays the first two chapters line by line. Select a phrase, slow the motion, adjust the delivery, then choose **Copy take link** or **Play with settings**. See the [performance checks](../Docs/ChroniclePerformance.md).
* [Street rehearsal](http://127.0.0.1:11500/Tools/exchange.html) lets you practise in the crowd, compare timings, record new inputs and share the moment of contact. Try [the pursuit](http://127.0.0.1:11500/Tools/exchange.html?act=chase&weather=passing&phase=62) under a passing shower.
* [Basket studio](http://127.0.0.1:11500/Tools/basket_review.html) shows the reed work, bread, sleeve, clasp and knot. Use the motion controls to check the wrist, hem and load and the bench to inspect a loose end.
* [Market paving](../Docs/ChronicleStone.md) compares the new Milion marble and road finishes to the district originals. Prepare the cache again after pulling changes to source materials.
* [Light and lens](http://127.0.0.1:11500/Tools/grade.html?view=walk) follows a repeatable path from the street through the bakery. Compare a fixed mark at several hours and export the look. See the [light study](../Docs/ChronicleLight.md).
* [Watch the rain pass](http://127.0.0.1:11500/Tools/grade.html?hour=day&weather=passing&phase=76&group=sky). Play the scene, scrub to the moment the street clears or [walk the district in rain](http://127.0.0.1:11500/?weather=rain). See [shelter, light and sound](../Docs/ChronicleWeather.md) for preparation and tests.
* [Story desk](http://127.0.0.1:11500/Story/editor.html) edits the bilingual script. Validate a draft, rehearse the paths and play it in separate journey slots.
* [Two Replies](http://127.0.0.1:11500/Story/knock-lab.html) follows the letters that leave the weavers’ yard after the table closes. Compare both households and the effect of missed wages.
* [Lookout map](http://127.0.0.1:11500/?practice=letter&desk=1) shows the letter in transit. Try another pace or range of vision, simulate a route and play it. F4 reopens the map during the exercise. See the [field guide](../Docs/ChronicleCourier.md#lookout-map).
* [Pursuit rehearsal](http://127.0.0.1:11500/Story/pursuit-lab.html) lets you watch the clerk turn, select a hiding place, compare gaps and share a timing study. The rehearsal uses the game’s walk and leaves your journey intact.
* [City notes](http://127.0.0.1:11500/Story/editor.html?notes=1) previews six discoveries with illustrations and historical sources.
* [Gallery performance](http://127.0.0.1:11500/workshop.html?asset=zoe&clip=lower_tablet&time=1.2) shares the tablet, attachment points and 4.25 second catch mark with the game. Switch to [the stranger](http://127.0.0.1:11500/workshop.html?asset=stranger&clip=show_tape&time=1.1&frame=bust) to check his grip.
* [Character materials](../Docs/ChroniclePortraits.md) are shared by the game and the workshop. In the workshop select the traveller, change equipment under **Wardrobe**, then choose **Lighting**. Use **Motion → Copy pose link** to send a teammate the same take with your equipment and lighting settings.
* [Sparring lab](http://127.0.0.1:11500/Systems/lab.html) compares [combat and inventory rules](../Docs/ChronicleSystems.md).

### Compare the street

Run `Develop.cmd PrepareRPG -KeepCast` after updating an older district cache to bring its residents into play. Open F3 and use Camera to hide the street population for a visual comparison. The named cast and collision simulation stay active. Use Light to compare the district and coastal atmosphere. Set camera motion to zero in Settings for a fixed close-up at the handoff. The wider story and notebook remain available without fast input.

### Try a costume change

In Wardrobe, edit a dye and compare **Trial** with **Original**. B switches colours while the canvas has focus. Undo and redo preserve the last 60 states. Save trial keeps a browser copy. Export cast writes the full `trial.json` recipe to your browser's download location. The dye preview estimates cloth regions from vertex colours. Changes to tailoring, proportions and timing take effect on rebuild.

Place the exported recipe at `Work/Characters/trial.json`. From the repository root in the project shell, build just the affected role. The example changes Anna and then restores her standard recipe.

```powershell
python -X utf8 Constantinople1150/Chronicle/Characters/build.py --cast Work/Characters/trial.json --only anna
python -X utf8 Constantinople1150/Chronicle/Characters/check.py
# Reload the workshop and compare the same pose before restoring.
python -X utf8 Constantinople1150/Chronicle/Characters/build.py --only anna
```

For an accepted change, edit the relevant lines of [cast.json](Characters/cast.json) and regenerate. Keep downloaded GLBs and captures in ignored work space. The [character notes](../Docs/ChronicleCharacters.md) cover evidence and source rights.

## Local service

On Windows, run `Develop.cmd PrepareRPG` from the root after creating the Python environment. It installs the locked browser dependencies on the first run, builds any missing base geometry and generates the cast, textures, sky probe, ground survey and mesh cache. Rerun after a district bake. Use `-KeepCast` to preserve existing character builds or experiments. Run `Develop.cmd CheckRPG` after preparation. The [sparring lab](../Docs/ChronicleSystems.md) opens with `Develop.cmd Lab`. The [cast review](../Docs/ChronicleCharacters.md) and [district cameras](../Docs/ChronicleRendering.md) use the same service.

For a manual setup, use the project Python environment and Node.js 20 or newer. Start in PowerShell at the repository root after a district bake.

```powershell
. .\Develop.ps1 Shell
Set-Location Constantinople1150\Chronicle
npm.cmd ci --ignore-scripts --no-audit --no-fund
python -X utf8 Tools/prepare.py
python -X utf8 -m unittest discover -s Tests
python -X utf8 serve.py
```

The server binds to [127.0.0.1 on port 11500](http://127.0.0.1:11500/). Ctrl+C stops it. Use the same port and host between sessions to keep browser saves. Do not forward this port. The server reads local browser modules, selected art directories and generated assets. It has no upload, file editing or account endpoint. Generated content belongs in the repository's ignored `Work` folder.

## Dependencies and rights

[Three.js](https://github.com/mrdoob/three.js) and [meshoptimizer](https://github.com/zeux/meshoptimizer) are pinned in the npm lockfile. Keep their MIT license notices with any redistributed copies. See [project credits](../CREDITS.md) for the district assets. Source art and its original terms stay with the district. Check individual licenses before moving anything to another project.
