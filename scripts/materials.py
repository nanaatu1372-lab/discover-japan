"""Japanese learning materials page (learn-japanese-pdf.html): the owner's products
on Gumroad, with cover, what is inside, price and a button to buy on Gumroad.
English and Japanese (the language switch shows one). Data: data/gumroad.json (+ gumroad-found.json)."""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
esc = html.escape


def B(en, ja):
    return f'<span data-lang="en">{esc(en)}</span><span data-lang="ja">{esc(ja)}</span>'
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
    btn = B("Get it free", "無料で受け取る") if pr == "Free" else B("Buy on Gumroad", "Gumroadで買う")
    more = inside(f.get("desc", ""))
    more_html = f'<details class="inside"><summary>{B("What’s inside", "中身（英語）")}</summary><p>{esc(more)}</p></details>' if more else ""
    tags = " ".join([key] + it.get("lv", []) + (["free"] if pr == "Free" else []))
    search = f'{it["title"]} {it.get("tag", "")} {it.get("blurb", "")} {it.get("tag_ja", "")} {it.get("blurb_ja", "")}'.lower()
    return (f'<article class="product reveal{" big" if big else ""}" data-tags="{esc(tags)}" data-search="{esc(search)}" style="--d:{(n % 3) * 80}ms">'
            f'<a class="cover" href="{esc(url)}" target="_blank" rel="noopener">{thumb}'
            f'<span class="price-pill{" free" if pr == "Free" else ""}">{B("Free", "無料") if pr == "Free" else esc(pr)}</span></a>'
            f'<div class="pbody"><p class="ptag">{B(it.get("tag", ""), it.get("tag_ja") or it.get("tag", ""))}</p>'
            f'<h3><a href="{esc(url)}" target="_blank" rel="noopener">{esc(it["title"])}</a></h3>'
            f'<p class="pblurb">{B(it.get("blurb", ""), it.get("blurb_ja") or it.get("blurb", ""))}</p>{more_html}'
            f'<a class="btn-buy" href="{esc(url)}" target="_blank" rel="noopener">{btn} <span aria-hidden="true">&gt;</span></a>'
            f'</div></article>')


def page(head, FOOT):
    cfg, found = load()
    items = [(g, it) for g in cfg["groups"] for it in g["items"]]
    out = [head("Japanese Textbooks & Workbooks (PDF): JLPT N5–N1, Kids, Travel, Manga and Kaigo | 日本語の教科書・ワークブック",
                "Printable Japanese textbooks and workbooks (PDF) by a Japanese teacher: JLPT N5–N1 textbooks, kids workbooks, "
                "travel phrasebook, manga Japanese and care-work (kaigo) Japanese. 日本語の教科書 ワークブック 日本語教材 PDF JLPT Japanese textbook Japanese workbook")]
    covers = [(it, cover_of(found.get(it["p"], {}))) for g, it in items]
    covers = [(it, c) for it, c in covers if c]
    out.append('<div class="materials">'
               '<section class="mx-hero"><div class="wrap">'
               f'<p class="eyebrow">{B("Learn Japanese · Japanese textbooks & workbooks (PDF)", "日本語を学ぶ · 日本語の教科書・ワークブック（PDF）")}</p>'
               '<h1 class="mx-title"><span data-lang="en">Learn Japanese<br>with books made<br>by a teacher.</span><span data-lang="ja">日本語教師が<br>つくった本で<br>日本語を学ぶ。</span></h1>'
               f'<p class="lead">{B("Printable Japanese textbooks and workbooks from a Japanese teacher with 20 years of experience: JLPT N5 to N1, workbooks for kids, travel and manga Japanese, and Japanese for care workers.", "日本語教師歴20年の教師がつくった、印刷して使える日本語の教科書とワークブック。JLPT N5〜N1、子ども向けワークブック、旅行とマンガの日本語、介護の日本語があります。")}</p>'
               f'<ul class="mx-stats"><li><b>{len(items)}</b> {B("titles", "タイトル")}</li><li><b>N5–N1</b> {B("JLPT levels", "JLPTレベル")}</li>'
               f'<li><b>2</b> {B("free samples", "無料サンプル")}</li><li><b>PDF</b> {B("print at home", "家で印刷")}</li></ul></div>')
    if len(covers) >= 4:
        row = "".join(f'<a href="{esc(cfg["shop"])}/l/{esc(it["p"])}" target="_blank" rel="noopener" tabindex="-1">'
                      f'<img src="{esc(c)}" alt="" loading="lazy"></a>' for it, c in covers)
        out.append(f'<div class="marquee" aria-hidden="true"><div class="marquee-track">{row}{row}</div></div>')
    out.append('</section>\n')
    levels = [("n5", "N5", "N5", "Beginner", "初級"), ("n4", "N4", "N4", "Upper beginner", "初級の後半"), ("n3", "N3", "N3", "Intermediate", "中級"),
              ("n2", "N2", "N2", "Upper intermediate", "中上級"), ("n1", "N1", "N1", "Advanced", "上級"), ("kids", "Kids", "子ども", "Ages 1–15", "1〜15歳")]
    out.append(f'<section class="wrap level-pick"><h2>{B("Choose your level", "レベルを選ぶ")}</h2><div class="level-grid">'
               + "".join(f'<button type="button" class="chip level" data-filter="{k}"><b>{B(a, aj)}</b><span>{B(b, bj)}</span></button>'
                         for k, a, aj, b, bj in levels)
               + f'<button type="button" class="chip level on" data-filter="all"><b>{B("All", "すべて")}</b><span>{B("Every title", "全タイトル")}</span></button>'
               '</div></section>\n')
    out.append('<div class="filterbar" role="group" aria-label="Show"><div class="wrap filterbar-in">'
               + "".join(f'<button type="button" class="chip" data-filter="{esc(g["key"])}">{B(g["en"].split(":")[0], (g.get("ja") or g["en"]).split("：")[0])}</button>'
                         for g in cfg["groups"] if g["key"] != "free")
               + '<button type="button" class="chip" data-filter="free"><span data-lang="en">Free</span><span data-lang="ja">無料</span></button>'
               '<label class="search"><span class="sr-only">Search / 検索</span><input type="search" placeholder="Search / 検索: N4, kids, 旅行…" data-search-input></label>'
               '</div></div>\n')
    out.append('<div class="wrap"><div class="bento" data-filter-list>')
    n = 0
    for g in cfg["groups"]:
        for i, it in enumerate(g["items"]):
            out.append(card(cfg, it, found.get(it["p"], {}), n, g["key"], big=(i == 0 and g["key"] in ("free", "kappa-tengu", "kids"))))
            n += 1
    out.append(f'</div><p class="empty-note" hidden>{B("Nothing matches. Try another word.", "見つかりませんでした。別のことばで探してください。")}</p>'
               f'<p class="mat-note">{B("Sold through Gumroad, which handles payment and sends the download link by email. Prices are in US dollars; Gumroad may show them in your own currency.", "販売はGumroadです。支払いの手続きと、ダウンロード用リンクのメールはGumroadが行います。価格は米ドルで、Gumroadではお住まいの国の通貨で表示されることがあります。")}</p></div></div>\n')
    out.append(FOOT)
    with open(os.path.join(ROOT, "learn-japanese-pdf.html"), "w", encoding="utf-8") as f:
        f.write("".join(out))
