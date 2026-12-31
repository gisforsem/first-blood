# Glacier2 | Montana ice margins

Open any MP4 in films to watch immediately. Each film is a 30-second silent map animation with four inventory snapshots, a comparison of mapped footprints and a terrain profile. The moving light traces outlines. It is not a moving ice parcel. No intervening positions, seasonal mass budgets, velocities, steady states or new moraine ridges are simulated.

## Make a film on your Mac

Unzip the entire folder. In Terminal type cd followed by a space, drag the extracted glacier2 folder into the window, press Return and run

    blood run

Enter one number, or type **all** for twelve separate MP4s. The initial run uses Python 3 to create .venv and fetch NumPy, Pillow and imageio-ffmpeg. Allow internet access for this step. Python 3.11 or 3.12 is recommended. No global pip install or Conda change is needed. The menu buffers renderer messages until completion. Outputs replace the corresponding files in films after successful encoding.

| No. | Glacier | No. | Glacier |
|---|---|---|---|
| 1 | Grinnell | 7 | Logan |
| 2 | Sperry | 8 | Old Sun |
| 3 | Harrison | 9 | Vulture |
| 4 | Agassiz | 10 | Swiftcurrent |
| 5 | Boulder | 11 | Piegan |
| 6 | Kintla | 12 | Sexton |

Blood 0.0.28 reads the two observation tables, computes area change and three line displacements, writes results.csv and starts the renderer. Python draws the maps with the supplied DejaVu fonts. FFmpeg compresses them. Commands for individual steps:

    blood test
    blood run -- --table
    bash start.sh 1
    bash start.sh all
    .venv/bin/python audit.py

The shell launcher can use the bundled results.csv without Blood. The GIS inputs are already packaged. Running the app does not fetch new mapping years. Tested on Linux. A Mac was not available for testing.

## Reading the science

The same reference photo is used for all dates for orientation. Only the outlines and measurements are dated. The glacier names identify the USGS inventory features, which can include very small ice remnants. Areas represent horizontal mapped footprints. One hectare equals 10,000 square meters. The last inventory is labeled 2015 by the archive. USGS notes that some areas needed 2016 imagery. Labels do not imply a common exact survey day or present conditions.

**Moraine elevations are unavailable.** The films show a published reconstruction of maximum Little Ice Age area as a number. A moraine-based reconstruction of area does not establish the coordinates and surveyed altitude of a terminal ridge or any subsequent recessional crest. The crest field is intentionally empty. No dated ice edge is interpreted as a ridge. The plotted elevations are contemporary DEM grid samples at the horizontal locations of two ice margins, potentially over lake water, rock or ice. They are neither historical ice surface elevations nor surveyed terrain changes.

**Retreat is local.** The white line starts within the ice footprint common to all four dates. A dot marks the first exit from contiguous mapped ice along the line. The app subtracts the later distance from the 1966 distance. Positive means inward, negative means outward. This is a calculated map displacement along a reproducible reference transect. It is not an official USGS centerline measurement, a surveyed terminus retreat or a measure of mass loss. In irregular terrain it can intersect a side margin, a hole or a detached remnant. A local advance and net area loss can coexist. The two parallel displacements 25 m to either side show sensitivity to placement. They are not confidence limits. Small shifts may be indistinguishable from mapping uncertainty. No formal error estimates are available here. Decimals in CSV files preserve calculation precision only.

## Reproduction and checks

* published.csv transcribes the USGS area table, in km². These values supply all displayed areas and percent changes. measurements.csv contains the separately calculated geometry areas and edge positions. The final year code is 2015 throughout. area_audit.csv preserves both values and their differences. For Harrison, Kintla and Agassiz, some differences exceed 0.01 ha, reaching about 1.19 ha. Their cause is unresolved. Neither the geometry nor the table was rescaled to force agreement.
* data/*.json contains the four multipart outline sets and their holes, line endpoints a and b, map bounds, the 1966 centroid and 160 elevation profile samples. Map coordinates are WGS 84 / UTM zone 12N, meters. Centroids are longitude, latitude. Polygons were transformed from the EPA geographic layers and repaired using buffer(0). The colored area comparison shows spatial differences, while the headline number is the change in published totals.
* The start is the center of a maximum inscribed circle in the common footprint, at 3 m algorithm tolerance. The analysis tested headings every 4 degrees and kept candidates with intersections on all three lines. The selected heading maximizes the DEM drop to 40 m beyond the furthest crossing, minus 1.8 times cumulative uphill rise over 30 sample points and 0.4 times the average cross-transect spread of the three distances. This heuristic favors downslope, consistent crossings. It does not recover a physical flowline.
* terrain/*.tif contains 480 by 480 USGS 3DEP extracts resampled bilinearly from 1/3 arc-second terrain tiles N49W114 and N49W115. Source resolution is about 10 m. The profile uses nearest cells. Sampling on a finer grid does not improve original resolution. The map scale is based on projected meters.
* audit.py recomputes 48 areas by polygon summation and 144 intersections using segment crossing arithmetic. It tests the packaged geometry independently of the earlier GIS processing. The check tolerances account for coordinate serialization, not field accuracy. Reference imagery and terrain are static. No future ice loss is extrapolated.

## Sources

1. Fagre, McKeon, Dick and Fountain (2017), [USGS glacier margin time series](https://doi.org/10.5066/F7P26WB1). [Methods and final inventory date caveat](https://www.usgs.gov/centers/norock/science/time-series-glacier-retreat).
2. [USGS area table, page 1](https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/s3fs-public/media/files/Table%20of%20Area%20of%20the%20Named%20Glaciers_USGS%20Logo.pdf). [USGS moraine-based inventory](https://doi.org/10.5066/P95YJ3CN) for the interpretation of Little Ice Age maximum extent.
3. [EPA glacial extent service](https://www.arcgis.com/home/item.html?id=cf6238c2b5564520b89198cffaf2e292), layers 4, 3, 2, 1 in chronological order. Retrieved as GeoJSON in EPSG:4326.
4. [USGS National Map Imagery Only](https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer) 1200 × 1200 JPEG exports using the listed UTM envelopes. Individual mosaic acquisition dates were not established.
5. [USGS 3DEP](https://www.usgs.gov/3d-elevation-program). National Map tiles [N49W114](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n49w114/USGS_13_n49w114.tif) and [N49W115](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n49w115/USGS_13_n49w115.tif). The current tile URLs may change contents.

DejaVu font terms are included in font-license.txt.
