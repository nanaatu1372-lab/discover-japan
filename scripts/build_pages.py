"""Build the article pages of Discover Nippon from content/*.json.

Each content file holds one page: {"slug", "title", "blocks": [...]}, where a block is
{"h": text} | {"p": text} | {"ul": [..]} | {"a": {"text", "url"}} | {"img": {"src", "caption"}} | {"video": url}.
The script writes <slug>.html at the site root, plus japan-travel-guide.html (all prefectures).

  python3 scripts/build_pages.py            # build pages
  python3 scripts/build_pages.py --images   # also copy pictures from the old Google Site into assets/photos/
                                            # (run by GitHub Actions, which can reach Google)
Uses only the Python standard library. All text is HTML-escaped.
"""
import glob, hashlib, html, json, math, os, re, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = "sites.google.com/japanproducts-jp.com/learn-japanese-free-discover-j/"
CONTACT = "nihongomichi.support@gmail.com"
PHOTO_DIR = "assets/photos"

# Pages that are folded into another page, or not built
SKIP = {"sightseeing-tokyo", "sakura-spots", "objects-to-keep", "useful-websites-for-learning-japanese"}   # the last one deleted (her ask, 12-30)
# The old "sightseeing" page holds the Tokyo guide
RENAME = {"sightseeing": "sightseeing-tokyo"}

PREF_JA = {"hokkaido": "北海道", "aomori": "青森県", "akita": "秋田県", "iwate": "岩手県", "miyagi": "宮城県", "yamagata": "山形県",
           "fukushima": "福島県", "ibaraki": "茨城県", "tochigi": "栃木県", "gunma": "群馬県", "saitama": "埼玉県", "chiba": "千葉県",
           "tokyo": "東京都", "kanagawa": "神奈川県", "niigata": "新潟県", "toyama": "富山県", "ishikawa": "石川県", "fukui": "福井県",
           "nagano": "長野県", "gifu": "岐阜県", "shizuoka": "静岡県", "aichi": "愛知県", "mie": "三重県", "shiga": "滋賀県",
           "fukuoka": "福岡県", "okinawa": "沖縄県"}
try:
    _M = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "japan-map.json"), encoding="utf-8"))
    for _c in sorted(_M.get("prefs", {})):
        PREF_JA.setdefault(_M["prefs"][_c]["slug"], _M["prefs"][_c]["ja"])
    _ALL_PREFS = [_M["prefs"][_c]["slug"] for _c in sorted(_M.get("prefs", {}))]
except Exception:
    _ALL_PREFS = []
PREFS = ["hokkaido", "aomori", "akita", "iwate", "miyagi", "yamagata", "fukushima", "ibaraki", "tochigi",
         "gunma", "saitama", "chiba", "tokyo", "kanagawa", "niigata", "toyama", "ishikawa", "fukui", "nagano",
         "gifu", "shizuoka", "aichi", "mie", "shiga", "fukuoka", "okinawa"]

# Old Google Sites paths -> new pages
OLD_MAP = {
    "": "index.html", "home": "index.html", "sightseeing": "japan-travel-guide.html",
    "seasons": "seasons.html", "sakura-spots": "cherry-blossoms.html", "best-beaches": "seasons.html",
    "autumn-leaves": "autumn-leaves.html", 
    "japanese-language": "japanese-language.html",
    "japanese-language/0-class": "japanese-0-class.html", "japanese-language/beginner": "japanese-beginner.html",
    "japanese-language/advanced": "japanese-advanced.html", "japanese-language/japanese-for-kids": "japanese-for-kids.html",
    "japanese-culture": "japanese-culture.html", "japanese-culture/book-creator": "book-creator.html",
    "japanese-culture/wordwall": "wordwall.html",
    "japanese-culture/introduction-to-useful-websites-for-learning-japanese": "japanese-culture.html",
    "searching-for-property-in-japan": "property-in-japan.html", "job-search-in-japan": "job-search-in-japan.html",
    "helpful-information-about-japan": "helpful-information.html",
    "helpful-information-about-japan/special-pages": "special-pages.html",
    "sightseeing/cherry-blossoms-in-japan-best-places-to-see-sakura": "cherry-blossoms.html",
    "sightseeing/autumn-leaves-in-japan-best-places-for-fall-colors": "autumn-leaves.html",
    "sightseeing/snow-winter-in-japan-best-places-for-snow-and-onsen": "snow-winter.html",
    "sightseeing/tochigi-draft-old": "sightseeing-tochigi.html",
    "sightseeing/gunma-draft-old": "sightseeing-gunma.html",
}

