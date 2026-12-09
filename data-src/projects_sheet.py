"""Projects, events and centres for the 3D map (new/explore.html), kept in a spreadsheet.

The Trust's team keeps the list in a Google Sheet. data-src/projects.csv is a copy of it, and build_new.py
reads that copy with load(). A row with a problem is left off the map and reported; the rest still publish.

Update the copy from the sheet (the GitHub Action in .github/workflows/update-projects.yml does this):

    python3 -I data-src/projects_sheet.py <link to the Google Sheet>
    python3 build_new.py

The link can be the sheet's own link (shared as "Anyone with the link – Viewer") or a "Publish to web" CSV link.
Photo links in the sheet (Google Drive, Dropbox or any web image) are downloaded into new/img/projects/.
"""
import csv, difflib, hashlib, io, json, os, re, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
NEW = os.path.join(os.path.dirname(HERE), "new")
CSV_PATH = os.path.join(HERE, "projects.csv")
PHOTO_DIR = "img/projects"                    # inside new/

# columns of the sheet, in order: (field, heading). Headings are matched ignoring case, spaces and punctuation.
COLUMNS = [
    ("show", "Show on map"), ("title", "Title"), ("short", "Pin label"), ("type", "Type"), ("program", "Programs"),
    ("place", "Village or place"), ("taluka", "Taluka"), ("text", "Description"), ("img", "Photo"), ("img_alt", "Photo description"),
    ("when", "Date"), ("month", "Month"), ("link", "Link"), ("link_label", "Link text"),
    ("lat", "Latitude"), ("lon", "Longitude"), ("approx", "Approximate location"), ("boundary", "Outline"), ("tanks", "Tanks"), ("id", "ID"),
]
REQUIRED = ("title", "type", "program", "place")
TYPES = {"project": "project", "event": "event", "centre": "centre", "center": "centre"}
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
NO = {"no", "n", "false", "0", "hide", "hidden", "draft"}
KUTCH = (22.6, 24.8, 68.0, 71.3)              # lat, lat, lon, lon

key = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower())
HEAD = {key(h): f for f, h in COLUMNS} | {key(f): f for f, h in COLUMNS}
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60].strip("-")
words = lambda t: set(re.sub(r"\(.*?\)|[^a-z ]", " ", t.lower()).split())
outline = lambda b: "" if b.strip().lower() in ("", "auto") else b.strip().lower() if b.strip().lower() in ("taluka", "none") else b.strip()


def skel(w):
    """Rough sound of a word, so spellings like Nakhatrana / Nakhtrana or Mandvi / Mandavi still match."""
    w = re.sub(r"(.)\1+", r"\1", w.lower()).replace("w", "v").replace("z", "j")
    return re.sub(r"[aeiouy]", "", re.sub(r"([kgcjtdpbs])h", r"\1", w))


def read_rows(text):
    """CSV text -> ([(row number, {field: value})], fields present, unknown headings)."""
    rows = list(csv.reader(io.StringIO(text)))
    top = next((k for k, r in enumerate(rows) if any(c.strip() for c in r)), None)
    if top is None:
        return [], [], []
    head = [HEAD.get(key(h)) for h in rows[top]]
    seen = set()
    head = [f if f and not (f in seen or seen.add(f)) else None for f in head]      # first column of each kind wins
    unknown = [h.strip() for h, f in zip(rows[top], head) if h.strip() and not f]
    out = []
    for n, r in enumerate(rows[top + 1:], start=top + 2):
        if any(c.strip() for c in r):
            out.append((n, {f: (r[k].strip() if k < len(r) else "") for k, f in enumerate(head) if f}))
    return out, [f for f in head if f], unknown


def photo_file(url):
    """Where a downloaded photo is kept (inside new/): the name comes from the link, so it is only fetched once."""
    return "%s/%s.jpg" % (PHOTO_DIR, hashlib.sha1(url.strip().encode()).hexdigest()[:12])


