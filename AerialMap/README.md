# Blood Aerial Map

Run `blood run` from the AerialMap directory. Enter latitude first and longitude second in WGS84 decimal degrees, separated by a comma. Use negative numbers for west or south. Try `45.23, -122.76` in Oregon. Press Return and wait for the download.

Requires a working Blood native toolchain (tested with 0.0.28 on Linux), curl on PATH and internet access. No API key or additional Blood packages required. Run `blood test` for offline checks.

## Files

Each successful run replaces aerial.png and aerial.pgw in the working directory. Move both files together to keep a previous result. The example directory contains a real Oregon download.

The PNG is north up, 2048 by 2048 pixels, about 3.16 miles per side. Your point lies at the center. The image has no added markers or labels. The world file (.pgw) stores the pixel size and location. In QGIS, open the PNG with its matching .pgw beside it and assign EPSG:3857 (WGS 84 / Pseudo-Mercator) if prompted. The world file itself does not store the CRS.

## Coverage and method

Source: USGS The National Map, USGSImageryOnly
https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer

The program sends the bounding box to USGS over HTTPS. This reveals the selected area to the service. USGS imagery is a mosaic. Dates and detail vary. Expect the best results in the contiguous United States. Elsewhere a valid PNG may show coarse satellite imagery or no useful detail. This is not a live feed. Output pixel spacing does not guarantee source resolution.

Blood converts the center to Web Mercator, adjusts the requested width for local WGS84 area distortion and asks the export endpoint for a square. Ground area is approximately 10 square miles, ignoring terrain slopes. Inputs beyond 85 degrees latitude and boxes crossing the date line are unsupported.

If the request fails, check your connection and run curl --version. The program checks the response signature, dimensions and end marker before saving. If an earlier file exists, check for the success message before using it.
