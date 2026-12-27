"""Write a GSPro field-test card from the selected scoring profile and Unity package."""

import argparse
import csv
import gzip
import hashlib
import json
import math
import sys
import tarfile
from pathlib import Path

COURSES = Path(__file__).resolve().parents[1] / "courses"


def score_profiles(directory):
    profiles = {}
    compressed = directory / "ScoringProfiles.csv.gz"
    if compressed.exists():
        with gzip.open(compressed, "rt", encoding="utf-8-sig", newline="") as source:
            for row in csv.DictReader(source):
                if "physical_hole" in row:
                    key = row["rating_profile"], row["category"]
                    record = (
                        row["card_hole"],
                        row["physical_hole"],
                        row["authored_tee"],
                        row["hole_par"],
                        row["hole_yards"],
                        row["published_stroke_index"],
                        row["full_card_rating"],
                        row["full_card_slope"],
                    )
                else:
                    key = row["tee"], row["rating_category"]
                    record = (
                        row["hole"],
                        row["hole"],
                        row["tee"],
                        row["par"],
                        row["yards"],
                        row["index"],
                        row["course_rating"],
                        row["slope_rating"],
                    )
                profiles.setdefault(key, []).append(record)
    else:
        with (directory / "Scorecard.csv").open(
            encoding="utf-8-sig", newline=""
        ) as source:
            for row in csv.DictReader(source):
                for column in (k for k in row if k.endswith("_yd")):
                    tee = column.removesuffix("_yd").title()
                    index = row["red_handicap" if tee == "Red" else "handicap"]
                    profiles.setdefault((tee, "Card"), []).append(
                        (
                            row["hole"],
                            row["hole"],
                            tee,
                            row["par"],
                            row[column],
                            index,
                            "",
                            "",
                        )
                    )
    return profiles


def read_package_assets(directory, manifest, filenames):
    package = directory / manifest["toolchain"]["package"]
    with package.open("rb") as source:
        if (
            hashlib.file_digest(source, "sha256").hexdigest()
            != manifest["package_sha256"]
        ):
            raise ValueError(
                f"Package digest differs from manifest for {directory.name}"
            )
    with tarfile.open(package) as archive:
        assets = {}
        for member in archive.getmembers():
            if not member.name.endswith("/pathname"):
                continue
            filename = archive.extractfile(member).read().decode().rsplit("/", 1)[-1]
            if filename in filenames:
                if filename in assets:
                    raise ValueError(f"Duplicate {filename} in {package}")
                payload = member.name.split("/")[0] + "/asset"
                assets[filename] = archive.extractfile(payload).read()
        if set(assets) != set(filenames):
            raise ValueError(f"Missing {set(filenames) - set(assets)} in {package}")
    return assets


def read_markers(directory, manifest):
    assets = read_package_assets(directory, manifest, {"Placements.json"})
    markers = json.loads(assets["Placements.json"])["markers"]
    return {(m["hole"], m["type"], m["variant"]): m for m in markers}


def route_yardages(directory):
    checks = directory / "YardageCheck.csv.gz"
    if checks.is_file():
        with gzip.open(checks, "rt", encoding="utf-8-sig", newline="") as stream:
            return {
                (int(r["hole"]), r["tee"]): float(r["model_yards"])
                for r in csv.DictReader(stream)
            }
    with gzip.open(directory / "routes.geojson.gz", "rt", encoding="utf-8") as stream:
        routes = json.load(stream)["features"]
    properties = (r["properties"] for r in routes)
    return {(r["hole"], r["tee"]): float(r["modeled_yd"]) for r in properties}


def round_rows(slug, profile, category, pin):
    directory = COURSES / slug
    manifest = json.loads(
        (directory / "course-manifest.json").read_text(encoding="utf-8")
    )
    profiles = score_profiles(directory)
    if (profile, category) not in profiles:
        raise ValueError(f"Unknown profile or category. Available: {list(profiles)}")
    records = sorted(profiles[profile, category], key=lambda row: int(row[0]))
    numbers = [int(r[0]) for r in records]
    if len(records) not in {9, 18} or numbers != list(range(1, len(records) + 1)):
        raise ValueError(f"Unexpected scoring card for {slug}, {profile}, {category}")
    if {int(r[1]) for r in records} != set(range(1, manifest["holes"] + 1)):
        raise ValueError(f"Scoring card does not cover the physical layout for {slug}")
    if len(records) == 9:
        records = records * 2
    route_distances = route_yardages(directory)
    marks = read_markers(directory, manifest)
    rows = []
    for i, (
        card_hole,
        physical_hole,
        tee,
        par,
        yards,
        index,
        rating,
        slope,
    ) in enumerate(records, 1):
        hole = int(physical_hole)
        start = marks[hole, "Tee", tee]
        cup = marks[hole, "Pin", str(pin)]
        x, y, z = start["xyz"]
        aim_x, aim_z = start["aimXZ"]
        bearing = math.degrees(math.atan2(aim_x - x, aim_z - z)) % 360
        rows.append(
            {
                "course": slug,
                "source_package_sha256": manifest["package_sha256"],
                "profile": profile,
                "rating_category": category,
                "round_hole": i,
                "card_hole": int(card_hole),
                "physical_hole": hole,
                "tee": tee,
                "card_par": int(par),
                "card_yards": int(yards),
                "modeled_route_yards": route_distances[hole, tee],
                "full_card_rating": rating,
                "full_card_slope": slope,
                "stroke_index": int(index) if index else "",
                "tee_name": start["name"],
                "tee_x_m": x,
                "tee_y_m": y,
                "tee_z_m": z,
                "tee_bearing_deg": round(bearing, 4) % 360,
                "aim_x_m": aim_x,
                "aim_z_m": aim_z,
                "pin_name": cup["name"],
                "pin_x_m": cup["xyz"][0],
                "pin_y_m": cup["xyz"][1],
                "pin_z_m": cup["xyz"][2],
                "observed_score": "",
                "observed_lies_and_roll": "",
                "observed_cup_and_advance": "",
                "observed_penalty_or_ob": "",
                "evidence_or_issue": "",
            }
        )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "course", choices=sorted(p.name for p in COURSES.iterdir() if p.is_dir())
    )
    parser.add_argument("--list-profiles", action="store_true")
    parser.add_argument("--profile")
    parser.add_argument("--category")
    parser.add_argument("--pin", type=int, choices=range(1, 5), default=1)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.list_profiles:
        for name, category in score_profiles(COURSES / args.course):
            print(f"{name} ({category})")
        return
    if not (args.profile and args.category and args.out):
        parser.error("Specify --profile, --category and --out or use --list-profiles")
    rows = round_rows(args.course, args.profile, args.category, args.pin)
    with args.out.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} holes to {args.out}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, tarfile.TarError) as exc:
        sys.exit(str(exc))
