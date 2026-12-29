"""Find a free-licence photo on Wikimedia Commons for each item listed in
data/item-queries.json, and save it in assets/photos.

The result goes to data/item-photos.json: for each page and item, the chosen
file, its author and licence, and a few other candidates to check by eye.
An item can name its own file with "file": "File:Name.jpg" to skip the search.
"""
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUERIES = os.path.join(ROOT, "data", "item-queries.json")
OUT = os.path.join(ROOT, "data", "item-photos.json")
PHOTO_DIR = os.path.join(ROOT, "assets", "photos")
API = "https://commons.wikimedia.org/w/api.php"
UA = "DiscoverJapanSite/1.0 (https://github.com/nanaatu1372-lab/discover-japan)"
OK_LICENSE = re.compile(r"^(cc0|cc-zero|public domain|pd\b|pd-|cc[- ]by([- ]sa)?[- ]\d(\.\d)?)", re.I)
BAD_TITLE = re.compile(r"logo|map|diagram|flag|emblem|icon|chart|sign\b|menu|nude|naked|topless|shunga|erotic|tako to ama|fisherman.s wife|amas in shima", re.I)


def get(params):
    """Ask Commons, waiting and trying again when it is busy."""
    url = API + "?" + urllib.parse.urlencode(params)
    data = {}
    for wait in (0, 4, 12):
        time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.loads(r.read().decode("utf-8"))
        except Exception as e:
            print("  retry after error:", e)
            continue
        if "error" in data:
            print("  retry after api error:", data["error"].get("code"))
            continue
        return data
    return data


def plain(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    return html.unescape(s).strip()


def info_from_pages(pages):
    out = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata") or {}
        lic = plain((md.get("LicenseShortName") or {}).get("value", ""))
        out.append({
            "file": p["title"],
            "index": p.get("index", 0),
            "mime": ii.get("mime", ""),
            "width": ii.get("width", 0),
            "height": ii.get("height", 0),
            "thumb": ii.get("thumburl", ""),
            "license": lic,
            "author": plain((md.get("Artist") or {}).get("value", ""))[:80] or "Unknown",
            "restrictions": plain((md.get("Restrictions") or {}).get("value", "")),
        })
    return sorted(out, key=lambda x: x["index"])


def acceptable(c, used, skip=()):
    return (c["file"] not in skip and c["mime"] == "image/jpeg" and c["width"] >= 800 and c["height"] >= 500
            and OK_LICENSE.match(c["license"] or "") and not BAD_TITLE.search(c["file"])
            and not c["restrictions"] and c["file"] not in used and c["thumb"])


def search(q):
    data = get({"action": "query", "format": "json", "generator": "search",
                "gsrsearch": f"{q} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 12,
                "prop": "imageinfo", "iiprop": "url|mime|size|extmetadata", "iiurlwidth": 1280})
    return info_from_pages((data.get("query") or {}).get("pages", {}).values())


def by_file(name):
    data = get({"action": "query", "format": "json", "titles": name,
                "prop": "imageinfo", "iiprop": "url|mime|size|extmetadata", "iiurlwidth": 1280})
    return info_from_pages((data.get("query") or {}).get("pages", {}).values())


def download(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    if not data.startswith(b"\xff\xd8") or len(data) > 4_000_000:
        raise ValueError("not a small JPEG")
    with open(path, "wb") as f:
        f.write(data)


BUDGET = 25 * 60   # seconds per run; the next run carries on where this one stopped


def main():
    t0 = time.time()
    queries = json.load(open(QUERIES, encoding="utf-8"))
    try:
        found = json.load(open(OUT, encoding="utf-8"))
    except Exception:
        found = {}
    os.makedirs(PHOTO_DIR, exist_ok=True)
    for slug, items in queries.items():
        page = found.setdefault(slug, {})
        used = set()
        for n, (item, q) in enumerate(items.items(), start=1):
            local = f"assets/photos/item-{slug}-{n}.jpg"
            old = page.get(item)
            want_file = q.get("file")
            if time.time() - t0 > BUDGET:
                print("time budget used; the next run carries on")
                break
            if old and old.get("query") == q["q"] and (not want_file or old.get("file") == want_file) \
                    and old.get("file") not in set(q.get("not", [])) \
                    and old.get("local") == local and os.path.exists(os.path.join(ROOT, local)):
                used.add(old["file"])
                old["en"], old["ja"] = q["en"], q["ja"]
                continue
            skip = set(q.get("not", []))
            cands = []
            pick = None
            for query in ([want_file] if want_file else [q["q"]] + q.get("more", [])):
                try:
                    cands = by_file(query) if want_file else search(query)
                except Exception as e:
                    print("search failed:", slug, item, e)
                    cands = []
                pick = next((c for c in cands if want_file or acceptable(c, used, skip)), None)
                if pick:
                    break
                time.sleep(1.5)
            if not pick:
                why = "; ".join(f'{c["file"][5:40]} {c["mime"]} {c["width"]} {c["license"]} {c["restrictions"][:20]}' for c in cands[:3])
                print("no photo:", slug, item, "|", q["q"], "|", len(cands), "results |", why)
                page.pop(item, None)
                continue
            try:
                download(pick["thumb"], os.path.join(ROOT, local))
            except Exception as e:
                print("download failed:", slug, item, e)
                continue
            used.add(pick["file"])
            page[item] = {"query": q["q"], "file": pick["file"], "author": pick["author"],
                          "license": pick["license"], "local": local,
                          "page": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(pick["file"].replace(" ", "_")),
                          "en": q["en"], "ja": q["ja"],
                          "others": [c["file"] for c in cands if c is not pick and acceptable(c, used, skip)][:3]}
            print("ok:", slug, item, "->", pick["file"], "|", pick["license"])
            time.sleep(1.5)
        for item in list(page):
            if item not in items:
                page.pop(item)
    json.dump(found, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    sys.exit(main())
