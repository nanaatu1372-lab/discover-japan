"""Build the article pages of Discover Japan from content/*.json.

Each content file holds one page: {"slug", "title", "blocks": [...]}, where a block is
{"h": text} | {"p": text} | {"ul": [..]} | {"a": {"text", "url"}} | {"img": {"src", "caption"}} | {"video": url}.
The script writes <slug>.html at the site root, plus japan-travel-guide.html (all prefectures).

  python3 scripts/build_pages.py            # build pages
  python3 scripts/build_pages.py --images   # also copy pictures from the old Google Site into assets/photos/
                                            # (run by GitHub Actions, which can reach Google)
Uses only the Python standard library. All text is HTML-escaped.
"""
import glob, hashlib, html, json, os, re, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = "sites.google.com/japanproducts-jp.com/learn-japanese-free-discover-j/"
CONTACT = "nihongomichi.support@gmail.com"
PHOTO_DIR = "assets/photos"

# Pages that are folded into another page, or not built
SKIP = {"sightseeing-tokyo", "sakura-spots", "objects-to-keep"}
# The old "sightseeing" page holds the Tokyo guide
RENAME = {"sightseeing": "sightseeing-tokyo"}

PREFS = ["hokkaido", "aomori", "akita", "iwate", "miyagi", "yamagata", "fukushima", "ibaraki", "tochigi",
         "gunma", "saitama", "chiba", "tokyo", "kanagawa", "niigata", "toyama", "ishikawa", "fukui", "nagano",
         "gifu", "shizuoka", "aichi", "mie", "shiga", "fukuoka", "okinawa"]

# Old Google Sites paths -> new pages
OLD_MAP = {
    "": "index.html", "home": "index.html", "sightseeing": "japan-travel-guide.html",
    "seasons": "seasons.html", "sakura-spots": "cherry-blossoms.html", "best-beaches": "seasons.html",
    "autumn-leaves": "autumn-leaves.html", "food": "food.html", "objects-to-keep": "shop.html",
    "crafts-makers": "crafts-makers.html", "japanese-language": "japanese-language.html",
    "japanese-language/0-class": "japanese-0-class.html", "japanese-language/beginner": "japanese-beginner.html",
    "japanese-language/advanced": "japanese-advanced.html", "japanese-language/japanese-for-kids": "japanese-for-kids.html",
    "japanese-culture": "japanese-culture.html", "japanese-culture/book-creator": "book-creator.html",
    "japanese-culture/wordwall": "wordwall.html",
    "japanese-culture/introduction-to-useful-websites-for-learning-japanese": "useful-websites-for-learning-japanese.html",
    "searching-for-property-in-japan": "property-in-japan.html", "job-search-in-japan": "job-search-in-japan.html",
    "helpful-information-about-japan": "helpful-information.html",
    "helpful-information-about-japan/special-pages": "special-pages.html",
    "sightseeing/cherry-blossoms-in-japan-best-places-to-see-sakura": "cherry-blossoms.html",
    "sightseeing/autumn-leaves-in-japan-best-places-for-fall-colors": "autumn-leaves.html",
    "sightseeing/snow-winter-in-japan-best-places-for-snow-and-onsen": "snow-winter.html",
    "sightseeing/tochigi-draft-old": "sightseeing-tochigi.html",
    "sightseeing/gunma-draft-old": "sightseeing-gunma.html",
}

CSP = ("default-src 'self'; img-src 'self' https://upload.wikimedia.org https://assets.st-note.com "
       "https://sites.google.com https://*.googleusercontent.com https://commons.wikimedia.org https://thumb.wikimedia.org data:; script-src 'self'; style-src 'self'; "
       "connect-src 'self'; frame-src https://www.youtube-nocookie.com; base-uri 'self'; form-action 'none'; object-src 'none'")

esc = html.escape


def existing_slugs():
    out = set()
    for f in glob.glob(os.path.join(ROOT, "content", "*.json")):
        s = os.path.basename(f)[:-5]
        if s in SKIP:
            continue
        out.add(RENAME.get(s, s))
    return out


