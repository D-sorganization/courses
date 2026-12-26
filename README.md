# D-sorganization/courses

Public repository for GSPro golf course development, authoring pipelines, versioned course manifests, and automated validation tooling.

## Courses

| Course | Location | Holes | Tees / Pins | Status |
| --- | --- | --- | --- | --- |
| [Sun Willows](courses/sun-willows/README.md) | Pasco, WA | 18 | 90 tees / 72 pins | Authoring scaffold (native GSPro export & playtest pending) |

## Repository Layout

- `courses/<slug>/` — Versioned course manifest (`course-manifest.json`), terrain provenance notes, redistribution-cleared authored metadata, and validation evidence.
- `scripts/` — Reusable validation and build-prep utilities (Python 3.11+).
- `tests/` — Automated unit tests executed by CI (`quality-gate`).
- `docs/authoring.md` — Toolchain version pins (OPCD / GSPro GreenKeeper / Unity / Blender), asset redistribution rules, and authoring workflow.
- `docs/playtest.md` — Local GSPro 18-hole playtest and verification checklist.

## Toolchain & Compatibility

GSPro course authoring uses the official [GSPro Course Creation](https://gsprogolf.com/courses/index.html) and [OPCD (Open Platform Course Designer)](https://zerosandonesgcd.com/open-platform-course-designer/) pipelines with Unity, Blender, Inkscape/QGIS, and GSPro GreenKeeper. See [docs/authoring.md](docs/authoring.md) for exact version pins before installing or opening Unity projects.

## Local Validation

```bash
pip install ruff pytest
ruff check .
pytest -q
```

## Policy

- Do not commit private personal files, local license keys, API credentials, unlicensed third-party assets, or unverified imagery/scorecard scans.
- Do not mark a course playable or submit to SGT until native GSPro export and an actual 18-hole local playtest pass with recorded receipts.
