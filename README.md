# GOOS platforms in the Pacific and ASEAN regions

An interactive map of the ocean observing platforms registered with [OceanOPS](https://www.ocean-ops.org/), the WMO–IOC centre that tracks the Global Ocean Observing System (GOOS). It covers every platform whose last known position falls in the Pacific and ASEAN regions. You can filter by status and platform type, colour by country, date or type, and download the map as a PNG.

The page is hosted with GitHub Pages from the `docs` folder.

## What's in the repository

| Path | What it is |
| --- | --- |
| `oceanops_pacific_asean.ipynb` | Downloads platform metadata from the OceanOPS API into `data/raw`, then tabulates and maps it |
| `data/raw/` | The downloaded API pages (`platform_<STATUS>_<offset>.json`) and the status list |
| `docs/build_platforms.py` | Turns `data/raw` into `docs/platforms.json`, the data file the website reads |
| `docs/index.html` | The website |
| `docs/platforms.json` | Platform data for the website |
| `docs/countries.json` | Country outlines and names ([Natural Earth](https://www.naturalearthdata.com/) 1:50m) |
| `outputs/` | The notebook's own table (`platforms.csv`) and Plotly map, which the website does not use |

## Setup

You need Python 3. From the repository folder:

```
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS or Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Updating the data

1. Open `oceanops_pacific_asean.ipynb`, set `REFRESH = True` in the first code cell, and run every cell. The download takes about 20 minutes, because the API limits how fast it can be queried. Set `REFRESH` back to `False` afterwards, so later runs reuse the saved pages.
2. Rebuild the website's data file:
   ```
   python docs/build_platforms.py
   ```
   The script prints the counts it found. Keep this output for the next step.
3. A few values in `docs/index.html` are typed in by hand, so update them from that output:
   - `RETRIEVED`, and the date in the footer text ("retrieved from the OceanOPS API … on …");
   - `NO_POS` and `NO_POS_BY`, the platforms with no position, in total and by status;
   - `WORLD_TOTAL`, the number of platforms in the download.
4. Preview the site locally:
   ```
   cd docs
   python -m http.server
   ```
   Then open http://localhost:8000. Opening `index.html` directly from disk does not work, because browsers block it from loading the data files.
5. Commit and push `data/raw`, `docs/index.html` and `docs/platforms.json`. GitHub Pages updates a minute or two after the push.

## Changing the region

The region and the ASEAN box are set separately in each file, because the files don't share settings:

- the first code cell of the notebook;
- the constants at the top of `docs/build_platforms.py`;
- for the ASEAN box, also `BOX` near the top of the script in `docs/index.html`, and the "92–142°E, 12°S–25°N" wording in the map notes and the PNG legend.

Change them all, then follow the steps above.

## Data sources and terms

- **Platform data:** [OceanOPS API](https://www.ocean-ops.org/api/help/). It is free for educational and non-commercial use, provided OceanOPS is credited. Keep the credit at the bottom of the page on any copy.
- **Coastlines, borders and country names:** [Natural Earth](https://www.naturalearthdata.com/), public domain.
- The descriptions under "Types of platform" on the page were written with AI help and have not been checked against OceanOPS documentation.
