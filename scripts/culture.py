"""Japanese culture theme pages, rebuilt from the owner's own lesson pages
(content/culture/<slug>.json), so visitors stay on the site.

Used by build_pages.py:
  culture.index_blocks(blocks)  -> (blocks without the old outside links, card pictures)
  culture.grid(cards)           -> the theme cards (photo + level + title + short excerpt)
  culture.build(helpers, cards) -> writes culture-<slug>.html for every theme
"""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
esc = html.escape
NOTION_ID = re.compile(r"notion\.site/(?:[^?#]*-)?([0-9a-f]{32})")
LEVEL = re.compile(r"[（(]\s*(N[1-5])\s*[）)]")


def pages():
    out = []
    for f in glob.glob(os.path.join(ROOT, "content", "culture", "*.json")):
        with open(f, encoding="utf-8") as fh:
            out.append(json.load(fh))
    return sorted(out, key=lambda p: p.get("order", 999))


def by_id():
    out = {}
    for p in pages():
        out[p["notion_id"]] = p
        for other in p.get("also_notion_ids", []):     # the same lesson kept twice in Notion
            out[other] = p
    return out


def B(en, ja):
    return f'<span data-lang="en">{esc(en)}</span><span data-lang="ja">{esc(ja or en)}</span>'


def norm(s):
    s = LEVEL.sub("", s or "")
    return re.sub(r"[^a-z]", "", s.lower())


def index_blocks(blocks):
    """Take the theme links out of the culture page. Returns the blocks left and,
    for each theme found, the owner's picture that stood beside it and its level."""
    ids = by_id()
    titles = {norm(p["title_en"]): p["notion_id"] for p in ids.values()}
    titles.update({norm(p["slug"]): p["notion_id"] for p in ids.values()})
    cards = {}          # notion id -> {"img": src, "level": "N4", "seq": n}
    keep = [None] * len(blocks)
    seq = 0
    for i, b in enumerate(blocks):
        keep[i] = b
    i = 0
    while i < len(blocks):
        b = blocks[i]
        nid = None
        if "a" in b:
            m = NOTION_ID.search((b["a"] or {}).get("url", ""))
            nid = m.group(1) if m and m.group(1) in ids else None
            text = (b["a"] or {}).get("text", "")
        elif "h" in b and norm(b["h"]) in titles and i > 0 and "img" in blocks[i - 1]:
            nid = titles[norm(b["h"])]
            text = b["h"]
        if nid:
            keep[i] = None
            img = ""
            for back in (1, 2):
                j = i - back
                if j >= 0 and keep[j] is not None and "h" in blocks[j] and back == 1 and "a" in b:
                    keep[j] = None          # heading that only repeats the theme name
                    continue
                if j >= 0 and keep[j] is not None and "img" in blocks[j]:
                    img = (blocks[j]["img"] or {}).get("src", "")
                    keep[j] = None
                    break
            lv = LEVEL.search(text or "")
            if nid not in cards:
                seq += 1
                cards[nid] = {"img": img, "level": lv.group(1) if lv else "", "seq": seq}
            # a short line that only describes the theme belongs to the card now
            if i + 1 < len(blocks) and "p" in blocks[i + 1] and "This page introduces" in blocks[i + 1]["p"]:
                keep[i + 1] = None
                i += 1
        i += 1
    left = [b for b in keep if b is not None]
    left = [b for b in left if not ("h" in b and "Three Greatest Gardens" in b["h"])]   # the gardens are cards now
    # drop headings left with nothing under them
    tidy = []
    for k, b in enumerate(left):
        nxt = left[k + 1] if k + 1 < len(left) else None
        if "h" in b and (nxt is None or "h" in nxt) and not (nxt and norm(nxt["h"]).startswith(norm(b["h"]))):
            continue
        if "h" in b and nxt and "h" in nxt and norm(nxt["h"]).startswith(norm(b["h"])):
            continue        # "Dance Koshien" right above "Dance Koshien – A Cultural ..."
        tidy.append(b)
    return tidy, cards


def card_of(p, cards):
    for i in [p["notion_id"]] + p.get("also_notion_ids", []):
        if i in cards:
            return cards[i]
    return {}


def ordered(cards):
    ps = pages()
    first = sorted((p for p in ps if card_of(p, cards)), key=lambda p: card_of(p, cards)["seq"])
    rest = [p for p in ps if not card_of(p, cards)]
    return first + rest


def level(p, cards):
    return card_of(p, cards).get("level") or (p.get("level") if re.match(r"N[1-5]$", p.get("level") or "") else "")


