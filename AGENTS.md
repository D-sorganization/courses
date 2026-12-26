# AGENTS.md — D-sorganization/courses

## Repository Scope & Safety Rules

- **Public repository hygiene:** Never commit private files (including anything from personal/Home projects), local license keys, API keys, `.env` files, or personal/private cloud download links.
- **Asset & redistribution provenance:** Only commit editable authored assets, geometry, scripts, and manifests whose redistribution rights are verified. Keep unlicensed third-party assets, raw proprietary imagery, scorecard scans, and third-party toolkits out of git history; document omitted inputs and reproducible retrieval steps in the course README.
- **No false playability claims:** Do not mark a course as playable or publish to SGT until native GSPro export and an actual 18-hole local playtest succeed with recorded receipts in `docs/playtest.md` / course validation notes.

## Engineering & PR Standards

- One issue, one non-draft PR targeting `main` (<500 changed lines unless `large-pr-approved`).
- TDD (failing test first), Design by Contract, Law of Demeter, DRY.
- Required CI check on `main`: `quality-gate` (`ruff check .` and `pytest -q`).
- Run `ruff check .` and `pytest -q` locally before pushing.
- Never use `--admin` merges or weaken required checks.
