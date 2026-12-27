# Buckskin Golf Ranch

Richland, WA · 9 holes · 27 tee references · 36 proposed cups.

Import **Buckskin.unitypackage** into the Unity project configured for your GreenKeeper version. Run **Tools → Regional Golf → Buckskin → Build course scene**. The package supplies editable scene-building inputs and editor code. Use the scorecard and generated hole transforms to register the layout, assign native lie and penalty settings, and export. Record a full GSPro round in [playtest notes](../../docs/playtest.md).

The accompanying gzip files expand with any standard gzip reader. Geometry coordinates are WGS84 longitude and latitude. Course data © OpenStreetMap contributors, available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Public USGS elevation and USDA NAIP data informed the authored terrain. Refer to [Sources.json](Sources.json) for source records and retrieval details. Raw source imagery, scorecard scans, GreenKeeper and GSPro are obtained separately.

## Tee placement review

The fourth hole follows the mown eastern corridor from its pair of northern tee pads. The sixth starts on the western pad beside the road. The eighth Blue and White positions share the long pad east of the seventh green. Their OSM way identifiers are recorded in RoutingSources.json. Each of the nine positions is at least 1.5 metres inside the mapped turf. Daily tee markers can move.

The printed figures below are the scorecard values used in this project. Model yardage follows the corrected route to the center of the green. Hole 6 Blue has the largest difference and needs a field measurement. Two published secondary cards also disagree on hole 8 White (230 or 260 yards). The authored White position measures 260 yards on the mapped pad. A current club scorecard would resolve the discrepancy.

| Hole | Tee | Card (yd) | Model (yd) | Difference (yd) |
|---|---|---:|---:|---:|
| 4 | Blue | 350 | 329.0 | -21.0 |
| 4 | White | 310 | 310.0 | +0.0 |
| 4 | Red | 300 | 279.3 | -20.7 |
| 6 | Blue | 350 | 318.9 | -31.1 |
| 6 | White | 325 | 315.6 | -9.4 |
| 6 | Red | 280 | 284.0 | +4.0 |
| 8 | Blue | 280 | 277.1 | -2.9 |
| 8 | White | 260 | 260.0 | +0.0 |
| 8 | Red | 150 | 156.9 | +6.9 |

[White tee card showing 260 yd](https://officialbadgolf.com/courses/wa/buckskin-golf-club/) · [Alternate reference showing 230 yd](https://www.golfify.io/courses/buckskin-golf-club-buckskin)
