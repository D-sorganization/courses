"""Keep the nine requested layouts usable from a fresh clone."""

import hashlib
import json
import tarfile
from collections import Counter
from pathlib import Path

import pytest

COURSES = Path(__file__).resolve().parents[1] / "courses"
LAYOUTS = (
    "sun-willows", "china-creek", "buckskin", "lakeview", "rivers-bend",
    "polson-bay-olde", "polson-bay-championship", "new-mexico-state", "university-of-idaho",
)


@pytest.mark.parametrize("slug", LAYOUTS)
def test_package_matches_manifest(slug):
    directory = COURSES / slug
    manifest = json.loads((directory / "course-manifest.json").read_text(encoding="utf-8"))
    package = directory / manifest["toolchain"]["package"]
    assert hashlib.sha256(package.read_bytes()).hexdigest() == manifest["package_sha256"]
    with tarfile.open(package, "r:gz") as archive:
        assets = {
            archive.extractfile(member).read().decode(): member.name.split("/")[0]
            for member in archive.getmembers() if member.name.endswith("/pathname")
        }
        placements = [guid for path, guid in assets.items() if path.endswith("/Placements.json")]
        assert len(placements) == 1
        markers = json.load(archive.extractfile(f"{placements[0]}/asset"))["markers"]
    counts = Counter(marker["type"] for marker in markers)
    assert counts["Tee"] == manifest["tees_total"]
    assert counts["Pin"] == manifest["pins_total"]
    assert {marker["hole"] for marker in markers if marker["type"] == "Pin"} == set(
        range(1, manifest["holes"] + 1)
    )

    for marker in markers:
        if marker["type"] == "Tee":
            x, _, z = marker["xyz"]
            aim_x, aim_z = marker["aimXZ"]
            assert 0.01 < (aim_x - x) ** 2 + (aim_z - z) ** 2 < 650**2
        else:
            assert "aimXZ" not in marker