def new_link(url, slugs):
    """Turn a link to the old Google Site into a link inside this site."""
    if OLD not in url:
        return url
    path = url.split(OLD, 1)[1].split("?")[0].split("#")[0].strip("/")
    path = urllib.parse.unquote(path)
    if path in OLD_MAP:
        return OLD_MAP[path]
    m = re.match(r"sightseeing/sightseeing-in-([a-z]+)-japan", path)
    if m and f"sightseeing-{m.group(1)}" in slugs:
        return f"sightseeing-{m.group(1)}.html"
    return "japan-travel-guide.html"


def clean_url(url):
    url = url.strip()
    url = re.sub(r"([?&])tag=naomi[^&]*&?", r"\1", url).rstrip("?&")   # no personal name in links
    if url.startswith("mailto:"):
        return "mailto:" + CONTACT
    return url


def local_photo(src):
    """Return the local copy of a picture if it was downloaded."""
    if not src:
        return ""
    name = hashlib.sha1(src.encode()).hexdigest()[:16]
    for ext in (".jpg", ".png", ".webp", ".gif"):
        p = f"{PHOTO_DIR}/{name}{ext}"
        if os.path.exists(os.path.join(ROOT, p)):
            return p
    # Old Google Sites pictures can't be loaded from other sites, so leave
    # them out until a copy is saved in assets/photos.
    host = urllib.parse.urlparse(src).netloc
    if host == "sites.google.com" or host.endswith(".googleusercontent.com"):
        return ""
    return src


def download(src):
    host = urllib.parse.urlparse(src).netloc
    if not (host == "sites.google.com" or host.endswith(".googleusercontent.com")):
        return
    name = hashlib.sha1(src.encode()).hexdigest()[:16]
    if any(os.path.exists(os.path.join(ROOT, f"{PHOTO_DIR}/{name}{e}")) for e in (".jpg", ".png", ".webp", ".gif")):
        return
    try:
        req = urllib.request.Request(src, headers={"User-Agent": "discover-japan-site/1.0"})
        with urllib.request.urlopen(req, timeout=40) as r:
            data = r.read()
    except Exception as e:
        print("photo skipped:", e)
        return
    ext = ".png" if data[:8] == b"\x89PNG\r\n\x1a\n" else ".webp" if data[8:12] == b"WEBP" else \
          ".gif" if data[:4] == b"GIF8" else ".jpg" if data[:3] == b"\xff\xd8\xff" else ""
    if not ext or len(data) > 8_000_000:
        return
    os.makedirs(os.path.join(ROOT, PHOTO_DIR), exist_ok=True)
    with open(os.path.join(ROOT, f"{PHOTO_DIR}/{name}{ext}"), "wb") as f:
        f.write(data)


def yt(url):
    m = re.search(r"(?:embed/|youtu\.be/|v=)([A-Za-z0-9_-]{6,})", url or "")
    return f"https://www.youtube-nocookie.com/embed/{m.group(1)}" if m else ""


def is_shop(url):
    return any(h in url for h in ("amazon.", "amzn.to", "rakuten.", "gumroad.", "notion.site", "booth.pm"))


