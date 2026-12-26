"""Validate course-manifest.json files across courses/*/."""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path
from typing import Any

LOGGER = logging.getLogger(__name__)

REQUIRED_TOP_LEVEL_KEYS = frozenset(
    {
        "schema_version",
        "slug",
        "name",
        "location",
        "holes",
        "tees_total",
        "pins_total",
        "status",
        "playable_verified",
        "sgt_published",
        "toolchain",
        "provenance",
    }
)

VALID_STATUSES = frozenset(
    {
        "authoring-scaffold",
        "in-development",
        "export-verified",
        "playtest-verified",
    }
)


def validate_manifest_data(data: dict[str, Any], expected_slug: str | None = None) -> list[str]:
    """Return a list of validation error strings (empty when valid)."""
    if not isinstance(data, dict):
        return ["Manifest root must be a JSON object."]

    errors: list[str] = []
    missing = sorted(REQUIRED_TOP_LEVEL_KEYS - set(data.keys()))
    if missing:
        errors.append(f"Missing required keys: {', '.join(missing)}")
        return errors

    slug = data["slug"]
    if not isinstance(slug, str) or not slug.strip():
        errors.append("slug must be a non-empty string.")
    elif expected_slug is not None and slug != expected_slug:
        errors.append(f"slug '{slug}' does not match directory '{expected_slug}'.")

    holes = data["holes"]
    if not isinstance(holes, int) or isinstance(holes, bool) or holes not in {9, 18}:
        errors.append("holes must be an integer equal to 9 or 18.")

    for count_key in ("tees_total", "pins_total"):
        val = data[count_key]
        if not isinstance(val, int) or isinstance(val, bool) or val <= 0:
            errors.append(f"{count_key} must be a positive integer.")

    status = data["status"]
    if status not in VALID_STATUSES:
        errors.append(f"status '{status}' must be one of: {', '.join(sorted(VALID_STATUSES))}.")

    playable = data["playable_verified"]
    sgt_pub = data["sgt_published"]
    if not isinstance(playable, bool) or not isinstance(sgt_pub, bool):
        errors.append("playable_verified and sgt_published must be booleans.")
    elif sgt_pub and not playable:
        errors.append("sgt_published cannot be true when playable_verified is false.")
    elif playable and status != "playtest-verified":
        errors.append("playable_verified cannot be true unless status is 'playtest-verified'.")

    provenance = data["provenance"]
    if not isinstance(provenance, dict) or not isinstance(
        provenance.get("redistribution_cleared"), bool
    ):
        errors.append("provenance.redistribution_cleared must be a boolean.")

    return errors


def validate_manifest_file(path: Path) -> list[str]:
    """Load and validate a single course-manifest.json file."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"Failed to read/parse {path}: {exc}"]
    return validate_manifest_data(raw, expected_slug=path.parent.name)


def validate_repo_manifests(repo_root: Path) -> list[str]:
    """Validate all courses/*/course-manifest.json files under repo_root."""
    courses_dir = repo_root / "courses"
    if not courses_dir.is_dir():
        return [f"Missing courses directory at {courses_dir}"]

    manifests = sorted(courses_dir.glob("*/course-manifest.json"))
    if not manifests:
        return ["No course-manifest.json files found under courses/*/"]

    all_errors: list[str] = []
    for manifest in manifests:
        for err in validate_manifest_file(manifest):
            all_errors.append(f"{manifest.relative_to(repo_root)}: {err}")
    return all_errors


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    repo_root = Path(__file__).resolve().parent.parent
    errors = validate_repo_manifests(repo_root)
    if errors:
        for err in errors:
            LOGGER.error("%s", err)
        return 1
    LOGGER.info("All course manifests validated successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