# ---------------- real villages (Census 2001 outlines in new/data/boundaries.json) ----------------
class Geo:
    def __init__(self):
        self.B = json.load(open(os.path.join(NEW, "data", "boundaries.json")))
        self.M = json.load(open(os.path.join(NEW, "data", "kutch.json")))
        self.q, self.V, self.T = self.B["q"], self.B["villages"], self.B["talukas"]
        self.tal = {t["n"].lower(): i for i, t in enumerate(self.T)}

    def xz(self, lat, lon):
        M = self.M
        return (lon - M["lonc"]) * M["kmx"] * self.q, (M["latc"] - lat) * M["kmy"] * self.q

    def latlon(self, x, z):
        M = self.M
        return round(M["latc"] - z / self.q / M["kmy"], 4), round(x / self.q / M["kmx"] + M["lonc"], 4)

    @staticmethod
    def inside(x, z, r):
        c, n = False, len(r) // 2
        for i in range(n):
            x1, z1, x2, z2 = r[2 * i], r[2 * i + 1], r[2 * ((i + 1) % n)], r[2 * ((i + 1) % n) + 1]
            if (z1 > z) != (z2 > z) and x < x1 + (z - z1) * (x2 - x1) / (z2 - z1):
                c = not c
        return c

    def village_at(self, lat, lon):
        x, z = self.xz(lat, lon)
        return next((i for i, v in enumerate(self.V) if any(self.inside(x, z, r) for r in v["r"])), None)

    def find(self, name, taluka=None):
        """Census villages called `name` (word order and small spelling differences don't matter)."""
        pw = words(name)
        if not pw:
            return []
        cands = [i for i, v in enumerate(self.V) if taluka is None or v["t"] == taluka]
        for test in (lambda vw: vw == pw, lambda vw: vw <= pw, lambda vw: {skel(w) for w in vw} == {skel(w) for w in pw}):
            hits = [i for i in cands if words(self.V[i]["n"]) and test(words(self.V[i]["n"]))]
            if hits:
                return hits
        return []

    def suggest(self, name, taluka=None):
        names = {self.V[i]["n"].lower(): "%s (%s)" % (self.V[i]["n"], self.T[self.V[i]["t"]]["n"]) for i in range(len(self.V)) if taluka is None or self.V[i]["t"] == taluka}
        return [names[m] for m in difflib.get_close_matches(name.lower(), list(names), n=3, cutoff=.6)]

    def middle(self, vi):
        """A point well inside village vi (lat, lon): the middle of its widest east–west crossing."""
        r = max(self.V[vi]["r"], key=len)
        xs, zs = r[0::2], r[1::2]
        best = None
        for f in (.5, .4, .6, .3, .7):
            cz = min(zs) + (max(zs) - min(zs)) * f
            cuts = sorted(xs[i] + (cz - zs[i]) * (xs[(i + 1) % len(xs)] - xs[i]) / (zs[(i + 1) % len(xs)] - zs[i])
                          for i in range(len(xs)) if (zs[i] > cz) != (zs[(i + 1) % len(xs)] > cz))
            for a, b in zip(cuts[0::2], cuts[1::2]):
                if best is None or b - a > best[0]:
                    best = (b - a, (a + b) / 2, cz)
        return self.latlon(best[1], best[2])