def head(title, desc):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{esc(title)} | Discover Japan</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<link rel="stylesheet" href="assets/css/style.css">
<script src="assets/js/app.js" defer></script>
</head>
<body data-page="article">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header" id="site-header"></header>
<main id="main">
"""


FOOT = """</main>
<footer class="site-footer" id="site-footer"></footer>
</body>
</html>
"""


def clean_title(t):
    t = re.sub(r"^Discover Japan\s*[-–|]\s*", "", t or "").strip()
    return t


def commons_photo(slug):
    """Free-licence hero photo for a page, from data/page-photos.json (Wikimedia Commons)."""
    try:
        with open(os.path.join(ROOT, "data", "page-photos.json"), encoding="utf-8") as f:
            ph = json.load(f).get("pages", {}).get(slug)
    except Exception:
        return None
    if not ph:
        return None
    name = ph["file"].replace(" ", "_")
    q = urllib.parse.quote(name)
    local = f"{PHOTO_DIR}/commons-{slug}.jpg"
    src = local if os.path.exists(os.path.join(ROOT, local)) else f"https://commons.wikimedia.org/wiki/Special:FilePath/{q}?width=1280"
    return {"src": src, "remote": f"https://commons.wikimedia.org/wiki/Special:FilePath/{q}?width=1280", "local": local,
            "page": f"https://commons.wikimedia.org/wiki/File:{q}",
            "credit": f"{ph['author']}, {ph['license']}",
            "alt": ph.get("alt", {}).get("en", "")}


def save_commons(url, local):
    """Keep a copy of a Wikimedia Commons photo in the site, so it loads fast and never breaks."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "DiscoverJapanSite/1.0 (https://github.com/nanaatu1372-lab/discover-japan)"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        if len(data) > 4_000_000 or data[:3] != b"\xff\xd8\xff":
            print("commons photo skipped (not a JPEG):", url)
            return
        os.makedirs(os.path.dirname(os.path.join(ROOT, local)), exist_ok=True)
        with open(os.path.join(ROOT, local), "wb") as f:
            f.write(data)
        print("saved", local)
    except Exception as e:
        print("commons photo skipped:", url, e)


def render(page, slugs):
    title = clean_title(page.get("title")) or page["slug"]
    blocks = page.get("blocks", [])
    first_img = next((b["img"]["src"] for b in blocks if "img" in b and b["img"].get("src")), "")
    first_p = next((b["p"] for b in blocks if "p" in b and len(b["p"]) > 40), "")
    desc = (first_p[:150] + "…") if len(first_p) > 150 else first_p or f"{title}: Discover Japan guide."
    out = [head(title, desc)]
    hero = local_photo(first_img)
    cp = None if hero else commons_photo(page["slug"])
    if cp:
        hero = cp["src"]
    if hero:
        alt = (cp and cp["alt"]) or title
        out.append(f'<section class="hero hero-page"><figure><img src="{esc(hero)}" alt="{esc(alt)}" fetchpriority="high" referrerpolicy="no-referrer"></figure>'
                   f'<div class="caption"><h1>{esc(title)}</h1></div></section>\n')
    out.append('<div class="wrap"><article class="prose article">\n')
    if cp:
        out.append(f'<p class="credit photo-credit">Photo: <a href="{esc(cp["page"])}" target="_blank" rel="noopener noreferrer">{esc(cp["credit"])}</a>, via Wikimedia Commons</p>\n')
    if not hero:
        out.append(f'<h1 class="page-title">{esc(title)}</h1>\n')
    used_hero = False
    links = []
    def flush_links():
        if links:
            out.append('<ul class="link-list">' + "".join(links) + "</ul>\n")
            links.clear()
    for b in blocks:
        if "a" in b:
            a = b["a"] or {}
            url = new_link(clean_url(a.get("url", "")), slugs)
            text = (a.get("text") or url).strip()
            if not url or not (url.startswith("https://") or url.startswith("mailto:") or url.endswith(".html")):
                continue
            ext = url.startswith("https://")
            attrs = ' target="_blank" rel="noopener noreferrer' + (' sponsored nofollow"' if is_shop(url) else '"') if ext else ""
            cls = "btn-shop" if is_shop(url) else ""
            label = text.replace(CONTACT, CONTACT) if not url.startswith("mailto:") else CONTACT
            links.append(f'<li><a class="{cls}" href="{esc(url)}"{attrs}>{esc(label)}{" ↗" if ext else " →"}</a></li>')
            continue
        flush_links()
        if "h" in b:
            out.append(f"<h2>{esc(b['h'])}</h2>\n")
        elif "p" in b:
            if b["p"].strip():
                out.append(f"<p>{esc(b['p'])}</p>\n")
        elif "ul" in b:
            out.append("<ul>" + "".join(f"<li>{esc(str(i))}</li>" for i in b["ul"]) + "</ul>\n")
        elif "img" in b:
            src = (b["img"] or {}).get("src", "")
            if not src or (src == first_img and not used_hero and hero):
                used_hero = True
                continue
            cap = (b["img"] or {}).get("caption", "")
            if not local_photo(src):
                continue
            out.append(f'<figure class="photo"><img src="{esc(local_photo(src))}" alt="{esc(cap or title)}" loading="lazy" referrerpolicy="no-referrer">'
                       + (f"<figcaption>{esc(cap)}</figcaption>" if cap else "") + "</figure>\n")
        elif "video" in b:
            v = yt(b["video"])
            if v:
                out.append(f'<div class="video"><iframe src="{esc(v)}" title="YouTube video" loading="lazy" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>\n')
    flush_links()
    if any(is_shop(new_link(clean_url((b.get("a") or {}).get("url", "")), slugs)) for b in blocks if "a" in b):
        out.append('<p class="disclosure">PR: Some links on this page are affiliate links.</p>\n')
    out.append("</article></div>\n")
    out.append(FOOT)
    return "".join(out), title, hero


def main():
    want_images = "--images" in sys.argv
    files = sorted(glob.glob(os.path.join(ROOT, "content", "*.json")))
    pages = []
    for f in files:
        with open(f, encoding="utf-8") as fh:
            p = json.load(fh)
        s = os.path.basename(f)[:-5]
        if s in SKIP:
            continue
        p["slug"] = RENAME.get(s, s)
        pages.append(p)
    if want_images:
        for p in pages:
            for b in p.get("blocks", []):
                if "img" in b and (b["img"] or {}).get("src"):
                    download(b["img"]["src"])
    if want_images:
        for p in pages:
            cp = commons_photo(p["slug"])
            if cp and not os.path.exists(os.path.join(ROOT, cp["local"])):
                save_commons(cp["remote"], cp["local"])
    slugs = {p["slug"] for p in pages}
    guide = []
    for p in pages:
        doc, title, hero = render(p, slugs)
        with open(os.path.join(ROOT, p["slug"] + ".html"), "w", encoding="utf-8") as fh:
            fh.write(doc)
        if p["slug"].startswith("sightseeing-"):
            guide.append((p["slug"], title, hero, commons_photo(p["slug"]) if hero and "Special:FilePath" in hero else None))
    # Travel guide hub, in north-to-south order
    order = {f"sightseeing-{k}": i for i, k in enumerate(PREFS)}
    guide.sort(key=lambda g: order.get(g[0], 99))
    cards = []
    credits = []
    for slug, title, hero, cp in guide:
        name = slug.replace("sightseeing-", "").capitalize()
        if cp:
            pass
            credits.append(f'<a href="{esc(cp["page"])}" target="_blank" rel="noopener noreferrer">{esc(name)}: {esc(cp["credit"])}</a>')
        thumb = f'<img src="{esc(hero)}" alt="{esc(name)}" loading="lazy" referrerpolicy="no-referrer">' if hero else f'<span class="placeholder">{esc(name)}</span>'
        cards.append(f'<a class="card" href="{slug}.html"><div class="thumb">{thumb}</div><div class="meta"><div class="code">{esc(name.upper())}</div><h3 class="name">{esc(title)}</h3></div></a>')
    hub = head("Japan Travel Guide by Prefecture: Best Places to Visit & Local Crafts",
               "Japan travel guide by prefecture: sightseeing, food and local crafts from Hokkaido to Okinawa. 都道府県別の日本の観光ガイド。")
    hub += ('<div class="wrap"><section class="section"><p class="eyebrow">Japan travel guide · 都道府県別の観光ガイド</p>'
            '<h1 data-t="guideTitle">Japan travel guide by prefecture</h1>'
            '<p class="lead">Sightseeing, food and local crafts, from Hokkaido to Okinawa.</p></section>'
            '<div class="guide-links"><a class="pill" href="cherry-blossoms.html">Cherry blossoms</a> <a class="pill" href="autumn-leaves.html">Autumn leaves</a> '
            '<a class="pill" href="snow-winter.html">Snow &amp; onsen</a> <a class="pill" href="seasons.html">Seasons</a></div>'
            '<div class="grid three guide-grid">' + "".join(cards) + "</div>"
            + ('<p class="credit photo-credits">Photos via Wikimedia Commons: ' + " / ".join(credits) + "</p>" if credits else "")
            + "</div>\n" + FOOT)
    with open(os.path.join(ROOT, "japan-travel-guide.html"), "w", encoding="utf-8") as fh:
        fh.write(hub)
    import stamp_assets
    stamp_assets.stamp()
    print(f"Built {len(pages)} pages + japan-travel-guide.html")


if __name__ == "__main__":
    main()
