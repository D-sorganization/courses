"""Import checked-in course packages and verify the generated Unity scenes."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

COURSES = Path(__file__).resolve().parents[1] / "courses"
UNIVERSITIES = {"NewMexicoState", "UniversityOfIdaho"}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def project_version(project):
    if not (project / "Assets").is_dir():
        raise ValueError(f"Missing Unity Assets directory in {project}")
    text = (project / "ProjectSettings/ProjectVersion.txt").read_text(
        encoding="utf-8-sig"
    )
    match = re.search(r"^m_EditorVersion:\s*(\S+)", text, re.MULTILINE)
    if not match:
        raise ValueError("Cannot read the project editor version")
    return match.group(1)


def verify_package(project, package, wanted_digest, previous=None):
    if digest(package) != wanted_digest:
        raise ValueError(f"Package digest differs from manifest: {package}")
    assets = (project / "Assets").resolve()
    with tarfile.open(package, "r:gz") as archive:
        members = {item.name for item in archive.getmembers()}
        for pathname in sorted(name for name in members if name.endswith("/pathname")):
            guid = pathname.split("/")[0]
            parts = archive.extractfile(pathname).read().decode().split("/")
            if parts[:2] not in (["Assets", "RegionalGolf"], ["Assets", "SunWillows"]):
                raise ValueError(f"Unexpected asset location in {package}")
            if any(part in ("", ".", "..") or "\\" in part for part in parts):
                raise ValueError(f"Invalid asset path in {package}")
            target = project.joinpath(*parts)
            if assets not in target.resolve().parents:
                raise ValueError(f"Asset resolves outside project: {target}")
            metadata = target.with_name(target.name + ".meta")
            if (
                metadata.exists()
                and f"guid: {guid}"
                not in metadata.read_text(encoding="utf-8-sig").splitlines()
            ):
                raise ValueError(f"Conflicting Unity GUID at {metadata}")
            payload = guid + "/asset"
            if payload in members and target.exists():
                upstream = hashlib.file_digest(
                    archive.extractfile(payload), "sha256"
                ).hexdigest()
                previous_digest = (
                    (previous or {}).get("/".join(parts))
                    if metadata.is_file()
                    else None
                )
                accepted = {upstream}
                if isinstance(previous_digest, list):
                    accepted.update(previous_digest)
                elif previous_digest:
                    accepted.add(previous_digest)
                if not target.is_file() or digest(target) not in accepted:
                    raise ValueError(f"Existing local edit at {target}")


def check_receipt(report, code, manifest):
    for name in (f"{code}.prefab", "CourseAssets.asset", "CourseReview.unity"):
        asset = report.parent / name
        if not asset.is_file() or not asset.stat().st_size:
            raise ValueError(f"Missing generated Unity asset {asset}")
    expected = (
        "{tees_total} tees, {pins_total} pins and {holes} green centers hit".format(
            **manifest
        )
    )
    text = report.read_text(encoding="utf-8-sig")
    if expected not in text:
        raise ValueError(f"Unexpected collider counts in {report}")
    if f"Verified tee bearings: {manifest['tees_total']}." not in text.splitlines():
        raise ValueError(f"Unexpected tee bearings in {report}")


def build(project, editor, manifest, package, logs):
    code = package.stem
    if code == "SunWillows":
        source = project / "Assets/SunWillows"
        method = "SunWillows.Authoring.BuildSunWillows.Build"
    else:
        source = project / "Assets/RegionalGolf/Courses" / code
        builder = "UniversityCourseMenus" if code in UNIVERSITIES else "BuildCourses"
        method = f"RegionalGolf.Authoring.{builder}.Build{code}"
    previous = set(source.glob("*/CourseReview.qa.txt"))
    for stage, arguments in (
        ("import", ["-importPackage", str(package)]),
        ("build", ["-executeMethod", method]),
    ):
        logfile = logs / f"{code}-{stage}.log"
        command = [
            str(editor),
            "-batchmode",
            "-quit",
            "-projectPath",
            str(project),
            "-logFile",
            str(logfile),
            *arguments,
        ]
        proc = subprocess.run(command, check=False)
        if proc.returncode:
            raise RuntimeError(
                f"{code} {stage} exited {proc.returncode}. Read {logfile}"
            )
    reports = set(source.glob("*/CourseReview.qa.txt")) - previous
    if len(reports) != 1:
        raise RuntimeError(
            f"{code} did not generate exactly one new collider report. Read {logs}"
        )
    report = reports.pop()
    check_receipt(report, code, manifest)
    return str(report.relative_to(project))


def main():
    choices = {
        path.parent.name: path for path in COURSES.glob("*/course-manifest.json")
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--unity-editor", type=Path)
    parser.add_argument(
        "--courses", nargs="+", choices=sorted(choices), default=sorted(choices)
    )
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    project = args.project.resolve()
    version = project_version(project)
    hub = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Unity/Hub/Editor"
    editor = (args.unity_editor or hub / version / "Editor/Unity.exe").resolve()
    if not editor.is_file():
        raise ValueError(
            f"Provide the executable for Unity {version} with --unity-editor"
        )
    layouts = []
    for slug in dict.fromkeys(args.courses):
        manifest = json.loads(choices[slug].read_text(encoding="utf-8"))
        package = choices[slug].parent / manifest["toolchain"]["package"]
        verify_package(
            project,
            package,
            manifest["package_sha256"],
            manifest.get("upgrade_asset_sha256"),
        )
        layouts.append((slug, manifest, package))
    if args.check_only:
        print(f"Verified {len(layouts)} packages for Unity {version}.")
        return 0
    parent = project / "Library/RegionalCourseBuild"
    parent.mkdir(parents=True, exist_ok=True)
    if (project / "Temp/UnityLockfile").exists():
        raise ValueError(f"Close the open Unity project before building {project}")
    lock = parent / "source-build.lock"
    try:
        lock.mkdir()
    except FileExistsError:
        raise ValueError(
            f"Another build holds {lock}. Confirm it has exited before removing a stale lock."
        ) from None
    try:
        logs = Path(tempfile.mkdtemp(prefix="run-", dir=parent))
        print(f"Scene build logs and receipts: {logs}", flush=True)
        failed = False
        for slug, manifest, package in layouts:
            try:
                report = build(project, editor, manifest, package, logs)
                print(f"{slug}: {report}", flush=True)
                receipt = {
                    "course": slug,
                    "project_version": version,
                    "collider_report": report,
                    "package_sha256": manifest["package_sha256"],
                }
                (logs / f"{slug}.json").write_text(
                    json.dumps(receipt, indent=2), encoding="utf-8"
                )
            except (OSError, ValueError, RuntimeError) as error:
                failed = True
                print(error, file=sys.stderr, flush=True)
        return int(failed)
    finally:
        lock.rmdir()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (
        OSError,
        ValueError,
        RuntimeError,
        subprocess.SubprocessError,
        tarfile.TarError,
    ) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