# ---------------- sheet rows -> map items ----------------
def load(programs, path=CSV_PATH):
    """Read the projects sheet. -> (items, problems); a problem is (row, title, message, skipped)."""
    text = open(path, encoding="utf-8-sig").read()
    rows, fields, unknown = read_rows(text)
    missing = [h for f, h in COLUMNS if f in REQUIRED and f not in fields]
    if missing:
        raise SystemExit("%s: the sheet has no %s column" % (os.path.relpath(path), ", ".join(missing)))
    geo, problems, items, ids = Geo(), [], [], {}
    pnames = {}
    for p in programs:
        for n in (p["id"], p["short"], p["kick"], p["kick"].split("·")[0]):
            pnames[key(n)] = p["id"]
    plist = ", ".join(p["short"] for p in programs)
    for h in unknown:
        problems.append((1, "", 'column "%s" is not used by the map' % h, False))

    for n, r in rows:
        title = r.get("title", "")
        if r.get("show", "").lower() in NO:
            continue
        err = lambda m: problems.append((n, title, m, True))
        note = lambda m: problems.append((n, title, m, False))
        if not title:
            err("the Title is empty"); continue
        typ = TYPES.get(r.get("type", "").lower())
        if not typ:
            err('Type must be Project, Event or Centre (it is "%s")' % r.get("type", "")); continue
        progs, bad = [], []
        for p in re.split(r"[,;/+\n]", r.get("program", "")):
            if p.strip():
                (progs if key(p) in pnames else bad).append(pnames.get(key(p), p.strip()))
        if bad or not progs:
            err('unknown program "%s" – use one or more of: %s' % (", ".join(bad), plist) if bad else "Programs is empty – use one or more of: " + plist); continue
        progs = list(dict.fromkeys(progs))
        place, taluka = r.get("place", ""), r.get("taluka", "").strip()
        if not place:
            err("Village or place is empty"); continue
        ti = None
        if taluka:
            if taluka.lower().replace(" taluka", "") not in geo.tal:
                err('unknown taluka "%s" – use one of: %s' % (taluka, ", ".join(t["n"] for t in geo.T))); continue
            ti = geo.tal[taluka.lower().replace(" taluka", "")]
            taluka = geo.T[ti]["n"]

        # position: Latitude/Longitude if given, else the middle of the named village
        lat, lon = r.get("lat", ""), r.get("lon", "")
        if lat and not lon and "," in lat:                          # "23.34, 70.26" pasted from Google Maps
            lat, lon = (s.strip() for s in lat.split(",", 1))
        if lat or lon:
            try:
                lat, lon = float(lat), float(lon)
            except ValueError:
                err("Latitude and Longitude must both be numbers, like 23.343 and 70.263"); continue
            if not (KUTCH[0] < lat < KUTCH[1] and KUTCH[2] < lon < KUTCH[3]):
                err("Latitude %s, Longitude %s is outside Kutch" % (lat, lon)); continue
        else:
            b = outline(r.get("boundary", ""))
            hits = geo.find(b if b not in ("", "taluka", "none") else place, ti)
            if len(hits) != 1:
                sug = geo.suggest(place, ti)
                if not hits:
                    err('no village called "%s"%s on the Census map – check the spelling%s, or fill in Latitude and Longitude'
                        % (place, " in %s taluka" % taluka if taluka else "", " (closest: %s)" % ", ".join(sug) if sug else ""))
                else:
                    err('%d villages are called "%s" – fill in the Taluka (%s)' % (len(hits), place, ", ".join(geo.T[geo.V[i]["t"]]["n"] for i in hits)))
                continue
            lat, lon = geo.middle(hits[0])
            if not taluka:
                taluka = geo.T[geo.V[hits[0]]["t"]]["n"]

        iid = r.get("id", "")
        if not iid:   # made from the title; it would change with the title, so ask for it to be kept in the ID column
            iid = slug(title) or "item-" + hashlib.sha1(title.encode()).hexdigest()[:8]
            note('no ID – using "%s". Copy it into the ID column so shared links keep working if the title changes' % iid)
        if not re.fullmatch(r"[a-z0-9-]+", iid):
            err('ID "%s" may only use lower-case letters, digits and -' % iid); continue
        if iid in ids or iid in {p["id"] for p in programs}:
            err('ID "%s" is already used by %s – give this row its own ID' % (iid, "row %d" % ids[iid] if iid in ids else "a program")); continue

        tk = r.get("tanks", "").strip()
        if tk and not tk.isdigit():
            note('Tanks "%s" is not a whole number – left out' % tk); tk = ""
        m = r.get("month", "").strip().lower()
        month = int(m) if m.isdigit() and 1 <= int(m) <= 12 else next((k + 1 for k, M in enumerate(MONTHS) if m and (m == M or m == M[:3])), 0)
        if m and not month:
            note('Month "%s" not understood – use 1–12 or a month name' % r.get("month"))

        img = r.get("img", "")
        if img.startswith(("http://", "https://")):
            local = photo_file(img)
            if os.path.exists(os.path.join(NEW, local)):
                img = local
            else:
                note("the photo link could not be downloaded – shown without a photo"); img = ""
        elif img:
            img = re.sub(r"^/+|^new/", "", img)
            if not (re.fullmatch(r"[\w./-]+\.(jpe?g|png|webp)", img, re.I) and ".." not in img and os.path.exists(os.path.join(NEW, img))):
                note('photo "%s" not found – shown without a photo' % img); img = ""

        link = r.get("link", "")
        if link and not (re.match(r"https?://[^\s\"'<>]+$", link) or re.fullmatch(r"[\w.~/#?=&%-]+", link) and ":" not in link):
            note('Link "%s" is not a web address – left out' % link); link = ""

        ids[iid] = n
        items.append(dict(id=iid, program=progs, type=typ, short=r.get("short", "") or (title if len(title) <= 24 else place),
                          title=title, place=place, taluka=taluka, lat=lat, lon=lon, approx=r.get("approx", "").lower() in ("yes", "y", "true", "1", "x"),
                          when=r.get("when", ""), month=month, text=r.get("text", ""), img=img, img_alt=(r.get("img_alt", "") or title) if img else "",
                          link=link, link_label=(r.get("link_label", "") or "Read more") if link else "", boundary=outline(r.get("boundary", "")), tanks=int(tk or 0), row=n))

    # each item's real outline: {"v": village index}, {"t": taluka index} or None
    for it in items:
        it["area"] = _area(it, geo, problems)
    return items, problems


