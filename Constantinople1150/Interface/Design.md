# Reading the city

Regia uses the street itself to explain what a person can do. A name appears on arrival, a small plan takes its place, a seal picks out a witness, and a conversation opens along the bottom of the view. Keep the person, building or object that prompted the interaction visible. Give the whole screen to decisions that need comparison, such as choosing equipment or a route.

Use [Implementation](Implementation.md) for rendering, input and save ownership. The dimensions below come from the Unreal source. They describe **logical canvas units** before scale and centring. They are independent of the resolution at which the world renders.

## Iron development direction

Use [Iron](Variants/iron/style.json) for current dungeon playtests. Inspect the [OpenGame studies and design decisions](References.md#iron-study) before starting a new screen. **Regia** is the original city interface. **Folio** retains the illustrated alternative. Iron opts into a native set of layouts, a separate map treatment and different focus drawing. The baseline measurements below remain useful for comparisons.

| Decision | Iron rule |
| --- | --- |
| Read or act | Put bone text `#E9E3D6` on charcoal `#0B0B0E` or `#1E1E22`. Use `#C4C0B7` for supporting text. A crimson field or lower edge identifies focus. Give persistent states an icon, a word or an underline. Disabled actions show their actual blocker. |
| Enter and pause | The loft supplies the title background. Keep the live resident beside the action column. Settings and help can use the centre of the screen. Escape offers Cancel first on exit. The mouse, keyboard and pad use the same controls. |
| Inspect | Keep the fighter visible between the item grid and fixed comparison. Use the same mesh recipes for the icons, fighter and turntable. Preserve item colours. Show a pending sale in its own action with its actual payout. A shortcut beside a price has a distinct keycap. |
| Stow and upgrade | At home, separate the equipped kit, selection and rank. Compare the selected weapon’s current and next rank. Report stored material, cost and remaining balance. A bell proves a victory and stays in the chest. Show an unbanked satchel as at risk. |
| Fight | Keep the player, enemy and windup visible. Health and mana border the lower action group. The stamina line runs across that group. The weapon marks world attacks. Spells and the flask are live controls. Show the source and amount of the last blow on defeat. |
| Navigate | Preserve the level’s actual projection. Put the next step, place and reason for going together. Show the objective’s real tracked, locked or completed state. Keep the person visible and leave the centre of the scene open for movement. |
| Review a model | Use the live stage and sample code. Read the actor, weapon, motion and frame in the [model review](../Docs/ModelReview.md). Keep enough margin around the tip, off hand and head at contact and during the windup. |

### Test each change

Pair English with Brazilian Portuguese at 1600 × 900, 960 × 1080, 1024 × 768 and ultrawide. Include the larger text setting on screens that support it. Inspect a short and a long label, focus above and below, one state change and the return path. Check the smallest legal target, its cut corners and a click just outside it after a resize. Inspect both the visible keycap and the actual binding when changing input devices. Keep combat cues legible during bright attacks and in the dark. Share only the variant ID, source revision, map, take, frame and actionable observations in Git. Keep captures and profiles private.

## Original city baseline

### Shape, colour and lettering

| Element | Treatment and meaning |
| --- | --- |
| Reading surface | Ink `#091517` and slate `#172D30` support ivory `#FFF4DD` text. Mist `#B9CACA` carries secondary information. A translucent edge leaves the world visible. Give the text itself a quiet, dark field. |
| Frame | A thin brass `#A98049` stroke follows the clipped corners. A fading rule separates content. Reserve the flower and flanking diamonds for a change of section. The [original marks](../District/Source/Regia/YardMenuArt.h) share a 100 × 100 drawing square. |
| Focus | On pause buttons and street replies, a pale paper-to-honey fill reverses the lettering to dark ink. The extra diamond or chevron identifies the active choice even without colour. Keep a locked row visible, give it a lock and skip it during navigation. |
| State | Gold `#F2CD8E` carries the main objective. Pale blue `#96D3FD` marks an optional one. In [StoryHUD](../District/Source/Regia/StoryHUD.cpp), a circle identifies a person and a diamond a place or task. The centre changes from an exclamation mark for new work to a star for active work or a question mark for a return. |
| Consequence | The journal uses indigo, thread and red wax. The campaign book uses a dark teal register and a light leaf with dark writing. Garnet identifies the consequential action in a pause confirmation. Keep **Cancel** first and initially focused. |

The [variant selector](README.md) compares 14 shared sRGB colours used by [FPaint](../District/Source/Regia/YardMenuPaint.h). The illustrated guide and scene-specific pigments have their own sources. Compare each variant on a focused pause button, a light ledger page and a dark fight. Check the boundary between shared and local colours, especially the lettering on a focused reply.

### What a variant changes

| Surface | Live controls and emphasis | Keep stable during a palette comparison |
| --- | --- | --- |
| Landing, speech and pause | Ink, Slate and Ivory set reading contrast. Gold and Honey mark active choices. An underline distinguishes the active device in the key guide. | Harbour miniature, actor, camera and character pose |
| Settings and map | Check the selected row, quest card, seal, active pin, time caption and map backdrop. | Engraved place names, map plates and icons in the printed guide |
| Journal and ledger | Ivory also supplies the light page. Check dark Ink on that page and Mist against Slate. Read the verdict before confirming it. | The order of arguments and the two-step confirmation |
| Gear and talents | A pending sale keeps its price and moves emphasis away from Equip. A refund marks the pending confirmation. A garment without an effect follows its actual ownership state. | Equipment models, earned rewards and comparison values |
| Combat and exploration | Main and side accents use Gold and Azure. The dark field follows Ink. | Health, mana, stamina and the colours of elemental effects |

For native implementation use `PanelTint(original, role)` at draw time. Local tints created before the launch options are read cannot follow the chosen variant. [InterfaceStyle.cpp](../District/Source/Regia/InterfaceStyle.cpp) treats an explicit Regia wire and an unstyled launch alike.

Use **Cormorant Garamond** for display and **Source Sans 3** for reading. On panels that opt into the guide fonts, the change to display type happens at size **29** before scaling. The [pause home](../District/Source/Regia/PauseDraw.cpp) uses 59 for its heading, 27 for the scene and 32 or 35 for its actions. The [tracker](../District/Source/Regia/StoryHUD.cpp) uses 16 for category, 30 for title, 22 for action and 18 for hint. Give instructions in the action line and reserve the hint for a location, key or condition.

The printed [city plan](../District/Tools/guide.py) has separate typesetting. Its title is 69 in English and 56 in Brazilian Portuguese, with 33-unit destination names. The longer translated title keeps the same margin. Shorten the copy or give it another line before shrinking a whole control.

## Surfaces and variants

For a reference frame of width `w` and height `h`, start with `min(viewportWidth / w, viewportHeight / h)`. Some panels then expand into available width. Each breakpoint below compares viewport width divided by height.

| Family | Composition and changing states |
| --- | --- |
| [Landing register](../District/Source/Regia/ArrivalDraw.cpp) | The crossing gives way to the clerk, six callings and a farewell. Keep the live visitor between the leaves. Fit 1240 × 900, cap width at 1800 and each leaf at 342–425. The shade extends past the controls to the viewport edge. Space skips the voyage. Up and Down browse, Left and Right turn, Enter accepts and K preserves an existing kit on replay. |
| [Street guide](../District/Source/Regia/Guide.cpp) | A 1024 × 120 area title fades in over 0.53 s and out from 2.11 to 2.96 s. A 202-unit square at upper right shows 58.43 m of neighbourhood, with a separate name strip and north plaque. A site opens a 1024 × 444 reading card. Leave the lower strip free for actions and notices. H or F1 shows keys, F4 sources and F10 a clean street view. |
| [Street conversation](../District/Source/Regia/StreetTalkDraw.cpp) | Anchor the panel 22 units above the bottom. Pair the speaker and role with up to six lines of speech at size 23. Up to four replies use size 21, heights 45 or 62 and gaps of 6. Below 1.17, stack the speaker above the answers and change the fit from 1030 × 760 to 650 × 1040. Focus changes a numbered cap to a gamepad A when appropriate. |
| [Bakery note](../District/Source/Regia/YardJournalDraw.cpp) | J or RB + L3 opens the note during the bakery case. The right-hand folio is 720–810 wide and 702 high. A choice extends it to 836. Two verdicts share a baseline with a 16-unit gap. Clicking a verdict selects it. Confirm twice with Enter or A to commit. Back first cancels confirmation. |
| [Campaign book](../District/Source/Regia/ChapterLedger.cpp) | Three entries lead to the main story, the optional names and the bakery note. The spine sits at 39.8% of the spread. Below 1.13, the register becomes a tab row above the page. Fit 1120 × 900 or 774 × 1176. A tracking button appears only for the unfinished optional quest after unlock. |
| [Bronze Yard](../District/Source/Regia/YardMenuDraw.cpp) | Keys 1–4 or the shoulder buttons reach equipment, spells, talents and training. The list and details frame a live preview. Talents replace it with a tree. Use 30-unit margins and panels from y 105 to 785. At 1920 × 1080 the 1240 × 900 fit produces a 1600-unit canvas at 1.2×, two 427.2-unit sides and a 685.6-unit centre. |
| [Object collection](../District/Source/Regia/YardCollectionDraw.cpp) and [combat study](../District/Source/Regia/YardStudioDraw.cpp) | F8 from equipment opens an object view with heading, data and controls around a 3D model. Fit 1140 × 900. F7 in the Yard opens the study. A 360 × 852 settings column on the left identifies the A or B comparison and leaves the test visible. |
| [Fight](../District/Source/Regia/YardHUD.cpp) and [church](../District/Source/Regia/CryptHUD.cpp) | Fit combat at 1410 × 855. Keep vitals, spell slots and potions clear of the opponent and attack cues. A result curtain adds the score, review and next action. Church dialogue, retry and exploration use 1240 × 900. The objective contracts during combat so it can share the fight layout. |
| [Pause](../District/Source/Regia/PauseDraw.cpp) | Five pages cover home, controls, key guide, quit and return to street. The harbour illustration shares the wide home and confirmation spread. Fit 1224 × 832 or 1350 × 886 for the key guide. Below 1.19 these become 760 × 1060 and 760 × 1340. The home rows grow from 68 to 85 high. The guide changes exploration bindings inside the chapter. |

## Bell Vault combat

**F2 · Combat camera** has four positions. Player stays centred on the resident. Adaptive starts square to the hall and frames the action. Left diagonal and Right diagonal keep that framing from either side. Flip between the two while the Keeper is preparing a blow. Both shoulders and the weapon should read with the combat panel closed. Check a sidestep with each view. Movement and stick aim stay aligned with the screen. A floor click stays attached to the selected paving stone as the camera moves.

The Vines Lane prompt uses the same bronze bell as the room and the right branch of the exit choice. The left branch uses a staircase. Preserve the icons and verbs as well as the colour difference. Keep the vault descent optional. Hide the prompt outside the loft and final approach, during a conversation, behind another menu or in photograph mode.

At rest, one card explains the stake, the next shows the actual loadout and a third lists controls. The E or A prompt outside becomes F or Y inside. In a fight the centre of the screen belongs to the player's feet, the next enemy strike and damage at the point of contact.

Compact puts the three resource bars at upper left. The opposite corner holds combo, total damage, enemies left and iron. Reserve the upper centre for the Keeper and urgent warnings. Leave the lower centre open for a retreat. A spell shows its cost, binding and icon, then a cooldown arc when spent. Hover for the name. Detailed keeps the names, elapsed time and longer input reminders visible. Keep the binding and action together in both layouts. The health numbers and shortcut keys must survive the smallest supported window.

Watch the bow duel from each camera angle. Both fighters gradually share the frame as they separate. In a close fight, the view should follow the resident again without a jump. Use F2 to switch to player framing and compare how much of the opponent's head, striking arm and warning are visible. Floating values should separate from the bodies. An incoming hit must be readable even with three outgoing hits on the same frame. In Pack, hold a longbow on the hounds. The camera should ease along the shaft and let you read the furthest impact. Sidestepping enemies should never pull a stationary cursor back and forth. Compare Adaptive and Player with the same zoom.

Match the rectangles in [the combat HUD](../District/Source/Regia/DelveHUD.cpp) to the pointer targets. At an aspect ratio below 1.28 the briefing stacks. The tuning panel uses its own [layout and hit tests](../District/Source/Regia/DelveTuning.cpp). Compare both languages, the narrow window and a wide view on one build. Check critical numbers, incoming hits and shield breaks on the same crowded frame.

## One objective at three distances

**Across the district.** M or View opens the illustrated 2048 × 1152 plan. Eleven rows sit in a 645-unit western column. Keys 1 through 9, 0 and B select destinations. Arrows or the D-pad move focus and Enter or A travels. At the well use 0, at the bakery use 3. A matching seal links a row to the printed pin. The 458 × 232 objective card moves between two patches of sea to leave the visitor arrow visible.

**On foot.** The 428-unit tracker begins at (26, 23), opposite the neighbourhood plan. Its action and hint can each occupy two lines. A visible target carries distance and a seal. A concealed or off-screen target gets a bearing. When a witness is away at night, explain when to return. A decision in a book needs a key hint and no invented destination.

**Inside the chapter.** Tab or RB + View opens the campaign book from the street. After the bakery verdict J also routes there. Travel to Upper Lykos starts in the book. M or View now opens a [local floor plan](../District/Source/Regia/ChapterMap.cpp) with an 800 × 510 drawing field, visitor heading and dotted bearing. Below 1.19 the legend moves under the plan and the frame changes from 1300 × 780 to 908 × 982. T or X switches tracking in the crypt at steps 3 and 5 while names remain and combat is inactive. The next optional marker follows the nearest unreturned tag.

## Comparing an item with its fitting

Keep the model at one scale through a turn. Preserve enough margin for the tip of a pole, the bowstring and the rim of a shield. At a quarter turn, look for missing thickness, intersecting layers and hidden handles. At a half turn, check the reverse surface and attachments. The first frame is the model’s authored orientation. Inspect grip direction, side of the body and overlap with adjacent pieces in the fitting view.

Keep focus and slot labels stable as the piece changes. Include the name, equipment slot and item position in the reading order. The same object in English and Portuguese should occupy the same space. In a side-by-side review match the angle and state of the object before comparing text, finish or lighting.

## Reading and operating the controls

- Use a short verb with the key. E or A speaks on the street. In a conversation, arrows, wheel and D-pad move focus, 1–4 choose directly, Enter or A replies and Esc or B leaves. In combat E bashes. Label the current context.
- Esc or Menu pauses live play. An open book, map or inspection can consume Back first. In pause, the five adjustments are mouse sensitivity (25–300% in steps of five), mouse Y inversion, keyboard and stick speed, volume and field of view. The separate O or F2 street panel also offers brightness, render scale, sharpness and frame limit. Its reset replaces the full preferences object, including mouse values.
- P switches between English and Brazilian Portuguese on the street, in conversations and in the books. Check both versions with a pointer and a controller. Compare long labels, accents, decimal commas, line breaks, disabled states and focus after Back. Use the drawn directional pad where fallback glyphs can fail. The render scale setting changes the 3D image while the HUD keeps its canvas dimensions.
- Keep [historical interpretation](../Docs/HISTORICAL_SOURCES.md) distinct from the [fictional chapter](../Docs/BellBelow.md). Preserve conjecture labels on the guide and the K mosaic visibility control. The campaign’s witness seals and dotted directions describe play objectives.
