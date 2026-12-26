"""Unit tests for scripts.validate_manifest."""

from __future__ import annotations

from pathlib import Path

from scripts.validate_manifest import (
    validate_manifest_data,
    validate_repo_manifests,
)


def _valid_manifest() -> dict[str, object]:
    return {
        "schema_version": "1.0.0",
        "slug": "sample-course",
        "name": "Sample Course",
        "location": {"city": "Pasco", "region": "WA", "country": "US"},
        "holes": 18,
        "tees_total": 90,
        "pins_total": 72,
        "status": "authoring-scaffold",
        "playable_verified": False,
        "sgt_published": False,
        "toolchain": {
            "target_simulator": "GSPro",
            "pipeline": "OPCD / GreenKeeper / Unity",
        },
        "provenance": {
            "terrain_source": "public-lidar",
            "redistribution_cleared": False,
        },
    }


def test_repo_manifests_are_valid() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    assert validate_repo_manifests(repo_root) == []


def test_rejects_sgt_published_without_playtest() -> None:
    manifest = _valid_manifest()
    manifest["sgt_published"] = True
    errors = validate_manifest_data(manifest, expected_slug="sample-course")
    assert any("sgt_published" in err for err in errors)


def test_rejects_playable_without_playtest_verified_status() -> None:
    manifest = _valid_manifest()
    manifest["playable_verified"] = True
    errors = validate_manifest_data(manifest, expected_slug="sample-course")
    assert any("playable_verified" in err for err in errors)


def test_rejects_slug_mismatch() -> None:
    manifest = _valid_manifest()
    errors = validate_manifest_data(manifest, expected_slug="other-course")
    assert any("does not match directory" in err for err in errors)


def test_rejects_invalid_hole_count() -> None:
    manifest = _valid_manifest()
    manifest["holes"] = 12
    errors = validate_manifest_data(manifest, expected_slug="sample-course")
    assert any("holes must be" in err for err in errors)
