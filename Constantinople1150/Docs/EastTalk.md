# Voices of the East Gardens

A good direction is something the speaker would have a reason to know. The net mender can point towards the marble steps, the guard knows where to turn and the gardener can explain the irrigation gate. No quest or journal entry is necessary. All dialogue in this group is original fiction, grade E. It offers no testimony about a particular person or event.

## Finding people

* At the imperial landing, stop by the bench under the awning. The two passengers are waiting for different people. Ask one and then the other.
* At the water garden find the gardener on the circuit between the beds. Find the turning wheel on the dry bank and try the gate. The water stops at night.
* On the kitchen street, look for a stalk of wheat carved on a board opposite the ovens. A carrier takes wrapped bread across the street. Walk the other way with the wine and speak to both supper guests at the steps. Ask each twice. Find the window seat upstairs, then return after dark when the counter is unattended.
* Walk the service side of the Nineteen Couches. The cook points out the distinction between the hatch and the door. Ask the steward about the rings overhead.
* At the vineyard, take the path of the gardener who heads downhill from the stalls. At dusk, return by the sail loft or the guard stair and listen to the lamp tenders.

## How it works

The game uses its usual neighbourhood greeting, in English and Brazilian Portuguese. The two personal lines belong to one duty. The next two give a local direction and a comment about the place. The last changes after dark. Existing journal news has priority. Repainting the screen or changing languages repeats the current reply without consuming a turn. The exchanges use text and the existing conversation poses. There is no recorded speech in this addition.

The [appointments](../District/Source/Regia/EastTalk.inl) are restricted to First Hill. Each uses the first point of a worker’s authored route in centimetres. A clothing change, a new appointment earlier in the list and walking away from the start do not change the speaker. When a start point changes, check the new position, duty and both translations before updating its row.

Run `python -B Tools/east_talk_check.py` from District after the campaign bake. It checks names, line lengths, uniqueness, the exact task and a single matching binary route. The game’s `CheckYard` rehearsal also checks the C++ lookups, four distinct visits at each hour, both languages, exclusion from other maps and priority of the investigation.