def card_photo(p, cards, local_photo, item_photo):
    """The owner's own picture from the old culture page, else a free Commons photo."""
    src = local_photo(card_of(p, cards).get("img", ""))
    if src:
        return {"src": src, "alt": p["title_en"], "own": True}
    x = item_photo("culture", p["slug"])
    if x:
        return {"src": x["local"], "alt": x["en"], "alt_ja": x["ja"], "page": x["page"],
                "credit": f'{x["author"]}, {x["license"]}', "own": False}
    return None


LV_NAME = {"N5": ("Beginner", "初級"), "N4": ("Upper beginner", "初級後半"), "N3": ("Intermediate", "中級"),
           "N2": ("Upper intermediate", "中上級"), "N1": ("Advanced", "上級")}


def grid(cards, local_photo, item_photo):
    ps = ordered(cards)
    levels = sorted({level(p, cards) for p in ps if level(p, cards)}, reverse=True)
    out = ['<section class="cx-hero"><p class="eyebrow">Japanese culture · 日本の文化 · Learn Japanese</p>'
           f'<h1 class="cx-title">{B("Japanese culture,", "日本の文化を、")}<br>{B("in easy Japanese.", "やさしい日本語で。")}</h1>'
           f'<p class="lead">{B("Short lessons on traditions, food, places and everyday life in Japan, with romaji and English under every line. For beginner to intermediate learners (JLPT N5–N3).", "日本の伝統・食べもの・場所・暮らしを、一文ずつローマ字と英語つきで読む短いレッスン。初級から中級（JLPT N5〜N3）向けです。")}</p>'
           f'<ul class="mx-stats"><li><b>{len(ps)}</b> {B("lessons", "レッスン")}</li><li><b>N5–N3</b> {B("levels", "レベル")}</li>'
           f'<li><b>3</b> {B("languages on every line", "つの表記（日本語・ローマ字・英語）")}</li>'
           f'<li class="progress-stat" hidden><b><span class="learned-n">0</span>/{len(ps)}</b> {B("learned on this device", "この端末で学習済み")}</li></ul></section>\n'
           f'<section class="level-pick"><h2>{B("Choose your level", "レベルを選ぶ")}</h2><div class="level-grid">'
           + "".join(f'<button type="button" class="chip level" data-filter="{esc(lv.lower())}"><b>{esc(lv)}</b>'
                     f'<span>{B(LV_NAME.get(lv, ("", ""))[0], LV_NAME.get(lv, ("", ""))[1])}</span></button>' for lv in levels)
           + f'<button type="button" class="chip level on" data-filter="all"><b>{B("All", "すべて")}</b><span>{B("Every lesson", "全レッスン")}</span></button>'
           '</div></section>\n'
           '<div class="filterbar" role="group" aria-label="Show"><div class="filterbar-in">' +
           f'<label class="search"><span class="sr-only">Search</span><input type="search" placeholder="Search: tea, ninja, sushi…" data-search-input></label>'
           '</div></div>\n<div class="bento culture-bento" data-filter-list>']
    for n, p in enumerate(ps):
        ph = card_photo(p, cards, local_photo, item_photo)
        thumb = (f'<img src="{esc(ph["src"])}" alt="{esc(ph["alt"])}" loading="lazy" referrerpolicy="no-referrer">' if ph
                 else f'<span class="placeholder">{esc(p["title_en"])}</span>')
        lv = level(p, cards)
        big = n % 7 == 0
        search = f'{p["title_en"]} {p["title_ja"]} {p.get("excerpt_en", "")} {p.get("excerpt_ja", "")}'.lower()
        out.append(f'<div class="cwrap reveal{" big" if big else ""}" data-tags="{esc(lv.lower())}" data-search="{esc(search)}" data-slug="{esc(p["slug"])}" style="--d:{(n % 3) * 70}ms">'
                   f'<a class="card culture-card{" big" if big else ""}" href="culture-{esc(p["slug"])}.html"><div class="thumb">{thumb}'
                   + (f'<span class="lv-pill">{esc(lv)}</span>' if lv else "") + '<span class="done-pill" hidden>✓</span></div>'
                   f'<div class="meta"><h3 class="name">{B(p["title_en"], p["title_ja"])}</h3>'
                   f'<p class="sub">{B(p.get("excerpt_en", ""), p.get("excerpt_ja", ""))}</p>'
                   f'<span class="more">{B("Read the lesson", "レッスンを読む")} →</span></div></a>'
                   f'<label class="pick"><input type="checkbox" value="{esc(p["slug"])}"> {B("Add to print", "印刷に追加")}</label></div>')
    out.append('</div><p class="empty-note" hidden>Nothing matches. Try another word.</p>\n')
    out.append(f'<div class="print-bar" hidden><span class="n">0</span> {B("selected", "件えらび中")}'
               f'<a class="btn-buy" href="culture-print.html">{B("Print / PDF", "まとめて印刷・PDF")} →</a>'
               f'<button type="button" class="clear">{B("Clear", "解除")}</button></div>\n')
    out.append(support_box())
    return "".join(out)


