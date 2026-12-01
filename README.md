# KFFFDT site preview (kfffdt.org.in)

Live preview (GitHub Pages): https://tejas20002.github.io/kfffdt/

- `index.html`  – chooser: "Same as live" vs "New design"
- `original/`   – offline mirror of the 14 real pages (WordPress/Elementor output, static)
- `new/`        – redesigned static site (plain HTML/CSS, no CMS)
- `build_new.py` – generates `new/*.html`; edit content/styles there, then `python3 build_new.py`
- `new/js/explore.js` – the "Explore in 3D" page (three.js scene + glass UI). In `build_new.py`: `X3D` = the programs
  (one pin each), `X3D_MONTHS` = the month-by-month season notes. The projects, events and centres come from the
  Trust's Google Sheet – see "Updating the map" below. Visitors can search any of the 958 villages (or click one on
  the map) to see the Trust's work there, share any view, and support a project.
  The "Events" button shows every event on one map in date order, with a year slider and Play. Pins are shaped by type
  (round = project, flag with its year = event, house = centre); when more than 30 pins are on screen and you are zoomed
  out, they merge into one bubble per taluka (Jal Mandir bubbles count tanks) – tap one to zoom in.
  Deep links: `explore.html#fruit`, `explore.html#fruit/beej-rath`, `explore.html#events`, `explore.html#events/<id>`,
  `explore.html#village/mandvi/nani-khakhar`, `explore.html#taluka/abdasa`; add `?month=aug` to open on a month.
- `new/map/<id>/` – one small page per program and project, made by the build. Shared links point here so WhatsApp and
  others show that project's title, text and photo; the page then opens the 3D map. `SITE` in `build_new.py` must be the
  public address of `new/` (change it when the site moves to kfffdt.org.in).
- `new/support.html` – "Support our work": bank details with copy buttons, the 80G note, and a form that opens the
  donor's email app addressed to the Trust. The 3D map's "Support this project" opens it with that project chosen
  (`support.html?project=<id>` or `?program=<id>`).
- `new/vendor/three/` – three.js r187 (MIT), served from the site itself, no CDN
- `new/data/kutch.bin` + `kutch.json` – the real Kutch ground for the 3D page (1.6 km grid: height, land cover, inside-district flag).
  Rebuild with `python3 -I data-src/make_kutch_terrain.py <cache-dir> new/data`.
  Sources: NASA SRTM via AWS Terrain Tiles, ESA WorldCover 2021 (CC BY 4.0), OpenStreetMap district boundary (ODbL) – credited on the page.
- `new/data/boundaries.json` – real boundaries for the 3D page: the district outline (the land is cut along it) and the 10 talukas
  from OpenStreetMap, and all 958 Kutch village boundaries from the Census 2001 maps published by DataMeet (both ODbL).
  Rebuild with `python3 -I data-src/make_kutch_boundaries.py <cache-dir> new/data`, then run `build_new.py` again
  (it matches every project to its village outline and warns if a name does not match).
- `video-src/make_story_video.py` – builds the story video (working files and masters are not in git)
- `serve.sh`    – run `./serve.sh` then open http://localhost:8080

## Updating the map (Google Sheet)

The projects, events and centres on the 3D map live in a Google Sheet that the Trust's team edits.
`data-src/projects.csv` is the copy in this repository; `build_new.py` reads it.

**One-time setup**

1. Google Sheets → File → Import → Upload `data-src/projects.csv` → "Replace spreadsheet".
2. Share → General access: "Anyone with the link" – Viewer. Copy the link.
3. GitHub → this repository → Settings → Secrets and variables → Actions → Variables → New repository variable:
   name `PROJECTS_SHEET`, value = the link.
4. Actions → "Update map from Google Sheet" → Run workflow. After that it runs by itself every 3 hours.

**Filling in a row** (one row = one pin; the first row holds the column names – don't rename them)

| Column | What to write |
|---|---|
| Show on map | `yes`, or `no` to keep a draft row off the map |
| Title | Full name, e.g. "Watershed project, Lathedi" |
| Pin label | Short name of the project or event on the map pin (under ~22 letters), without the village – the pin shows the village on a second line; empty = the title |
| Type | `Project`, `Event` or `Centre` |
| Programs | One or more of: Jal Mandir, Check dams, Drinking water, Fodder, Fruit & seeds, Forest, Animal health, Rebuilding, Schools, Our centres (comma between them) |
| Village or place | The village name. With no Latitude/Longitude the pin goes in the middle of that village (Census 2001 spelling; small differences are fine) |
| Taluka | Abdasa, Anjar, Bhachau, Bhuj, Gandhidham, Lakhpat, Mandvi, Mundra, Nakhatrana or Rapar |
| Description | One or two sentences |
| Photo | A Google Drive link to the photo (shared "Anyone with the link"), any web image link, or a path like `img/gal/jal-01.jpg` |
| Photo description | What the photo shows (for blind visitors) |
| Date | Text such as "28 March 1989" or "Since 2012" |
| Month | 1–12 or a month name: adds "See Kutch in <month>" |
| Link, Link text | Optional page to read more, e.g. `u-anmol-beej-rath-launch.html` / "Read the news report" |
| Latitude, Longitude | Optional exact position (from Google Maps: right-click → copy the numbers) |
| Approximate location | `yes` if the position is only roughly known |
| Outline | Empty = the village outline at the pin; a Census village name to pick another; `taluka` = the whole taluka; `none` |
| ID | Leave empty on a new row (made from the title). Once a row is on the map, don't change its ID – shared links use it |

The sheet started with 173 rows: the original 27, 17 new projects and events from the Trust's 2026 brochure, notes and
press clippings, and one row per village with a Jal Mandir tank from 2022 onwards (129 villages, 235 tanks) built from the
Jal Mandir spreadsheets. 29 places in those spreadsheets – mostly herders' hamlets (wandh) with no Census outline – still
need a Latitude/Longitude to appear. The source documents are kept locally in `rawdataforkfffdtwebsite/` (not in git).

A row with a problem (unknown program or taluka, a village name that isn't on the Census map, …) is left off and
listed in the run's summary, and the run is marked failed so GitHub sends an email; the other rows still publish.

By hand: `python3 -I data-src/projects_sheet.py "<sheet link>"` (needs `pip install pillow` for photos), then
`python3 build_new.py`, which prints any rows it left off.

## Updating the live preview

```sh
python3 build_new.py          # regenerate the new design
git add -A && git commit -m "Update site"
git push                      # GitHub Pages republishes in about a minute
```

Every page carries `noindex` so this preview never competes with kfffdt.org.in in search results.
When the new design moves to the real domain, set `NOINDEX = False` in `build_new.py`.
`.nojekyll` must stay: the mirror has an `_ext/` folder that Jekyll would otherwise drop.

Not mirrored: the 48 unused Echofy demo pages, wp-admin/PHP/database (needs a Hostinger backup).
