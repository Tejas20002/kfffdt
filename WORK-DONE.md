# KFFFDT website – work done

*Status on 7 December 2026 · Kutch Fodder Fruit & Forest Development Trust (kfffdt.org.in)*

Live preview: https://kfffdt.jaghitlabs.com/new/
The preview is hidden from search engines until it moves to kfffdt.org.in.

| Page | Link |
|---|---|
| 3D map of Kutch | https://kfffdt.jaghitlabs.com/new/explore.html |
| All events on the 3D map | https://kfffdt.jaghitlabs.com/new/explore.html#events |
| 2D map of Kutch | https://kfffdt.jaghitlabs.com/new/map2d.html |
| Pin mode (for the Trust's team) | https://kfffdt.jaghitlabs.com/new/map2d.html#pin |
| Timeline | https://kfffdt.jaghitlabs.com/new/about.html#timeline |
| Support our work | https://kfffdt.jaghitlabs.com/new/support.html |
| Latest updates | https://kfffdt.jaghitlabs.com/new/updates.html |
| Impact | https://kfffdt.jaghitlabs.com/new/activities.html |

---

## 1. The 3D map of Kutch

**The land**
- **Real ground:** Kutch is built from satellite terrain and land-cover data, cut exactly along the official district outline, with open sea around it.
- **Real boundaries:** all 10 talukas and 958 villages are drawn. Village outlines come from the Census of India 2001 maps.
- **Village names:** move the mouse over a village to see its name; on a phone, tap it.
- **Seasons:** a month list (January to December) changes the land, tanks, crops, rain and winter birds. "Play the year" steps through the months.
- **Starting month:** the map opens on the current month, and the month list folds away when it isn't needed.

**Programs, projects and events**
- **10 program buttons:** Jal Mandir, Check dams, Drinking water, Fodder, Fruit & seeds, Forest, Animal health, Rebuilding, Schools and Our centres. Each opens only that program's projects and events, and outlines their villages on the map.
- **177 places** on the map:
  - every village with a Jal Mandir tank from 2022 onwards (129 villages, 235 tanks);
  - field centres, seed centres and plantations;
  - 13 events.
- **Pins:** each shows a name and, under it, the village.
- **Pin shapes:**
  - a round pin is a project;
  - a flag with its year is an event;
  - a house is a centre.
- **Taluka bubbles:** when the whole district is in view, the many Jal Mandir pins merge into one bubble per taluka (for example "Lakhpat · 55 tanks"). Tap a bubble to zoom in to its villages.

**Finding things**
- **Find your village:** type a village, taluka, program or project in the search box. Spelling differences are fine; "Nakhtrana" finds Nakhatrana.
- **Click or tap any village:** you see the Trust's work in that village and in the rest of its taluka.
- **Events view:** the "Events" button shows every event on one map, oldest first.
  - The year slider fades the events after the chosen year.
  - "Play" flies from one event to the next.

**Sharing and support**
- **Share button** on every panel: WhatsApp, copy link or email; on phones it opens the phone's own share sheet. Shared links to a program or project show its own title, text and photo in WhatsApp.
- **Support button** on every panel, which opens the Support page with that project already chosen.

**Direct links** (can be sent to anyone)

| Link ending | Opens |
|---|---|
| `explore.html#jal` | a program (here, Jal Mandir) |
| `explore.html#fodder/bhada-gauchar` | a project (here, Bhada's grazing land) |
| `explore.html#events` | the Events view |
| `explore.html#village/mandvi/nani-khakhar` | a village |
| `explore.html#taluka/abdasa` | a taluka |
| `explore.html?month=aug` | any of the above, set to a month |

## 2. The 2D map of Kutch

A flat map of Kutch, like Google Maps, with the same 177 places as the 3D map, each pinned at its own spot (`map2d.html`).

**For visitors**
- **Satellite photo or street map:** the map opens on the satellite photo; the square button at the bottom left switches to the street map and back.
- **Pins:** coloured by program and shaped by type (a solid pin is a project, a white pin is an event, a diamond is a centre). When zoomed out, nearby pins merge into a numbered bubble. Zoomed in, each pin shows its name and village.
- **List and filters:** the panel lists every place. The program and type buttons narrow it, and the search finds projects, events and any of the 958 villages.
- **A place's card:** photo, date, description, and buttons for **Directions** (Google Maps), **See in 3D** and **Share**, plus "Support this project" and its exact latitude and longitude.
- **Village outlines:** the chosen place's village is outlined. Village borders appear when zoomed in.
- **Show where I am:** the target button puts a blue dot at the visitor's own position.
- **Links between the maps:** the 3D map has "Flat 2D map with exact pins", and each 3D project card has "See the exact spot on the 2D map". The home page shows the two maps side by side in "Step into Kutch" – a 3D card and a 2D card, each with its own picture, text and button (the 2D picture is `img/map2d-poster.jpg`, a screenshot of the map). The footer links to the 2D map too.

**Pin mode, for the Trust's team** (`map2d.html#pin`, or "Fix a pin" under the list)
- **Satellite view:** the map switches to the satellite photo so the tank or centre itself can be seen.
- **Computer guesses first:** pins marked *rough* or *guess* were placed by the computer, so they are listed first. Each card says how its pin was placed.
- **Moving a pin:** drag it to the exact spot. Or paste the numbers from Google Maps (right-click the spot there, click the numbers) or from Google Earth, or stand at the place and press **I'm here** to use the phone's GPS.
- **Adding a place:** press **Add a place**, click the map, and fill in the title, program, type, date and description. The village and taluka fill themselves in from the Census map.
- **Nothing is saved on the website:** changes stay in that browser, under **Changes**, until they are passed on in one of two ways.
  - **Into the Google Sheet:** **Copy for the sheet**, then paste into the row's Latitude cell (Longitude fills in too). For a new place, **Copy row for the sheet**, then paste into the first empty row.
  - **As a file:** **Download changes (CSV)**, and send it to the developer.

| Link ending | Opens |
|---|---|
| `map2d.html#jm-akadna` | a place (any ID from the sheet) |
| `map2d.html#jal` | one program |
| `map2d.html#events` | only the events |
| `map2d.html#pin` | pin mode |

## 3. Content added from the Trust's own papers

These sources were read in full:
- the 2026 brochure;
- "Brief about the KFFFDT";
- the website notes;
- the notes on the Bio Resource Centres, grazing land and tree plantation;
- five Jal Mandir spreadsheets (2022 to 2026);
- 12 newspaper clippings.

Updated across the site:
- **Jal Mandir:** 392 tanks revived in 196 villages since 2012, for ₹650.05 lakh, 45% of it paid by the villagers.
- **Reach:** 250+ villages in 8 talukas (Bhuj added).
- **Drinking water:** schemes in 56+ villages.
- **Program pages:** each opens with key figures from the 2026 brochure.
- **Agriculture page, new sections:**
  - the Krishi Seva Kendras;
  - the three Bio Resource Centres and their products;
  - pest traps at Pantiya;
  - native seed varieties;
  - Bhada's grazing land;
  - plantation villages.
- **Other new sections:**
  - **Animal health:** brucellosis control and the Pashupalak Mitra service.
  - **Disaster relief:** the 1999 cyclone and heavy-rain relief.
  - **Drinking water:** the Nirmal Gram award at Kandhay.
  - **Education:** the school at Kalara Wandh, the school for salt-pan workers' children, digital literacy at Bidada, and homes for Parkara Koli families.
- **Impact page:**
  - the totals now add up correctly (₹2,803 lakh);
  - new "2026 at a glance" figures;
  - a Jal Mandir table season by season.
- **Updates:** 13 new posts, most with the original newspaper clipping (21 posts in all).
- **About page:** a new "Awards and recognition" section covering 2007, 2022, 2023 and 2024.
- **Partners:** 38 supporters listed (Reliance Foundation, Powerica, Agrocel, Mitsu Foundation and others added).
- **Legal page:** the renewed 80G and 12AB numbers, the auditor and legal advisers, and the bank MICR code.
- **Gallery:** three photos from the brochure.

## 4. Timeline – "Our journey"

- **About page:** the full timeline has 34 entries from 1988 to 2026: 16 projects and 18 events. Buttons switch between All, Projects and Events.
- **Home page:** shows 8 key moments, with a button to the full timeline.
- **Each entry** gives its date, place and source. Places link to the 3D map.
- **Animations:**
  - A water drop runs down the line as you scroll, and each date it reaches fills in with a ripple.
  - Entries grow out of their dot. Projects show a bar for how long they ran ("10 years", "since 2012 – ongoing").
  - Each entry has its own small animated scene: a pond filling, a seed sprouting, a tree growing, an award medal, a newspaper unfolding, an earthquake house being rebuilt and more.
  - Switching filters moves the entries smoothly.
- **Reduced motion:** visitors who have set their device to reduce motion see everything without animation.

## 5. Support page

- **The chosen project or program**, with its photo. It can be changed from a list.
- **Bank transfer details**, with copy buttons, and the 80G and 12A tax benefit.
- **A short form** (name, email, amount, transfer reference, PAN) that opens the donor's email app addressed to kfffdt@gmail.com.
- **Notes for companies and overseas donors:** CSR partners are asked to write for a proposal, and donors outside India to write before they transfer.
- **Links to it:** from the website footer and from "Fund a Jal Mandir tank".
- **Pay by UPI from the Legal page:** a QR code beside the bank account. Any UPI app (Google Pay, PhonePe, Paytm, BHIM) can scan it, and the money goes straight to the Trust's Bank of Baroda account. On a phone, "Save the QR" downloads the image to open from the UPI app's scanner. A link leads to this page for the 80G receipt.

## 6. Keeping the map up to date (Google Sheet)

The projects and events on the map come from a spreadsheet (`data-src/projects.csv`), so the Trust's team can add new work without a developer.

One-time setup, not done yet:
1. In Google Sheets, choose File → Import and upload `data-src/projects.csv`.
2. Share the sheet as "Anyone with the link – Viewer".
3. In the GitHub repository, go to Settings → Secrets and variables → Actions → Variables. Add `PROJECTS_SHEET`, with the sheet's link as the value.

After that, the site updates itself from the sheet every 3 hours.
- **Placing a pin:** a new row only needs a title, type, program and village name. The pin goes to a real spot in that village: for a Jal Mandir row, the pond nearest the village's houses (found on OpenStreetMap or in satellite water maps); otherwise the village itself. Coordinates copied from Google Maps into the sheet always win.
- **Fixing pins:** use pin mode on the 2D map (section 2). It shows the satellite photo, so the right tank can be picked by eye.
- **Checking pins:** `data-src/pin-positions.csv` lists every pin with how it was placed and a Google Maps link, least certain first. In December 2026, 116 pins sit on a pond next to their village, 22 on the village itself and 29 use the Trust's own coordinates; 10 could only go in the middle of the village's Census outline and need the right spot from the Trust. The satellite maps can't tell which pond is which tank, so each pond is a best guess until the Trust checks it.
- **Photos:** links to photos (for example in Google Drive) are downloaded automatically.
- **Mistakes:** a row with a mistake is left off the map, and GitHub sends an email explaining why.

## 7. Questions for the Trust

1. **Water stored by the Jal Mandirs:** the papers give 1,554 crore litres (press), 156 crore and "1.55 lac litre" (brochure). Re-adding the season figures gives about 118 crore litres. No total is shown on the site until this is confirmed.
2. **AU Small Finance Bank account:** it is not in the 2026 papers, so only the Bank of Baroda account is shown. Is the AU account closed?
3. **12AB renewal number:** it is printed with a missing digit in the brochure. The site shows AAATK7287R25AD01; please confirm.
4. **Native seed total:** the brochure says 84,800 kg, but a July 2026 news report says over 1 lakh kg.
5. **Earthquake rebuilding:** the sources say either 134 or 196 permanent houses, and either 174 or 475 temporary shelters.
6. **Drinking water:** 37 villages in the cost table, but "more than 56" in the Trust's notes.
7. **Lumpy outbreak:** its year is shown as 2022 because the brochure gives no year.
8. **Jal Mandir places not on the map:** 29 places, mostly herders' hamlets (wandh), have no village outline. They need a latitude and longitude.
9. **Different talukas:** five villages are in a different taluka on the Census map than in the spreadsheets: Dador, Paneli, Valka Mota, Suvai and Sarli.
10. **Approximate locations:** Kalara Wandh and the village rebuilt after the 2001 earthquake.
11. **Undated events:** the Pabasari Jal Mandir revival and the Anmol Beej Rath launch.
12. **Village outlines:** they come from the 2001 Census, and some may have changed since.

## 8. For the developer

| Commit | What |
|---|---|
| *(not committed yet)* | 2D map with pin mode |
| `857935a` | 3D map: programs open their own projects and events; month-by-month seasons |
| `4c23685` | Real boundaries, Kutch cut to its outline in open ocean, folding month panel |
| `50e39cf` | Find your village, projects from a Google Sheet, Support page, sharing |
| `2be29bd` | Raw-data content, event timeline with animations, clearer 3D map (events view, pin shapes, taluka bubbles) |

- **Pin changes from the Trust:** run `python3 data-src/apply_pin_changes.py <downloaded file>` (add `--check` to see the changes first), then rebuild. Once the Google Sheet is connected, make the same changes in the sheet as well.
- **Rebuilding:** run `python3 build_new.py`, then commit and push; GitHub Pages republishes in about a minute. `README.md` has the details.
- **Moving to kfffdt.org.in:**
  - change `SITE` in `build_new.py`, so link previews use the new address;
  - set `NOINDEX = False`, so search engines can list the site.
- **Source documents:** the raw documents (`rawdataforkfffdtwebsite/`) are kept only on the local machine and are not in the public repository.
- **Data credits:**
  - **Terrain:** NASA SRTM.
  - **Land cover:** ESA WorldCover 2021.
  - **District and talukas:** © OpenStreetMap contributors.
  - **Villages:** Census of India 2001 via DataMeet.
  - **Ponds and village centres:** © OpenStreetMap contributors, and EC JRC/Google Global Surface Water.
  - **2D map backgrounds:** street map © OpenStreetMap contributors; satellite photo by Esri, Maxar and Earthstar Geographics. The map itself is drawn with Leaflet (BSD-2), stored on the site in `new/vendor/leaflet/`.
  - All are credited on the map pages.