def queries():
    """Free-photo searches for data/item-queries.json: a card photo for themes with no
    picture of the owner's, and up to two photos inside each theme page."""
    q = {"culture": {}}
    for p in pages():
        if p.get("photo_query"):
            q["culture"][p["slug"]] = {"q": p["photo_query"], "en": p.get("photo_label_en") or p["title_en"],
                                       "ja": p.get("photo_label_ja") or p["title_ja"]}
        n = 0
        for b in p["blocks"]:
            if b["t"] == "image" and b.get("photo_query") and n < 2:
                n += 1
                q.setdefault("culture-" + p["slug"], {})[f"img{n}"] = {
                    "q": b["photo_query"], "en": b.get("desc_en") or p["title_en"], "ja": b.get("desc_ja") or p["title_ja"]}
    return q


def _rich(t):
    t = esc(t or "")
    return t.replace("\n", "<br>")


def page_html(p, cards, prev, nxt, h):
    """h: helpers from build_pages (head, FOOT, local_photo, item_photo, item_figure, yt)."""
    lv = level(p, cards)
    title = f'{p["title_en"]}: Japanese Culture in Easy Japanese | {p["title_ja"]}'
    desc = f'{p.get("seo_en", "")} {p.get("seo_ja", "")}'.strip()
    out = [h["head"](title, desc)]
    ph = card_photo(p, cards, h["local_photo"], h["item_photo"])
    if ph:
        out.append(f'<section class="hero hero-page"><figure><img src="{esc(ph["src"])}" alt="{esc(ph["alt"])}" fetchpriority="high" referrerpolicy="no-referrer"></figure>'
                   f'<div class="caption"><h1>{B(p["title_en"], p["title_ja"])}</h1></div></section>\n')
    out.append('<div class="wrap"><article class="prose article culture">\n')
    if ph and not ph["own"]:
        out.append(f'<p class="credit photo-credit">{B("Photo", "写真")}: <a href="{esc(ph["page"])}" target="_blank" rel="noopener noreferrer">{esc(ph["credit"])}</a>, via Wikimedia Commons</p>\n')
    eb = "Japanese culture" + (f" · JLPT {lv}" if lv else "")
    out.append(f'<p class="eyebrow">{B(eb, "日本の文化" + (f" · {lv}" if lv else ""))}</p>\n')
    if not ph:
        out.append(f'<h1 class="page-title">{B(p["title_en"], p["title_ja"])}</h1>\n')
    out.append(f'<p class="lead">{B(p.get("excerpt_en", ""), p.get("excerpt_ja", ""))}</p>\n')
    lines = [b for b in p["blocks"] if b["t"] == "line" and b.get("ja") and b.get("en")]
    out.append(f'<div class="lesson-tools no-print" data-slug="{esc(p["slug"])}">'
               f'<button type="button" class="tool" data-act="print">{B("Print / PDF", "印刷・PDF")}</button>'
               + (f'<button type="button" class="tool" data-act="cards">{B("Flashcards", "フラッシュカード")}</button>'
                  f'<button type="button" class="tool" data-act="quiz">{B("Quick quiz", "小テスト")}</button>' if len(lines) >= 4 else "")
               + f'<button type="button" class="tool learned" data-act="learned" aria-pressed="false">{B("Mark as learned", "学習済みにする")}</button>'
               '</div>\n')
    ids = by_id()
    n_img = 0
    for b in p["blocks"]:
        t = b["t"]
        if t in ("h2", "h3"):
            out.append(f'<{t}>{_rich(b["text"])}</{t}>\n')
        elif t == "line":
            parts = []
            if b.get("ja"):
                parts.append(f'<p class="ja" lang="ja">{_rich(b["ja"])}</p>')
            if b.get("romaji"):
                parts.append(f'<p class="romaji">{_rich(b["romaji"])}</p>')
            if b.get("en"):
                parts.append(f'<p class="en">{_rich(b["en"])}</p>')
            if parts:
                out.append('<div class="jline">' + "".join(parts) + "</div>\n")
        elif t == "p":
            s = _rich(b.get("text"))
            if not s:
                continue
            st = b.get("style")
            s = f"<strong>{s}</strong>" if st == "bold" else f"<em>{s}</em>" if st == "italic" else s
            out.append(f"<p>{s}</p>\n")
        elif t == "list":
            tag = "ol" if b.get("ordered") else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{_rich(i)}</li>" for i in b.get("items", [])) + f"</{tag}>\n")
        elif t == "table":
            rows = b.get("rows") or []
            if rows:
                body = "".join("<tr>" + "".join(f"<td>{_rich(c)}</td>" for c in r) + "</tr>" for r in rows)
                out.append(f'<div class="table-wrap"><table>{body}</table></div>\n')
        elif t == "hr":
            out.append("<hr>\n")
        elif t == "youtube":
            v = h["yt"](b.get("url", ""))
            if v:
                out.append(f'<div class="video"><iframe src="{esc(v)}" title="YouTube video" loading="lazy" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>\n')
        elif t == "link":
            url = b.get("url", "")
            if url.startswith("https://") and "notion." not in url:
                out.append(f'<ul class="link-list"><li><a class="btn-out" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{_rich(b.get("text") or url)} ↗</a></li></ul>\n')
        elif t == "notion_ref":
            q = ids.get(b.get("notion_id"))
            if q:
                out.append(f'<ul class="link-list"><li><a href="culture-{esc(q["slug"])}.html">{B(q["title_en"], q["title_ja"])} →</a></li></ul>\n')
        elif t == "image" and b.get("photo_query") and n_img < 2:
            n_img += 1
            x = h["item_photo"]("culture-" + p["slug"], f"img{n_img}")
            if x:
                out.append(h["item_figure"](x))
    out.append(worksheet(p, lines))
    out.append(support_box())
    nav = ['<nav class="culture-nav">']
    if prev:
        nav.append(f'<a href="culture-{esc(prev["slug"])}.html">← {B(prev["title_en"], prev["title_ja"])}</a>')
    nav.append(f'<a class="all" href="japanese-culture.html">{B("All Japanese culture lessons", "日本の文化のレッスン一覧")}</a>')
    if nxt:
        nav.append(f'<a href="culture-{esc(nxt["slug"])}.html">{B(nxt["title_en"], nxt["title_ja"])} →</a>')
    nav.append("</nav>\n")
    out.append("".join(nav))
    out.append("</article></div>\n")
    out.append(h["FOOT"])
    return "".join(out)