def _area(it, geo, problems):
    b = it["boundary"]
    note = lambda m: problems.append((it["row"], it["title"], m, False))
    if b == "none":
        return None
    if b == "taluka":
        if it["taluka"].lower() not in geo.tal:
            note('Outline is "taluka" but the Taluka is empty'); return None
        return {"t": geo.tal[it["taluka"].lower()]}
    if b:
        hits = geo.find(b, geo.tal.get(it["taluka"].lower()))
        if len(hits) != 1:
            note('Outline: no single Census village called "%s"' % b); return None
        vi = hits[0]
        if geo.village_at(it["lat"], it["lon"]) != vi:                # keep the pin inside its own village
            it["lat"], it["lon"] = geo.middle(vi)
        return {"v": vi}
    vi = geo.village_at(it["lat"], it["lon"])
    if vi is None or not words(geo.V[vi]["n"]) <= words(it["place"]) and {skel(w) for w in words(geo.V[vi]["n"])} != {skel(w) for w in words(it["place"])}:
        if not it["approx"]:
            note("the pin is in %s, not %s – no village outline shown (fill in Outline to choose one)" % (geo.V[vi]["n"] if vi is not None else "no village", it["place"]))
        return None
    return {"v": vi}


# ---------------- update data-src/projects.csv from the Google Sheet ----------------
UA = {"User-Agent": "Mozilla/5.0 (site-update script)"}


def sheet_csv_url(u):
    """Accept the sheet's normal link, a "Publish to web" link, or a CSV link; return a CSV download link."""
    p = urllib.parse.urlparse(u.strip())
    if p.netloc != "docs.google.com" or "/spreadsheets/" not in p.path:
        return u.strip()
    qs = urllib.parse.parse_qs(p.query)
    gid = (qs.get("gid") or [None])[0] or (re.search(r"gid=(\d+)", p.fragment) or [None, None])[1]
    m = re.search(r"/spreadsheets/(?:u/\d+/)?d/e/([\w-]+)", p.path)
    if m:                                                            # published to the web
        return "https://docs.google.com/spreadsheets/d/e/%s/pub?output=csv%s" % (m.group(1), "&single=true&gid=" + gid if gid else "")
    m = re.search(r"/spreadsheets/(?:u/\d+/)?d/([\w-]+)", p.path)
    return "https://docs.google.com/spreadsheets/d/%s/export?format=csv%s" % (m.group(1), "&gid=" + gid if gid else "") if m else u.strip()


