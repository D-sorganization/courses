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
