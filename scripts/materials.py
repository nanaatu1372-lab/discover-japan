"""Japanese learning materials page (learn-japanese-pdf.html): the owner's products
on Gumroad, with cover, what is inside, price and a button to buy on Gumroad.
Shown in English (the owner's wish). Data: data/gumroad.json (+ gumroad-found.json)."""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
esc = html.escape
PRICE = {"jmxscj": "0+", "wfqhlo": "0+", "uejvu": "15", "uhhxnu": "15", "idlyhh": "15", "ixgvyz": "15", "meiycr": "15",
         "flxfcl": "5", "tcoxee": "10", "xktkbm": "25", "hajimete-nurie-1sai": "6.02", "abuje": "6", "dzpatp": "8",
         "ntdwbe": "4", "tvaqqy": "15", "asedlq": "5", "qenmv": "12.16", "pphcye": "19", "zyckve": "39", "snwgr": "3.07",
         "dajdueq": "3.50", "xeahtj": "1.84+"}
JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
SALE = re.compile(r"\b(code|coupon|launch\d*|discount|sale)\b|%\s*off|\boff\b|https?://|\.gumroad\.com", re.I)


def load():
    cfg = json.load(open(os.path.join(ROOT, "data", "gumroad.json"), encoding="utf-8"))
    try:
        found = json.load(open(os.path.join(ROOT, "data", "gumroad-found.json"), encoding="utf-8"))
    except Exception:
        found = {}
    return cfg, found


def inside(desc):
    """English sentences from the Gumroad description, without codes, sales or links."""
    out = []
    for s in re.split(r"(?<=[.!?])\s+", desc or ""):
        s = s.strip()
        if not s or JP.search(s) or SALE.search(s) or len(s) < 12:
            continue
        out.append(s)
        if sum(len(x) for x in out) > 260:
            break
    return " ".join(out)


def price_label(p, f):
    v = (f.get("price") or "").strip() if (f.get("currency") or "").lower() in ("", "usd") else ""
    v = v or PRICE.get(p, "")
    if v in ("0", "0+", "0.0"):
        return "Free"
    plus = "+" if v.endswith("+") else ""
    try:
        n = float(v.rstrip("+"))
        v = (f"{n:.0f}" if n == int(n) else f"{n:.2f}") + plus
    except ValueError:
        pass
    return f"${v}" if v else ""


def cover_of(f):
    return f.get("local") if f.get("local") and os.path.exists(os.path.join(ROOT, f["local"])) else ""


def card(cfg, it, f, n, key, big=False):
    p = it["p"]
    url = f'{cfg["shop"]}/l/{p}'
    cover = cover_of(f)
    thumb = (f'<img src="{esc(cover)}" alt="Cover of {esc(it["title"])}" loading="lazy">' if cover
             else f'<span class="placeholder">{esc(it["title"])}</span>')
    pr = price_label(p, f)
    btn = "Get it free" if pr == "Free" else "Buy on Gumroad"
    more = inside(f.get("desc", ""))
    more_html = f'<details class="inside"><summary>What’s inside</summary><p>{esc(more)}</p></details>' if more else ""
    tags = " ".join([key] + it.get("lv", []) + (["free"] if pr == "Free" else []))
    search = f'{it["title"]} {it.get("tag", "")} {it.get("blurb", "")}'.lower()
    return (f'<article class="product reveal{" big" if big else ""}" data-tags="{esc(tags)}" data-search="{esc(search)}" style="--d:{(n % 3) * 80}ms">'
            f'<a class="cover" href="{esc(url)}" target="_blank" rel="noopener">{thumb}'
            f'<span class="price-pill{" free" if pr == "Free" else ""}">{esc(pr)}</span></a>'
            f'<div class="pbody"><p class="ptag">{esc(it.get("tag", ""))}</p>'
            f'<h3><a href="{esc(url)}" target="_blank" rel="noopener">{esc(it["title"])}</a></h3>'
            f'<p class="pblurb">{esc(it.get("blurb", ""))}</p>{more_html}'
            f'<a class="btn-buy" href="{esc(url)}" target="_blank" rel="noopener">{btn} <span aria-hidden="true">&gt;</span></a>'
            f'</div></article>')


