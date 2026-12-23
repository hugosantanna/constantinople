# East Gardens sound

The running channels lead down from the gardens to water against the quay.
During daylight one bird calls from the orchard and gulls call over the
water. At dusk the orchard gives way to insects. A few stones shift and
drops fall in the old court. There is no continuous water source in Daphne.

The sounds, timings and exact positions are grade D design choices for this
walk. They carry no claim about historical species, acoustics or the exact
location of an ancient fountain. All sources are original numerical synthesis.
No recording, sample library or external runtime plug-in is used.

## Build and verify

`Tools/upper_palace.py` calls `east_sounds.generate(sound_folder)` alongside
the palace lyre. The normal installer imports the sources into
`/Game/Soundscapes` and marks the three `Loop` waves for looping. The First
Hill sound log should show 148 loaded and expected with the current 127
base sounds, four Apollo notes and 17 East Gardens sources. Other maps
retain the base bank.

To check the generators separately, run from District and supply a scratch
directory. The second command reads those files and repeats synthesis in
memory. Neither command opens Unreal.

```text
python -B Tools/east_sounds.py <scratch-directory>
python -B Tools/east_sounds_check.py <scratch-directory> --repeat
```

The checker compares the names against the C++ bank, verifies the mono
32 kHz 16-bit format, levels, endpoints and loop splice, and bounds
simultaneous water sites by testing their spheres including the release
margin. A seam score of one means the splice step is one standard deviation
of ordinary sample differences within the loop. These checks apply to source
PCM. Listen again to a cooked build to check compression and stereo placement.

## Runtime

`FEastSounds` belongs to the existing `URegiaAcoustics` instance. Its waves
use the same audio device, mix, spatial attenuation and distance filtering
as the streets. The master mix and controls are unchanged. A mono source can
move across the stereo field as the camera turns. Random entry offsets and
small differences in pitch separate the wave wash between adjacent berths.

The ordinary listener update supplies metres, mix interval and dungeon
exclusion. A moving listener within earshot also checks for cover about
every 0.62 seconds. One short static ray suffices under open sky. Three
blocked rays damp the sound under a roof, including broad arcades. This
is a shelter approximation. It cannot distinguish a closed window from
an open one. Entering a dungeon releases the voices and clears pending
accents. Only two water sites can be in range at once. A single ambient
accent plays between irregular rests.

`FEastWater` calls `SetGate` with the current opening fraction. It also
uses `Work` once per transition for `EastSluice` or `EastLatch`. These
local mechanical sounds are independent of the ambient accent budget
and leave the fishing impact counter alone.

## In-engine listening walk

Positions are world metres in the District frame. Use the named features
as camera targets, stand on adjacent walkable ground and turn slowly.
Allow about a minute at the quay to hear the less frequent accents.

| Feature | Target in metres | Check |
| --- | --- | --- |
| Upper channel | (65, 405, −4.15) | A light trickle and individual drops, with crickets near dusk. |
| Lower cascade | (65, 484, −8) | A broader rush. Walk beyond the basin and listen for a gradual release. |
| Nea forecourt | (148.15, 520.48, −14.28) and (153.67, 528.82, −14.28) | A lighter rill to the north, a fall to the south. Walk under the portico and listen for shelter. |
| Orchard | (149, 390, −13.6) | Birds sound above the listener by day. Insects sound near the ground at dusk and soften late at night. |
| Residential fruit courts | (326.73, 497.95, −31.01) and (275.68, 490.70, −28.50) | Songbirds and insects alternate at the store orchard and pear walk. |
| Mint and nursery wells | (341.63, 435.22, −30.88) and (194.32, 640.61, −31.09) | A few drops near each lip. No loop should fill the lane. |
| Irrigation trough | (176.50, 386.53, −12.84) | Open and close the sluice in daylight. The stream follows the blade, leaving a few drops as it seats. |
| Imperial stair | (59, 754, −32.8) | Lap below the landing and a distant gull over the water by day. |
| West gate | (−1, 783, −32.8) | Water comes from the quay edge to the south. Walk east toward the launch. |
| Launch | (18.92, 779.49, −33) | Short strains, timber and rigging come from the mooring. The berth grows quieter late at night. |
| Daphne dry court | (−10, 348, −0.8) | Isolated stone and drip sounds. Descend into the dungeon and check that both fade out. |

Return to a garden after time underground. Accents should resume with a
fresh pause, without a burst of overdue calls. Check that a muted mix stays
muted and that an indoor visit attenuates the outside sounds. For an audio
capture, use the game's normal sound-enabled recording path. Silent test
runs load the bank but do not mix voices.
