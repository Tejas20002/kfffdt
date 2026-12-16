"""Download the ponds, tanks and village centres of Kutch from OpenStreetMap, for placing map pins at real spots.

Usage:  python3 -I data-src/make_kutch_water.py <cache-dir> data-src

Source (downloaded once into <cache-dir>): OpenStreetMap (ODbL) via the Overpass API, inside relation 8269590 "Kutch":
  - water bodies: natural=water, water=pond/reservoir/lake/basin, landuse=reservoir/basin (not rivers, canals or salt pans)
  - places: nodes with place=city/town/village/hamlet

  - and, because few village tanks are mapped there, every pond seen from space: JRC Global Surface Water 1984–2021
    occurrence (EC JRC/Google, 30 m; Pekel et al. 2016, Nature), tiles 60E_30N and 70E_30N. A pond is a patch of
    pixels that held water in at least 5% of the months observed (10% at its wettest), 0.3 ha to 3 km² –
    Kutch's tanks fill in the monsoon and dry later.

Writes kutch-osm.json, read by projects_sheet.py when a sheet row has no Latitude/Longitude:
  {"credits": ..., "water": [[lat, lon, area m², name, name:gu], ...], "places": [[lat, lon, place, name, name:gu], ...],
   "ponds": [[lat, lon, area m², % of months with water], ...]}
"""
import json, math, os, re, struct, sys, time, urllib.parse, urllib.request

CACHE, OUT = sys.argv[1], sys.argv[2]
os.makedirs(CACHE, exist_ok=True)
UA = {"User-Agent": "site-build-script/1.0"}
SERVERS = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
AREA = "area(id:%d)->.k;" % (3600000000 + 8269590)
SKIP_WATER = {"river", "canal", "stream", "ditch", "drain", "wastewater", "salt_pool", "salt_pond", "saltern", "rapids", "moat", "pool"}


