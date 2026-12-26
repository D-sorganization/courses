# Local GSPro Playtest & Validation Checklist

A course must **not** be marked `playable` or submitted to SGT until every check below passes on a real local GSPro installation with recorded receipts.

## Pre-Export Checks (Unity / GreenKeeper)

- [ ] Project opens cleanly in the pinned Unity Editor version with zero compile errors.
- [ ] All 18 holes have valid tee markers, pin placements, green surfaces, and flyover/aim points in GreenKeeper.
- [ ] Surface tags (fairway, rough, deep rough, bunker, green, water, OB, tee) and physics colliders verified on every hole.
- [ ] Yardages, par, and handicap indices match the course manifest (`course-manifest.json`).
- [ ] Asset bundle / `.gsp` export completes cleanly without missing shaders or pink materials.

## Local 18-Hole GSPro Playtest

- [ ] Course loads cleanly in local GSPro with no console/crash errors.
- [ ] All 18 holes played/verified from tee to green (ball lie, bunker bounce, green roll, cup drop, water/OB drops).
- [ ] Lighting, trees, and elevation transitions visually inspected.
- [ ] Playtest receipt (date, host, GSPro version, Unity version, observed issues/fixes) recorded under `courses/<slug>/`.