CSP = ("default-src 'self'; img-src 'self' https://*.a8.net https://upload.wikimedia.org https://assets.st-note.com "
       "https://sites.google.com https://*.googleusercontent.com https://commons.wikimedia.org https://thumb.wikimedia.org data:; script-src 'self' https://static.cloudflareinsights.com; style-src 'self'; "
       "connect-src 'self' https://firestore.googleapis.com https://cloudflareinsights.com; frame-src https://www.youtube-nocookie.com; base-uri 'self'; form-action https://*.sibforms.com; object-src 'none'")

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
    # drop ad-click tracking left over from copied links
    if "?" in url:
        base, q = url.split("?", 1)
        frag = ""
        if "#" in q:
            q, frag = q.split("#", 1)
        keep = [kv for kv in q.split("&") if kv and not re.match(r"(utm_|gad_|gclid|gbraid|wbraid|gclsrc|fbclid|vos=|cmp_id|_ga=|si=)", kv)]
        url = base + ("?" + "&".join(keep) if keep else "") + ("#" + frag if frag else "")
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
<title>{esc(title)} | Discover Nippon</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<link rel="stylesheet" href="assets/css/style.css">
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="assets/app/favicon-48.png" sizes="48x48">
<link rel="apple-touch-icon" href="assets/app/apple-touch-icon.png">
<meta name="apple-mobile-web-app-title" content="Nippon">
<script src="assets/js/app.js" defer></script>
<script src="assets/js/learn.js" defer></script>
</head>
<body data-page="article">
<a class="skip" href="#main" data-t="skip">Skip to content</a>
<header class="site-header" id="site-header"></header>
<main id="main">
"""


import culture as _culture
FOOT = """</main>
<footer class="site-footer" id="site-footer"></footer>
</body>
</html>
"""


def clean_title(t):
    t = re.sub(r"^Discover (?:Japan|Nippon)\s*[-–|]\s*", "", t or "").strip()
    return t


def commons_item(ph, local):
    name = ph["file"].replace(" ", "_")
    q = urllib.parse.quote(name)
    src = local if os.path.exists(os.path.join(ROOT, local)) else f"https://commons.wikimedia.org/wiki/Special:FilePath/{q}?width=1280"
    return {"src": src, "remote": f"https://commons.wikimedia.org/wiki/Special:FilePath/{q}?width=1280", "local": local,
            "page": f"https://commons.wikimedia.org/wiki/File:{q}", "credit": f"{ph['author']}, {ph['license']}",
            "alt": ph.get("alt", {}).get("en", ""), "alt_ja": ph.get("alt", {}).get("ja", "")}


def inline_photos(slug):
    try:
        with open(os.path.join(ROOT, "data", "page-photos.json"), encoding="utf-8") as f:
            ph = json.load(f).get("pages", {}).get(slug) or {}
    except Exception:
        return []
    return [commons_item(x, f"{PHOTO_DIR}/commons-{slug}-{i + 1}.jpg") for i, x in enumerate(ph.get("inline", []))]


ITEM_PHOTOS = None
ORPHAN_CAPTION = re.compile(r"^(photo\b.{0,120}wikimedia commons\.?|[^.]{0,70}\. photo via wikimedia commons\.?|[^.()]{0,70} \(wikimedia commons\))$", re.I)


def item_photo(slug, text):
    """A free-licence photo found for one item (a shop, a dish, a place)."""
    global ITEM_PHOTOS
    if ITEM_PHOTOS is None:
        try:
            with open(os.path.join(ROOT, "data", "item-photos.json"), encoding="utf-8") as f:
                ITEM_PHOTOS = json.load(f)
        except Exception:
            ITEM_PHOTOS = {}
    x = (ITEM_PHOTOS.get(slug) or {}).get(text)
    if not x or not os.path.exists(os.path.join(ROOT, x.get("local", ""))):
        return None
    return x


def item_figure(x, cls="photo item"):
    return (f'<figure class="{cls}"><img src="{esc(x["local"])}" alt="{esc(x["en"])}" loading="lazy">'
            f'<figcaption><span data-lang="en">{esc(x["en"])}</span><span data-lang="ja">{esc(x["ja"])}</span>'
            f' · <a href="{esc(x["page"])}" target="_blank" rel="noopener noreferrer">{esc(x["author"])}, {esc(x["license"])}</a>'
            f'</figcaption></figure>\n')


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


JA = {}


JA_ONLY = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
try:
    with open(os.path.join(ROOT, "content-en", "_common.json"), encoding="utf-8") as _f:
        EN = json.load(_f)
except Exception:
    EN = {}


def load_ja(slug):
    """Japanese text for a page: content-ja/<slug>.json maps each English text to its Japanese."""
    JA.clear()
    for name in ("_common", slug):
        try:
            with open(os.path.join(ROOT, "content-ja", name + ".json"), encoding="utf-8") as f:
                JA.update(json.load(f))
        except FileNotFoundError:
            pass


NOTE_RES = [
    re.compile(r"\s*(?:Amazon search|Search on Amazon|Amazonで探す|Amazon検索)\s*[:：]\s*https?://\S+", re.I),
    re.compile(r"\s*[\(（](?:photo|example photo|写真|イメージ)[^)）]*(?:wikimedia|commons|cc[ -]by|cc0)[^)）]*[\)）]", re.I),
    re.compile(r"[^.。!?！？]*[\(（](?:example photo|イメージ写真)[\)）][^.。]*[.。]?", re.I),
    re.compile(r"\s*(?:photo|写真)\s*(?:via|[:：])?\s*(?:via\s*)?wikimedia(?: commons)?[^.。]*[.。]?", re.I),
    re.compile(r"\s*https?://\S+"),
    re.compile(r"\s*(?:Official (?:web)?site|公式サイト|公式ホームページ)\s*[:：]?\s*$", re.I),
]


def strip_notes(t):
    """Take raw web addresses and old photo notes out of body text (the buttons carry the links)."""
    out = str(t)
    for r in NOTE_RES:
        out = r.sub("", out)
    out = re.sub(r"\s*[:：]\s*$", "", out.strip())
    out = re.sub(r"\s+(and|と)\s*$", "", out)
    out = re.sub(r"\s+([と、。])", r"\1", out)
    return out.strip()


def bi(text):
    """English and Japanese side by side; the language switch shows one of them."""
    text = str(text)
    if "\n" in text.strip():
        a, b = [x.strip() for x in text.strip().split("\n", 1)]
        if JA_ONLY.search(a) and re.search(r"[A-Za-z]{3}", b) and not JA_ONLY.search(b):
            return f'<span data-lang="en">{esc(b)}</span><span data-lang="ja">{esc(a)}</span>'
    ja = JA.get(text.strip())
    en_t = strip_notes(text)
    if JA_ONLY.search(text) and not re.search(r"[A-Za-z]{3}", text):
        en = EN.get(text.strip())
        if en:
            return f'<span data-lang="en">{esc(en)}</span><span data-lang="ja">{esc(en_t)}</span>'
        return f'<span data-lang="ja">{esc(en_t)}</span>'    # Japanese-only note: shown in the JA view only
    if not ja or ja == text:
        return esc(en_t)
    return f'<span data-lang="en">{esc(en_t)}</span><span data-lang="ja">{esc(strip_notes(ja))}</span>'


def short(name):
    """A name without its bracketed explanation, for button labels."""
    out = re.sub(r"\s*[（(][^）)]*[）)]\s*$", "", name.strip())
    return out or name.strip()


def pair(en, ja):
    return f'<span data-lang="en">{esc(en)}</span><span data-lang="ja">{esc(ja)}</span>'


def url_label(url, text, heading=""):
    """A readable label when the old page used a bare address as the link text."""
    t = text.strip()
    if not (t.startswith("http") or t.startswith("/") or "japanproducts-jp.com" in t):
        return None
    if url.endswith(".html"):
        m = re.match(r"sightseeing-([a-z]+)\.html$", url)
        if m:
            k = m.group(1)
            return pair(f"{k.capitalize()} guide", f"{PREF_JA.get(k, k)}のガイド")
        return pair("Open the page", "ページを開く")
    host = urllib.parse.urlparse(url).netloc.lower()
    if host.endswith("amazon.co.jp") or host.endswith("amazon.com"):
        return pair("See on Amazon", "Amazonで見る")
    if host.endswith("note.com"):
        return pair("Read on note", "noteで読む")
    if host.endswith("youtube.com") or host == "youtu.be":
        return pair("Watch on YouTube", "YouTubeで見る")
    h = host[4:] if host.startswith("www.") else host
    hd = (heading or "").strip()
    if hd and len(hd) <= 60:
        hj = JA.get(hd, hd)
        return pair(f"{short(hd)}: official site", f"{short(hj)}の公式サイト")
    return pair(f"Official site ({h})", f"公式サイト（{h}）")


SEARCH_PAGES = {"property-in-japan", "job-search-in-japan"}


def name_label(url, text, slug):
    """On the house and job pages, a bare site name becomes 'Search on …'."""
    t = text.strip()
    if slug not in SEARCH_PAGES or not url.startswith("https://") or url.lower().endswith(".pdf"):
        return None
    if re.search(r"template|resume|@", t, re.I):
        return None
    return pair(f"Search on {short(t)}", f"{short(JA.get(t, t))}で探す")


JMAP = None
# "5G": big-city prefectures; everything else is "No Signal" countryside (a first proposal to confirm)
CITY_PREFS = {"11", "12", "13", "14", "23", "26", "27", "28", "40"}
# capitals shown as red dots in 5G mode: the city prefectures plus the big regional cities
CITY_DOTS = CITY_PREFS | {"01", "04", "34"}


def japan_map():
    global JMAP
    if JMAP is None:
        try:
            with open(os.path.join(ROOT, "data", "japan-map.json"), encoding="utf-8") as f:
                JMAP = json.load(f)
        except Exception:
            JMAP = {}
    return JMAP


def pref_of(slug):
    """The map entry for a prefecture page (sightseeing-<name>)."""
    name = slug.replace("sightseeing-", "")
    for code, x in (japan_map().get("prefs") or {}).items():
        if x["slug"] == name:
            return code, x
    return None, None


def pref_shape(x, cls="pref-shape"):
    """The prefecture's outline, with its capital as a small red circle and its name."""
    sh, cap = x["shape"], x["cap"]
    w, h = sh["w"], sh["h"]
    right = sh["cx"] > w * 0.62
    tx = sh["cx"] - 12 if right else sh["cx"] + 12
    anchor = "end" if right else "start"
    ty = sh["cy"] + 5
    return (f'<figure class="{cls}"><svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(x["en"])}: {esc(cap["en"])}">'
            f'<path class="land" d="{sh["d"]}"/>'
            f'<circle class="cap" cx="{sh["cx"]}" cy="{sh["cy"]}" r="7"/>'
            f'<text data-lang="en" x="{tx}" y="{ty}" text-anchor="{anchor}">{esc(cap["en"])}</text>'
            f'<text data-lang="ja" x="{tx}" y="{ty}" text-anchor="{anchor}">{esc(cap["ja"])}</text>'
            f'</svg><figcaption><span data-lang="en">Capital: {esc(cap["en"])}</span><span data-lang="ja">県庁所在地：{esc(cap["ja"])}</span></figcaption></figure>')


