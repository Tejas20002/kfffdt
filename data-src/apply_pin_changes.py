"""Put the changes made in the 2D map's pin mode into data-src/projects.csv.

In map2d.html#pin the Trust's team drags pins to their exact spot and adds new places, then presses
"Download changes (CSV)". That file has a "Change" column and then the sheet's own columns:

  Moved  only Latitude and Longitude are used (found by ID); "Approximate location" is emptied
  New    the whole row is added at the end, as it is

    python3 data-src/apply_pin_changes.py ~/Downloads/kfffdt-pin-changes-2026-12-17.csv          # make the changes
    python3 data-src/apply_pin_changes.py ~/Downloads/kfffdt-pin-changes-2026-12-17.csv --check  # only show them

Then run build_new.py. projects.csv is a copy of the Trust's Google Sheet: once the sheet is connected
(PROJECTS_SHEET, see README.md), make the same changes in the sheet too, or the next update from it undoes them.
"""
import csv
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "projects.csv")
KUTCH = (21.5, 25.5, 66.5, 73.5)   # lat, lat, lon, lon – a little wider than the district, like the map's own check


def number(v, lo, hi):
    try:
        x = float(v)
    except ValueError:
        return None
    return x if lo < x < hi else None


def main(path, check):
    with open(CSV_PATH, encoding="utf8", newline="") as f:
        text = f.read()
    rows = list(csv.reader(io.StringIO(text)))
    head, col = rows[0], {h: i for i, h in enumerate(rows[0])}
    by_id = {r[col["ID"]]: r for r in rows[1:] if len(r) > col["ID"] and r[col["ID"]]}
    with open(path, encoding="utf-8-sig", newline="") as f:
        changes = list(csv.DictReader(f))
    if not changes or "Change" not in changes[0]:
        sys.exit("%s is not a pin-changes file from the 2D map (no Change column)" % path)

    done, skipped = [], []
    for n, c in enumerate(changes, 2):
        kind, iid = (c.get("Change") or "").strip().lower(), (c.get("ID") or "").strip()
        lat, lon = number(c.get("Latitude", ""), *KUTCH[:2]), number(c.get("Longitude", ""), *KUTCH[2:])
        if lat is None or lon is None:
            skipped.append("line %d (%s): Latitude/Longitude missing or outside Kutch" % (n, c.get("Title") or iid)); continue
        if kind == "moved":
            r = by_id.get(iid)
            if not r:
                skipped.append('line %d: no row with ID "%s" in projects.csv' % (n, iid)); continue
            old = "%s, %s" % (r[col["Latitude"]] or "-", r[col["Longitude"]] or "-")
            r[col["Latitude"]], r[col["Longitude"]] = c["Latitude"].strip(), c["Longitude"].strip()
            r[col["Approximate location"]] = ""
            done.append("moved  %-40s %s  ->  %s, %s" % (iid, old, r[col["Latitude"]], r[col["Longitude"]]))
        elif kind == "new":
            if not iid:
                skipped.append("line %d (%s): no ID" % (n, c.get("Title", ""))); continue
            if iid in by_id:
                skipped.append('line %d: ID "%s" is already in projects.csv – already added?' % (n, iid)); continue
            missing = [h for h in ("Title", "Type", "Programs", "Village or place") if not (c.get(h) or "").strip()]
            if missing:
                skipped.append("line %d (%s): %s empty" % (n, iid, ", ".join(missing))); continue
            r = [(c.get(h) or "").strip() for h in head]
            rows.append(r); by_id[iid] = r
            done.append("new    %-40s %s, %s  (%s)" % (iid, r[col["Latitude"]], r[col["Longitude"]], c.get("Village or place", "")))
        else:
            skipped.append('line %d: Change is "%s" – expected Moved or New' % (n, c.get("Change", "")))

    print("\n".join(done) or "nothing to change")
    if skipped:
        print("\nskipped:\n  " + "\n  ".join(skipped))
    if check or not done:
        print("\n(not saved)" if check and done else "")
        return
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(rows)
    with open(CSV_PATH, "w", encoding="utf8", newline="") as f:
        f.write(out.getvalue())
    print("\nprojects.csv: %d change%s saved – now run build_new.py" % (len(done), "" if len(done) == 1 else "s"))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    main(args[0], "--check" in sys.argv)
