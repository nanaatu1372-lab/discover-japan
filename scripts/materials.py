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
    return f"${v}" if v else ""


def card(cfg, it, f, n):
    p = it["p"]
    url = f'{cfg["shop"]}/l/{p}'
    cover = f.get("local") if f.get("local") and os.path.exists(os.path.join(ROOT, f["local"])) else ""
    thumb = (f'<img src="{esc(cover)}" alt="Cover of {esc(it["title"])}" loading="lazy">' if cover
             else f'<span class="placeholder">{esc(it["title"])}</span>')
    pr = price_label(p, f)
    btn = "Get it free" if pr == "Free" else "Buy on Gumroad"
    more = inside(f.get("desc", ""))
    more_html = f'<details class="inside"><summary>What’s inside</summary><p>{esc(more)}</p></details>' if more else ""
    return (f'<article class="product reveal" style="--d:{(n % 3) * 90}ms">'
            f'<a class="cover" href="{esc(url)}" target="_blank" rel="noopener">{thumb}</a>'
            f'<div class="pbody"><p class="ptag">{esc(it.get("tag", ""))}</p>'
            f'<h3><a href="{esc(url)}" target="_blank" rel="noopener">{esc(it["title"])}</a></h3>'
            f'<p class="pblurb">{esc(it.get("blurb", ""))}</p>{more_html}'
            f'<div class="pbuy"><span class="price">{esc(pr)}</span>'
            f'<a class="btn-buy" href="{esc(url)}" target="_blank" rel="noopener">{btn} <span aria-hidden="true">→</span></a></div>'
            f'</div></article>')


def page(head, FOOT):
    cfg, found = load()
    out = [head("Japanese Learning PDFs & Workbooks: JLPT N5–N1, Kids, Travel, Manga and Kaigo",
                "Printable Japanese learning PDFs and workbooks by a Japanese teacher: JLPT N5–N1 textbooks, kids workbooks, "
                "travel phrasebook, manga Japanese and care-work (kaigo) Japanese. 日本語教材 PDF ワークブック JLPT")]
    out.append('<div class="wrap materials">'
               '<section class="mat-intro reveal"><p class="eyebrow">Learn Japanese · Japanese learning materials · 日本語教材</p>'
               '<h1>Japanese learning PDFs and workbooks</h1>'
               '<p class="lead">Printable Japanese textbooks and workbooks made by a Japanese teacher with 20 years of experience: '
               'JLPT N5 to N1, workbooks for kids, travel and manga Japanese, and Japanese for care workers. '
               'Every item opens on Gumroad, where you can see the full description and buy it safely.</p>'
               '<nav class="mat-jump" aria-label="Categories">'
               + "".join(f'<a href="#{esc(g["key"])}">{esc(g["en"])}</a>' for g in cfg["groups"]) +
               '</nav></section>\n')
    for g in cfg["groups"]:
        out.append(f'<section class="mat-group" id="{esc(g["key"])}"><h2 class="reveal">{esc(g["en"])}</h2><div class="products">')
        out.extend(card(cfg, it, found.get(it["p"], {}), n) for n, it in enumerate(g["items"]))
        out.append("</div></section>\n")
    out.append('<p class="mat-note">Sold through Gumroad, which handles payment and sends the download link by email. '
               'Prices are in US dollars; Gumroad may show them in your own currency.</p></div>\n')
    out.append(FOOT)
    with open(os.path.join(ROOT, "learn-japanese-pdf.html"), "w", encoding="utf-8") as f:
        f.write("".join(out))
