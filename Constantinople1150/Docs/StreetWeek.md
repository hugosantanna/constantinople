# The week in Regia

Development branch, 20 December 2026. The city has a repeating week for ordinary work. The opening morning is Monday. A cycle takes 20 play minutes at the usual speed. Dawn starts the next workday. This calendar does not assign a particular date or festival to the visit.

In the street, **U** cycles through 1×, 6× and 30×. **L** moves to the next part of the day. Only the step from late night to morning changes the date. The clock marks Saturday and Sunday in gold. The filled mark indicates today. In First Hill, **M** shows the day and a short schedule. In the resident route, approach the upstairs bed and use **E** or **A** on a controller to sleep until the next morning. A view saved with **F5** remembers its day when restored with **F9**. A view that predates this field keeps the current day.

## Schedule for the Mangana harvest

| Key | Day | First Hill work |
| --- | --- | --- |
| 1 | Deftéra (Δευτέρα) | Fish deliveries and grape harvest |
| 2 | Tríti (Τρίτη) | Grape harvest and net work |
| 3 | Tetárti (Τετάρτη) | Fish deliveries and wine boat |
| 4 | Pémpti (Πέμπτη) | Grape harvest and net work |
| 5 | Paraskeví (Παρασκευή) | Fish deliveries and grape harvest |
| 6 | Sávvaton (Σάββατον) | Fish deliveries and wine boat |
| 0 | Kyriakí (Κυριακή) | Quiet day on the quay |

Greek forms follow the names in [the discussion of the colophon of Vaticanus gr. 354, note 62](https://uplopen.com/books/10280/files/a89f3c96-163f-47ab-a92c-fce5f4940d73.pdf#page=262), with short labels and modern accent typography. The Latin letters are a pronunciation aid. The two-day weekend highlight, start at dawn, weekly deliveries and daily work schedule are game conventions, grade E. Saturday remains a workday. None of these dates is a claim about a specific monastic rule, fast or market day in 1150.

## What moves

The fishers work the nets and sorting board on the six working days. The carrier walks between them with fish, then returns with an empty basket. The driver leaves the preserved shore house with a loaded donkey on four mornings. He follows 668 m of the shore, crosses the new boardwalk, unloads at the market on the lower quay and returns along 671 m with empty baskets. The animal follows on a 2.2 m lead, including both turning circles. These distances use the original city scale.

At St George a worker gathers grapes and takes them to the wine house on harvest days. On the two shipping days a different carrier follows the upper path past the bakery, descends the same coastal incline the visitor uses and takes a sealed jar to the southern jetty. A second worker carries dry goods inland from the moored skiff. The skiff stays at its mooring between deliveries. This service is fictional. There is no passenger timetable.

The new routines are confined to the First Hill overlay. They are independent of the quest state. The ordinary resident walk is peaceful at night. Launch with both `-ManganaHome -HauntedLane` for a separate night visit that starts upstairs after curfew. Four apparitions move along the street by the monastery and in the abandoned range. They remain away from the bakery and church. They disappear at dawn. The earlier grove demo uses its original site.

## Checks

Use `-Weekday=6 -SkySeconds=1199` for the transition to Sunday. The launch key accepts 0 to 6. A lighting test, a view restored from disk and the return from an interior use an explicit time seek. Only advancing elapsed time or choosing a later morning crosses into another day. Check `HouseHours` for the fixed cycle, `SkyCycle` for both clocks, `HillBookmarks` for a view round trip and the `city-first-hill-plan` and `city-sky-speed` screens in English and Brazilian Portuguese. Verify the native game with the latest assets before treating a source checkpoint as playable.
