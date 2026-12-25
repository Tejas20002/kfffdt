# KFFFDT site preview (kfffdt.org.in)

Live preview (GitHub Pages): https://kfffdt.jaghitlabs.com/ – it opens the new design (`new/`). DNS: Cloudflare CNAME `kfffdt` → tejas20002.github.io (proxied); the domain is in `CNAME`.
For a plain-language summary of everything built so far (and the open questions for the Trust), see `WORK-DONE.md`.

## Files

- `index.html` – made by the build: sends the bare domain to `new/` (with the home page's link-preview card)
- `choose.html` – chooser: "Same as live" vs "New design"
- `original/` – offline mirror of the 14 real pages (WordPress/Elementor output, static)
- `new/` – redesigned static site (plain HTML/CSS/JS, no CMS). Everything in it except `js/`, `vendor/`, `data/`, `video/` and the
  images is generated – edit `build_new.py`, never the HTML.
- `build_new.py` – generates `new/*.html`, `new/u-*.html` (update posts) and `new/map/<id>/` (share pages).
  Run `python3 build_new.py`; it prints any map rows it left off. The build is repeatable (same input → same output).
- `new/js/explore.js` – the "Explore in 3D" page (three.js scene + glass UI)
- `new/vendor/three/` – three.js r187 (MIT), served from the site itself, no CDN
- `new/js/map2d.js` – the 2D map (`map2d.html`): Leaflet satellite photo (opens first) / street map with every place as a pin, and pin mode
- `new/vendor/leaflet/` – Leaflet 1.9.4 (BSD-2) and Leaflet.markercluster 1.5.3 (MIT), from npm (checksums checked), no CDN
- `new/data/kutch.bin` + `kutch.json` – the real Kutch ground for the 3D page (1.6 km grid: height, land cover, inside-district flag).
  Rebuild with `python3 -I data-src/make_kutch_terrain.py <cache-dir> new/data`.
  Sources: NASA SRTM via AWS Terrain Tiles, ESA WorldCover 2021 (CC BY 4.0), OpenStreetMap district boundary (ODbL) – credited on the page.
- `new/data/boundaries.json` – the district outline (the land is cut along it) and the 10 talukas from OpenStreetMap, and all
  958 Kutch village boundaries from the Census 2001 maps published by DataMeet (both ODbL).
  Rebuild with `python3 -I data-src/make_kutch_boundaries.py <cache-dir> new/data`, then run `build_new.py` again.
- `data-src/projects.csv` – the projects, events and centres on the 3D map (a copy of the Trust's Google Sheet, see below)
- `data-src/projects_sheet.py` – reads that sheet: checks each row, places it at a real spot in its village (see "Where a pin goes"), downloads photo links
- `data-src/kutch-osm.json` – the ponds, tanks and village centres used to place pins: OpenStreetMap (ODbL) plus ~15,000 ponds
  seen from space (JRC Global Surface Water, 1984–2021). Rebuild with `python3 -I data-src/make_kutch_water.py <cache-dir> data-src`
  (downloads ~100 MB of satellite tiles into the cache once), then run `build_new.py` again.
- `data-src/pin-positions.csv` – written by every build: where each pin went and how, least certain first, with a Google Maps link
- `data-src/apply_pin_changes.py` – puts a CSV downloaded from the 2D map's pin mode into `projects.csv` (see "The 2D map")
- `data-src/make_pay_qr.py` – makes the UPI payment QR on the Legal page (`new/img/pay-qr.svg` + `.png`) from the first account in `BANKS`.
  Run `pip install segno && python3 data-src/make_pay_qr.py` after changing `BANKS`; until then `build_new.py` stops, so the page never shows a QR for an old account
- `.github/workflows/update-projects.yml` – pulls the Google Sheet and rebuilds the site every 3 hours
- `video-src/make_story_video.py` – builds the story video (working files and masters are not in git)
- `rawdataforkfffdtwebsite/` – the Trust's source documents (brochure, spreadsheets, clippings). Local only, kept out of git
  because the repository is public.
- `serve.sh` – run `./serve.sh` then open http://localhost:8080

## Where the content lives (`build_new.py`)

| Name | What it holds |
|---|---|
| `PROGRAMS`, `ORDER` | Program pages `p-*.html`: intro, `figures` (key numbers at the top, with `figures_src`), `bullets`, `sections`, `note`, tables |
| `ACT` | The Impact page table. Group subtotals, the grand total, the water-structure count and the stats above the table (and on Home) are all worked out from the rows – only edit the rows |
| `TIMELINE` | The timeline (About page, and `key=True` entries on Home) – see below |
| `UPDATES` | News posts (`updates.html`, one `u-<slug>.html` each) – see below |
| `X3D`, `X3D_MONTHS` | The 3D map's 10 programs (pin, panel figures, text) and the month-by-month season notes |
| `LEGAL_REGS`, `BANKS` | Registrations and the bank account (Legal and Support pages) |
| `ALL_SUPPORTERS`, `FUNDING_LOGOS`, `IMPL_LOGOS` | Partners section; the counts shown are worked out from these lists |
| `PHOTOS`, `GROUPS` | Gallery: `(group, file, caption, width, height)`; put the photo in `new/img/gal/` and a 720 px wide copy in `new/img/gal/t/` |
| `SITE` | Public address of `new/` – link previews (WhatsApp, Facebook) need it. Change it when the site moves |
| `NOINDEX` | `True` keeps the preview out of search results |

**A timeline entry**: `dict(when="7 August 2024", type="event", anim="tree", title=..., text=..., place="Jangi, Bhachau", src="Divya Bhaskar, 7 August 2024")`
- `type` – `"project"` (work over months or years) or `"event"` (a day: launch, award, news story)
- `place` – `"Village, Taluka"` links to that village on the 3D map, `"Abdasa taluka"` to the taluka; empty for none
- `anim` – the small animated scene beside the entry: `water`, `tap`, `sprout`, `tree`, `grass`, `health`, `award`,
  `book`, `quake`, `wind`, `seal`, `radio`, `news`, `lab`, `house`, `bug`, `aid` (drawings in `TL_SCENES`)
- `link` – the page that tells more: an update post (`u-<slug>.html`, shown as "Read the story"), a program page (`p-<key>.html`, "See the program")
  or any other page ("Read more"). It also puts the entry in that program's "Projects and events" list on the program page
- `pin` – the map row ID of this project or event: the place then opens that exact pin on the 3D map instead of the village
- `under` – events only: the exact `title` of the project the event belongs to. On the About page the event is then not on the line
  itself but folded inside that project ("Show 4 events"); the build warns if no project has that title
- `key=True` also shows it on the home page; `since=True` draws an "ongoing" bar for a project that started that year
- A project's duration bar comes from its `when` ("1989 – 1999", "Dec 2024 – June 2025")

**An update post**: `dict(slug=..., date="2025-08-04", when="4 Aug 2025", type="media", source="Divya Bhaskar", title=..., summary=..., body=[...], img=..., clip=..., link=..., link_label=...)`
- `type` – `story`, `milestone`, `event` or `media`; the list is sorted by `date` automatically (undated ones last)
- `clip` – a newspaper clipping in `new/img/updates/` (no `.jpg`), shown full size on the post; `img` is the card picture
- The post's program comes from `link` when it is a program page; otherwise set `prog="<program key>"`. The program page then lists
  the post under "News and updates", and the post shows the program and "More from this program"
- "See it on the 3D map" opens the map row whose Link is this post (an event first). Set `pin=` to a map row ID or a map program ID
  (`jal`, `fruit`…) to choose another; with neither, the post's program on the map is used when it has just one there

**Interlinks** – the build checks every timeline `link`/`pin` and update `prog`/`pin`, and prints `!` lines for any that point nowhere.

## The 3D map (`explore.html`)

- Programs: each dock button shows only that program's projects, events and centres, and outlines their villages.
- Pins show the name and, under it, the village. Shape by type: round = project, flag with its year = event, house = centre.
  With more than 30 pins on screen and the camera zoomed out, they merge into one bubble per taluka
  (Jal Mandir bubbles count tanks) – tap one to zoom in.
- "Events" button: every event on one map, oldest first, with a year slider and Play.
- Search ("Find your village") covers the 958 villages, the talukas, programs and projects; clicking (or tapping) a
  village on the map opens it too, with the Trust's work there and in its taluka.
- Months: the land, tanks, crops, rain and winter birds change month by month; the page opens on the current month.
- Share button: WhatsApp / copy link / email (the phone's share sheet on phones). Programs and projects share
  `new/map/<id>/`, a small page per item made by the build so link previews show its own title, text and photo.
- Support button: opens `support.html?project=<id>` (or `?program=<id>` for programs and past events).

Deep links: `explore.html#jal`, `#fodder/bhada-gauchar`, `#events`, `#events/<id>`, `#village/mandvi/nani-khakhar`,
`#taluka/abdasa`; add `?month=aug` to open on a month.

## The 2D map (`map2d.html`)

- Same programs and places as the 3D map, on map tiles: OpenStreetMap's standard tiles
  (tile.openstreetmap.org, credited, fine for a small site under OSM's tile policy) or Esri World Imagery with Esri's place
  labels (credited). Carto's basemaps were tried first, but they now need an API key. Zoom snaps to whole levels, because
  in-between levels leave hairline seams between tiles in Chrome.
- Pins are coloured by program and shaped by type; nearby pins merge into bubbles (markercluster) until zoomed in. The panel lists
  every place, with program/type filters and a search that also finds the 958 Census villages (`data/boundaries.json`,
  converted from scene units with the centre and km-per-degree in `data/kutch.json`).
- Links: `map2d.html#<id>` (a place), `#<program>`, `#events`, `#pin`, `#pin/<id>`. The 3D page links to the 2D map, and
  each 3D card links to its place on it.

**Pin mode** (`map2d.html#pin`, for the Trust's team) shows the satellite photo, makes every pin draggable and lists the
computer-placed pins first ("rough" = Census middle, "guess" = village centre or nearest pond). A spot can also be typed or
pasted (decimal or degrees-minutes-seconds) or taken from the phone's GPS, and "Add a place" makes a new row. Changes are
kept in the browser's localStorage (`kfffdt-map-pins`) and never sent anywhere. They leave the browser in two ways:
- copied into the sheet: "Copy for the sheet" puts `latitude⇥longitude` on the clipboard, so pasting into a row's Latitude
  cell fills both. A new place copies a whole tab-separated row in the sheet's column order;
- downloaded as a CSV ("Download changes"): a `Change` column (Moved / New) and then the sheet's columns. Apply it with
  `python3 data-src/apply_pin_changes.py <file>` (`--check` to preview): a Moved row sets only Latitude/Longitude by ID and
  empties "Approximate location"; a New row is appended unless its ID is already there. Then run `build_new.py`. Once the
  sheet is connected, do the same in the sheet, or its next update undoes it.

## Updating the map (Google Sheet)

The projects, events and centres on the 3D map live in a Google Sheet that the Trust's team edits.
`data-src/projects.csv` is the copy in this repository; `build_new.py` reads it.

**One-time setup** (not done yet)

1. Google Sheets → File → Import → Upload `data-src/projects.csv` → "Replace spreadsheet".
2. Share → General access: "Anyone with the link" – Viewer. Copy the link.
3. GitHub → this repository → Settings → Secrets and variables → Actions → Variables → New repository variable:
   name `PROJECTS_SHEET`, value = the link.
4. Actions → "Update map from Google Sheet" → Run workflow. After that it runs by itself every 3 hours.
   The workflow pushes to `main` itself, so run `git pull` before pushing your own changes.

**Filling in a row** (one row = one pin; the first row holds the column names – don't rename them)

| Column | What to write |
|---|---|
| Show on map | `yes`, or `no` to keep a draft row off the map |
| Title | Full name, e.g. "Watershed project, Lathedi" |
| Pin label | Short name of the project or event on the map pin (under ~22 letters), without the village – the pin shows the village on a second line; empty = the title |
| Type | `Project`, `Event` or `Centre` |
| Programs | One or more of: Jal Mandir, Check dams, Drinking water, Fodder, Fruit & seeds, Forest, Animal health, Rebuilding, Schools, Our centres (comma between them) |
| Village or place | The village name (Census 2001 spelling; small differences are fine). With no Latitude/Longitude the pin is placed at a real spot in that village – see "Where a pin goes" |
| Taluka | Abdasa, Anjar, Bhachau, Bhuj, Gandhidham, Lakhpat, Mandvi, Mundra, Nakhatrana or Rapar |
| Description | One or two sentences |
| Photo | A Google Drive link to the photo (shared "Anyone with the link"), any web image link, or a path like `img/gal/jal-01.jpg` |
| Photo description | What the photo shows (for blind visitors) |
| Date | Text such as "28 March 1989" or "Since 2012". Events are put in date order from it in the Events view |
| Month | 1–12 or a month name: adds "See Kutch in <month>" |
| Link, Link text | Optional page to read more, e.g. `u-anmol-beej-rath-launch.html` / "Read the news report" |
| Latitude, Longitude | Optional exact position (from Google Maps: right-click or long-press the spot → copy the numbers; both can go in Latitude as "23.34, 70.26"). Always wins over the automatic spot |
| Approximate location | `yes` if the position is only roughly known |
| Outline | Empty = the village outline at the pin; a Census village name to pick another; `taluka` = the whole taluka; `none` |
| Tanks | Jal Mandir rows only: how many tanks the row stands for (a whole number). The map's taluka bubbles add these up |
| ID | Leave empty on a new row: the build makes one and the run's summary says which – copy it into this column so links keep working if the title changes. Once a row is on the map, don't change its ID |

The sheet now has 177 rows: the original 27; 21 projects and events from the Trust's 2026 brochure, notes and press
clippings; and one row per village with a Jal Mandir tank from 2022 onwards (129 villages, 235 tanks), built from the
Jal Mandir spreadsheets. 29 places in those spreadsheets – mostly herders' hamlets (wandh) with no Census outline – still
need a Latitude/Longitude to appear.

### Where a pin goes

A row with Latitude/Longitude goes exactly there. Otherwise the build looks in the named village, in this order:

1. **Jal Mandir rows:** an OpenStreetMap pond whose name matches a tank named in the Description (few are named yet);
2. **Jal Mandir rows:** the free pond nearest the village's houses – within 2.5 km, from OpenStreetMap or seen from space,
   and nearer to this village than to any other. A pond at a tank placed from the sheet counts as taken;
3. the village's own point on OpenStreetMap (its houses) – names in Gujarati or English both match;
4. the middle of the village's Census 2001 outline, if none of the above is found.

A row that stands for several tanks gets one pin, at one of its tanks' ponds. `data-src/pin-positions.csv` lists every
pin with how it was placed and a Google Maps link, least certain first. The satellite maps can't tell which pond is which
tank, so a pond is a best guess until the Trust checks it. To fix a wrong one, paste the right position into the row's
Latitude column in the sheet – pin mode on the 2D map (`map2d.html#pin`) is the easy way to find it. On 16 Dec 2026: 116 at the pond nearest the village, 22 at the village centre, 10 at the
Census middle, 29 from the sheet.

A row with a problem (unknown program or taluka, a village name that isn't on the Census map, …) is left off and
listed in the run's summary, and the run is marked failed so GitHub sends an email; the other rows still publish.
Notes (a made-up ID to copy into the sheet, a photo that could not be used) are listed too but don't fail the run.

Shared links keep working: `data-src/published-ids.txt` remembers every ID ever published, and an ID that has gone
(row renamed or removed) still gets a page under `new/map/` that opens the 3D map. The workflow re-enables itself on
each scheduled run, so GitHub's 60-day inactivity rule does not switch it off, and if `main` moves during a run it
rebuilds on top of the new `main` before pushing.

By hand: `python3 -I data-src/projects_sheet.py "<sheet link>"` (needs `pip install pillow` for photos), then
`python3 build_new.py`, which prints any rows it left off.

## Updating the live preview

```sh
python3 build_new.py          # regenerate the new design
git add -A && git commit -m "Update site"
git push                      # GitHub Pages republishes in about a minute
```

Every page carries `noindex` so this preview never competes with kfffdt.org.in in search results.
`.nojekyll` must stay: the mirror has an `_ext/` folder that Jekyll would otherwise drop.

## Moving to kfffdt.org.in

1. Set `SITE` in `build_new.py` to the new address of the new design (e.g. `https://kfffdt.org.in/`).
2. Set `NOINDEX = False`.
3. Run `python3 build_new.py` and publish the contents of `new/`.

Not mirrored: the 48 unused Echofy demo pages, wp-admin/PHP/database (needs a Hostinger backup).