REGIONS = [("Hokkaido", "北海道", ["01"]), ("Tohoku", "東北", ["02", "03", "04", "05", "06", "07"]),
           ("Kanto", "関東", ["08", "09", "10", "11", "12", "13", "14"]),
           ("Chubu", "中部", ["15", "16", "17", "18", "19", "20", "21", "22", "23"]),
           ("Kinki", "近畿", ["24", "25", "26", "27", "28", "29", "30"]),
           ("Chugoku", "中国", ["31", "32", "33", "34", "35"]), ("Shikoku", "四国", ["36", "37", "38", "39"]),
           ("Kyushu & Okinawa", "九州・沖縄", ["40", "41", "42", "43", "44", "45", "46", "47"])]


def region_of(code):
    for en, ja, codes in REGIONS:
        if code in codes:
            return en, ja
    return "", ""


def map_section(guide_pages):
    """The prefecture map: tap a prefecture, it turns red, the map zooms in and a small card opens (MORE leads to the guide)."""
    m = japan_map()
    if not m.get("prefs"):
        return ""
    vb = " ".join(str(v) for v in m["viewBox"])
    ins = m.get("inset")
    shapes, cards = [], []
    for code, x in m["prefs"].items():
        slug = "sightseeing-" + x["slug"]
        info = guide_pages.get(slug)
        cls = ("pref has-page" if info else "pref") + (" city" if code in CITY_PREFS else " country")
        b = ",".join(str(v) for v in x["bbox"])
        shapes.append(f'<a class="{cls}" href="#pref-{x["slug"]}" data-pref="{x["slug"]}" data-bbox="{b}">'
                      f'<title>{esc(x["en"])} / {esc(x["ja"])}</title><path d="{x["d"]}"/></a>')
        ren, rja = region_of(code)
        sh = x["shape"]
        if info and info.get("hero"):
            thumb = f'<img src="{esc(info["hero"])}" alt="" loading="lazy">'
        else:
            thumb = (f'<svg viewBox="0 0 {sh["w"]} {sh["h"]}" aria-hidden="true"><path class="land" d="{sh["d"]}"/>'
                     f'<circle class="cap" cx="{sh["cx"]}" cy="{sh["cy"]}" r="9"/></svg>')
        intro = f'<p class="pc-intro">{info["intro"]}</p>' if info and info.get("intro") else ""
        if info:
            more = (f'<a class="pc-more" href="{slug}.html"><span data-lang="en">MORE</span><span data-lang="ja">もっと見る</span> &gt;</a>')
        else:
            more = '<span class="pc-soon"><span data-lang="en">Guide coming soon</span><span data-lang="ja">ガイドは準備中です</span></span>'
        cards.append(
            f'<div class="pref-card" id="pref-{x["slug"]}" data-pref="{x["slug"]}" role="dialog" aria-label="{esc(x["en"])}">'
            '<button type="button" class="pc-close" aria-label="Close / 閉じる">×</button>'
            f'<div class="pc-body"><div class="pc-thumb">{thumb}</div><div class="pc-info">'
            f'<div class="pc-name"><span data-lang="en">{esc(x["en"])}</span><span data-lang="ja">{esc(x["ja"])}</span></div>'
            f'<div class="pc-meta"><i class="pc-dot"></i><span data-lang="en">{esc(ren.upper())}</span><span data-lang="ja">{esc(rja)}</span></div>'
            f'<div class="pc-cap"><span class="pc-label"><span data-lang="en">CAPITAL</span><span data-lang="ja">県庁所在地</span></span> '
            f'<span data-lang="en">{esc(x["cap"]["en"])}</span><span data-lang="ja">{esc(x["cap"]["ja"])}</span></div>'
            f'{intro}</div></div>'
            f'<div class="pc-foot"><span class="pc-code">JP-{code}</span>{more}</div></div>')
    dots = "".join(f'<circle class="city-dot" cx="{x["cap"]["x"]}" cy="{x["cap"]["y"]}" r="5"><title>{esc(x["cap"]["en"])} / {esc(x["cap"]["ja"])}</title></circle>'
                   for code, x in m["prefs"].items() if code in CITY_DOTS)
    bars = lambda: ('<svg class="bars" viewBox="0 0 22 16" aria-hidden="true">'
                    '<rect x="0" y="11" width="3.4" height="5" rx="1"/><rect x="6" y="7.5" width="3.4" height="8.5" rx="1"/>'
                    '<rect x="12" y="4" width="3.4" height="12" rx="1"/><rect x="18" y="0" width="3.4" height="16" rx="1"/></svg>')
    modes = ('<div class="jmap-modes" role="group" aria-label="Map view">'
             f'<button type="button" class="mode mode-5g" data-mode="city" aria-pressed="false">{bars()}<span>5G</span></button>'
             f'<button type="button" class="mode mode-ns" data-mode="country" aria-pressed="false">{bars()}<span>No Signal</span></button>'
             '</div>')
    frame = ""
    if ins:
        frame = f'<rect class="inset" x="{ins[0]}" y="{ins[1]}" width="{ins[2] - ins[0]}" height="{ins[3] - ins[1]}"/>'
    return ('<section class="jmap" aria-label="Map of Japan">'
            '<div class="jmap-stage">'
            f'<svg class="jmap-svg" viewBox="{vb}" data-full="{vb}" role="group" aria-label="Prefectures of Japan">{frame}{"".join(shapes)}<g class="city-dots">{dots}</g></svg>'
            + modes +
            '<button type="button" class="jmap-back" hidden><span data-lang="en">&lt; All of Japan</span><span data-lang="ja">&lt; 全国の地図へ</span></button>'
            + "".join(cards) + '</div>'
            '<p class="credit"><span data-lang="en">Map data</span><span data-lang="ja">地図データ</span>: '
            '<a href="https://www.naturalearthdata.com/" target="_blank" rel="noopener noreferrer">Natural Earth</a> (public domain)</p>'
            '</section>')


