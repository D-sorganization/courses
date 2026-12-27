"""Measure short test putts on the triangulated green in an authored Unity package."""

import argparse
import csv
import io
import json
import math
import struct
from pathlib import Path

if __package__:
    from .native_round import COURSES, read_package_assets
else:
    from native_round import COURSES, read_package_assets


HEADINGS = tuple(
    (math.sin(math.tau * i / 16), math.cos(math.tau * i / 16)) for i in range(16)
)


class GreenSurface:
    """Index projected triangles and linearly interpolate their Unity-local elevations."""

    CELL = 4.0

    def __init__(self, vertices, faces):
        self.cells = {}
        for a, b, c in faces:
            x, y, z = vertices[a]
            bx, by, bz = vertices[b]
            cx, cy, cz = vertices[c]
            dx1, dz1, dx2, dz2 = bx - x, bz - z, cx - x, cz - z
            det = dx1 * dz2 - dx2 * dz1
            if abs(det) < 1e-12:
                continue
            triangle = (x, y, z, dx1, dz1, dx2, dz2, by - y, cy - y, det)
            for ix in range(self.cell(min(x, bx, cx)), self.cell(max(x, bx, cx)) + 1):
                for iz in range(
                    self.cell(min(z, bz, cz)), self.cell(max(z, bz, cz)) + 1
                ):
                    self.cells.setdefault((ix, iz), []).append(triangle)

    @classmethod
    def cell(cls, coordinate):
        return math.floor(coordinate / cls.CELL)

    def height(self, east, north):
        for x, y, z, dx1, dz1, dx2, dz2, dy1, dy2, det in self.cells.get(
            (self.cell(east), self.cell(north)), ()
        ):
            ex, nz = east - x, north - z
            u, v = (ex * dz2 - nz * dx2) / det, (dx1 * nz - dz1 * ex) / det
            if min(u, v, 1 - u - v) >= -1e-9:
                return y + u * dy1 + v * dy2
        raise ValueError(f"Point ({east:.3f}, {north:.3f}) is outside the green mesh")

    @classmethod
    def from_terrain(cls, data):
        stream = io.BytesIO(data)
        if stream.read(4) != b"SWT1":
            raise ValueError("Unrecognized terrain mesh")
        vertices, sections = struct.unpack("<ii", stream.read(8))
        if vertices < 3 or sections != 10:
            raise ValueError("Unexpected terrain section or vertex count")
        coords = list(struct.iter_unpack("<fff", stream.read(12 * vertices)))
        stream.seek(8 * vertices, io.SEEK_CUR)
        # SWT1 lie order places the putting surface in section 8.
        for section in range(9):
            (count,) = struct.unpack("<i", stream.read(4))
            if count < 0:
                raise ValueError("Invalid triangle count")
            if section == 8:
                return cls(coords, struct.iter_unpack("<iii", stream.read(12 * count)))
            stream.seek(12 * count, io.SEEK_CUR)


def measure(surface, cup):
    x, marker_height, z = cup
    center = surface.height(x, z)

    def ring(radius):
        return [
            surface.height(x + radius * dx, z + radius * dz) - center
            for dx, dz in HEADINGS
        ]

    near, middle, outer = ring(0.5), ring(1.0), ring(1.5)
    # Least-squares plane over the one-metre circle. Its orthogonal sine and
    # cosine columns each have squared length N/2.
    gx, gz = (
        2 * sum(h * d[k] for h, d in zip(middle, HEADINGS)) / len(middle)
        for k in (0, 1)
    )
    grade = math.hypot(gx, gz)
    result = {
        "cup_mesh_y_m": round(center, 5),
        "marker_minus_mesh_mm": round(1000 * (marker_height - center), 2),
        "cup_plane_grade_pct": round(100 * grade, 3),
        "plane_downhill_bearing_deg": round(math.degrees(math.atan2(-gx, -gz)) % 360, 2)
        % 360
        if grade > 1e-8
        else "",
        "max_half_metre_grade_pct": round(200 * max(map(abs, near)), 3),
    }
    opposed = [
        i for i, h in enumerate(outer) if h > 1e-6 and outer[(i + 8) % 16] < -1e-6
    ]
    # A domed or dished cup can have both starts on the same side of cup elevation.
    high = max(opposed or range(16), key=lambda i: outer[i] - outer[(i + 8) % 16])
    for label, i in (("putt_a", high), ("putt_b", (high + 8) % 16)):
        above_mm = round(1000 * outer[i], 2)
        direction = "level"
        if above_mm > 0:
            direction = "downhill"
        elif above_mm < 0:
            direction = "uphill"
        result[label + "_direction_to_cup"] = direction
        result[label + "_start_bearing_from_cup_deg"] = 22.5 * i
        result[label + "_start_x_m"] = round(x + 1.5 * HEADINGS[i][0], 4)
        result[label + "_start_z_m"] = round(z + 1.5 * HEADINGS[i][1], 4)
        result[label + "_start_above_cup_mm"] = above_mm
    return result


def course_rows(slug):
    directory = COURSES / slug
    manifest = json.loads(
        (directory / "course-manifest.json").read_text(encoding="utf-8")
    )
    assets = read_package_assets(
        directory, manifest, {"Placements.json", "Terrain.bytes"}
    )
    surface = GreenSurface.from_terrain(assets["Terrain.bytes"])
    pins = [
        m
        for m in json.loads(assets["Placements.json"])["markers"]
        if m["type"] == "Pin"
    ]
    keys = {(m["hole"], int(m["variant"])) for m in pins}
    expected = {(h, p) for h in range(1, manifest["holes"] + 1) for p in range(1, 5)}
    if keys != expected or len(keys) != len(pins):
        raise ValueError(f"Unexpected cup set in {slug}")
    return [
        {
            "course": slug,
            "source_package_sha256": manifest["package_sha256"],
            "hole": m["hole"],
            "pin": m["variant"],
            "pin_name": m["name"],
            "cup_x_m": m["xyz"][0],
            "cup_z_m": m["xyz"][2],
            **measure(surface, m["xyz"]),
            "observed_roll_and_cup": "",
            "gspro_green_speed": "",
            "evidence_or_issue": "",
        }
        for m in sorted(pins, key=lambda m: (m["hole"], int(m["variant"])))
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "course", choices=sorted(p.name for p in COURSES.iterdir() if p.is_dir())
    )
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    rows = course_rows(args.course)
    with args.out.open("x", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} proposed cups to {args.out}")


if __name__ == "__main__":
    main()
