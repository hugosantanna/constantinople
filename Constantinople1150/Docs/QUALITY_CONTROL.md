# Acceptance
Inspect skyline over 100 m, architecture at 10–100 m, human scale at 1–10 m and close views at 20 cm–1 m. Compare identical cameras and light. Check seams, repetition, stretching, flat ornament, weight, floating parts, empty spaces, edge wear and construction logic.
At milestone review score historical fidelity, architecture, geometry, materials, close detail, lighting, wear, storytelling, consistency, immersion, stability and runtime performance individually out of ten with evidence. Target 9 or better. Leave untested categories explicitly unrated. Attach severity, location, evidence, cause, fix and retest to defects. Require Blender and in-engine inspection before acceptance.

## 88 · Regression checks

* Rebuild with Rebuild.ps1 -GeometryOnly -CheckCloth in the source checkout. Run District/Tools/renewalcheck.py and District/Tools/postcheck.py --strict. Inspect all four lower exedrae, alternate surfaces at joins, and confirm the ornament against its actual support.
* Walk from the western court into the narthex. Reach the east end, face the relic and press E or gamepad A. Check text, camera, exit and re-entry in English and Portuguese. Confirm that a distant or turned-away player cannot take the item. Compare Crimson, Wine, WhitePier, Hitch and Globe on RenewalFlight against the corresponding geometry. Save raw screenshots before approving the release.
* The installed game passed Flight, CloakLight, PorticoVault, AvatarRun, BreadTrade, WalkFilm, Landmarks, Shoulder, Plaques, Bookmarks, HomeCheck, SouthCheck, RelicStudy, RenewalFlight, PorchChecks, HallVaults, PierVaults, PorchFlight, LimeFlight and CrownFlight with the crowd audit. Screen tests used the same release. Keep the last known-good game while testing its replacement.
