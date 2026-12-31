# Glacier3 | Montana in motion

From the extracted glacier3 directory, run all 12 films in sequence with live progress.

    bash start.sh all

To open the Blood menu, run `blood run` and choose a number or all. The direct Blood batch command is `blood run -- all`. Blood buffers child output until completion. To make only Grinnell use `bash start.sh 1`. To preview the queue without encoding use `bash start.sh all --dry-run`.

The first launch creates a private .venv and uses the internet to install NumPy, Pillow and imageio-ffmpeg. Use Python 3.11 or 3.12. No global Python changes are needed. The launcher uses Blood when available and otherwise reads the bundled results.csv. Each completed 72-second silent H.264 movie replaces its namesake in films/ at 1280 × 720 and 24 fps. An interrupted encode may leave a disposable .part.mp4. No movies are included.

| No. | Glacier | No. | Glacier |
|---|---|---|---|
| 1 | Grinnell | 7 | Logan |
| 2 | Sperry | 8 | Old Sun |
| 3 | Harrison | 9 | Vulture |
| 4 | Agassiz | 10 | Swiftcurrent |
| 5 | Boulder | 11 | Piegan |
| 6 | Kintla | 12 | Sexton |

## Reading the film

The first 12 seconds show a generic cartoon cross-section. Winter accumulation, summer melt, flow arrows, debris transport and the end moraine illustrate processes. They do not give site-specific velocities, thicknesses, durations or moraine positions. The same schematic continues beside the illustrated terrain for four 12-second snapshots. The last 12 seconds compare mapped margins with a small overhead inset.

The blue footprints use the 1966, 1998, 2005 and 2015 inventory outlines. Some 2015 coverage used 2016 imagery. Gold marks the 1966 margin. The camera looks obliquely uphill over fixed modern relief. Foreshortening and terrain can hide portions of the ice. The far skyline is decorative. The program makes no estimates between inventories or beyond them. It does not reconstruct past ice surfaces or impose steady states. Published areas refer to horizontal footprints. One hectare equals 10,000 square meters.

Moraine crest elevations remain unavailable. The Little Ice Age number describes reconstructed maximum area. No mapped ice edge or modern terrain sample establishes a surveyed terminal or recessional moraine height.

Blood 0.0.28 computes published area changes and local margin shifts. Python draws the illustrations and invokes FFmpeg. For checks after setup run the following commands.

    blood test
    blood run -- --table
    .venv/bin/python audit.py

Data checks, still-image tests and queue tests were performed on Linux. macOS and video encoding were not tested for this edition.

**Retreat is local.** The white line starts within the ice footprint common to all four dates. A dot marks the first exit from contiguous mapped ice along the line. The app subtracts the later distance from the 1966 distance. Positive means inward, negative means outward. This is a calculated map displacement along a reproducible reference transect. It is not an official USGS centerline measurement, a surveyed terminus retreat or a measure of mass loss. In irregular terrain it can intersect a side margin, a hole or a detached remnant. A local advance and net area loss can coexist. The two parallel displacements 25 m to either side show sensitivity to placement. They are not confidence limits. Small shifts may be indistinguishable from mapping uncertainty. No formal error estimates are available here. Decimals in CSV files preserve calculation precision only.

## Reproduction and checks

* published.csv transcribes the USGS area table, in km². These values supply all displayed areas and percent changes. measurements.csv contains the separately calculated geometry areas and edge positions. The final year code is 2015 throughout. area_audit.csv preserves both values and their differences. For Harrison, Kintla and Agassiz, some differences exceed 0.01 ha, reaching about 1.19 ha. Their cause is unresolved. Neither the geometry nor the table was rescaled to force agreement.
* data/*.json contains the four multipart outline sets and their holes, line endpoints a and b, map bounds, the 1966 centroid and 160 elevation profile samples. Map coordinates are WGS 84 / UTM zone 12N, meters. Centroids are longitude, latitude. Polygons were transformed from the EPA geographic layers and repaired using buffer(0). The colored area comparison shows spatial differences, while the headline number is the change in published totals.
* The start is the center of a maximum inscribed circle in the common footprint, at 3 m algorithm tolerance. The analysis tested headings every 4 degrees and kept candidates with intersections on all three lines. The selected heading maximizes the DEM drop to 40 m beyond the furthest crossing, minus 1.8 times cumulative uphill rise over 30 sample points and 0.4 times the average cross-transect spread of the three distances. This heuristic favors downslope, consistent crossings. It does not recover a physical flowline.
* terrain/*.tif contains 480 by 480 USGS 3DEP extracts resampled bilinearly from 1/3 arc-second terrain tiles N49W114 and N49W115. Source resolution is about 10 m. The profile uses nearest cells. Sampling on a finer grid does not improve original resolution. Projection uses horizontal and vertical distances in meters.
* audit.py recomputes 48 areas by polygon summation and 144 intersections using segment crossing arithmetic. It tests the packaged geometry independently of the earlier GIS processing. The check tolerances account for coordinate serialization, not field accuracy. Terrain is static. No future ice loss is extrapolated.

## Sources

1. Fagre, McKeon, Dick and Fountain (2017), [USGS glacier margin time series](https://doi.org/10.5066/F7P26WB1). [Methods and final inventory date caveat](https://www.usgs.gov/centers/norock/science/time-series-glacier-retreat).
2. [USGS area table, page 1](https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/s3fs-public/media/files/Table%20of%20Area%20of%20the%20Named%20Glaciers_USGS%20Logo.pdf). [USGS moraine-based inventory](https://doi.org/10.5066/P95YJ3CN) for the interpretation of Little Ice Age maximum extent.
3. [EPA glacial extent service](https://www.arcgis.com/home/item.html?id=cf6238c2b5564520b89198cffaf2e292), layers 4, 3, 2, 1 in chronological order. Retrieved as GeoJSON in EPSG:4326.
4. [USGS 3DEP](https://www.usgs.gov/3d-elevation-program). National Map tiles [N49W114](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n49w114/USGS_13_n49w114.tif) and [N49W115](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n49w115/USGS_13_n49w115.tif). The current tile URLs may change contents.

DejaVu font terms are included in font-license.txt.
