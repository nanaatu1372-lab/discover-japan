"""Read each product page of the Gumroad shop in data/gumroad.json and keep its
cover picture (assets/photos/gumroad-<permalink>.*), price and description in
data/gumroad-found.json. Runs on GitHub; the site shows what it found."""
import html, json, os, re, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "DiscoverNipponSite/1.0 (https://github.com/nanaatu1372-lab/discover-japan)"


def get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        data = r.read()
    return data if binary else data.decode("utf-8", "replace")


def meta(page, prop):
    m = re.search(r'<meta[^>]+(?:property|name)=["\']' + re.escape(prop) + r'["\'][^>]+content=["\']([^"\']*)', page) or \
        re.search(r'<meta[^>]+content=["\']([^"\']*)["\'][^>]+(?:property|name)=["\']' + re.escape(prop) + r'["\']', page)
    return html.unescape(m.group(1)).strip() if m else ""


def main():
    cfg = json.load(open(os.path.join(ROOT, "data", "gumroad.json"), encoding="utf-8"))
    out_path = os.path.join(ROOT, "data", "gumroad-found.json")
    try:
        found = json.load(open(out_path, encoding="utf-8"))
    except Exception:
        found = {}
    os.makedirs(os.path.join(ROOT, "assets", "photos"), exist_ok=True)
    for g in cfg["groups"]:
        for it in g["items"]:
            p = it["p"]
            try:
                page = get(f'{cfg["shop"]}/l/{p}')
            except Exception as e:
                print("skip", p, e)
                continue
            img = meta(page, "og:image")
            rec = found.get(p, {})
            rec.update({"desc": meta(page, "og:description"), "price": meta(page, "product:price:amount"),
                        "currency": meta(page, "product:price:currency"), "image": img})
            if img.startswith("https://") and (not rec.get("local") or rec.get("image_saved") != img):
                try:
                    data = get(img, binary=True)
                    ext = ".png" if data[:8] == b"\x89PNG\r\n\x1a\n" else ".jpg" if data[:3] == b"\xff\xd8\xff" else \
                          ".webp" if data[8:12] == b"WEBP" else ".gif" if data[:4] == b"GIF8" else ""
                    if ext and len(data) < 8_000_000:
                        local = f"assets/photos/gumroad-{p}{ext}"
                        with open(os.path.join(ROOT, local), "wb") as f:
                            f.write(data)
                        rec["local"], rec["image_saved"] = local, img
                except Exception as e:
                    print("cover skipped", p, e)
            found[p] = rec
            print("ok", p, bool(rec.get("local")))
    json.dump(found, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
