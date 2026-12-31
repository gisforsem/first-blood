# Placer | 10 × 10 mile gold reconnaissance

Open Example.png for the Percha Creek result. The model ranks locations for further research. It does not detect gold or authorize panning.

## Mac quick start

Extract the whole ZIP. In Terminal, type cd followed by a space, drag the extracted Placer folder into Terminal, then press Return. Run

    bash start.sh

Enter a latitude and longitude such as 32.919151, -107.530491. Use a negative longitude in the US. The map opens in Preview on macOS via the default PNG viewer. If you already use Blood 0.0.28, you can instead run `blood run` and enter the pair separated by a comma, or type `demo`. No need to deactivate Conda.

The app includes the compiled Blood engine. Python 3.10+ with venv and pip is required for the GIS host. A current 64-bit Python 3.12 installation is recommended. First launch installs dependencies from PyPI inside .venv in the extracted folder. Allow several minutes, an internet connection and about 1 GB of free space. If you move the folder, recreate the local .venv. The launcher supports macOS and Linux. No API keys are required.

    bash start.sh --demo
    bash start.sh 32.919151 -107.530491

The demo replays cached December 2026 data after setup. A live run sends the projected study envelope to USGS and BLM services and ArcGIS Online. Data services can change or throttle requests. Retry later if downloads fail. Results are written to a unique UTC-stamped directory inside results. Keep the raw files if you need reproducibility.

## Read the result

* result.png is the verdict. map.png always retains the underlying map on a completed analysis. Numbers identify up to eight review points, spaced at least 750 m apart. The gold line shows prospective reaches even outside the surface screen. The white cross marks the requested center. North is UTM grid north.
* REVIEW TARGETS means some reaches passed both screens. NO LAND MATCH means none of the qualifying cells passed the selected land filters. LOW EVIDENCE covers other inconclusive outcomes.
* FAIL! NO GOLD! is the requested graphic for a narrow negative screen. It requires modeled drainage, no mapped Au record in the analysis window, no strong or intermediate host class, and no score of 55 or higher. Gold can still be present. Historic records are incomplete and sources can lie outside the window. A missing download, inadequate geology or unusable DEM stops the run without a verdict.
* targets.csv has WGS84 coordinates, index, mapped unit, drainage area, modeled slope and access status. Coordinates identify model cells, not surveyed sites. summary.json contains coverage statistics and endpoint URLs. Imagery is a visual backdrop, not an automated mineral detector.
* In QGIS load channels.geojson and the GeoTIFFs. drainage_km2 is contributing area. channel_score is the relative index. surface_code is 1 for BLM, 2 for USFS and 0 for other, ambiguous or unknown. claims_mask shows mapped claim footprints. review_mask is the preliminary land filter. host, gravel and routed_gold are evidence indices. elevation.tif covers a larger buffered area. The raw vector files may include entire regional polygons that intersect the window.

## Before going into the field

Every point has UNVERIFIED permission. This checks mapped BLM and Forest Service surface land and the BLM MLRS not-closed mining claim layer. It drops cells near a selected surface edge and cells within six pixels of a mapped claim in any grid direction. The margins are modeling choices, not legal setbacks. Claim geometry can be generalized, incomplete or delayed. Overlapping claims, split estates, patents, private access routes, tribal rights, mineral withdrawals, conservation and wilderness restrictions, posted closures, in-stream activity rules and permits require separate checks.

Check [BLM MLRS](https://mlrs.blm.gov/), county recorder filings and [BLM land records](https://www.blm.gov/programs/lands-and-realty/land-records). Ask the local land manager about the exact coordinates, legal route and intended hand-panning method. Verify state water and wildlife restrictions. Obtain required permissions before entry or sampling. Stay out of abandoned mine workings.

## Method and limitations

The supplied Hillsboro and Kingston materials informed the separation of bedrock sources, placer traps and access. This is an independently implemented, simplified national screen. It does not reproduce their district-specific calibration or train a machine learning model.

The output square is 16,093.44 projected meters per side in the center's WGS84 UTM zone. The center is checked against generalized US state boundaries. Near a coast or international border the box may extend beyond mapped units. A 100-cell margin on all sides gives about 2 km of additional drainage context. The working grid is 1,000 × 1,000 cells at 20.1168 m, with an 800 × 800 output. The delineation omits upstream terrain beyond the margin. Closed basins, flat fans, culverts, dry washes, old terraces and engineered drainage can defeat this approximation.

The Python host handles network requests, raster alignment, lithology keywords, distance transforms, land filtering and cartography. It supplies five numerical layers to the Blood WebAssembly module. Blood runs a minimum-heap priority flood, routes D8 steepest descent with parent links across flats, accumulates drainage area and carries the strongest upstream source along the flow path. It computes the channel index. There is no Python fallback for these calculations.

Host classes favor intrusives and greenstones then volcanic and metamorphic rocks. The sediment proxy favors alluvium and gravel. These broad rules miss regional exceptions. Au-coded USGS MRDS sites and mapped faults have exponential distance scales of 400 m and 450 m. Source strength combines Au proximity (65%), host class (22%) and fault proximity (13%). Along-channel evidence decays over 12 km. Channels start at 0.25 km². Scoring requires routed Au support of at least 0.14, slope at most 13% and less than 2 m of depression fill. Index weights are source 48%, sediment 17%, gentle slope 13%, local slope drop 12%, drainage area 10%. All cutoffs are heuristics. Index 80 does not mean an 80% probability. There is no assay, yield estimate, water availability test or independent predictive validation.

## Data and build

USGS 3DEP bare-earth elevation, The National Map Imagery Only, State Geologic Map Compilation units and mapped faults, USGS MRDS Compact Version, BLM national surface management agency layers 7 and 9 and MLRS Mining Claims Not Closed. See sources.py for endpoints. State outline from https://github.com/PublicaMundi/MappingAPI/blob/master/data/geojson/us-states.json for approximate input screening only.

To rebuild the engine with Blood 0.0.28, Clang and wasm-ld in this folder, run

    blood test
    blood build --target wasm32-unknown-unknown --emit cdylib -o placer.wasm
    bash start.sh --demo

Editing main.blood requires rebuilding placer.wasm for analysis changes to take effect. Run blood test to check pit filling and conservation. Compare demo results with Example-targets.csv. Data revisions and platform differences may affect live runs.
