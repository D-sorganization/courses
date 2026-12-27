"""Check surveyed tee pad assignments against the attributed course geometry."""

import gzip
import json
import tarfile
from itertools import pairwise
from pathlib import Path

BUCKSKIN = Path(__file__).resolve().parents[1] / "courses/buckskin"


def inside_ring(x, y, coords):
    inside = False
    for (x1, y1), (x2, y2) in pairwise(coords):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def test_corrected_tees_land_on_their_mapped_turf():
    with gzip.open(BUCKSKIN / "Course.geojson.gz", "rt", encoding="utf-8") as stream:
        features = json.load(stream)["features"]
    sources = json.loads((BUCKSKIN / "RoutingSources.json").read_text())["holes"]
    pads = {
        f["properties"]["source"]: f["geometry"]["coordinates"]
        for f in features
        if f["properties"].get("surface") == "Tee"
        and f["properties"].get("source", "").startswith("OSM way")
    }
    positions = {
        f["properties"]["name"]: f["geometry"]["coordinates"]
        for f in features
        if f["properties"].get("type") == "Tee"
    }
    with tarfile.open(BUCKSKIN / "Buckskin.unitypackage") as archive:
        guid = next(
            m.name.split("/")[0]
            for m in archive
            if m.name.endswith("/pathname")
            and archive.extractfile(m).read().endswith(b"/Placements.json")
        )
        markers = json.load(archive.extractfile(guid + "/asset"))["markers"]
    checked = set()
    for m in markers:
        if m["type"] != "Tee" or m["hole"] not in (4, 6, 8):
            continue
        source = sources[m["hole"] - 1]["tee_pads"][m["variant"]]
        assert m["method"].startswith(source + ";")
        x, y = positions[m["name"]][:2]
        exterior, *holes = pads[source]
        assert inside_ring(x, y, exterior)
        assert not any(inside_ring(x, y, ring) for ring in holes)
        checked.add((m["hole"], m["variant"]))
    assert checked == {(h, t) for h in (4, 6, 8) for t in ("Blue", "White", "Red")}
