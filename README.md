# D-sorganization/courses

Public repository for GSPro golf course development, authoring pipelines, versioned course manifests, and automated validation tooling.

## Courses

| Course | Location | Holes | Tees / Pins | Status |
| --- | --- | --- | --- | --- |
| [Buckskin Golf Ranch](courses/buckskin/README.md) | Richland, WA | 9 | 27 / 36 | Authored, native test pending |
| [China Creek Golf Course](courses/china-creek/README.md) | Arlington, OR | 9 | 36 / 36 | Authored, native test pending |
| [Lakeview Country Club](courses/lakeview/README.md) | Baker, MT | 9 | 36 / 36 | Authored, native test pending |
| [New Mexico State University Golf Course](courses/new-mexico-state/README.md) | Las Cruces, NM | 18 | 72 / 72 | Authored, native test pending |
| [Polson Bay Championship Course](courses/polson-bay-championship/README.md) | Polson, MT | 18 | 72 / 72 | Authored, native test pending |
| [Polson Bay Olde Course](courses/polson-bay-olde/README.md) | Polson, MT | 9 | 27 / 36 | Authored, native test pending |
| [River’s Bend Golf Course](courses/rivers-bend/README.md) | Thompson Falls, MT | 9 | 36 / 36 | Authored, native test pending |
| [Sun Willows Golf Course](courses/sun-willows/README.md) | Pasco, WA | 18 | 90 / 72 | Authored, native test pending |
| [University of Idaho Golf Course](courses/university-of-idaho/README.md) | Moscow, ID | 18 | 72 / 72 | Authored, native test pending |

Palouse Ridge Golf Club in Pullman is already in the [SGT course catalog](https://simulatorgolftour.com/course_manifest.json) as course 1334 by ptoad.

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
