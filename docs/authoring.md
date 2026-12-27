# Course Authoring Guide (GSPro / OPCD / GreenKeeper)

## Official References

- GSPro Course Creation: https://gsprogolf.com/courses/index.html
- Open Platform Course Designer (OPCD): https://zerosandonesgcd.com/open-platform-course-designer/

## Toolchain Version Pinning

Do **not** assume the latest Unity or Blender release is compatible with OPCD or GSPro GreenKeeper. Always pin the exact engine and plugin versions required by the target GSPro release:

| Tool | Track | Notes |
| --- | --- | --- |
| Unity Hub + Unity Editor | Pin to target GSPro/OPCD version (`Unity 6` for GSPro v4.x HDRP/URP/BIRP; `2018.2.8f1` for legacy OPCD v4 projects) | Verify against the project's `ProjectSettings/ProjectVersion.txt` before opening |
| Blender | `2.83 LTS` (legacy OPCD v4 add-on) or current OPCD-pinned LTS | Match the OPCD Blender add-on manifest |
| Inkscape / QGIS | Latest stable (or OPCD-pinned `1.0.2` for legacy SVG scripts) | Used for spline/SVG layout and LiDAR/DEM preparation |
| Python | `3.11+` | Used for manifest validation and terrain/data prep scripts |
| GSPro Windows Client | Existing owner entitlement only | Used strictly for local GreenKeeper verification and 18-hole playtesting |

## Asset & Redistribution Rules

1. **Commit only cleared sources:** Versioned manifests (`course-manifest.json`), provenance metadata, reproducible Python/terrain prep scripts, and authored geometry cleared for public redistribution.
2. **Exclude raw proprietary inputs:** Keep large raw LiDAR archives, proprietary satellite tiles, licensed Unity Asset Store packages, local license files, and compiled `.unity3d`/`.gsp` builds out of git (enforced by `.gitignore`).
3. **Document regeneration:** Every course README must list omitted raw inputs and how to regenerate local build artifacts from public or licensed sources.

## Build the checked-in scenes

From a Windows clone, run these commands in PowerShell with Python 3.11 or later. Set the project path to the existing GreenKeeper-configured Unity project and close its editor before the build.

```powershell
$project = 'D:\Golf\GreenKeeperProject'
py -3 scripts/build_scenes.py --project "$project" --check-only
py -3 scripts/build_scenes.py --project "$project"
```

Use `--courses new-mexico-state university-of-idaho` to build just those layouts. The command locates the Unity Hub editor pinned by the project's `ProjectVersion.txt`. For a custom installation, pass that version's executable with `--unity-editor`. The preflight checks all selected package digests and scans existing project assets for GUID conflicts and local edits.

Each successful build produces a new prefab, scene, asset bank and collider report. The command records the package digest, editor version, and collider report location under `Library/RegionalCourseBuild/run-*`. If a course fails, consult its import or build log and rerun it using `--courses`. In GreenKeeper, register the holes and lie types, configure penalties and export each layout. Record the simulator rounds in [the playtest checklist](playtest.md).

### Tee orientation

A generated tee marker's blue local Z axis points down its intended opening line. The two `aimXZ` values in each tee's packaged Placements.json give the target in course-local metres (east and north). Use the marker's forward direction when registering that tee in GreenKeeper. The opening review camera uses the same bearing. Every generated collider report now records how many saved-prefab tee directions passed its angular check.

All 468 opening lines were screened on the authored tree geometry using a 15-degree launch over the first 55 metres. Five regional tees on Polson Olde and River’s Bend use adjustments of up to 6.75°. Three university tees also use small bearing adjustments. NMSU hole 6 Aggie aims 3.5° clockwise from the mapped reference. University of Idaho hole 10 Gold and Silver aim 5.5° and 2.5° counterclockwise, respectively. Compound doglegs keep their separate downstream aim markers.

## Regional routing sources

Each regional layout includes per-hole source records. Sun Willows includes the computed center and approach-aligned edges of each putting outline in GreenControls.geojson. The other six layouts identify the OpenStreetMap ways and USDA NAIP observations in RoutingSources.json. Tree shadow limits the putting-edge interpretation on Polson Olde holes 4 and 8. These edges are candidates for field verification. Rebuild the generated scenes when upgrading from an earlier revision.
