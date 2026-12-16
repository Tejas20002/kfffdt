"""Projects, events and centres for the 3D map (new/explore.html), kept in a spreadsheet.

The Trust's team keeps the list in a Google Sheet. data-src/projects.csv is a copy of it, and build_new.py
reads that copy with load(). A row with a problem is left off the map and reported; the rest still publish.

Update the copy from the sheet (the GitHub Action in .github/workflows/update-projects.yml does this):

    python3 -I data-src/projects_sheet.py <link to the Google Sheet>
    python3 build_new.py

The link can be the sheet's own link (shared as "Anyone with the link – Viewer") or a "Publish to web" CSV link.
Photo links in the sheet (Google Drive, Dropbox or any web image) are downloaded into new/img/projects/.
"""
import csv, difflib, hashlib, io, json, math, os, re, sys, urllib.parse, urllib.request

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


GU = dict(zip("કખગઘઙચછજઝઞટઠડઢણતથદધનપફબભમયરલળવશષસહ", "k kh g gh n ch chh j jh n t th d dh n t th d dh n p ph b bh m y r l l v sh sh s h".split()))


def gu_latin(s):
    """Rough Latin spelling of Gujarati text – enough for sound() to compare it with an English spelling."""
    out = ""
    for c in s:
        o = ord(c)
        if c in GU:
            out += GU[c] + "a"                              # a consonant with its built-in "a"
        elif o == 0x0ACD:
            out = out[:-1] if out.endswith("a") else out    # virama: joined to the next consonant
        elif 0x0A85 <= o <= 0x0A94:
            out += "a"                                      # a vowel letter (sound() drops vowels anyway)
        elif o in (0x0A81, 0x0A82):
            out += "N"                                      # nasal mark: an n, except at the end of a word
        elif not 0x0A81 <= o <= 0x0AEF:
            out += c                                        # vowel signs and visarga are dropped
    return out.rstrip("N").replace("N", "n")


def sound(w):
    """Like skel(), but lenient on what English and Gujarati spellings of Kutch names do differently:
    m / n (Kumbhardi / કુંભારડી, Rampar / રામપર), f / ph, l / d / ળ (Faradi / ફરાળી), and doubled letters."""
    w = re.sub(r"([kgcjtdpbs])h", r"\1", w.lower().replace("w", "v").replace("z", "j").replace("f", "ph").replace("m", "n"))
    w = re.sub(r"([kgcjtdpbs])h", r"\1", re.sub(r"[aeiouy]", "", w)).replace("l", "d")
    return re.sub(r"(.)\1+", r"\1", w)


# words that only say "tank" or "village", so they can't tell one pond from another
GENERIC = {skel(w) for w in "jal mandir talav talao talab talavdi talavadi tank tanks lake pond sarovar dam bandh gam gaam gram village nu no ni na old new juno navu".split()}


def name_skels(*names, least=2, skip=GENERIC):
    """The telling words of one or more names (English or Gujarati), as sound() hears them. Words with fewer than
    `least` consonants, or in `skip` (compared strictly, by skel(), so Maldhari isn't taken for mandir), are dropped.
    Village names use least=1 and skip=() (Umaiya, Jalu, Bandiya)."""
    out = set()
    for s in names:
        for w in re.findall(r"[a-z]+|[\u0a80-\u0aff]+", re.sub(r"\(.*?\)", " ", (s or "").lower())):
            k = sound(gu_latin(w))
            if len(k) >= least and skel(gu_latin(w)) not in skip:
                out.add(k)
    return out


