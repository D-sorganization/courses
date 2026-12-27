# Local GSPro Playtest & Validation Checklist

A course must **not** be marked `playable` or submitted to SGT until every check below passes on a real local GSPro installation with recorded receipts.

## Pre-Export Checks (Unity / GreenKeeper)

- [ ] Project opens cleanly in the pinned Unity Editor version with zero compile errors.
- [ ] All physical holes listed in the layout manifest have valid tee markers, pin placements, green surfaces, and flyover/aim points in GreenKeeper.
- [ ] Surface tags (fairway, rough, deep rough, bunker, green, water, OB, tee) and physics colliders verified on every hole.
- [ ] Yardages, par, and handicap indices match the selected scoring profile and scorecard.
- [ ] Asset bundle / `.gsp` export completes cleanly without missing shaders or pink materials.

## Local 18-Hole GSPro Playtest

- [ ] Course loads cleanly in local GSPro with no console/crash errors.
- [ ] All 18 holes of the test round played from tee to green (ball lie, bunker bounce, green roll, cup drop, water/OB drops).
- [ ] Lighting, trees, and elevation transitions visually inspected.
- [ ] Playtest receipt (date, host, GSPro version, Unity version, observed issues/fixes) recorded under `courses/<slug>/`.

## Prepare the test round

Choose the tee and rating category from the source card. Run these commands from the checkout. The CSV records expected pars, indexes, printed yardages and modeled route lengths, plus the tee and cup coordinates and the opening bearings. Compare the scorecard and modeled columns when checking an apparent yardage discrepancy. The simulated distance to a selected cup may also vary with its position or a dogleg. Unity-local X points east, Y is up and Z points north. Bearings run clockwise from north.

```powershell
py -3 scripts/native_round.py rivers-bend --list-profiles
py -3 scripts/native_round.py rivers-bend --profile "White/Gold" --category Men --pin 2 --out RiversBend-Round.csv
```

For Lakeview and River’s Bend the card selects the appropriate tee on each pass over the nine physical holes. A nine-hole printed card such as China Creek repeats for the 18-hole test. The printed card number resets at ten while the round number continues. NMSU Roadrunner uses its published par of 74. Gold and Silver at Idaho have separate rating categories. Choose the pin position configured in the native build. The output keeps observed scoring, lies, cup drop, hole advance and penalties blank until someone actually plays the round. Save the filled card with the native export identity, GSPro version and dated round evidence.

### Opposed putts at a selected cup

Generate the putting sheet with `py -3 scripts/putting_check.py polson-bay-championship --out Polson-Putting.csv`. Match its physical hole, pin and source-package digest to the round card. In a practice session on the exported course, locate the two 1.5 m start positions as closely as the simulator permits and putt toward the same cup. Record actual starting positions if they differ, the GSPro green-speed setting, observed roll and cup entry. Prioritize larger measured grades for the first pass.

All coordinates are Unity-local metres. The direction-to-cup fields describe net elevation change from each start. A putt marked downhill starts above the cup. The signed offsets are millimetres relative to the mesh at the cup. Start positions form the opposed pair with the greatest elevation difference among 16 compass headings that straddle the cup elevation. If no pair straddles the cup elevation, the sheet uses the largest opposed difference and labels both starts by their measured elevations. The reported plane fits 16 points on a one-metre-radius circle. Its downhill bearing is clockwise from north. The half-metre column is the maximum absolute center-to-sample grade at that radius. These are measurements of the authored green. Actual break, roll and cup entry depend on native play.