def photo_url(u):
    """Direct-download form of a Google Drive or Dropbox share link."""
    m = re.search(r"drive\.google\.com/(?:file/d/|open\?id=|uc\?(?:.*&)?id=)([\w-]{20,})", u)
    if m:
        return "https://drive.google.com/uc?export=download&id=" + m.group(1)
    if "dropbox.com" in u:
        return re.sub(r"([?&])dl=0", r"\1dl=1", u) if "dl=0" in u else u + ("&" if "?" in u else "?") + "dl=1"
    return u


def fetch(url, limit):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        data = r.read(limit + 1)
    if len(data) > limit:
        raise ValueError("larger than %d MB" % (limit >> 20))
    return data


def save_photo(data, dest):
    from PIL import Image, ImageOps
    Image.MAX_IMAGE_PIXELS = 60_000_000
    im = Image.open(io.BytesIO(data))
    im.load()
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA", "PA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 253, 248))
        bg.paste(im, mask=im.getchannel("A"))
        im = bg
    else:
        im = im.convert("RGB")
    im.thumbnail((1280, 1280))
    tmp = dest + ".part"
    im.save(tmp, "JPEG", quality=80, optimize=True, progressive=True)
    os.replace(tmp, dest)


def sync(link):
    url = sheet_csv_url(link)
    try:
        raw = fetch(url, 5 << 20)
    except Exception as e:
        raise SystemExit("Could not download the sheet (%s). Check the link and that the sheet is shared as "
                         "'Anyone with the link – Viewer' or published to the web." % e)
    text = raw.decode("utf-8-sig", "replace").replace("\r\n", "\n").replace("\r", "\n")
    if text.lstrip().startswith("<"):
        raise SystemExit("The link opened a web page, not the sheet's data. Share the sheet as 'Anyone with the link – Viewer' "
                         "(or use File → Share → Publish to web → CSV) and try again.")
    rows, fields, _ = read_rows(text)
    missing = [h for f, h in COLUMNS if f in REQUIRED and f not in fields]
    if missing:
        raise SystemExit("The sheet has no %s column – nothing was changed. The first row must hold the column names." % ", ".join(missing))
    if not any(r.get("title") for _, r in rows):
        raise SystemExit("The sheet has no rows with a Title – nothing was changed.")

    # photos: download new links once, drop files no row uses any more
    os.makedirs(os.path.join(NEW, PHOTO_DIR), exist_ok=True)
    keep, failed = set(), 0
    for n, r in rows:
        u = r.get("img", "")
        if not u.startswith(("http://", "https://")):
            continue
        local = photo_file(u)
        keep.add(os.path.basename(local))
        dest = os.path.join(NEW, local)
        if os.path.exists(dest):
            continue
        try:
            save_photo(fetch(photo_url(u), 25 << 20), dest)
            print("  photo for row %d saved as new/%s" % (n, local))
        except ImportError:
            raise SystemExit("Downloading photos needs Pillow: pip install pillow")
        except Exception as e:
            failed += 1
            why = "it did not open as a photo" if "identify image" in str(e) else str(e)
            print("  ! row %d \"%s\": could not use the photo link (%s) – is it shared as 'Anyone with the link'?" % (n, r.get("title", ""), why))
    for f in os.listdir(os.path.join(NEW, PHOTO_DIR)):
        if f.endswith(".jpg") and f not in keep:
            os.remove(os.path.join(NEW, PHOTO_DIR, f))
            print("  removed unused photo new/%s/%s" % (PHOTO_DIR, f))

    text = text.rstrip("\n") + "\n"
    old = open(CSV_PATH, encoding="utf-8").read() if os.path.exists(CSV_PATH) else ""
    if text != old:
        open(CSV_PATH, "w", encoding="utf-8").write(text)
    print("sheet: %d rows%s; %s" % (len(rows), ", %d photo links failed" % failed if failed else "", "projects.csv updated" if text != old else "no changes"))
    return failed


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sync(sys.argv[1])      # a failed photo is reported with "!" and the run carries on; the workflow flags it at the end