def overpass(query, name):
    """Run an Overpass query (cached in CACHE/name); tries each server, waiting longer after each busy reply."""
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        body = urllib.parse.urlencode({"data": "[out:json][timeout:240];" + AREA + query}).encode()
        for attempt in range(9):
            url = SERVERS[attempt % len(SERVERS)]
            try:
                with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=UA), timeout=300) as r:
                    data = r.read()
                json.loads(data)
                open(path, "wb").write(data)
                break
            except Exception as e:  # busy, timeout or half a reply: try the next server
                print("  %s: %s – retrying" % (url.split("/")[2], str(e)[:80]))
                time.sleep(min(60, 5 * 2 ** (attempt // len(SERVERS))))
        else:
            sys.exit("Overpass did not answer – try again later")
    return json.load(open(path))["elements"]


def ring_area_centre(pts):
    """Area (m²) and centre (lat, lon) of a closed ring of {"lat", "lon"} points."""
    la0 = sum(p["lat"] for p in pts) / len(pts)
    kx, ky = 111320 * math.cos(math.radians(la0)), 110540
    xy = [((p["lon"]) * kx, p["lat"] * ky) for p in pts]
    a = cx = cy = 0
    for (x1, y1), (x2, y2) in zip(xy, xy[1:] + xy[:1]):
        f = x1 * y2 - x2 * y1
        a, cx, cy = a + f, cx + (x1 + x2) * f, cy + (y1 + y2) * f
    if abs(a) < 1e-9:
        return 0, (la0, sum(p["lon"] for p in pts) / len(pts))
    return abs(a) / 2, (cy / (3 * a) / ky, cx / (3 * a) / kx)


water = overpass('(way["natural"="water"](area.k);relation["natural"="water"](area.k);way["water"~"^(pond|reservoir|lake|basin)$"](area.k);'
                 'way["landuse"~"^(reservoir|basin)$"](area.k););out geom;', "osm-kutch-water.json")
places = overpass('node["place"~"^(city|town|village|hamlet)$"](area.k);out body;', "osm-kutch-places.json")

W, seen = [], set()
for e in water:
    t = e.get("tags", {})
    if e["id"] in seen or t.get("water") in SKIP_WATER or t.get("landuse") == "salt_pond" or t.get("salt") == "yes":
        continue
    seen.add(e["id"])
    if e["type"] == "way":
        rings = [e.get("geometry", [])]
    else:   # multipolygon: its outer ways (good enough for a centre and a size)
        rings = [m.get("geometry", []) for m in e.get("members", []) if m.get("role") == "outer"]
    best = max((ring_area_centre(r) for r in rings if len(r) >= 4), default=None, key=lambda ac: ac[0])
    if not best or best[0] < 400:          # too small to be a village tank
        continue
    a, (la, lo) = best
    W.append([round(la, 5), round(lo, 5), round(a), t.get("name", ""), t.get("name:gu", "")])

P = [[round(e["lat"], 5), round(e["lon"], 5), e["tags"]["place"], e["tags"].get("name", ""), e["tags"].get("name:gu", "")] for e in places if e.get("tags", {}).get("name")]


# ---------------- ponds seen from space (JRC Global Surface Water occurrence) ----------------
def lzw(data):
    """Decode one TIFF LZW strip/tile (MSB first, codes widen one code early)."""
    out, table, bits, buf, nb, prev = bytearray(), [bytes([i]) for i in range(256)] + [b"", b""], 9, 0, 0, None
    for byte in data:
        buf = (buf << 8) | byte; nb += 8
        while nb >= bits:
            nb -= bits; code = buf >> nb; buf &= (1 << nb) - 1
            if code == 256:
                table, bits, prev = table[:258], 9, None; continue
            if code == 257:
                return bytes(out)
            if prev is None:
                e = table[code]
            elif code < len(table):
                e = table[code]; table.append(prev + e[:1])
            else:
                e = prev + prev[:1]; table.append(e)
            out += e; prev = e
            if len(table) + 1 >= (1 << bits) and bits < 12:
                bits += 1
    return bytes(out)


class Tif:
    """A tiled, LZW, 8-bit GeoTIFF as JRC publishes them (40000 x 40000 px, 256 px tiles, 0.00025° a pixel)."""
    def __init__(self, path):
        self.b = b = open(path, "rb").read()
        off = struct.unpack("<I", b[4:8])[0]
        T = {}
        for i in range(struct.unpack("<H", b[off:off + 2])[0]):
            tag, typ, cnt, val = struct.unpack("<HHII", b[off + 2 + 12 * i:off + 14 + 12 * i]); T[tag] = (typ, cnt, val)
        def arr(tag):
            typ, cnt, val = T[tag]; f = {3: "H", 4: "I", 12: "d", 16: "Q"}[typ]; sz = struct.calcsize(f)
            return struct.unpack("<%d%s" % (cnt, f), b[val:val + cnt * sz] if cnt * sz > 4 else struct.pack("<I", val)[:cnt * sz])
        assert T[259][2] == 5 and T[258][2] == 8 and T[322][2] == T[323][2] == 256, "unexpected GeoTIFF layout"
        self.W, self.offs, self.cnts = T[256][2], arr(324), arr(325)
        self.px, (self.lon0, self.lat0) = arr(33550)[0], arr(33922)[3:5]
        self.nx = (self.W + 255) // 256

    def tile(self, tx, ty):
        k = ty * self.nx + tx
        return lzw(self.b[self.offs[k]:self.offs[k] + self.cnts[k]])


def satellite_ponds(lat_s, lat_n, lon_w, lon_e, min_occ=5, peak_occ=10, min_px=4, max_px=4500):
    """Ponds in the box: patches of pixels with water in >= min_occ % of months, wet in >= peak_occ % somewhere,
    4 px (~0.3 ha) to ~3 km² (bigger patches are the Rann, the sea or salt pans). -> [[lat, lon, area m², max occurrence %], ...]"""
    files = []
    for name in ("60E_30N", "70E_30N"):
        path = os.path.join(CACHE, "gsw_occurrence_%s.tif" % name)
        if not os.path.exists(path):
            url = "https://storage.googleapis.com/global-surface-water/downloads2021/occurrence/occurrence_%sv1_4_2021.tif" % name
            print("  downloading", url)
            open(path, "wb").write(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600).read())
        files.append(Tif(path))
    px = files[0].px
    gx0, gy0 = round(lon_w / px), round((90 - lat_n) / px)              # global pixel grid, 0.00025°
    rows, parent, stat = {}, [], []                                     # runs per row: [x0, x1, id]; union-find; per run stats
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    hit = re.compile(rb"[%c-d]+" % min_occ)                             # 5..100 % (255 = no data)
    ty0, ty1 = int((files[0].lat0 - lat_n) / px) // 256, int((files[0].lat0 - lat_s) / px) // 256
    for ty in range(ty0, ty1 + 1):
        for f in files:
            c0, c1 = max(0, int((lon_w - f.lon0) / px)), min(f.W, int((lon_e - f.lon0) / px) + 1)
            if c0 >= c1:
                continue
            for tx in range(c0 // 256, (c1 - 1) // 256 + 1):
                t = f.tile(tx, ty)
                if not any(t):
                    continue
                for y in range(256):
                    gy = round((90 - f.lat0) / px) + ty * 256 + y - gy0
                    seg = t[y * 256:(y + 1) * 256]
                    for m in hit.finditer(seg):
                        a, b = m.start() + tx * 256, m.end() - 1 + tx * 256
                        if b < c0 or a >= c1:
                            continue
                        a, b = max(a, c0), min(b, c1 - 1)
                        ga, gb = a + round(f.lon0 / px) - gx0, b + round(f.lon0 / px) - gx0
                        rid = len(parent); parent.append(rid)
                        n = gb - ga + 1
                        stat.append([n, (ga + gb) * n / 2, gy * n, max(seg[m.start():m.end()])])
                        rr = rows.setdefault(gy, [])
                        if rr and rr[-1][1] + 1 == ga:                  # continues across a tile edge
                            parent[find(rid)] = find(rr[-1][2])
                        rr.append([ga, gb, rid])
    for gy, rr in rows.items():                                         # join runs that touch the row above (8 neighbours)
        up, j = rows.get(gy - 1, []), 0
        for a, b, rid in rr:
            while j < len(up) and up[j][1] < a - 1:
                j += 1
            k = j
            while k < len(up) and up[k][0] <= b + 1:
                ra, rb2 = find(rid), find(up[k][2])
                if ra != rb2:
                    parent[ra] = rb2
                k += 1
    comp = {}
    for rid, (n, sx, sy, mo) in enumerate(stat):
        c = comp.setdefault(find(rid), [0, 0, 0, 0])
        c[0] += n; c[1] += sx; c[2] += sy; c[3] = max(c[3], mo)
    out = []
    for n, sx, sy, mo in comp.values():
        if min_px <= n <= max_px and mo >= peak_occ:
            la, lo = 90 - (gy0 + sy / n + .5) * px, (gx0 + sx / n + .5) * px
            out.append([round(la, 5), round(lo, 5), round(n * (px * 111320 * math.cos(math.radians(la))) * (px * 110574)), mo])
    return sorted(out)


S = satellite_ponds(22.6, 24.8, 68.0, 71.3)
W.sort(); P.sort()
out = {"credits": "© OpenStreetMap contributors, ODbL (openstreetmap.org/copyright); ponds: EC JRC/Google Global Surface Water (Pekel et al. 2016)",
       "water": W, "places": P, "ponds": S}
json.dump(out, open(os.path.join(OUT, "kutch-osm.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print("%d mapped water bodies (%d named), %d places, %d ponds seen from space -> %s"
      % (len(W), sum(1 for w in W if w[3] or w[4]), len(P), len(S), os.path.join(OUT, "kutch-osm.json")))