def atlas_section(guide_pages):
    """The map of Japan: hover a prefecture to light it red, tap it to fly in and see its sights."""
    m = japan_map()
    if not m.get("prefs"):
        return ""
    cards, index = [], []
    by_code = m["prefs"]
    for code, x in by_code.items():
        slug = "sightseeing-" + x["slug"]
        info = guide_pages.get(slug) or {}
        ren, rja = region_of(code)
        d = pref_intro_data(x["slug"]) or {}
        intro = (f'<p class="at-intro"><span data-lang="en">{esc(d["en"][0])}</span><span data-lang="ja">{esc(d["ja"][0])}</span></p>'
                 if d.get("en") else "")
        sl = (d.get("sights") or [])[:6]
        # one slide for each sight that has a photo, and the list shows the same sights, so they always match
        shown = [(en, ja, item_photo("atlas", f'{x["slug"]}|{en}')) for en, ja in sl]
        with_ph = [t for t in shown if t[2]]
        slides, items = [], []
        if with_ph:
            use = with_ph
        else:
            use = [(en, ja, None) for en, ja in sl]
        for i, (en, ja, ph) in enumerate(use):
            if ph:
                slides.append(f'<figure class="at-slide" data-i="{i}" data-credit="{esc(ph["author"])}, {esc(ph["license"])}" data-page="{esc(ph["page"])}">'
                              f'<img src="{esc(ph["local"])}" alt="{esc(en)}" loading="lazy">'
                              f'<figcaption><span class="at-sn"><span data-lang="en">{esc(en)}</span><span data-lang="ja">{esc(ja)}</span></span></figcaption></figure>')
            items.append(f'<li data-i="{i}"><button type="button" class="at-sight"><span data-lang="en">{esc(en)}</span><span data-lang="ja">{esc(ja)}</span></button>'
                         f'{maps_link(ja + " " + x["ja"])}</li>')
        if not slides and info.get("hero"):
            # no sight photo yet: one photo of the prefecture, with no sight name on it
            slides.append(f'<figure class="at-slide" data-i="0" data-credit="" data-page=""><img src="{esc(info["hero"])}" alt="" loading="lazy" referrerpolicy="no-referrer"></figure>')
        sl = slides
        more = (f'<a class="at-more" href="{slug}.html" lang="en"><span class="om"><span class="om-o">O</span>pen the {esc(x["en"])} guide</span>'
                f' <span class="om-arrow">&gt;</span><i class="om-dot" aria-hidden="true"></i></a>') if info else ""
        cards.append(
            f'<article class="at-card" id="pref-{x["slug"]}" data-pref="{x["slug"]}" aria-label="{esc(x["en"])}" hidden>'
            '<button type="button" class="at-close" aria-label="Close / 閉じる">×</button>'
            '<div class="at-top">'
            f'<div class="at-slides">{"".join(slides)}</div>'
            f'<div class="at-over"><p class="at-kicker">JP-{code} · <span data-lang="en">{esc(ren.upper())}</span><span data-lang="ja">{esc(rja)}</span></p>'
            f'<h2 class="at-name"><span data-lang="en">{esc(x["en"])}</span><span data-lang="ja">{esc(x["ja"])}</span></h2></div>'
            + (f'<p class="at-dots" aria-hidden="true">{"".join("<i></i>" for _ in sl)}</p>' if len(sl) > 1 else "")
            + '</div>'
            '<p class="at-credit"></p>'
            '<div class="at-body">'
            + (f'<h3 class="at-h"><span data-lang="en">Top sights</span><span data-lang="ja">主な見どころ</span></h3><ol class="at-sights">{"".join(items)}</ol>' if items else "")
            + f'<p class="at-cap"><span data-lang="en">Capital · {esc(x["cap"]["en"])}</span><span data-lang="ja">県庁所在地・{esc(x["cap"]["ja"])}</span></p>'
            + intro + more + '</div></article>')
    for en, ja, codes in REGIONS:
        links = "".join(f'<li><a href="sightseeing-{by_code[c]["slug"]}.html" data-pref="{by_code[c]["slug"]}">'
                        f'<span data-lang="en">{esc(by_code[c]["en"])}</span><span data-lang="ja">{esc(by_code[c]["ja"])}</span></a></li>'
                        for c in codes if c in by_code)
        index.append(f'<div class="at-region"><h3><span data-lang="en">{esc(en)}</span><span data-lang="ja">{esc(ja)}</span></h3><ul>{links}</ul></div>')
    names = {x["slug"]: {"en": x["en"], "ja": x["ja"], "code": c, "cap": [x["cap"]["en"], x["cap"]["ja"]]} for c, x in by_code.items()}
    kk = math.cos(math.radians(36)) * 60.0
    for c, x in by_code.items():
        lon, lat = (127.681, 26.212) if c == "47" else (x["cap"]["x"] / kk + 128.3, 45.8 - x["cap"]["y"] / 60.0)
        names[x["slug"]]["ll"] = [round(lon, 3), round(lat, 3)]
    return ('<section class="atlas" aria-label="Map of Japan">'
            '<div class="at-stage">'
            '<canvas class="at-canvas" aria-hidden="true"></canvas>'
            '<div class="at-head"><p class="at-eyebrow"><span data-lang="en">Japan travel map · 47 prefectures</span><span data-lang="ja">日本の観光マップ・47都道府県</span></p>'
            '<h1 class="at-title"><span data-lang="en">Where in Japan?</span><span data-lang="ja">日本のどこへ行く？</span></h1>'
            '<p class="at-hint"><span data-lang="en">Tap a prefecture to see its sights.</span><span data-lang="ja">県をタップすると見どころが出ます</span></p></div>'
            '<div class="at-tip" hidden></div>'
            + "".join(cards) +
            f'<script type="application/json" id="atlas-names">{json.dumps(names, ensure_ascii=False)}</script>'
            '</div>'
            '<div class="wrap at-index"><h2><span data-lang="en">Japan travel guide by prefecture</span><span data-lang="ja">都道府県別の観光ガイド</span></h2>'
            f'<div class="at-regions">{"".join(index)}</div></div>'
            '</section>')


INTRO = None
INTRO_LABELS = [("Overview", "概要"), ("History and culture", "歴史と文化"), ("Food", "名物・食べもの"),
                ("Traditional crafts", "伝統工芸"), ("Best time to visit", "行きやすい季節"), ("Getting there", "アクセス")]


def pref_intro_data(key):
    global INTRO
    if INTRO is None:
        try:
            with open(os.path.join(ROOT, "data", "pref-intro.json"), encoding="utf-8") as f:
                INTRO = json.load(f)
        except Exception:
            INTRO = {}
    return INTRO.get(key)


def maps_link(query):
    """A button that opens Google Maps on a search for the place (no API key needed)."""
    url = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(query)
    return (f'<a class="btn-map" href="{esc(url)}" target="_blank" rel="noopener noreferrer">'
            f'<span data-lang="en">Open in Google Maps</span><span data-lang="ja">Googleマップで見る</span> &gt;</a>')


