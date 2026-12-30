"""Data for the globe map (japan-travel-guide.html).

data/globe-japan.json: the 47 prefectures as longitude/latitude rings, made from data/japan-map.json.
data/globe-land.json: the world's land, from Natural Earth 1:50m land (public domain). Made once, in GitHub Actions.
"""
import json
import math
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = math.cos(math.radians(36))
S = 60.0
LON0, LAT0 = 128.3, 45.8
NAHA = (127.681, 26.212)
LAND_SRC = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson"


def inv(x, y):
    return (round(x / (K * S) + LON0, 3), round(LAT0 - y / S, 3))


def rings_of(d):
    out = []
    for part in re.findall(r"M([^Z]+)Z", d):
        pts = [tuple(float(v) for v in p.split(",")) for p in part.split("L")]
        out.append(pts)
    return out


def japan():
    m = json.load(open(os.path.join(ROOT, "data", "japan-map.json"), encoding="utf-8"))
    prefs = {}
    for code, x in m["prefs"].items():
        sx = sy = 0.0
        if code == "47":
            px, py = (NAHA[0] - LON0) * K * S, (LAT0 - NAHA[1]) * S
            sx, sy = x["cap"]["x"] - px, x["cap"]["y"] - py
        rings = [[inv(a - sx, b - sy) for a, b in r] for r in rings_of(x["d"])]
        lons = [p[0] for r in rings for p in r]
        lats = [p[1] for r in rings for p in r]
        prefs[code] = {"slug": x["slug"], "r": rings,
                       "b": [min(lons), min(lats), max(lons), max(lats)]}
    out = os.path.join(ROOT, "data", "globe-japan.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(prefs, f, separators=(",", ":"))
    return prefs


def simplify(pts, tol):
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (ax, ay), (bx, by) = pts[a], pts[b]
        dx, dy = bx - ax, by - ay
        n = math.hypot(dx, dy) or 1e-9
        far, idx = -1.0, None
        for i in range(a + 1, b):
            px, py = pts[i]
            dd = abs(dy * px - dx * py + bx * ay - by * ax) / n
            if dd > far:
                far, idx = dd, i
        if idx is not None and far > tol:
            keep[idx] = True
            stack += [(a, idx), (idx, b)]
    return [p for p, k in zip(pts, keep) if k]


def land(prefs):
    out = os.path.join(ROOT, "data", "globe-land.json")
    if os.path.exists(out) and "--force" not in sys.argv:
        print("globe-land.json already there")
        return
    req = urllib.request.Request(LAND_SRC, headers={"User-Agent": "DiscoverNipponSite/1.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        geo = json.loads(r.read().decode("utf-8"))
    boxes = [p["b"] for p in prefs.values()]
    rings = []
    for f in geo["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            r = poly[0]
            lon = sum(c[0] for c in r) / len(r)
            lat = sum(c[1] for c in r) / len(r)
            if any(b[0] - .3 <= lon <= b[2] + .3 and b[1] - .3 <= lat <= b[3] + .3 for b in boxes):
                continue   # Japan is drawn from the prefectures
            pts = [(c[0], c[1]) for c in r]
            if len(pts) > 2 and pts[0] == pts[-1]:
                pts = pts[:-1]
            h = len(pts) // 2   # two halves, so the ends of each line are different points
            s = simplify(pts[: h + 1], 0.06)[:-1] + simplify(pts[h:] + [pts[0]], 0.06)[:-1]
            if len(s) < 4:
                continue
            rings.append([[round(a, 2), round(b, 2)] for a, b in s])
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rings, f, separators=(",", ":"))
    print("land rings", len(rings))


if __name__ == "__main__":
    p = japan()
    print("prefectures", len(p))
    try:
        land(p)
    except Exception as e:
        print("land not made:", e)
