# Ice in motion | A shrinking valley glacier

Open **Glacier.mp4** directly in QuickTime or another MP4 player. It is a silent, captioned film with 1,440 frames at 24 fps, 1280 × 720. No install is needed to watch.

## Rebuild on macOS or Linux

Extract the ZIP. In Terminal type cd and a space, drag the extracted folder into Terminal, press Return, then run

    bash build.sh

The script tests and runs the Blood model when Blood is installed. Without Blood it renders from the supplied glacier.csv. It installs the renderer packages in a local .venv and replaces Glacier.mp4. Python 3.11 or 3.12 and internet access for the first install are recommended. The renderer uses a system FFmpeg with libx264, or the imageio-ffmpeg binary if ffmpeg is absent. No external images or GIS downloads are needed.

To work on the science separately, edit main.blood and run

    blood test
    blood run

This regenerates the numerical time series. To preview six frames after setup use .venv/bin/python render.py --check. For the full film run .venv/bin/python render.py. Timing and stage boundaries in render.py assume the included 15-year model. Tested with Blood 0.0.28 on Linux. The Mac script is provided but was not tested on Mac hardware.

## Reading the film

The large panel looks uphill. Down on the screen is downvalley. The small side section looks across the glacier, with downhill to the right. The two views are schematic and use different scales. Blue arrows show movement of ice. Pebbles on the margins ride downhill. The brown ridges record deposition. Snow cover is bright white, exposed ice is blue and runoff is bright turquoise. Each four seconds shows one year beginning at the start of accumulation.

| Seconds | Years | Annual behavior |
|---|---|---|
| 0–12 | 1–3 | Mass balance zero. The outer terminal moraine grows at 360 m. |
| 12–24 | 4–6 | First negative balance interval. The front retreats about 68 m. |
| 24–36 | 7–9 | Balance restored at about 292 m. The first recessional moraine builds. |
| 36–48 | 10–12 | Second negative balance interval. Another 61 m of retreat. |
| 48–60 | 13–15 | Balance restored at about 231 m. The second recessional moraine builds. |

Stored mass is shown relative to the initial autumn value. A stable annual budget still has winter gains and summer losses. The annual balance readout is the prescribed budget for that entire model year. An earlier end ridge may survive retreat while another forms upvalley. Rockfall feeds lateral debris. End moraines also receive debris delivered within and under the ice. They are not made solely by the two lateral ridges flowing into one another.

## Model and limits

This is an idealized, prescribed mass-budget experiment. It is not a site reconstruction, an ice dynamics solver or a forecast. Blood computes all 1,440 model rows. The Python renderer projects a synthetic mountain height field, draws the glacier and its moving surface tracers, and sends frames to FFmpeg. Seasonal cover, clouds of snow, streams, crevasses, velocity arrows, rockfalls and cross-sectional geometry are illustrative. The valley width, vertical relief, debris and ridge growth are exaggerated for clarity.

Initial length is 360 m. Effective width is 96 m and initial mean storage is 12 m water equivalent. Initial volume is 414,720 cubic meters water equivalent. The model integrates a uniform glacier-wide winter gain of 1.10 m w.e. and a summer loss of 1.10 m w.e. plus a prescribed deficit over the start-of-year area. Smooth ramps distribute these over 55% and 45% of each year. In each warming episode the deficits are 1.65, 1.15 and 0.65 m w.e. per year. The diminishing deficits and return to balance are assumed, not derived from temperature data.

The target autumn length scales as the initial length times the two-thirds power of the remaining volume fraction. Seasonal storage primarily affects thickness. The toe adjusts toward the new target during the latter part of the year. Flow distance integrates a positive speed (20 m/yr plus up to 9 m/yr summer enhancement, scaled by the square root of relative length). Margin tracers move more slowly than central ice. The model prescribes flow, including a sliding component, rather than solving for stress or water pressure. Annual mass balance is conserved in the bulk ledger, not by individual rendered pixels. Sediment piles grow by a relative deposition index during stillstands. No sediment yield, moraine age or exact real-world formation time is inferred. Actual ridges can be eroded or absent.

CSV columns include frame number, model year, phase, water-equivalent volume, length in meters, annual net balance, snow and runoff indices, a schematic accumulation boundary (ela, normalized along initial length, not elevation in meters), flow distance in meters, three relative ridge indices and three fixed ridge positions in meters. The last frame samples just before the final summer ends.

## Scientific background

* USGS, [Mass Balance Methods](https://www.usgs.gov/programs/ecosystems-land-change-science-program/science/mass-balance-methods-measuring-glacier)
* National Park Service, [How Glaciers Move](https://www.nps.gov/articles/howglaciersmove.htm)
* National Park Service, [Terminal and Recessional Moraines](https://www.nps.gov/articles/terminalandrecessionalmoraines.htm)

The sources describe physical processes. The scenario values and artistic choices are original. DejaVu Sans fonts are included under the terms in font-license.txt.