def pref_intro(key):
    d = pref_intro_data(key)
    if not d:
        return ""
    en_name = key.replace("-", " ").title()
    ja_name = PREF_JA.get(key, en_name)
    short_ja = ja_name[:-1] if ja_name[-1:] in "県府" and len(ja_name) > 2 else ja_name
    h = (f'<h2><span data-lang="en">Things to do in {esc(en_name)}: {esc(en_name)} travel guide</span>'
         f'<span data-lang="ja">{esc(short_ja)}観光ガイド：見どころ・名物・アクセス</span></h2>')
    rows = []
    for i, (le, lj) in enumerate(INTRO_LABELS):
        rows.append(f'<div class="pi-row"><dt><span data-lang="en">{le}</span><span data-lang="ja">{lj}</span></dt>'
                    f'<dd><span data-lang="en">{esc(d["en"][i])}</span><span data-lang="ja">{esc(d["ja"][i])}</span></dd></div>')
        if i == 3:
            items = "".join(f'<li><span class="pi-sight"><span data-lang="en">{esc(en)}</span><span data-lang="ja">{esc(ja)}</span></span>'
                            f'{maps_link(ja + " " + ja_name)}</li>' for en, ja in d["sights"])
            rows.append(f'<div class="pi-row"><dt><span data-lang="en">Top sights</span><span data-lang="ja">主な見どころ</span></dt>'
                        f'<dd><ul class="pi-sights">{items}</ul></dd></div>')
    return f'<section class="pref-intro">{h}<dl>{"".join(rows)}</dl></section>\n'