def page(head, FOOT):
    cfg, found = load()
    items = [(g, it) for g in cfg["groups"] for it in g["items"]]
    out = [head("Japanese Learning PDFs & Workbooks: JLPT N5–N1, Kids, Travel, Manga and Kaigo",
                "Printable Japanese learning PDFs and workbooks by a Japanese teacher: JLPT N5–N1 textbooks, kids workbooks, "
                "travel phrasebook, manga Japanese and care-work (kaigo) Japanese. 日本語教材 PDF ワークブック JLPT")]
    covers = [(it, cover_of(found.get(it["p"], {}))) for g, it in items]
    covers = [(it, c) for it, c in covers if c]
    out.append('<div class="materials">'
               '<section class="mx-hero"><div class="wrap">'
               '<p class="eyebrow">Learn Japanese · Japanese learning materials · 日本語教材</p>'
               '<h1 class="mx-title">Learn Japanese<br>with books made<br>by a teacher.</h1>'
               '<p class="lead">Printable Japanese textbooks and workbooks from a Japanese teacher with 20 years of experience: '
               'JLPT N5 to N1, workbooks for kids, travel and manga Japanese, and Japanese for care workers.</p>'
               f'<ul class="mx-stats"><li><b>{len(items)}</b> titles</li><li><b>N5–N1</b> JLPT levels</li>'
               '<li><b>2</b> free samples</li><li><b>PDF</b> print at home</li></ul></div>')
    if len(covers) >= 4:
        row = "".join(f'<a href="{esc(cfg["shop"])}/l/{esc(it["p"])}" target="_blank" rel="noopener" tabindex="-1">'
                      f'<img src="{esc(c)}" alt="" loading="lazy"></a>' for it, c in covers)
        out.append(f'<div class="marquee" aria-hidden="true"><div class="marquee-track">{row}{row}</div></div>')
    out.append('</section>\n')
    levels = [("n5", "N5", "Beginner"), ("n4", "N4", "Upper beginner"), ("n3", "N3", "Intermediate"),
              ("n2", "N2", "Upper intermediate"), ("n1", "N1", "Advanced"), ("kids", "Kids", "Ages 1–15")]
    out.append('<section class="wrap level-pick"><h2>Choose your level</h2><div class="level-grid">'
               + "".join(f'<button type="button" class="chip level" data-filter="{k}"><b>{esc(a)}</b><span>{esc(b)}</span></button>'
                         for k, a, b in levels)
               + '<button type="button" class="chip level on" data-filter="all"><b>All</b><span>Every title</span></button>'
               '</div></section>\n')
    out.append('<div class="filterbar" role="group" aria-label="Show"><div class="wrap filterbar-in">'
               + "".join(f'<button type="button" class="chip" data-filter="{esc(g["key"])}">{esc(g["en"].split(":")[0])}</button>'
                         for g in cfg["groups"] if g["key"] != "free")
               + '<button type="button" class="chip" data-filter="free">Free</button>'
               '<label class="search"><span class="sr-only">Search</span><input type="search" placeholder="Search: JLPT N4, kids, travel…" data-search-input></label>'
               '</div></div>\n')
    out.append('<div class="wrap"><div class="bento" data-filter-list>')
    n = 0
    for g in cfg["groups"]:
        for i, it in enumerate(g["items"]):
            out.append(card(cfg, it, found.get(it["p"], {}), n, g["key"], big=(i == 0 and g["key"] in ("free", "kappa-tengu", "kids"))))
            n += 1
    out.append('</div><p class="empty-note" hidden>Nothing matches. Try another word.</p>'
               '<p class="mat-note">Sold through Gumroad, which handles payment and sends the download link by email. '
               'Prices are in US dollars; Gumroad may show them in your own currency.</p></div></div>\n')
    out.append(FOOT)
    with open(os.path.join(ROOT, "learn-japanese-pdf.html"), "w", encoding="utf-8") as f:
        f.write("".join(out))
