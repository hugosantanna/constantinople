# Rehearsing a conversation

Start the [local game server](../Chronicle/README.md). Open **F3 → Rehearse** in the game, choose **Rehearse dialogue** in an actor’s Motion tab or try these linked takes. The reader covers the 37 scripted exchanges in the two opening chapters, in English and Brazilian Portuguese. Later scenes use the same runtime when they have a speaker.

* [Anna raises the last loaf](http://127.0.0.1:11500/Tools/rehearsal.html?node=oven&t=1.08). Start in the street, inspect her face and switch to Hands. Look for white above the iris and a sliding grip. Step to the end of her question.
* [Leon after a bout](http://127.0.0.1:11500/Tools/rehearsal.html?node=won&t=2.15). Watch the gesture end. He should settle and wait for an answer. His hand should stay with the staff.
* [Zoe’s tablet](http://127.0.0.1:11500/Tools/rehearsal.html?node=rope&camera=street&t=4.25). Compare the line under tension at the catch and at 0.55 s. Step backwards and check the attachment.
* [The stranger at night](http://127.0.0.1:11500/Tools/rehearsal.html?node=proof&hour=night&t=2.15&lang=pt). Compare the first glance with his return to the listener.

Select a phrase to jump to it. Use Space to play or pause with the background focused, arrows to step at 30 frames per second and B to compare the authored body clip with the directed face and gaze. The ochre curve shows estimated jaw motion. The green band is the cue to look at the article. The coral line rises when the speaker rounds the lips. Select **Mouth** to see the front teeth, corners and lip seal. This tool has no voice recordings. **Copy take link** includes the scene, language, hour, inspection camera, time, comparison state, detail profile and four adjustments. A link requires the same checkout and local service. **Play with settings** applies the direction to the game for that visit. It does not skip any part of the story. The rehearsal never opens a saved journey.

| Direction | What changes |
| --- | --- |
| Speaking pace | Length of vowel beats, breath spaces and pauses in the text. The physical lift retains its own clock. |
| Eye contact | Weight of the procedural aim relative to the actor’s authored head and eye movement. |
| Attention to object | How much the actor looks toward the raised object before returning to the listener. |
| Emphasis | Jaw travel, brow changes and punctuation gestures. |

## What the cameras taught us

A looping talk animation repeated the same point long after a sentence ended. [Delivery](../Chronicle/Engine/delivery.mjs) now gives each character a pace, a first breath and a finite gesture. Punctuation, vowel groups and short closures estimate the rhythm of each translation. Words such as names, silent letters and foreign quotations can still produce a poor reading. This is a visual blocking aid. A recorded performance would need a reviewed timing track.

The lips anticipate the next vowel, with a stronger purse on U and O. The tongue lifts earlier than the jaw for several consonants, and M, P and B normally produce a seal. The lower lip and tongue live under the chin. Subtract the jaw translation when setting the lower lip. The recorded mouth shapes on the body clip have already moved the corners. Recover the recorded rounding from the upper lip’s forward motion before blending a new one, or the same corners can move twice. Older character packs keep their original chin treatment until a rebuild.

[Attention](../Chronicle/Engine/attention.mjs) works after the body mixer. The world-space listener and the held article guide the neck, head and two eyes. The eyes lead, then the chin follows. A rotation measured from the joint to the pupil would add about eight degrees of error. The openings sit below the joint origins. Offset the ray origins by the scaled 2.48 mm instead. Preserve the eyelid’s translation over the globe as well as its rotation. Before the next sample restore every altered transform, even if time has not moved. The animation mixer can skip an unchanged track.

Initially the gaze missed Anna’s loaf by almost 19° near the top of the lift. Letting her neck participate and adjusting lid travel brought it within 5.2° at 1.20 s on the groomed cast. Interpolating between the positions of the camera and a nearby wrist also made her head accelerate close to the wrist. At 60 Hz the test showed a peak of about 289°/s. Blending angles reduced it to 113°/s in this shot. Limiting head travel still means the eyes can miss the mark while an object is well below the chest. Look at the actual gesture before adjusting a limit.

Use the [rehearsal checks](ChronicleQA.md) on a freshly prepared cast. `Tools/check_reading.mjs` reads the animation channels of the GLBs in memory without their textures. It checks six marks per translation, compares the wrist and article between the two modes and repeats a directed sample after switching back. At five fixed listener positions the largest angular error at 2.17 s was 0.51°. The visitor’s approach, mobile lens and a moving hand can change that result. The browser captures include the rendered surfaces and live light. They use a temporary clipboard inside the test browser.

The groomed cast on `66e8167` had 78 sky fields with 2,320,832 bytes of lighting data. All 23 generated files matched the independent trial. The validation pass reported zero warnings and errors, and the clothed traveller with sash and first-person arms imported in Blender with the three sample comparisons within 0.001 mm. These are measurements of that particular build. Repeat after changing geometry.