def render(page, slugs):
    load_ja(page["slug"])
    title = clean_title(page.get("title")) or page["slug"]
    blocks = page.get("blocks", [])
    first_img = next((b["img"]["src"] for b in blocks if "img" in b and b["img"].get("src")), "")
    first_p = next((b["p"] for b in blocks if "p" in b and len(b["p"]) > 40), "")
    desc = (first_p[:150] + "…") if len(first_p) > 150 else first_p or f"{title}: Discover Nippon guide."
    out = [head(title, desc)]
    if page["slug"] == "japanese-culture":
        first_img = ""      # the theme cards carry the pictures; the grid has its own title
    hero = local_photo(first_img)
    cp = None if hero or page["slug"] == "japanese-culture" else commons_photo(page["slug"])
    if cp:
        hero = cp["src"]
    if not hero and page["slug"].startswith("sightseeing-"):
        ph = item_photo("pref-hero", page["slug"][12:])
        if ph:
            hero = ph["local"]
            cp = {"alt": ph["en"], "page": ph["page"], "credit": f'{ph["author"]}, {ph["license"]}'}
    if hero:
        alt = (cp and cp["alt"]) or title
        out.append(f'<section class="hero hero-page"><figure><img src="{esc(hero)}" alt="{esc(alt)}" fetchpriority="high" referrerpolicy="no-referrer"></figure>'
                   f'<div class="caption"><h1>{bi(title)}</h1></div></section>\n')
    out.append('<div class="wrap"><article class="prose article' + (' wide' if page["slug"] == "japanese-culture" else '') + '">\n')
    if cp:
        out.append(f'<p class="credit photo-credit"><span data-lang="en">Photo</span><span data-lang="ja">写真</span>: <a href="{esc(cp["page"])}" target="_blank" rel="noopener noreferrer">{esc(cp["credit"])}</a>, via Wikimedia Commons</p>\n')
    if not hero and page["slug"] != "japanese-culture":
        out.append(f'<h1 class="page-title">{bi(title)}</h1>\n')
    pc, px = pref_of(page["slug"]) if page["slug"].startswith("sightseeing-") else (None, None)
    if px:
        out.append(pref_shape(px, "pref-shape page-shape") + "\n")
    if page["slug"].startswith("sightseeing-"):
        out.append(pref_intro(page["slug"][12:]))
        import a8_box
        out.append(a8_box.box())
    used_hero = False
    extra = inline_photos(page["slug"])
    links = []
    last_h = ""
    since_h = 99
    def flush_links():
        if links:
            out.append('<ul class="link-list">' + "".join(links) + "</ul>\n")
            links.clear()
    run = [0] * len(blocks)          # how many links stand together in each run
    j = 0
    while j < len(blocks):
        k = j
        while k < len(blocks) and "a" in blocks[k]:
            k += 1
        for m in range(j, k):
            run[m] = k - j
        j = max(k, j + 1)
    # Shops and places with their own photo get a Google Maps button (not products sold on Amazon).
    pref_key = page["slug"][12:] if page["slug"].startswith("sightseeing-") else ""
    map_for = {}
    for hi, hb in enumerate(blocks):
        if "h" not in hb or not pref_key or not item_photo(page["slug"], hb["h"]):
            continue
        nxt = next((x for x in range(hi + 1, len(blocks)) if "h" in blocks[x]), len(blocks))
        sect = [blocks[x] for x in range(hi + 1, nxt)]
        if any("amazon." in ((x.get("a") or {}).get("url") or "") for x in sect):
            continue
        if not any("a" in x for x in sect):
            continue
        hname = hb["h"].strip()
        m = re.search(r"[（(]([^）)]+)[）)]", hname)
        q = m.group(1) if m else (JA.get(hname) or hname)
        map_for[hi] = q + " " + PREF_JA.get(pref_key, "")
    pending_map = [None]
    GENERIC_H = re.compile(r"meet the makers|where to|related|history|highlights|places to|crafts|local secrets|only in|souvenir|recommended", re.I)
    for bi_, b in enumerate(blocks):
        if "culture_grid" in b:
            import culture
            _, cc = culture.index_blocks(json.load(open(os.path.join(ROOT, "content", "japanese-culture.json"), encoding="utf-8"))["blocks"])
            out.append(culture.grid(cc, local_photo, item_photo))
            continue
        if "a" in b:
            a = b["a"] or {}
            url = new_link(clean_url(a.get("url", "")), slugs)
            if "notion." in url:                       # never send visitors to Notion: use the lesson rebuilt on this site
                nid = re.search(r"([0-9a-f]{32})", url.replace("-", ""))
                q = _culture.by_id().get(nid.group(1)) if nid else None
                if not q:
                    print("WARNING: Notion link with no page on this site:", page["slug"], url)
                    continue
                url = f'culture-{q["slug"]}.html'
            text = (a.get("text") or url).strip()
            if not url or not (url.startswith("https://") or url.startswith("mailto:") or url.endswith(".html")):
                continue
            ext = url.startswith("https://")
            attrs = ' target="_blank" rel="noopener noreferrer' + (' sponsored nofollow"' if is_shop(url) else '"') if ext else ""
            cls = "btn-shop" if is_shop(url) else ""
            label = text.replace(CONTACT, CONTACT) if not url.startswith("mailto:") else CONTACT
            shown = url_label(url, label, last_h if since_h <= 1 and run[bi_] == 1 and not GENERIC_H.search(last_h) else "") or name_label(url, label, page["slug"]) or bi(label)
            if ext and not cls:
                cls = "btn-out"
            links.append(f'<li><a class="{cls}" href="{esc(url)}"{attrs}>{shown} &gt;</a></li>')
            continue
        if (links or "h" in b) and pending_map[0]:
            links.append(f'<li>{maps_link(pending_map[0])}</li>')
            pending_map[0] = None
        flush_links()
        since_h += 1
        if "h" in b:
            pending_map[0] = map_for.get(bi_)
            last_h = b["h"]
            since_h = 0
            out.append(f"<h2>{bi(b['h'])}</h2>\n")
            ip = item_photo(page["slug"], b["h"])
            if ip:
                out.append(item_figure(ip))
        elif "p" in b:
            if ORPHAN_CAPTION.match(b["p"].strip()):
                continue    # caption of an old Google Sites picture that is no longer shown
            if b["p"].strip():
                out.append(f"<p>{bi(b['p'])}</p>\n")
        elif "ul" in b:
            out.append("<ul>" + "".join(f"<li>{bi(i)}</li>" for i in b["ul"]) + "</ul>\n")
            grid = [item_photo(page["slug"], i) for i in b["ul"]]
            grid = [g for g in grid if g]
            if grid:
                out.append('<div class="photo-grid">' + "".join(item_figure(g, "photo") for g in grid) + "</div>\n")
        elif "img" in b:
            src = (b["img"] or {}).get("src", "")
            if not src or (src == first_img and not used_hero and hero):
                used_hero = True
                continue
            cap = (b["img"] or {}).get("caption", "")
            if not local_photo(src):
                if extra:
                    x = extra.pop(0)
                    out.append(f'<figure class="photo"><img src="{esc(x["src"])}" alt="{esc(x["alt"])}" loading="lazy" referrerpolicy="no-referrer">'
                               f'<figcaption><span data-lang="en">{esc(x["alt"])}</span><span data-lang="ja">{esc(x["alt_ja"])}</span>'
                               f' · <a href="{esc(x["page"])}" target="_blank" rel="noopener noreferrer">{esc(x["credit"])}</a></figcaption></figure>\n')
                continue
            out.append(f'<figure class="photo"><img src="{esc(local_photo(src))}" alt="{esc(cap or title)}" loading="lazy" referrerpolicy="no-referrer">'
                       + (f"<figcaption>{bi(cap)}</figcaption>" if cap else "") + "</figure>\n")
        elif "video" in b:
            v = yt(b["video"])
            if v:
                out.append(f'<div class="video"><iframe src="{esc(v)}" title="YouTube video" loading="lazy" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>\n')
    if pending_map[0]:
        links.append(f'<li>{maps_link(pending_map[0])}</li>')
    flush_links()
    if any(is_shop(new_link(clean_url((b.get("a") or {}).get("url", "")), slugs)) for b in blocks if "a" in b):
        out.append('<p class="disclosure"><span data-lang="en">PR: Some links on this page are affiliate links.</span><span data-lang="ja">PR：このページにはアフィリエイトリンクがあります。</span></p>\n')
    out.append("</article></div>\n")
    out.append(FOOT)
    return "".join(out), bi(title), hero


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
            for x in inline_photos(p["slug"]):
                if not os.path.exists(os.path.join(ROOT, x["local"])):
                    save_commons(x["remote"], x["local"])
    import culture
    culture_cards = {}
    for p in pages:
        if p["slug"] == "japanese-culture":
            p["blocks"], culture_cards = culture.index_blocks(p.get("blocks", []))
            p["blocks"].insert(0, {"culture_grid": True})
    slugs = {p["slug"] for p in pages}
    guide = []
    guide_info = {}
    for p in pages:
        doc, title, hero = render(p, slugs)
        with open(os.path.join(ROOT, p["slug"] + ".html"), "w", encoding="utf-8") as fh:
            fh.write(doc)
        if p["slug"].startswith("sightseeing-"):
            load_ja(p["slug"])
            fp = next((b["p"] for b in p.get("blocks", []) if "p" in b and len(b["p"]) > 60 and not ORPHAN_CAPTION.match(b["p"].strip())), "")
            pi = pref_intro_data(p["slug"][12:])
            intro = (f'<span data-lang="en">{esc(pi["en"][0])}</span><span data-lang="ja">{esc(pi["ja"][0])}</span>' if pi
                     else (bi(fp) if fp else ""))
            guide_info[p["slug"]] = {"hero": hero, "intro": intro}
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
        pja = PREF_JA.get(slug.replace("sightseeing-", ""), name)
        code = esc(name.upper())
        cards.append(f'<a class="card" href="{slug}.html"><div class="thumb">{thumb}</div><div class="meta"><div class="code">{code}</div><h3 class="name">{pair(name, pja)}</h3></div></a>')
    hub = head("Japan Travel Guide by Prefecture: Best Places to Visit & Local Crafts",
               "Japan travel guide by prefecture: sightseeing, food and local crafts from Hokkaido to Okinawa. 都道府県別の日本の観光ガイド。")
    def b2(en, ja):
        return f'<span data-lang="en">{en}</span><span data-lang="ja">{ja}</span>'
    hub += (atlas_section(guide_info) + '<script src="assets/js/atlas.js" defer></script>\n' + FOOT)
    with open(os.path.join(ROOT, "japan-travel-guide.html"), "w", encoding="utf-8") as fh:
        fh.write(hub)
    n_culture = culture.build(culture_cards, {"head": head, "FOOT": FOOT, "local_photo": local_photo,
                                              "item_photo": item_photo, "item_figure": item_figure, "yt": yt})
    print(f"Built {n_culture} culture pages")
    import podcast_feed
    podcast_feed.build()
    import seasons
    seasons.build(head, FOOT, {"pref": pref_of, "pref_shape": pref_shape, "item_photo": item_photo})
    import blog
    blog.build(head, FOOT)
    import goods
    goods.build(head, FOOT)
    culture.build_levels(culture_cards, {"head": head, "FOOT": FOOT, "local_photo": local_photo, "item_photo": item_photo})
    with open(os.path.join(ROOT, "offline.html"), "w", encoding="utf-8") as fh:   # shown by sw.js when a page was never opened and there is no connection
        fh.write(head("Offline | オフライン", "This page is not saved on this device yet.")
                 + '<section class="wrap offline-note"><h1><span data-lang="en">You are offline</span><span data-lang="ja">オフラインです</span></h1>'
                 '<p><span data-lang="en">This page has not been saved on this device yet. Pages you have opened before can still be read. Please connect to the internet to open this one.</span>'
                 '<span data-lang="ja">このページは、まだこの端末に保存されていません。一度開いたページは、電波がなくても読めます。このページを開くには、インターネットにつないでください。</span></p>'
                 '<p><a class="btn-buy" href="index.html"><span data-lang="en">Home</span><span data-lang="ja">ホーム</span> &gt;</a></p></section>\n' + FOOT)
    # Legal notice (特定商取引法に基づく表記) for the pass (her ask 1-2): no personal name; name, address and phone are given on request (law art. 11 proviso)
    def _tr(k_en, k_ja, v_en, v_ja):
        return (f'<tr><th><span data-lang="en">{k_en}</span><span data-lang="ja">{k_ja}</span></th>'
                f'<td><span data-lang="en">{v_en}</span><span data-lang="ja">{v_ja}</span></td></tr>')
    _mail = '<a href="mailto:nihongomichi.support@gmail.com">nihongomichi.support@gmail.com</a>'
    _rows = "".join([
        _tr("Seller", "販売事業者", "Nihongo Michi (sole proprietor)", "Nihongo Michi（個人事業）"),
        _tr("Name of the person responsible, address and phone number", "運営責任者の氏名・所在地・電話番号",
            "We will send these by email without delay and free of charge when you ask. Please write to the address below.",
            "ご請求があれば、電子メールで遅滞なく無料でお知らせします。下記のメールアドレスへご連絡ください。"),
        _tr("Email", "メールアドレス", _mail, _mail),
        _tr("Product and price", "商品と販売価格", "Discover Nippon Pass: US$19 (one payment, no subscription)", "Discover Nippon パス：19米ドル（1回払い・月額ではありません）"),
        _tr("Other costs", "商品代金以外の必要料金", "Internet connection costs are paid by the customer.", "インターネット接続に必要な通信料は、お客様のご負担となります。"),
        _tr("Payment", "お支払い方法", "Credit card and the other methods shown on the Stripe payment page", "クレジットカードなど、Stripeの支払い画面に表示される方法"),
        _tr("When you pay", "お支払い時期", "At the time of purchase.", "ご購入時にお支払いが確定します。"),
        _tr("When you can use it", "引渡時期", "Right after payment, on this site (digital content).", "決済完了後、ただちにこのサイトでご利用いただけます（デジタルコンテンツ）。"),
        _tr("Returns and refunds", "返品・キャンセル",
            "Because this is digital content, we do not accept returns or refunds after purchase. If the content does not work and we cannot fix it, please contact us and we will refund you.",
            "デジタルコンテンツの性質上、ご購入後の返品・返金はお受けしておりません。ただし、コンテンツに不具合があり当方で解決できない場合は、ご連絡をいただいたうえで返金いたします。"),
        _tr("Requirements", "動作環境",
            "A recent version of Google Chrome, Safari or Microsoft Edge. The pass is saved in your browser. On another device, use your unlock code.",
            "最新版の Google Chrome・Safari・Microsoft Edge を推奨します。パスはお使いのブラウザに保存されます。別の端末では解錠コードをお使いください。"),
    ])
    with open(os.path.join(ROOT, "legal-notice.html"), "w", encoding="utf-8") as fh:
        fh.write(head("Legal notice (Specified Commercial Transactions Act) | 特定商取引法に基づく表記 | Discover Nippon",
                      "Seller information for the Discover Nippon Pass, a pay-once pass for Japanese lessons. 特定商取引法に基づく表記。")
                 + '<section class="wrap legal-note"><h1><span data-lang="en">Legal notice</span><span data-lang="ja">特定商取引法に基づく表記</span></h1>'
                 '<p><span data-lang="en">Seller information under the Japanese Act on Specified Commercial Transactions.</span><span data-lang="ja">特定商取引法にもとづく、販売事業者の情報です。</span></p>'
                 f'<table class="legal-table"><tbody>{_rows}</tbody></table></section>\n' + FOOT)
    # Privacy policy (needed for the Google Play app, her pick 1-2). Says only what the site really does.
    def _sec(h_en, h_ja, p_en, p_ja):
        return (f'<h2><span data-lang="en">{h_en}</span><span data-lang="ja">{h_ja}</span></h2>'
                + "".join(f'<p><span data-lang="en">{a}</span><span data-lang="ja">{b}</span></p>' for a, b in zip(p_en, p_ja)))
    _priv = "".join([
        _sec("Who we are", "運営者",
             ["Discover Nippon (this website and the Discover Nippon app for Android) is run by Nihongo Michi, a sole proprietor in Japan. Contact: " + _mail + "."],
             ["Discover Nippon（このサイトとAndroid版アプリ）は、日本の個人事業 Nihongo Michi が運営しています。お問い合わせ：" + _mail + "。"]),
        _sec("What we collect", "集める情報",
             ["You do not need an account. We do not ask for your name, email address, location, contacts or photos, and we do not sell or share personal information.",
              "The app for Android shows this website inside the app. It collects nothing more than the website does."],
             ["アカウント登録は必要ありません。お名前・メールアドレス・位置情報・連絡先・写真などはお聞きしません。個人情報を売ったり、第三者に渡したりすることもありません。",
              "Android版アプリは、このサイトをアプリの中で表示しています。サイト以上の情報を集めることはありません。"]),
        _sec("What stays on your device", "端末に保存されるもの",
             ["Your language setting (English or Japanese), your lesson progress, the words you mark, your likes and your Discover Nippon Pass are saved only in your browser on your device (local storage). We cannot see them. You can delete them by clearing the site data in your browser or the app's storage."],
             ["表示言語（英語・日本語）、レッスンの進み具合、覚えた言葉の印、「いいね」、Discover Nippon パスは、お使いの端末のブラウザの中（ローカルストレージ）にだけ保存されます。運営者からは見えません。ブラウザのサイトデータ、またはアプリのストレージを消すと削除できます。"]),
        _sec("Counts without cookies", "Cookieを使わない集計",
             ["To see which pages are read, we may count visits with Cloudflare Web Analytics, which uses no cookies and does not identify you. If shared like counts are turned on, a like button sends only a count (no information about you) to Google Cloud Firestore."],
             ["どのページが読まれているかを知るため、Cloudflare Web Analytics で訪問数を数えることがあります。Cookieは使わず、個人を特定しません。「いいね」の数を共有する設定にした場合、「いいね」ボタンは数だけを Google Cloud Firestore に送ります（あなたの情報は送りません）。"]),
        _sec("Payments, newsletter and links", "お支払い・ニュースレター・リンク",
             ["The Discover Nippon Pass is paid on Stripe's page, and Stripe handles your payment details under its own privacy policy; we never see your card number. If you sign up for the newsletter, your email address is kept by Brevo, the newsletter service, only to send it, and you can stop it at any time. Shops and sites linked from here (some are affiliate links marked PR) have their own privacy policies."],
             ["Discover Nippon パスのお支払いは Stripe の画面で行い、お支払い情報は Stripe のプライバシーポリシーにもとづいて扱われます。カード番号が運営者に届くことはありません。ニュースレターに登録された場合、メールアドレスはニュースレターを送るためだけに配信サービスの Brevo が保管し、いつでも解除できます。このサイトからリンクしているお店やサイト（PRと表示したアフィリエイトリンクを含む）には、それぞれのプライバシーポリシーがあります。"]),
        _sec("Children", "お子さまについて",
             ["Discover Nippon is for learners of all ages, including children learning with their families. We do not knowingly collect personal information from anyone, including children."],
             ["Discover Nippon は、ご家族と一緒に学ぶお子さまを含め、どなたでも使える教材です。お子さまを含め、どなたの個人情報も意図して集めることはありません。"]),
        _sec("Changes and contact", "変更とお問い合わせ",
             ["If this policy changes, we will update this page and the date below. Questions: " + _mail + ".", "Last updated: January 2, 2027"],
             ["このポリシーを変えるときは、このページと下の日付を更新します。ご質問は " + _mail + " へどうぞ。", "最終更新日：2027年1月2日"]),
    ])
    with open(os.path.join(ROOT, "privacy.html"), "w", encoding="utf-8") as fh:
        fh.write(head("Privacy policy | プライバシーポリシー | Discover Nippon: Learn Japanese app",
                      "Privacy policy for Discover Nippon, the Learn Japanese website and Android app: no account, no personal data, progress saved on your device. プライバシーポリシー。")
                 + '<section class="wrap legal-note"><h1><span data-lang="en">Privacy policy</span><span data-lang="ja">プライバシーポリシー</span></h1>'
                 + _priv + '</section>\n' + FOOT)
    import conjunctions
    print(f"Built conjunctions page ({conjunctions.build(head, FOOT)} practices)")
    # The matcha (tip) button on every page, also the hand-made ones (home, seasons, journal ...).
    fl = _culture.float_html()
    mf = _culture.matcha_float()
    for fn in glob.glob(os.path.join(ROOT, "*.html")):
        with open(fn, encoding="utf-8") as fh:
            doc = fh.read()
        old = re.search(r'<div class="m-float.*?</div></div>\n', doc, re.S)
        # the newsletter box is only on the map page "Where in Japan" (her ask, 12-30)
        here = fl if os.path.basename(fn) == "japan-travel-guide.html" else mf   # everywhere else: the matcha box (her ask, 12-30)
        new = doc.replace(old.group(0), here) if old else doc.replace('<footer class="site-footer"', here + '<footer class="site-footer"', 1)
        new = new.replace("connect-src 'self';", "connect-src 'self' https://firestore.googleapis.com;")
        new = new.replace("form-action 'none'", "form-action https://*.sibforms.com")   # the newsletter box posts to Brevo
        # visitor counter (her ask, 1-2): Cloudflare Web Analytics, no cookies; on only when data/analytics.json has a token
        if "cloudflareinsights" not in new:
            new = re.sub(r"script-src 'self'(;| )", r"script-src 'self' https://static.cloudflareinsights.com\1", new, count=1)
            new = re.sub(r"connect-src 'self'( [^;]*)?;", lambda m: m.group(0)[:-1] + " https://cloudflareinsights.com;", new, count=1)
        # every link and button arrow is a plain ">" (her rule, 12-30); arrows inside lesson text stay
        for a, b2 in ((" →</a>", " &gt;</a>"), ("→</a>", "&gt;</a>"), (" ↗</a>", " &gt;</a>"), ("↗</a>", "&gt;</a>"),
                      ('<span aria-hidden="true">→</span>', '<span aria-hidden="true">&gt;</span>'), (" →</span></a>", " &gt;</span></a>")):
            new = new.replace(a, b2)
        if 'rel="manifest"' not in new:     # use the site as an app (her ask, 1-2)
            new = new.replace("</head>", '<link rel="manifest" href="manifest.webmanifest">\n<meta name="theme-color" content="#ffffff">\n<link rel="icon" href="assets/app/favicon-48.png" sizes="48x48">\n<link rel="apple-touch-icon" href="assets/app/apple-touch-icon.png">\n<meta name="apple-mobile-web-app-title" content="Nippon">\n' + "</head>", 1)
        if ("data-paid=" in new or "assets/js/conj.js" in new or os.path.basename(fn) in ("japanese-intermediate.html", "japanese-advanced.html", "japanese-beginner.html")) and "assets/js/paywall.js" not in new:   # pay-once pass for N3/N2 (her ask, 1-2)
            new = re.sub(r'(<script src="assets/js/app\.js[^"]*" defer></script>)', r'\1\n<script src="assets/js/paywall.js" defer></script>', new, count=1)
        if "m-float" in new and "assets/js/learn.js" not in new:     # the button needs learn.js
            new = re.sub(r'(<script src="assets/js/app\.js[^"]*" defer></script>)', r'\1\n<script src="assets/js/learn.js" defer></script>', new, count=1)
        if new != doc:
            with open(fn, "w", encoding="utf-8") as fh:
                fh.write(new)
    import materials
    materials.page(head, FOOT)
    # Learn Japanese pages: an opening animation (her asks, 12-30). Lessons by level keeps the kabuki rider;
    # the others show あいうえお, then お swells over the screen.
    ride = ('<div class="ride-cover" aria-hidden="true"></div>'
            '<img class="ride-bike" src="assets/guide/kabuki-rider.webp" alt="" aria-hidden="true">')
    kana = ('<div class="kana-cover" aria-hidden="true"><p class="kc-row">'
            + "".join(f'<span class="kc-l">{c}</span>' for c in "あいうえお") + '</p></div>')
    # Crafts page (her ask 12-31): 日本の手仕事 is written as if with a brush, then the page fades in.
    brush = ('<div class="brush-cover" aria-hidden="true"><p class="bc-t" lang="ja">'
             + "".join(f'<span class="bc-c">{c}</span>' for c in "日本の手仕事") + '</p></div>')
    # Crafts page: each best-selling craft gets the free photo found for it (data/item-queries.json "crafts").
    pf = os.path.join(ROOT, "data", "products.json")
    with open(pf, encoding="utf-8") as fh:
        prods = json.load(fh)
    before = json.dumps(prods, ensure_ascii=False)
    for pr in prods.get("products", []):
        x = item_photo("crafts", pr["id"])
        if x:
            pr["image"], pr["credit"], pr["credit_url"] = x["local"], f'{x["author"]}, {x["license"]}', x["page"]
    if json.dumps(prods, ensure_ascii=False) != before:
        with open(pf, "w", encoding="utf-8") as fh:
            json.dump(prods, fh, ensure_ascii=False, indent=1)
    for name in ("shop", "japanese-language", "learn-japanese-pdf", "japanese-0-class", "japanese-beginner", "japanese-intermediate",
                 "japanese-advanced", "japanese-for-kids", "japanese-culture", "book-creator", "wordwall", "journal", "japanese-conjunctions"):
        fn = os.path.join(ROOT, name + ".html")
        if not os.path.exists(fn):
            continue
        with open(fn, encoding="utf-8") as fh:
            doc = fh.read()
        old = doc
        # take out any earlier opening, then put in the right one
        doc = re.sub(r'\n?<div class="ride-cover"[^>]*></div><img class="ride-bike"[^>]*>', "", doc)
        doc = re.sub(r'\n?<div class="kana-cover".*?</p></div>', "", doc, flags=re.S)
        doc = re.sub(r'\n?<div class="brush-cover".*?</p></div>', "", doc, flags=re.S)
        doc = re.sub(r'<script src="assets/js/(ride|aiueo|brush)\.js[^"]*" defer></script>\n', "", doc)
        js = "brush" if name == "shop" else "ride"   # her choice (12-30): the kabuki rider on every Learn page; aiueo.js is kept but not used
        if js != "brush":   # the crafts page writes its own title in place, so it needs no cover
            doc = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + (ride if js == "ride" else kana), doc, count=1)
        doc = re.sub(r'<script src="assets/js/intro-gate\.js[^"]*"></script>\n', "", doc)
        doc = doc.replace("</head>", f'<script src="assets/js/intro-gate.js"></script>\n<script src="assets/js/{js}.js" defer></script>\n</head>', 1)
        if doc != old:
            with open(fn, "w", encoding="utf-8") as fh:
                fh.write(doc)
    import stamp_assets
    stamp_assets.stamp()
    print(f"Built {len(pages)} pages + japan-travel-guide.html")


if __name__ == "__main__":
    main()