SITE = "https://nanaatu1372-lab.github.io/discover-japan/"


def qr_svg(url):
    try:
        import segno
    except Exception:
        return ""
    import io
    buf = io.BytesIO()
    segno.make(url, error="m").save(buf, kind="svg", scale=3, border=1, xmldecl=False, svgns=True, nl=False)
    return buf.getvalue().decode("utf-8")


def worksheet(p, lines):
    """Printed only: a worksheet for class, with a QR code to the page's quiz."""
    if not lines:
        return ""
    pick = lines[:10]
    rows = "".join(f'<li><p class="ja" lang="ja">{_rich(b["ja"])}</p><p class="write">______________________________________________</p></li>' for b in pick)
    keys = "".join(f'<li>{_rich(b["en"])}</li>' for b in pick)
    qr = qr_svg(f'{SITE}culture-{p["slug"]}.html#practice')
    return ('<section class="worksheet print-only">'
            f'<h2>Worksheet · {esc(p["title_en"])} / {esc(p["title_ja"])}</h2>'
            '<p class="ws-meta">Name: ____________________ &nbsp; Date: ____________</p>'
            '<p><strong>Write the meaning in English (or your language).</strong></p>'
            f'<ol class="ws-lines">{rows}</ol>'
            + (f'<div class="ws-qr">{qr}<p>Scan for flashcards and the quiz on your phone.</p></div>' if qr else "")
            + f'<div class="ws-key"><p><strong>Answers</strong></p><ol>{keys}</ol></div>'
            '<p class="ws-foot">Discover Nippon · Japanese culture in easy Japanese</p></section>\n')


