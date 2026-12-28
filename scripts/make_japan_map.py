"""Make data/japan-map.json: the 47 prefectures as simple SVG paths.

Source: Natural Earth 1:10m admin-1 states and provinces (public domain,
https://www.naturalearthdata.com/). Runs once; delete the JSON to make it again.
"""
import json
import math
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "japan-map.json")
SRC = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_1_states_provinces.geojson"

# code: slug, English, Japanese, capital (English, Japanese, lat, lon)
PREFS = {
    "01": ("hokkaido", "Hokkaido", "北海道", "Sapporo", "札幌市", 43.064, 141.347),
    "02": ("aomori", "Aomori", "青森県", "Aomori", "青森市", 40.824, 140.740),
    "03": ("iwate", "Iwate", "岩手県", "Morioka", "盛岡市", 39.702, 141.154),
    "04": ("miyagi", "Miyagi", "宮城県", "Sendai", "仙台市", 38.269, 140.872),
    "05": ("akita", "Akita", "秋田県", "Akita", "秋田市", 39.719, 140.102),
    "06": ("yamagata", "Yamagata", "山形県", "Yamagata", "山形市", 38.240, 140.364),
    "07": ("fukushima", "Fukushima", "福島県", "Fukushima", "福島市", 37.750, 140.468),
    "08": ("ibaraki", "Ibaraki", "茨城県", "Mito", "水戸市", 36.341, 140.447),
    "09": ("tochigi", "Tochigi", "栃木県", "Utsunomiya", "宇都宮市", 36.566, 139.884),
    "10": ("gunma", "Gunma", "群馬県", "Maebashi", "前橋市", 36.391, 139.061),
    "11": ("saitama", "Saitama", "埼玉県", "Saitama", "さいたま市", 35.857, 139.649),
    "12": ("chiba", "Chiba", "千葉県", "Chiba", "千葉市", 35.605, 140.123),
    "13": ("tokyo", "Tokyo", "東京都", "Tokyo (Shinjuku)", "東京（新宿区）", 35.690, 139.692),
    "14": ("kanagawa", "Kanagawa", "神奈川県", "Yokohama", "横浜市", 35.448, 139.643),
    "15": ("niigata", "Niigata", "新潟県", "Niigata", "新潟市", 37.902, 139.023),
    "16": ("toyama", "Toyama", "富山県", "Toyama", "富山市", 36.695, 137.211),
    "17": ("ishikawa", "Ishikawa", "石川県", "Kanazawa", "金沢市", 36.594, 136.626),
    "18": ("fukui", "Fukui", "福井県", "Fukui", "福井市", 36.065, 136.222),
    "19": ("yamanashi", "Yamanashi", "山梨県", "Kofu", "甲府市", 35.664, 138.568),
    "20": ("nagano", "Nagano", "長野県", "Nagano", "長野市", 36.651, 138.181),
    "21": ("gifu", "Gifu", "岐阜県", "Gifu", "岐阜市", 35.391, 136.722),
    "22": ("shizuoka", "Shizuoka", "静岡県", "Shizuoka", "静岡市", 34.977, 138.383),
    "23": ("aichi", "Aichi", "愛知県", "Nagoya", "名古屋市", 35.180, 136.907),
    "24": ("mie", "Mie", "三重県", "Tsu", "津市", 34.730, 136.509),
    "25": ("shiga", "Shiga", "滋賀県", "Otsu", "大津市", 35.004, 135.869),
    "26": ("kyoto", "Kyoto", "京都府", "Kyoto", "京都市", 35.021, 135.756),
    "27": ("osaka", "Osaka", "大阪府", "Osaka", "大阪市", 34.686, 135.520),
    "28": ("hyogo", "Hyogo", "兵庫県", "Kobe", "神戸市", 34.691, 135.183),
    "29": ("nara", "Nara", "奈良県", "Nara", "奈良市", 34.685, 135.833),
    "30": ("wakayama", "Wakayama", "和歌山県", "Wakayama", "和歌山市", 34.226, 135.168),
    "31": ("tottori", "Tottori", "鳥取県", "Tottori", "鳥取市", 35.504, 134.238),
    "32": ("shimane", "Shimane", "島根県", "Matsue", "松江市", 35.472, 133.051),
    "33": ("okayama", "Okayama", "岡山県", "Okayama", "岡山市", 34.662, 133.935),
    "34": ("hiroshima", "Hiroshima", "広島県", "Hiroshima", "広島市", 34.396, 132.460),
    "35": ("yamaguchi", "Yamaguchi", "山口県", "Yamaguchi", "山口市", 34.186, 131.471),
    "36": ("tokushima", "Tokushima", "徳島県", "Tokushima", "徳島市", 34.066, 134.559),
    "37": ("kagawa", "Kagawa", "香川県", "Takamatsu", "高松市", 34.340, 134.043),
    "38": ("ehime", "Ehime", "愛媛県", "Matsuyama", "松山市", 33.842, 132.766),
    "39": ("kochi", "Kochi", "高知県", "Kochi", "高知市", 33.560, 133.531),
    "40": ("fukuoka", "Fukuoka", "福岡県", "Fukuoka", "福岡市", 33.607, 130.418),
    "41": ("saga", "Saga", "佐賀県", "Saga", "佐賀市", 33.249, 130.299),
    "42": ("nagasaki", "Nagasaki", "長崎県", "Nagasaki", "長崎市", 32.745, 129.874),
    "43": ("kumamoto", "Kumamoto", "熊本県", "Kumamoto", "熊本市", 32.790, 130.742),
    "44": ("oita", "Oita", "大分県", "Oita", "大分市", 33.238, 131.613),
    "45": ("miyazaki", "Miyazaki", "宮崎県", "Miyazaki", "宮崎市", 31.911, 131.424),
    "46": ("kagoshima", "Kagoshima", "鹿児島県", "Kagoshima", "鹿児島市", 31.560, 130.558),
    "47": ("okinawa", "Okinawa", "沖縄県", "Naha", "那覇市", 26.212, 127.681),
}