def tank_names(it_text, short):
    """Tank names in a Jal Mandir row: "Tank revived with the villagers: Kandhvaro Jal Mandir (2022) and Gam Talav (2025–26)."."""
    m = re.search(r":\s*([^.]*)", it_text or "")
    names = re.split(r",| and ", re.sub(r"\(.*?\)", "", m.group(1))) if m else []
    if short and re.search(r"jal mandir|talav|talab|talao|sarovar|bandh|\bdam\b", short, re.I):   # a pin label that is a tank's name
        names.append(short)
    return [n.strip() for n in names if n.strip()]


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
        # ponds and village centres from OpenStreetMap (data-src/kutch-osm.json, made by make_kutch_water.py)
        osm = os.path.join(HERE, "kutch-osm.json")
        o = json.load(open(osm)) if os.path.exists(osm) else {}
        self.W = [(*self.xz(la, lo), a, n, g) for la, lo, a, n, g in o.get("water", [])]
        self.P = [(*self.xz(la, lo), kind, n, g) for la, lo, kind, n, g in o.get("places", [])]
        self.W += [(*self.xz(la, lo), a, "", "") for la, lo, a, wet in o.get("ponds", [])]      # seen from space, no names
        self._seen = {}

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

    def near(self, vi, x, z, m):
        """Is the point (x, z) inside village vi, or within m units of its outline? (Census outlines are a little off.)"""
        if any(self.inside(x, z, r) for r in self.V[vi]["r"]):
            return True
        for r in self.V[vi]["r"]:
            for i in range(0, len(r), 2):
                x1, z1, x2, z2 = r[i], r[i + 1], r[(i + 2) % len(r)], r[(i + 3) % len(r)]
                dx, dz = x2 - x1, z2 - z1
                t = max(0, min(1, ((x - x1) * dx + (z - z1) * dz) / (dx * dx + dz * dz or 1)))
                if (x - x1 - t * dx) ** 2 + (z - z1 - t * dz) ** 2 < m * m:
                    return True
        return False

    def _around(self, vi, place):
        """(the village's houses or None, middle of its outline, its name sounds, ponds in or within 300 m of it)."""
        if (vi, place) not in self._seen:
            q, r = self.q, [c for ring in self.V[vi]["r"] for c in ring]
            x0, x1, z0, z1 = min(r[0::2]) - 2 * q, max(r[0::2]) + 2 * q, min(r[1::2]) - 2 * q, max(r[1::2]) + 2 * q
            mid = self.xz(*self.middle(vi))
            spell = [s for s in (name_skels(self.V[vi]["n"], least=1, skip=()), name_skels(place, least=1, skip=())) if s]   # Census and sheet spellings
            # the village's houses: an OpenStreetMap place with the village's name, in or up to 1.5 km around its outline
            homes = [p for p in self.P if x0 < p[0] < x1 and z0 < p[1] < z1 and any(s <= name_skels(p[3], p[4], least=1, skip=()) for s in spell)
                     and self.near(vi, p[0], p[1], 1.5 * q)]
            home = min(homes, key=lambda p: (p[2] == "hamlet", (p[0] - mid[0]) ** 2 + (p[1] - mid[1]) ** 2), default=None)
            # its ponds: in or within 300 m of its Census outline, or – as those outlines are a little off – within
            # 2.5 km of its houses and nearer to them than to any other village or town
            towns = [p for p in self.P if p[2] != "hamlet" and x0 - 4 * q < p[0] < x1 + 4 * q and z0 - 4 * q < p[1] < z1 + 4 * q]
            ours = lambda w: home and (w[0] - home[0]) ** 2 + (w[1] - home[1]) ** 2 < (2.5 * q) ** 2 and \
                min(towns + [home], key=lambda p: (p[0] - w[0]) ** 2 + (p[1] - w[1]) ** 2) is home
            ponds = [j for j, w in enumerate(self.W) if x0 - q < w[0] < x1 + q and z0 - q < w[1] < z1 + q and (self.near(vi, w[0], w[1], .3 * q) or ours(w))]
            self._seen[(vi, place)] = home, mid, set().union(*spell), ponds
        return self._seen[(vi, place)]

    def spot(self, vi, place):
        """Where a pin goes in village vi when the sheet gives no Latitude/Longitude -> (lat, lon, how, detail):
        the village's own OpenStreetMap point (its houses), else the middle of its Census outline."""
        home, mid, own, ponds = self._around(vi, place)
        if home:
            return (*self.latlon(home[0], home[1]), "village centre", home[3])
        return (*self.latlon(*mid), "middle of the Census outline", "")

    def tank_spot(self, vi, place, names, used, named_only):
        """The pond for one Jal Mandir tank in village vi -> (lat, lon, how, detail, pond) or None.
        named_only: an OpenStreetMap pond whose name matches one of `names`; else the free pond nearest the village's
        houses (within 2.5 km). `used` holds the ponds (indexes in self.W) that other tanks already took."""
        home, mid, own, ponds = self._around(vi, place)
        free = [j for j in ponds if j not in used]
        if named_only:
            want = [s for s in (name_skels(n) - own for n in names) if s]
            named = [(max(len(s & name_skels(self.W[j][3], self.W[j][4])) for s in want), j) for j in free] if want else []
            named = [(k, j) for k, j in named if k]
            if not named:
                return None
            j = max(named, key=lambda kj: (kj[0], self.W[kj[1]][2]))[1]
            return (*self.latlon(*self.W[j][:2]), "pond with the tank's name", self.W[j][3] or self.W[j][4], j)
        if not home:
            return None
        d2 = lambda j: (self.W[j][0] - home[0]) ** 2 + (self.W[j][1] - home[1]) ** 2
        free = [j for j in free if d2(j) < (2.5 * self.q) ** 2]
        if not free:
            return None
        j = min(free, key=d2)
        w = self.W[j]
        return (*self.latlon(w[0], w[1]), "pond nearest the village", w[3] or w[4] or "%.1f ha pond" % (w[2] / 1e4), j)

    def pond_at(self, lat, lon, km):
        """The pond within km of a point, if any (index in self.W)."""
        x, z = self.xz(lat, lon)
        d, j = min((((w[0] - x) ** 2 + (w[1] - z) ** 2), j) for j, w in enumerate(self.W)) if self.W else (1e18, None)
        return j if d < (km * self.q) ** 2 else None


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

        # position: Latitude/Longitude if given, else a real spot found in the named village (Geo.spot)
        how, found, vi = "Latitude/Longitude in the sheet", "", None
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
            vi = hits[0]
            lat, lon, how, found = geo.spot(vi, place)   # a Jal Mandir tank moves to its own pond below (place_tanks)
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
                          link=link, link_label=(r.get("link_label", "") or "Read more") if link else "", boundary=outline(r.get("boundary", "")), tanks=int(tk or 0), row=n, how=how, found=found, vi=vi,
                          tank=tank_names(r.get("text", ""), r.get("short", "")) if "jal" in progs or tk not in ("", "0") else False))   # a tank: its names

    place_tanks(items, geo)
    # each item's real outline: {"v": village index}, {"t": taluka index} or None
    for it in items:
        it["area"] = _area(it, geo, problems)
    return items, problems


