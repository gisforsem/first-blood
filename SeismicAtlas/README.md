# Seismic Atlas

In a terminal, change to the SeismicAtlas folder and run `blood run`.
Press Return for the last 365 completed UTC days, or type a whole number from 1 to 3650. For example, enter 30 for a month or 1825 for roughly five years. The current partial UTC day is excluded. Both dates on the image are inclusive.

Open earthquakes.png in this folder. Each successful run replaces it, so rename any map you want to keep. The example folder has a separate 365-day map.

## Requirements

A working native Blood toolchain, curl on PATH and internet access. Tested under Linux with Blood 0.0.28. No API key or third-party Blood package is needed. Keep the two asset files alongside the Blood source. Run `blood test` for offline checks.

## Reading the map

Each dot marks an earthquake epicenter in USGS ComCat, magnitude 4.5 or higher. Size bands start at 4.5, 5, 6, 7 and 8. Orange indicates depths below 70 km in numerical value, pink 70 to under 300 km and cyan 300 km or deeper. Larger magnitude bands draw last. Overlapping markers can hide smaller events. The total counts all returned events, including those underneath other dots.

Thin teal lines show the PB2002 tectonic plate model. They are independent of the plotted events. Coastlines and plate boundaries often differ. Compare the middle of the Atlantic with the western edge of South America. Try 30 days and then five years to see which belts become easier to trace. A gap in the dots does not establish that an area is inactive.

## Implementation and sources

Blood calculates the UTC range from your system clock, requests nonoverlapping batches of at most 365 days through curl, parses CSV, projects epicenters, draws the markers and header values, and encodes the PNG. The basemap (world.rgb) is a prepared 2400 × 1500 RGB raster with land, plate lines, static labels and legend. digits.gray is a glyph strip. The map is equirectangular, centered at 150° E with its seam at 30° W. Polar regions are stretched.

USGS Earthquake Catalog, https://earthquake.usgs.gov/fdsnws/event/1/ . Catalog entries can change after review. Large queries exceeding the service limit, empty responses and network errors stop the run without replacing your map. Try fewer days if needed.

Land from Natural Earth, 1:110m, public domain, https://www.naturalearthdata.com/ .

Plate boundaries from Peter Bird (2003), An updated digital model of plate boundaries, https://doi.org/10.1029/2001GC000252 . Converted by Hugo Ahlenius, Nordpil, with GeoJSON by csterling. https://github.com/fraxen/tectonicplates . Used under Open Data Commons Attribution License 1.0, https://opendatacommons.org/licenses/by/1-0/ . See LICENSE-plates.md. Keep the source credits on shared maps.