K = math.cos(math.radians(36))
S = 60.0                      # pixels per degree of latitude
LON0, LAT0 = 128.3, 45.8      # top-left corner of the main map
INSET = (12.0, 12.0)          # where Okinawa's top-left corner goes


def proj(lon, lat):
    return ((lon - LON0) * K * S, (LAT0 - lat) * S)


def area(r):
    a = 0.0
    for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
        a += x1 * y2 - x2 * y1
    return abs(a) / 2


def simplify(pts, tol):
    """Douglas-Peucker on an open line."""
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = pts[a]
        bx, by = pts[b]
        dx, dy = bx - ax, by - ay
        n = math.hypot(dx, dy) or 1e-9
        far, idx = -1.0, None
        for i in range(a + 1, b):
            px, py = pts[i]
            d = abs(dy * px - dx * py + bx * ay - by * ax) / n
            if d > far:
                far, idx = d, i
        if idx is not None and far > tol:
            keep[idx] = True
            stack += [(a, idx), (idx, b)]
    return [p for p, k in zip(pts, keep) if k]


def ring_simplify(r, tol):
    if len(r) > 2 and r[0] == r[-1]:
        r = r[:-1]
    # split the closed ring in two halves so both ends stay fixed
    h = len(r) // 2
    out = simplify(r[: h + 1], tol)[:-1] + simplify(r[h:] + [r[0]], tol)[:-1]
    return out


def path(rings):
    parts = []
    for r in rings:
        if len(r) < 3:
            continue
        parts.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in r) + "Z")
    return "".join(parts)


def keep_poly(code, lon, lat):
    if code == "47":
        return lon < 130.0   # leave out the far Daito islands so the Okinawa box stays small
    if lat < 30.0:          # Amami, Ogasawara and other far islands stay off the main map
        return False
    if code == "13" and lat < 34.0:
        return False
    return True


def main():
    if os.path.exists(OUT) and "--force" not in sys.argv:
        print("japan-map.json already there")
        return
    req = urllib.request.Request(SRC, headers={"User-Agent": "DiscoverJapanSite/1.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        geo = json.loads(r.read().decode("utf-8"))
    polys = {}
    for f in geo["features"]:
        p = f["properties"]
        if p.get("adm0_a3") != "JPN":
            continue
        code = (p.get("iso_3166_2") or "").replace("JP-", "")
        if code not in PREFS:
            print("skip", p.get("iso_3166_2"), p.get("name"))
            continue
        g = f["geometry"]
        shapes = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in shapes:
            outer = poly[0]
            lon = sum(c[0] for c in outer) / len(outer)
            lat = sum(c[1] for c in outer) / len(outer)
            if keep_poly(code, lon, lat):
                polys.setdefault(code, []).append(outer)
    # Okinawa moves into an inset box at the top left
    ok_pts = [proj(*c) for r in polys.get("47", []) for c in r]
    ox = INSET[0] - min(x for x, _ in ok_pts)
    oy = INSET[1] - min(y for _, y in ok_pts)
    inset_box = [INSET[0] - 6, INSET[1] - 6,
                 max(x for x, _ in ok_pts) + ox + 6, max(y for _, y in ok_pts) + oy + 6]
    out = {"source": "Natural Earth 1:10m admin-1 (public domain)", "prefs": {}, "inset": inset_box}
    allx, ally = [], []
    for code, (slug, en, ja, cen, cja, clat, clon) in PREFS.items():
        rings = polys.get(code, [])
        shift = (ox, oy) if code == "47" else (0, 0)
        mp = [[(x + shift[0], y + shift[1]) for x, y in (proj(*c) for c in r)] for r in rings]
        mp.sort(key=area, reverse=True)
        big = area(mp[0]) if mp else 0
        mrings = [ring_simplify(r, 0.7) for i, r in enumerate(mp) if i == 0 or area(r) > max(6.0, big * 0.002)]
        xs = [x for r in mrings for x, _ in r]
        ys = [y for r in mrings for _, y in r]
        allx += xs
        ally += ys
        cx, cy = proj(clon, clat)
        # silhouette in its own 300 x 300 box
        sx0, sx1, sy0, sy1 = min(xs), max(xs), min(ys), max(ys)
        raw = [[(x, y) for x, y in r] for r in mp]
        sc = 280.0 / max(sx1 - sx0, sy1 - sy0)
        srings = []
        for i, r in enumerate(raw):
            if i and area(r) < big * 0.0015:
                continue
            rr = [((x - sx0) * sc + 10, (y - sy0) * sc + 10) for x, y in r]
            srings.append(ring_simplify(rr, 0.5))
        out["prefs"][code] = {
            "slug": slug, "en": en, "ja": ja,
            "d": path(mrings), "bbox": [round(sx0, 1), round(sy0, 1), round(sx1, 1), round(sy1, 1)],
            "cap": {"en": cen, "ja": cja, "x": round(cx + shift[0], 1), "y": round(cy + shift[1], 1)},
            "shape": {"d": path(srings), "w": round((sx1 - sx0) * sc + 20, 1), "h": round((sy1 - sy0) * sc + 20, 1),
                      "cx": round((cx + shift[0] - sx0) * sc + 10, 1), "cy": round((cy + shift[1] - sy0) * sc + 10, 1)},
        }
    out["viewBox"] = [0, 0, round(max(allx) + 12, 1), round(max(ally) + 12, 1)]
    missing = [c for c in PREFS if not polys.get(c)]
    if missing:
        print("missing prefectures:", missing)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
