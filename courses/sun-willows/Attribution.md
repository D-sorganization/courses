# Sources and attribution

## Golf course

Sun Willows Golf Course, Pasco, Washington. The club's published scorecard supplies the factual pars, yardages and handicap indices. GolfTraxx's labeled front, center and back green reference markers helped identify the 18 putting surfaces in the USDA orthophoto. The hole layouts, reconstructed tees, surface vectors, scenery and proposed cups in this package are independently authored. No commercial golf-game map, recording or course asset is included.

- [Sun Willows official scorecard](https://www.playsunwillows.com/golf-course/scorecard)
- [GolfTraxx reference layout](https://golftraxx.com/full-layout?city=Pasco&coursename=Sun+Willows+Golf+Course&state=WA&static=true&zipcode=99301)
- [Visit Tri-Cities course description](https://www.visittri-cities.com/directory/sun-willows-golf-course/)

## Terrain and imagery

United States Geological Survey, 3D Elevation Program. Washington Columbia Valley 2018 D19 project, collection WA_ColumbiaValley_4_2018, acquired 2019–2020. Native 0.5 m hydroflattened bare-earth raster. Tile suffixes 11TLM33671232, 11TLM33671240, 11TLM33671247, 11TLM33751232, 11TLM33751240, 11TLM33751247. Four of these tiles (33671232, 33671240, 33751232 and 33751240) supplied 53,840,826 lidar returns. Their combined footprint covers the full modeled golf property. The included canopy raster represents height above bare earth in centimeters and uses 65535 for unavailable coverage. The course extent has complete bare-earth DEM coverage. Near and distant landscape elevation also uses USGS 3DEP one arc-second tiles n47w119 and n47w120.

- [USGS project metadata and source directories](https://www.fisheries.noaa.gov/inport/item/78948)
- [USGS lidar point-cloud source directory](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/WA_ColumbiaValley_2018_D19/WA_ColumbiaValley_4_2018/LAZ/)
- [USGS regional elevation](https://www.usgs.gov/3d-elevation-program)

United States Department of Agriculture, National Agriculture Imagery Program, Washington. The 60 cm four-band photographs were acquired June 29, 2021, and June 30, 2023. The 2021 originals came from NOAA Digital Coast. The 2023 originals were NAIP items wa_m_4611956_nw_11_060_20230630_20230911 and wa_m_4611948_sw_11_060_20230630_20230911, accessed through Microsoft Planetary Computer. Both sets were resampled in EPSG:6340. Green outlines use visible and near-infrared transitions across the two dates. The 2023 images also informed tee placement and the hole book. The surrounding scenery uses the 2021 RGB bands. Older USGS US Topo imagery on the Pasco and Glade quadrangles provided another visual check.

- [USDA NAIP, Washington 2021, NOAA bulk files and metadata](https://coast.noaa.gov/htdata/raster5/imagery/WA_NAIP_2021_9586/)

- [USDA NAIP via Planetary Computer](https://planetarycomputer.microsoft.com/dataset/naip)

## Cart paths

Contains information from OpenStreetMap © OpenStreetMap contributors, made available under the Open Database License (ODbL) 1.0. The 19 source ways are included as a separate database in `course/mapped_cart_paths.geojson` with their way IDs. The corresponding polygons in `course/surfaces.geojson` carry source attribution and are available under the same license. Widths were added for course modeling. Additional service paths were interpreted from USDA imagery.

- [OpenStreetMap copyright and contributors](https://www.openstreetmap.org/copyright)
- [Open Data Commons Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/)

## Buildings

Building footprint source: Microsoft Global ML Building Footprints, United States, quadkey 021230312, release November 12, 2026. The clipped footprints and available model heights are included for reference. Roofs, windows, doors and façades are generalized scenery. Source data is provided under the Community Data License Agreement – Permissive, Version 2.0.

- [Microsoft Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints)
- [Community Data License Agreement – Permissive, Version 2.0](https://cdla.dev/permissive-2-0/)

## Regional land cover

ESA WorldCover 2021 v200 © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021), processed by ESA WorldCover consortium. Tile N45W120. Cropped and reprojected classifications color the distant 3D landscape. WorldCover is licensed under CC BY 4.0.

- [ESA WorldCover 2021](https://esa-worldcover.org/en/data-access)
- [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)

## GSPro authoring

GSPro and GreenKeeper are the respective owners' products. Use the installed course-authoring tools to create the final simulator package.

- [GSPro community course development](https://gsprogolf.com/courses/)
- [GSPro GreenKeeper tooling](https://gsprogolf.com/3rdparty.html)
- [OPCD developer](https://zerosandonesgcd.com/open-platform-course-designer/)
