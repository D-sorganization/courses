import hashlib
import json
from pathlib import Path

import pytest

from scripts import build_scenes as scenes


def test_editor_pin_and_project_input(tmp_path):
    (tmp_path / "Assets").mkdir()
    settings = tmp_path / "ProjectSettings"
    settings.mkdir()
    (settings / "ProjectVersion.txt").write_text("m_EditorVersion: 2018.2.8f1\n")
    assert scenes.project_version(tmp_path) == "2018.2.8f1"
    (settings / "ProjectVersion.txt").write_text("")
    with pytest.raises(ValueError, match="version"):
        scenes.project_version(tmp_path)


def test_preflight_detects_edits_on_disk(tmp_path):
    source = Path(__file__).resolve().parents[1] / "courses/china-creek"
    manifest = json.loads((source / "course-manifest.json").read_text())
    package = source / manifest["toolchain"]["package"]
    (tmp_path / "Assets").mkdir()
    scenes.verify_package(tmp_path, package, manifest["package_sha256"])
    altered = tmp_path / "Assets/RegionalGolf/Editor/BuildCourses.cs"
    altered.parent.mkdir(parents=True)
    altered.write_text("local changes")
    with pytest.raises(ValueError, match="local edit"):
        scenes.verify_package(tmp_path, package, manifest["package_sha256"])
    with pytest.raises(ValueError, match="digest"):
        scenes.verify_package(
            tmp_path, package, hashlib.sha256(b"unrelated").hexdigest()
        )


def test_success_receipt_requires_collider_counts_and_all_generated_assets(tmp_path):
    manifest = {"tees_total": 72, "pins_total": 72, "holes": 18}
    report = tmp_path / "CourseReview.qa.txt"
    report.write_text(
        "72 tees, 72 pins and 18 green centers hit\nVerified tee bearings: 72.\n"
    )
    with pytest.raises(ValueError, match="Missing"):
        scenes.check_receipt(report, "NewMexicoState", manifest)
    for name in ("NewMexicoState.prefab", "CourseAssets.asset", "CourseReview.unity"):
        (tmp_path / name).write_text("fixture")
    scenes.check_receipt(report, "NewMexicoState", manifest)
    report.write_text(
        "72 tees, 72 pins and 18 green centers hit\nVerified tee bearings: 0.\n"
    )
    with pytest.raises(ValueError, match="bearings"):
        scenes.check_receipt(report, "NewMexicoState", manifest)
    report.write_text("Incomplete scene")
    with pytest.raises(ValueError, match="counts"):
        scenes.check_receipt(report, "NewMexicoState", manifest)


def test_upgrade_accepts_only_known_previous_bytes_with_matching_guid(tmp_path):
    import tarfile

    source = Path(__file__).resolve().parents[1] / "courses/china-creek"
    manifest = json.loads((source / "course-manifest.json").read_text())
    package = source / manifest["toolchain"]["package"]
    name = "Assets/RegionalGolf/Editor/BuildCourses.cs"
    with tarfile.open(package) as archive:
        guid = next(
            member.name.split("/")[0]
            for member in archive
            if member.name.endswith("/pathname")
            and archive.extractfile(member).read().decode() == name
        )
    target = tmp_path / name
    target.parent.mkdir(parents=True)
    target.write_bytes(b"previous release")
    known = {name: hashlib.sha256(target.read_bytes()).hexdigest()}
    with pytest.raises(ValueError, match="local edit"):
        scenes.verify_package(tmp_path, package, manifest["package_sha256"], known)
    target.with_name(target.name + ".meta").write_text("guid: " + guid + "\n")
    scenes.verify_package(tmp_path, package, manifest["package_sha256"], known)
    older = hashlib.sha256(b"older release").hexdigest()
    known[name] = [known[name], older]
    scenes.verify_package(tmp_path, package, manifest["package_sha256"], known)
    target.write_bytes(b"older release")
    scenes.verify_package(tmp_path, package, manifest["package_sha256"], known)
    target.write_bytes(b"user edit")
    with pytest.raises(ValueError, match="local edit"):
        scenes.verify_package(tmp_path, package, manifest["package_sha256"], known)