def place_tanks(items, geo):
    """Give each Jal Mandir tank that has no Latitude/Longitude its own pond: first the tanks whose name matches a
    mapped pond, then the free pond nearest the village's houses. Ponds at tanks the sheet already placed are taken.
    Tanks left over in one village (more tanks than ponds found) are spread in a small ring around the village spot."""
    used = set()
    for it in items:
        if it["vi"] is None and it["tank"] is not False:
            j = geo.pond_at(it["lat"], it["lon"], .15)
            if j is not None:
                used.add(j)
    todo = [it for it in items if it["vi"] is not None and it["tank"] is not False]
    for named_only in (True, False):
        for it in todo:
            got = None if it.get("placed") else geo.tank_spot(it["vi"], it["place"], it["tank"], used, named_only)
            if got:
                it["lat"], it["lon"], it["how"], it["found"], j = got
                it["placed"] = True
                used.add(j)
    left = {}
    for it in todo:
        if not it.get("placed"):
            left.setdefault((it["lat"], it["lon"]), []).append(it)
    for (la, lo), group in left.items():
        if len(group) > 1:
            for k, it in enumerate(group):
                a = 2 * math.pi * k / len(group)
                it["lat"], it["lon"] = round(la + .0012 * math.cos(a), 4), round(lo + .0013 * math.sin(a), 4)
                it["found"] = "one of %d tanks spread around this spot – no free pond found" % len(group)


CHECK_PATH = os.path.join(HERE, "pin-positions.csv")
CHECK_ORDER = ["middle of the Census outline", "village centre", "pond nearest the village", "pond with the tank's name", "Latitude/Longitude in the sheet"]


def write_check_list(items, path=CHECK_PATH):
    """data-src/pin-positions.csv: where each pin went and how, least certain first, with a Google Maps link,
    so the Trust can check them. A wrong one is fixed by pasting the right Latitude, Longitude into the sheet."""
    rows = sorted(items, key=lambda it: (CHECK_ORDER.index(it["how"]), it["taluka"], it["place"], it["id"]))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["ID", "Title", "Village or place", "Taluka", "How the pin was placed", "What was found", "Latitude", "Longitude", "Open in Google Maps"])
        for it in rows:
            w.writerow([it["id"], it["title"], it["place"], it["taluka"], it["how"], it["found"], it["lat"], it["lon"],
                        "https://www.google.com/maps/search/?api=1&query=%s%%2C%s" % (it["lat"], it["lon"])])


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
        return {"v": vi}      # a real position just outside the (slightly off) Census outline stays where it is
    if it["vi"] is not None:  # placed by Geo.spot inside or just around this village
        return {"v": it["vi"]}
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