def build(cards, h):
    ps = ordered(cards)
    for i, p in enumerate(ps):
        doc = page_html(p, cards, ps[i - 1] if i else None, ps[i + 1] if i + 1 < len(ps) else None, h)
        with open(os.path.join(ROOT, f'culture-{p["slug"]}.html'), "w", encoding="utf-8") as f:
            f.write(doc)
    titles = {p["slug"]: [p["title_en"], p["title_ja"]] for p in ps}
    doc = (h["head"]("Print Japanese culture lessons (PDF) | 日本文化レッスンを印刷", "Print several Japanese culture lessons together as one PDF. 日本文化のレッスンをまとめて印刷・PDF保存。")
           + '<main id="main" class="wrap"><article class="prose article print-pack" data-titles=\'' + esc(json.dumps(titles, ensure_ascii=False)) + '\'>'
           f'<p class="eyebrow no-print">{B("Japanese culture · Print", "日本文化・印刷")}</p>'
           f'<h1 class="no-print">{B("Your print pack", "印刷セット")}</h1>'
           f'<p class="lead no-print">{B("Your chosen lessons are below. Press Print, then choose “Save as PDF” to keep a file.", "選んだレッスンが下に並びます。「印刷」を押し、保存先で「PDFに保存」を選ぶとファイルになります。")}</p>'
           f'<div class="lesson-tools no-print"><button type="button" class="tool" data-act="print">{B("Print / PDF", "印刷・PDF")}</button>'
           f'<label class="tool"><input type="checkbox" data-ws checked> {B("Add worksheets", "ワークシートも入れる")}</label>'
           f'<a class="tool" href="japanese-culture.html">{B("Back to all lessons", "一覧にもどる")}</a></div>'
           f'<div data-pack><p class="empty-note">{B("No lessons chosen yet. Tick “Add to print” on the lesson list.", "まだ選ばれていません。一覧で「印刷に追加」にチェックを入れてください。")}</p></div>'
           '</article></main>' + h["FOOT"])
    with open(os.path.join(ROOT, "culture-print.html"), "w", encoding="utf-8") as f:
        f.write(doc)
    return len(ps)


def _cup(i):
    return (f'<svg class="cup c{i}" viewBox="0 0 64 64" aria-hidden="true">'
            f'<defs><clipPath id="cupclip{i}"><path d="M12 18h34l-4 34a6 6 0 0 1-6 5H22a6 6 0 0 1-6-5z"/></clipPath></defs>'
            f'<g clip-path="url(#cupclip{i})"><rect class="fill" x="8" y="18" width="44" height="40"/></g>'
            f'<path d="M12 18h34l-4 34a6 6 0 0 1-6 5H22a6 6 0 0 1-6-5z" fill="none" stroke="#111" stroke-width="2.5"/>'
            f'<path d="M45 26h4a6 6 0 0 1 0 12h-5" fill="none" stroke="#111" stroke-width="2.5"/>'
            f'<path class="steam" d="M24 12c-2-3 2-5 0-8M32 12c-2-3 2-5 0-8" fill="none" stroke="#bbb" stroke-width="2" stroke-linecap="round"/></svg>')


def support_box():
    """A small, light-hearted tip box. The link is in data/support.json."""
    try:
        cfg = json.load(open(os.path.join(ROOT, "data", "support.json"), encoding="utf-8"))
    except Exception:
        return ""
    url = cfg.get("url", "")
    if not url.startswith("https://"):
        return ""
    page = ('<svg class="newpage" viewBox="0 0 64 64" aria-hidden="true"><path d="M16 6h22l12 12v40H16z" fill="#fff" stroke="#111" stroke-width="2.5"/>'
            '<path d="M38 6v12h12" fill="none" stroke="#111" stroke-width="2.5"/><circle cx="33" cy="36" r="7" fill="#bc002d"/></svg>')
    return ('<aside class="support reveal" id="support" aria-label="Support this site">'
            f'<div class="support-art">{_cup(1)}{_cup(2)}{_cup(3)}<span class="eq">=</span>{page}<span class="plus">+1</span></div>'
            '<div class="support-text">'
            f'<p class="eyebrow">{B("Enjoyed this page?", "このページが役に立ったら")}</p>'
            f'<h2>{B("3 coffees (about $15) = 1 new culture page.", "コーヒー3杯（約15ドル）で、新しいページが1つ。")}</h2>'
            f'<p>{B("This site is free for everyone. If it helped you, a coffee helps us write the next lesson.", "このサイトはだれでも無料で使えます。応援していただくと、次のレッスンを書く力になります。")}</p>'
            f'<p class="joke">{B("The kappa on our team promises not to spend it on cucumbers. 🥒", "チームのカッパは、きゅうりに使わないと約束しています。🥒")}</p>'
            f'<a class="btn-buy" href="{esc(url)}" target="_blank" rel="noopener">{B("Buy us a coffee", "コーヒーで応援する")} <span aria-hidden="true">→</span></a>'
            f'<p class="support-note">{B("Pay what you like, once. Secure checkout on " + cfg.get("provider", "") + ".", "金額は自由、1回だけです。お支払いは" + cfg.get("provider", "") + "の安全な画面で行います。")}</p>'
            '</div></aside>\n')
