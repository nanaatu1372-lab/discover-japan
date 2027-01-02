"""Japanese culture theme pages, rebuilt from the owner's own lesson pages
(content/culture/<slug>.json), so visitors stay on the site.

Used by build_pages.py:
  culture.index_blocks(blocks)  -> (blocks without the old outside links, card pictures)
  culture.grid(cards)           -> the theme cards (photo + level + title + short excerpt)
  culture.build(helpers, cards) -> writes culture-<slug>.html for every theme
"""
import kid_icons as _ki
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
    ps = [p for p in pages() if not p.get("home")]     # lessons that belong to another page are built on their own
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
        thumb = (f'<img src="assets/lessons/{esc(p["slug"])}.webp" alt="" loading="lazy">' if os.path.exists(os.path.join(ROOT, "assets", "lessons", p["slug"] + ".webp"))
             else f'<img class="cover-art" src="{esc(p["cover"])}" alt="" loading="lazy">' if p.get("cover")
             else f'<img src="{esc(ph["src"])}" alt="{esc(ph["alt"])}" loading="lazy" referrerpolicy="no-referrer">' if ph
                 else f'<span class="placeholder">{esc(p["title_en"])}</span>')
        lv = level(p, cards)
        big = n % 7 == 0
        search = f'{p["title_en"]} {p["title_ja"]} {p.get("excerpt_en", "")} {p.get("excerpt_ja", "")}'.lower()
        out.append(f'<div class="cwrap reveal{" big" if big else ""}" data-tags="{esc(lv.lower())}" data-search="{esc(search)}" data-slug="{esc(p["slug"])}" style="--d:{(n % 3) * 70}ms">'
                   f'<a class="card culture-card{" big" if big else ""}" href="culture-{esc(p["slug"])}.html"><div class="thumb">{thumb}'
                   + (f'<span class="lv-pill">{esc(lv)}</span>' if lv else "") + f'<span class="like-pill" data-like-count="{esc(p["slug"])}" hidden>♥ <b></b></span><span class="done-pill" hidden>✓</span></div>'
                   f'<div class="meta"><h3 class="name">{B(p["title_en"], p["title_ja"])}</h3>'
                   f'<p class="sub">{B(p.get("excerpt_en", ""), p.get("excerpt_ja", ""))}</p>'
                   f'<span class="more">{B("Read the lesson", "レッスンを読む")} &gt;</span></div></a>'
                   f'<label class="pick"><input type="checkbox" value="{esc(p["slug"])}"> {B("Add to print", "印刷に追加")}</label></div>')
    out.append('</div><p class="empty-note" hidden>Nothing matches. Try another word.</p>\n')
    out.append(f'<div class="print-bar" hidden><span class="n">0</span> {B("selected", "件えらび中")}'
               f'<a class="btn-buy" href="culture-print.html">{B("Print / PDF", "まとめて印刷・PDF")} &gt;</a>'
               f'<button type="button" class="clear">{B("Clear", "解除")}</button></div>\n')
    out.append(support_box())
    return "".join(out)



def level_cards(cur):
    """The level choice as cards, like "Choose your level" on the PDF page."""
    cards = [("japanese-0-class", ("From zero", "0から"), ("Start here · N5", "ここから · N5"), "lv-zero"),
             ("japanese-beginner", ("Beginner", "初級"), ("JLPT N5–N4", "JLPT N5〜N4"), "lv-beginner"),
             ("japanese-intermediate", ("Intermediate", "中級"), ("JLPT N3", "JLPT N3"), "lv-intermediate"),
             ("japanese-advanced", ("Advanced", "上級"), ("JLPT N2–N1", "JLPT N2〜N1"), "lv-advanced")]
    return ('<nav class="level-cards" id="levels" aria-label="Levels"><p class="level-cards-h">' + B("Choose your level", "レベルを選ぶ") + '</p><div class="level-grid level-grid-4">'
            + "".join(f'<a class="chip level{" on" if s2 == cur else ""}" href="{s2}.html#levels"{" aria-current=\"page\"" if s2 == cur else ""}>'
                      f'<img class="lv-pic" src="assets/guide/{pic}.webp" alt="" loading="lazy">'
                      f'<b>{B(*t)}</b><span>{B(*sub)}</span></a>' for s2, t, sub, pic in cards)
            + '</div></nav>')

LEVEL_PAGES = [
    ("japanese-beginner", ("N5", "N4"), ("Japanese for beginners", "初級の日本語"), ("JLPT N5–N4", "JLPT N5〜N4"),
     ("Read about Japanese culture in short, easy sentences. Every line has romaji and English.", "日本の文化を、短くやさしい文で読みます。どの文にもローマ字と英語がついています。")),
    ("japanese-intermediate", ("N3",), ("Intermediate Japanese", "中級の日本語"), ("JLPT N3", "JLPT N3"),
     ("Longer lessons on traditions, places and everyday life, with furigana, a kanji dictionary and English on tap.", "伝統・場所・暮らしの少し長いレッスン。ふりがな・漢字辞典・英語訳つきです。")),
    ("japanese-advanced", ("N2", "N1"), ("Advanced Japanese", "上級の日本語"), ("JLPT N2–N1", "JLPT N2〜N1"),
     ("N1 grammar with practice questions, and culture lessons with denser kanji.", "練習問題つきのN1文法と、漢字の多い日本文化のレッスン。")),
]



def _wc_img(path):
    """Her watercolour picture, with its real size so the page keeps its shape (landscape or square)."""
    w, h = 600, 600
    try:
        from PIL import Image
        with Image.open(os.path.join(ROOT, path)) as im:
            w, h = im.size
    except Exception:
        pass
    return f'<img class="wc-pic" src="{path}" alt="" width="{w}" height="{h}" loading="lazy">'

def pic_html(pic):
    """Word pictures: our own hand-drawn icons where we have one, otherwise the emoji."""
    out = []
    for t in pic.split():
        name = _ki.EMOJI.get(t)
        out.append(f'<img class="kid-ico" src="assets/kids/i/{name}.svg" alt="" width="80" height="80" loading="lazy">' if name else esc(t))
    return "".join(out)


def lesson_card(p, cards, local_photo, item_photo, n):
    ph = card_photo(p, cards, local_photo, item_photo)
    thumb = (f'<img class="cover-art" src="{esc(p["cover"])}" alt="" loading="lazy">' if p.get("cover")
             else f'<img src="{esc(ph["src"])}" alt="{esc(ph["alt"])}" loading="lazy" referrerpolicy="no-referrer">' if ph
             else f'<img class="cover-art" src="assets/kids/card-{esc(p["slug"])}.svg" alt="" loading="lazy">')
    lv = level(p, cards)
    return (f'<div class="cwrap reveal" data-slug="{esc(p["slug"])}" style="--d:{(n % 3) * 70}ms">'
            f'<a class="card culture-card" href="culture-{esc(p["slug"])}.html"><div class="thumb">{thumb}'
            + (f'<span class="lv-pill">{esc(lv)}</span>' if lv else "") + f'<span class="like-pill" data-like-count="{esc(p["slug"])}" hidden>♥ <b></b></span><span class="done-pill" hidden>✓</span></div>'
            f'<div class="meta"><h3 class="name">{B(p["title_en"], p["title_ja"])}</h3>'
            f'<p class="sub">{B(p.get("excerpt_en", ""), p.get("excerpt_ja", ""))}</p>'
            f'<span class="more">{B("Read the lesson", "レッスンを読む")} &gt;</span></div></a></div>')


def lesson_row(p, cards, local_photo, item_photo, n):
    """A lesson as a list row (layout idea from her reference site, 12-30): a line on top, the title on the left,
    a short line on the right, a small square ">" button and the lesson's picture below."""
    hers = os.path.join(ROOT, "assets", "lessons", p["slug"] + ".webp")
    own = os.path.join(ROOT, "assets", "lessons", p["slug"] + ".svg")
    ph = None if (os.path.exists(own) or os.path.exists(hers)) else card_photo(p, cards, local_photo, item_photo)
    thumb = (f'<img class="lp-old" src="assets/lessons/{esc(p["slug"])}-old.webp" alt="" loading="lazy">'
             f'<img class="lp-new" src="assets/lessons/{esc(p["slug"])}.webp" alt="" loading="lazy">' if os.path.exists(hers)
             else f'<img class="lp-old" src="assets/lessons/{esc(p["slug"])}.svg" alt="" loading="lazy">'
             f'<img class="lp-new" src="assets/lessons/{esc(p["slug"])}-new.svg" alt="" loading="lazy">' if os.path.exists(own)
             else f'<img src="{esc(p["cover"])}" alt="" loading="lazy">' if p.get("cover")
             else f'<img src="{esc(ph["src"])}" alt="" loading="lazy" referrerpolicy="no-referrer">' if ph
             else f'<img src="assets/kids/card-{esc(p["slug"])}.svg" alt="" loading="lazy">')
    lv = level(p, cards)
    return (f'<li class="cwrap lrow" data-slug="{esc(p["slug"])}"><a class="lrow-a" href="culture-{esc(p["slug"])}.html">'
            f'<p class="lrow-no">{n + 1:02d}' + (f' · {esc(lv)}' if lv else "") + '<span class="done-pill" hidden>✓</span>'
            f'<span class="like-pill" data-like-count="{esc(p["slug"])}" hidden>♥ <b></b></span></p>'
            f'<h3 class="lrow-t">{B(p["title_en"], p["title_ja"])}</h3>'
            f'<p class="lrow-d">{B(p.get("excerpt_en", ""), p.get("excerpt_ja", ""))}</p>'
            f'<span class="lrow-go" aria-hidden="true">&gt;</span>'
            f'<span class="lrow-pic">{thumb}</span></a></li>')


def build_levels(cards, h):
    """Beginner / intermediate / advanced pages: the culture lessons sorted by level, laid out like the home page."""
    allp = [p for p in pages()]
    for slug, lvs, title, sub, lead in LEVEL_PAGES:
        ps = [p for p in allp if level(p, cards) in lvs]
        ps.sort(key=lambda p: (0 if p.get("home") else 1, lvs.index(level(p, cards)) if level(p, cards) in lvs else 9, p.get("order", 999)))
        hero = next((card_photo(p, cards, h["local_photo"], h["item_photo"]) for p in ps if card_photo(p, cards, h["local_photo"], h["item_photo"])), None)
        others = [(s2, t2) for s2, _, t2, _, _ in LEVEL_PAGES if s2 != slug]
        out = [h["head"](f'{title[0]}: Japanese lessons by level ({sub[0]}) | {title[1]}',
                         f'{lead[0]} {lead[1]} Japanese culture lessons for {sub[0]} learners. {sub[1]}の日本語学習。')]
        out.append('<header class="lx-hero wrap level-hero"><div class="lx-head">'
                   f'<p class="eyebrow">{B("Learn Japanese · " + sub[0], "日本語を学ぶ · " + sub[1])}</p>'
                   f'<h1 class="lx-title"><span data-lang="en">{esc(title[0])}</span><span data-lang="ja">{esc(title[1])}</span></h1>'
                   f'<p class="lx-sub" lang="ja"><span data-lang="en">{esc(title[1])}</span><span data-lang="ja">{esc(title[0])}</span></p>'
                   f'<p class="lead">{B(lead[0], lead[1])}</p>'
                   f'<ul class="lx-meta"><li><b>{len(ps)}</b> {B("lessons", "レッスン")}</li><li><b>{esc(" · ".join(lvs))}</b> {B("level", "レベル")}</li>'
                   f'<li class="progress-stat" hidden><b><span class="learned-n">0</span>/{len(ps)}</b> {B("learned", "学習済み")}</li></ul>'
                   '</div>'
                   + (f'<figure class="lx-photo"><img src="{esc(hero["src"])}" alt="{esc(hero["alt"])}" fetchpriority="high" referrerpolicy="no-referrer">'
                      + (f'<figcaption class="credit photo-credit">{B("Photo", "写真")}: <a href="{esc(hero["page"])}" target="_blank" rel="noopener noreferrer">{esc(hero["credit"])}</a>, via Wikimedia Commons</figcaption>' if not hero["own"] else "")
                      + '</figure>' if hero else "")
                   + '</header>\n<div class="wrap level-body">'
                   + level_cards(slug)
                   + '<div class="bento culture-bento level-bento">'
                   + "".join(lesson_card(p, cards, h["local_photo"], h["item_photo"], n) for n, p in enumerate(ps))
                   + '</div>'
                   + __import__("conjunctions").level_block({"japanese-beginner": "n4", "japanese-intermediate": "n3", "japanese-advanced": "n2"}[slug])
                   + f'<p class="level-note">{B("Levels marked here are a guide. Some lessons were placed by how many kanji they use.", "レベルは目安です。一部のレッスンは、使っている漢字の多さで振り分けています。")}</p>'
                   + support_box() + '</div>\n' + h["FOOT"])
        with open(os.path.join(ROOT, f"{slug}.html"), "w", encoding="utf-8") as f:
            f.write("".join(out))
    # Japanese from zero: the starter lessons, all on this site
    ps = sorted([p for p in allp if (p.get("home") or {}).get("href") == "japanese-0-class.html"], key=lambda p: p.get("order", 999))
    out = [h["head"]("Japanese from zero: hiragana, katakana, numbers, time and verbs | 0からの日本語",
                     "Learn Japanese from zero: hiragana and katakana charts with audio, pronunciation, basic grammar, numbers, dates, colours, position words, time and verbs, with quizzes. ひらがな・カタカナから始める日本語。")]
    out.append(video_hero())
    out.append('<header class="lx-hero wrap level-hero zero-hero"><div class="lx-head">'
               f'<p class="eyebrow">{B("Learn Japanese · Start here · JLPT N5", "日本語を学ぶ · ここから · JLPT N5")}</p>'
               f'<h1 class="lx-title">{B("Japanese from zero", "0からの日本語")}</h1>'
               f'<p class="lx-sub" lang="ja"><span data-lang="en">0からの日本語</span><span data-lang="ja">Japanese from zero</span></p>'
               f'<p class="lead">{B("Start with the letters, then the words you need every day. Every page has audio, furigana, English, flashcards and a quick quiz.", "まず文字、それから毎日使うことば。どのページにも音声・ふりがな・英語訳・フラッシュカード・小テストがあります。")}</p>'
               f'<ul class="lx-meta"><li><b>{len(ps)}</b> {B("lessons", "レッスン")}</li><li><b>N5</b> {B("level", "レベル")}</li><li><b>0</b> {B("experience needed", "経験なしでOK")}</li><li><b>⭐ <span data-stars>0</span></b> {B("your stars", "あなたの星")}</li></ul>'
               f'<div class="lesson-tools"><button type="button" class="tool like" data-like="japanese-0-class" aria-pressed="false"><span class="heart" aria-hidden="true">♥</span> {B("Like", "いいね")} <span class="like-n" hidden></span></button></div>'
               '</div><figure class="lx-photo kabuki-guide">'
               f'<p class="guide-say">{B("Hello! I am your kabuki guide. Start from zero with me, or pick your level below.", "こんにちは！ぼくが案内するよ。0からいっしょに始めよう。レベルは下から選べるよ。")}</p>'
               '<img src="assets/guide/kabuki-guide.webp" alt="Ukiyo-e style picture of a kabuki actor with headphones riding an e-bike across the Shibuya crossing" fetchpriority="high"></figure></header>\n<div class="wrap level-body">'
               + level_cards("japanese-0-class")
               + f'<p class="guide-say guide-say-sm">{B("These are the lessons from zero. Let’s start with hiragana!", "0からのレッスンだよ。まずはひらがなから始めよう！")}</p>'
               + '<ul class="lesson-rows">'
               + "".join(lesson_row(p, cards, h["local_photo"], h["item_photo"], n) for n, p in enumerate(ps))
               + '</ul>' + support_box() + '</div><script src="assets/js/play.js" defer></script><script src="assets/js/lrow.js" defer></script>\n' + h["FOOT"])
    with open(os.path.join(ROOT, "japanese-0-class.html"), "w", encoding="utf-8") as f:
        f.write("".join(out))
    return len(LEVEL_PAGES)


def video_hero():
    """Top of the Lessons by level page: the words appear letter by letter on white, then silent
    clips of lesson themes (data/hero-videos.json) play one after another with the level buttons."""
    try:
        clips = json.load(open(os.path.join(ROOT, "data", "hero-videos.json"), encoding="utf-8"))["clips"]
    except Exception:
        return ""
    clips = [c for c in clips if os.path.exists(os.path.join(ROOT, "assets", "hero", c["id"] + ".mp4"))]
    if not clips:
        return ""
    vids = "".join(
        f'<video class="vh-v" muted playsinline loop preload="{"auto" if i == 0 else "none"}" '
        f'poster="assets/hero/{esc(c["id"])}.jpg" data-src="assets/hero/{esc(c["id"])}.mp4" '
        f'data-href="{esc(c["lesson"])}" data-en="{esc(c["en"])}" data-ja="{esc(c["ja"])}" '
        f'data-credit="{esc(c["artist"])}, {esc(c["license"])}" aria-hidden="true"></video>' for i, c in enumerate(clips))
    lv = [("japanese-0-class.html#levels", "From zero", "0から", "N5"), ("japanese-beginner.html#levels", "Beginner", "初級", "N5–N4"),
          ("japanese-intermediate.html#levels", "Intermediate", "中級", "N3"), ("japanese-advanced.html#levels", "Advanced", "上級", "N2–N1")]
    btns = "".join(f'<a class="vh-lv" href="{h}"><b>{B(en, ja)}</b><span>{esc(n)}</span><i aria-hidden="true">&gt;</i></a>' for h, en, ja, n in lv)
    c0 = clips[0]
    return ('<section class="vhero" aria-label="Learn Japanese through Japan">'
            f'<div class="vh-media">{vids}<div class="vh-dim"></div><span class="vh-dot" aria-hidden="true"></span></div>'
            '<div class="vh-in">'
            f'<p class="vh-tag" data-split>{B("Learn Japanese through Japan.", "日本を通して、日本語を学ぶ。")}</p>'
            f'<p class="vh-sub">{B("Choose your level", "レベルを選ぶ")}</p>'
            f'<nav class="vh-levels" aria-label="Levels">{btns}</nav>'
            f'<p class="vh-foot"><a class="vh-now" href="{esc(c0["lesson"])}"><span data-lang="en">{esc(c0["en"])}</span><span data-lang="ja">{esc(c0["ja"])}</span> <i aria-hidden="true">&gt;</i></a>'
            f'<span class="vh-credit">Video: <span class="vh-cr">{esc(c0["artist"])}, {esc(c0["license"])}</span>, via Wikimedia Commons</span></p>'
            '</div></section><script src="assets/js/vhero.js" defer></script>\n')


def queries():
    """Free-photo searches for data/item-queries.json: a card photo for themes with no
    picture of the owner's, and up to two photos inside each theme page."""
    q = {"culture": {}}
    for p in pages():
        if p.get("photo_query"):
            q["culture"][p["slug"]] = {"q": p["photo_query"], "en": p.get("photo_label_en") or p["title_en"],
                                       "ja": p.get("photo_label_ja") or p["title_ja"]}
            if p.get("photo_file"):
                q["culture"][p["slug"]]["file"] = p["photo_file"]
        n = 0
        for b in p["blocks"]:
            if b["t"] == "image" and b.get("photo_query") and n < 2:
                n += 1
                q.setdefault("culture-" + p["slug"], {})[f"img{n}"] = {
                    "q": b["photo_query"], "en": b.get("desc_en") or p["title_en"], "ja": b.get("desc_ja") or p["title_ja"]}
    return q


RUBY = re.compile(r"⟦([^|⟧]+)\|([^⟧]+)⟧")


KJ = re.compile(r"[\u4e00-\u9fff々]")


def _rich(t):
    t = esc(t or "")
    parts = re.split(r"(⟦[^⟧]*⟧)", t)
    out = []
    for part in parts:
        m = RUBY.fullmatch(part)
        if m:
            out.append(f"<ruby>{m.group(1)}<rt>{m.group(2)}</rt></ruby>")
        else:
            out.append(KJ.sub(lambda k: f'<span class="kj">{k.group(0)}</span>', part))
    return "".join(out).replace("\n", "<br>")


def plain(t):
    """Text without furigana markup."""
    return RUBY.sub(lambda m: m.group(1), t or "")


def page_html(p, cards, prev, nxt, h):
    """h: helpers from build_pages (head, FOOT, local_photo, item_photo, item_figure, yt)."""
    lv = level(p, cards)
    title = f'{p["title_en"]}: Japanese Culture in Easy Japanese | {p["title_ja"]}'
    desc = f'{p.get("seo_en", "")} {p.get("seo_ja", "")}'.strip()
    out = [h["head"](title, desc)]
    ph = card_photo(p, cards, h["local_photo"], h["item_photo"])
    jchars = sum(len(plain(b.get("ja") or b.get("text") or "")) for b in p["blocks"] if b["t"] in ("line", "p", "list"))
    mins = max(3, round(jchars / 280))
    nlines = sum(1 for b in p["blocks"] if b["t"] == "line")
    hm = p.get("home")
    eb = (hm["en"] if hm else "Japanese culture") + (f" · JLPT {lv}" if lv else "")
    eb_ja = (hm["ja"] if hm else "日本の文化") + (f" · {lv}" if lv else "")
    out.append('<header class="lx-hero wrap"><div class="lx-head">'
               f'<p class="eyebrow">{B(eb, eb_ja)}</p>'
               f'<h1 class="lx-title"><span data-lang="en">{esc(p["title_en"])}</span><span data-lang="ja">{esc(p["title_ja"])}</span></h1>'
               f'<p class="lx-sub" lang="ja"><span data-lang="en">{esc(p["title_ja"])}</span><span data-lang="ja">{esc(p["title_en"])}</span></p>'
               f'<p class="lead">{B(p.get("excerpt_en", ""), p.get("excerpt_ja", ""))}</p>'
               '<ul class="lx-meta">'
               f'<li><b>{mins}</b> {B("min read", "分で読めます")}</li>'
               + (f'<li><b>{nlines}</b> {B("example lines", "例文")}</li>' if nlines else "")
               + (f'<li><b>{esc(lv)}</b> {B("level", "レベル")}</li>' if lv else "")
               + '</ul></div>')
    hers = os.path.join(ROOT, "assets", "lessons", p["slug"] + ".webp")
    if os.path.exists(hers):
        ph = None
        out.append(f'<figure class="lx-photo lesson-art"><img src="assets/lessons/{esc(p["slug"])}-l.webp" alt="{esc(p["title_en"])}: Heian classroom illustration" width="1440" height="1080" fetchpriority="high"></figure>')
    elif not ph:
        out.append(f'<figure class="lx-photo kid-art"><img src="{esc(p.get("cover") or "assets/kids/card-" + p["slug"] + ".svg")}" alt="" fetchpriority="high"></figure>')
    if ph:
        out.append(f'<figure class="lx-photo"><img src="{esc(ph["src"])}" alt="{esc(ph["alt"])}" fetchpriority="high" referrerpolicy="no-referrer">'
                   + (f'<figcaption class="credit photo-credit">{B("Photo", "写真")}: <a href="{esc(ph["page"])}" target="_blank" rel="noopener noreferrer">{esc(ph["credit"])}</a>, via Wikimedia Commons</figcaption>' if not ph["own"] else "")
                   + '</figure>')
    out.append('</header>\n<div class="lx-progress no-print" aria-hidden="true"><span></span></div>\n')
    heads = [plain(b.get("text_r") or b.get("text", "")) for b in p["blocks"] if b["t"] == "h2"]
    toc = "".join(f'<li><a href="#s{i + 1}">{esc(re.sub(r"^[^\w\u3040-\u30ff\u4e00-\u9fff]+", "", t).strip())}</a></li>' for i, t in enumerate(heads))
    out.append('<div class="wrap lx-body"><aside class="lx-side no-print" aria-label="Lesson tools">TOOLS_HERE'
               + (f'<nav class="lx-toc"><p class="lx-toc-h">{B("On this page", "このページ")}</p><ol>{toc}</ol></nav>' if len(heads) >= 2 else "")
               + '</aside>\n<article class="prose article culture"' + (f' data-paid="{esc(lv)}"' if lv in ("N3", "N2", "N1") else "") + '>\n')
    lines = [b for b in p["blocks"] if b["t"] == "line" and b.get("ja") and b.get("en")]
    tools = (f'<div class="lesson-tools no-print" data-slug="{esc(p["slug"])}">'
             f'<button type="button" class="tool like" data-like="{esc(p["slug"])}" aria-pressed="false"><span class="heart" aria-hidden="true">♥</span> {B("Like", "いいね")} <span class="like-n" hidden></span></button>'
               f'<button type="button" class="tool" data-act="print">{B("Print / PDF", "印刷・PDF")}</button>'
               + (f'<button type="button" class="tool" data-act="cards">{B("Flashcards", "フラッシュカード")}</button>'
                  f'<button type="button" class="tool" data-act="quiz">{B("Quick quiz", "小テスト")}</button>' if len(lines) >= 4 else "")
               + (f'<button type="button" class="tool" data-act="en" aria-pressed="false">{B("English", "英語訳")} <span class="sw" aria-hidden="true"></span></button>'
                  if any(b.get("en") or b.get("items_en") or b.get("rows_en") for b in p["blocks"]) else "")
               + f'<button type="button" class="tool" data-act="furi" aria-pressed="true">{B("Furigana", "ふりがな")} <span class="sw" aria-hidden="true"></span></button>'
               + f'<button type="button" class="tool learned" data-act="learned" aria-pressed="false">{B("Mark as learned", "学習済みにする")}</button>'
               '</div>')
    out = [o.replace("TOOLS_HERE", tools) for o in out]
    out.append(listen_box(p))
    out.append(f'<p class="kanji-hint no-print">{B("Tip: tap any kanji to see its reading, meaning and stroke count.", "ヒント：漢字をタップすると、読み方・意味・画数が見られます。")}</p>\n')
    ids = by_id()
    n_h2 = 0
    n_img = 0
    n_pic = 0
    for b in p["blocks"]:
        t = b["t"]
        if t in ("h2", "h3"):
            tr = f'<span class="tr" lang="en">{esc(b["en"])}</span>' if b.get("en") else ""
            hid = ""
            if t == "h2":
                n_h2 += 1
                hid = f' id="s{n_h2}"'
            out.append(f'<{t}{hid}>{_rich(b.get("text_r") or b["text"])}{tr}</{t}>\n')
        elif t == "line":
            parts = []
            if b.get("pic"):
                n_pic += 1
                wc = f'assets/kids/w/{p["slug"]}-{n_pic:02d}.webp'   # her own watercolour picture for this example, when she has sent it
                parts.append(f'<span class="jl-pic" aria-hidden="true">'
                             + (_wc_img(wc) if os.path.exists(os.path.join(ROOT, wc)) else pic_html(b["pic"]))
                             + '</span>')
            if b.get("ja"):
                parts.append(f'<p class="ja" lang="ja" data-say="{esc(plain(b.get("ja_r") or b["ja"]))}">{_rich(b.get("ja_r") or b["ja"])}</p>')
            if b.get("romaji"):
                parts.append(f'<p class="romaji">{_rich(b["romaji"])}</p>')
            if b.get("en"):
                parts.append(f'<p class="en">{_rich(b["en"])}</p>')
            if parts:
                out.append(f'<div class="jline{" has-pic" if b.get("pic") else ""}">' + "".join(parts) + "</div>\n")
        elif t == "p":
            s = _rich(b.get("text_r") or b.get("text"))
            if not s:
                continue
            st = b.get("style")
            s = f"<strong>{s}</strong>" if st == "bold" else f"<em>{s}</em>" if st == "italic" else s
            out.append(f"<p>{s}</p>\n")
            if b.get("en"):
                out.append(f'<p class="tr" lang="en">{esc(b["en"])}</p>\n')
        elif t == "list":
            tag = "ol" if b.get("ordered") else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{_rich(i)}" + (f'<span class="tr" lang="en">{esc(e)}</span>' if e else "") + "</li>"
                                                for i, e in zip(b.get("items_r") or b.get("items", []), b.get("items_en") or [""] * len(b.get("items", [])))) + f"</{tag}>\n")
        elif t == "table":
            rows = b.get("rows_r") or b.get("rows") or []
            if rows:
                ens = b.get("rows_en") or [[""] * len(r) for r in rows]
                body = "".join("<tr>" + "".join(f"<td>{_rich(c)}" + (f'<span class="tr" lang="en">{esc(e)}</span>' if e else "") + "</td>" for c, e in zip(r, er)) + "</tr>" for r, er in zip(rows, ens))
                out.append(f'<div class="table-wrap"><table>{body}</table></div>\n')
        elif t == "kana":
            out.append('<div class="kana-grid" lang="ja">' + "".join(
                '<div class="kana-row">' + "".join(f'<button type="button" class="kana" data-say="{esc(k)}"><b>{esc(k)}</b><span>{esc(r)}</span></button>' for k, r in row) + '</div>'
                for row in b["rows"]) + '</div>\n')
        elif t == "qa":
            out.append(f'<div class="qa"><p class="q" lang="ja">{_rich(b.get("q_r") or b["q"])}</p>'
                       f'<details><summary>{B("Answer", "答え")}</summary><p class="a" lang="ja">{_rich(b.get("a_r") or b["a"])}</p></details></div>\n')
        elif t == "mcq":
            opts = b.get("opts_r") or b["opts"]
            tr = f'<span class="tr" lang="en">{esc(b["en"])}</span>' if b.get("en") else ""
            out.append(f'<div class="mcq" data-ans="{int(b["ans"])}"><p class="q" lang="ja">{_rich(b.get("q_r") or b["q"])}{tr}</p><ol>'
                       + "".join(f'<li><button type="button" class="mcq-opt">{_rich(o)}</button></li>' for o in opts)
                       + f'</ol><p class="mcq-fb" aria-live="polite"></p><details class="print-ans"><summary>{B("Answer", "答え")}</summary><p>{int(b["ans"])}</p></details></div>\n')
        elif t == "game":
            out.append(f'<section class="game no-print" data-game="{esc(p["slug"])}"><div class="g-head"><h3>{B(b.get("title_en", "Mini game"), b.get("title_ja", "ミニゲーム"))}</h3>'
                       f'<span class="g-stars" title="Stars">⭐ <b data-stars>0</b></span><span class="g-score"></span></div>'
                       f'<div class="g-stage"><p>{B(b.get("intro_en", ""), b.get("intro_ja", ""))}</p><button type="button" class="btn g-start">{B("Start", "スタート")}</button></div>'
                       '<div class="g-opts"></div><p class="g-fb" aria-live="polite"></p></section><script src="assets/js/play.js" defer></script>\n')
        elif t == "beats":
            def _bp(k, pic):   # her watercolour picture for beat row k, when she has sent it
                wc = f'assets/kids/w/{p["slug"]}-beat-{k:02d}.webp'
                return (_wc_img(wc) if os.path.exists(os.path.join(ROOT, wc)) else pic_html(pic))
            out.append('<div class="beat-set no-print">' + "".join(
                f'<button type="button" class="beat-row" data-w="{esc(w)}"><span class="beat-pic" aria-hidden="true">{_bp(k, pic)}</span><span class="beat-w" lang="ja">{esc(w)}</span><span class="beats" lang="ja"></span><span class="beat-en">{esc(en)}</span></button>'
                for k, (w, pic, en) in enumerate(b["rows"], start=1)) + f'<p class="beat-tip">{B("Tap a word: each box is one beat. Long sounds take one more box.", "ことばを押してね。四角1つが1拍です。のばす音は1拍ふえます。")}</p></div>'
                + '<script src="assets/js/play.js" defer></script>\n')
        elif t == "trace":
            out.append(f'<div class="trace-pad no-print"><p class="tr-head">{B("Trace it with your finger. Tap a letter in the chart to change it.", "指でなぞってみよう。表の字を押すと、字がかわります。")}</p>'
                       f'<div class="tr-box"><span class="tr-letter" lang="ja" aria-hidden="true">{esc(b.get("letter", "あ"))}</span><canvas aria-label="Tracing pad"></canvas></div>'
                       f'<div class="tr-actions"><button type="button" class="btn tr-done">{B("Done ⭐", "できた ⭐")}</button><button type="button" class="btn ghost tr-clear">{B("Clear", "けす")}</button></div></div>'
                       '<script src="assets/js/play.js" defer></script>\n')
        elif t == "wordpanel":
            out.append('<div class="kana-words" aria-live="polite" hidden></div>\n')
        elif t == "wordlab":
            rows = ["あいうえお", "かきくけこ", "さしすせそ", "たちつてと", "なにぬねの", "はひふへほ", "まみむめも", "や゛ゆ゜よ", "らりるれろ", "わ小をー⌫"]
            keys = "".join('<div class="wl-row">' + "".join(f'<button type="button" data-k="{c}">{c}</button>' for c in r) + "</div>" for r in rows)
            keys = keys.replace('<div class="wl-row"><button type="button" data-k="わ">', '<div class="wl-row"><button type="button" data-k="わ">', 1).replace('data-k="を">を</button>', 'data-k="を">を</button><button type="button" data-k="ん">ん</button>')
            out.append('<section class="wordlab no-print">'
                       f'<div class="wl-box"><label class="wl-label" for="wl-in">{B("Your word", "あなたのことば")}</label>'
                       '<input id="wl-in" class="wl-input" lang="ja" autocomplete="off" inputmode="text" placeholder="ねこ">'
                       f'<div class="wl-keys" aria-label="Hiragana keyboard">{keys}</div>'
                       f'<div class="wl-actions"><button type="button" class="btn wl-check">{B("Look it up", "しらべる")}</button>'
                       f'<button type="button" class="btn ghost wl-play">{B("Play in shiritori", "しりとりで出す")}</button>'
                       f'<button type="button" class="btn ghost wl-clear">{B("Clear", "けす")}</button></div>'
                       '<div class="wl-result" aria-live="polite"></div></div>'
                       f'<div class="wl-game"><h3>{B("Shiritori game", "しりとりゲーム")}</h3><p class="wl-need" aria-live="polite"></p>'
                       '<ol class="wl-chain" aria-live="polite"></ol>'
                       f'<button type="button" class="btn ghost wl-reset">{B("New game", "はじめから")}</button></div>'
                       '</section><script src="assets/js/kana-play.js" defer></script>\n')
        elif t == "fig":
            cap = _rich(b.get("cap_r") or b.get("cap", ""))
            cen = f'<span class="tr" lang="en">{esc(b["cap_en"])}</span>' if b.get("cap_en") else ""
            out.append(f'<figure class="lx-fig"><img src="{esc(b["src"])}" alt="{esc(b.get("alt", ""))}" width="800" height="{int(b.get("h", 500))}" loading="lazy">'
                       f'<figcaption lang="ja">{cap}{cen}' + (f'<span class="fig-credit">{esc(b["credit"])}</span>' if b.get("credit") else "") + '</figcaption></figure>\n')
        elif t == "hr":
            out.append("<hr>\n")
        elif t == "youtube":
            v = h["yt"](b.get("url", ""))
            if v:
                out.append(f'<div class="video"><iframe src="{esc(v)}" title="YouTube video" loading="lazy" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>\n')
        elif t == "link":
            url = b.get("url", "")
            if url.startswith("https://") and "notion." not in url:
                out.append(f'<ul class="link-list"><li><a class="btn-out" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{_rich(b.get("text") or url)} &gt;</a></li></ul>\n')
        elif t == "notion_ref":
            q = ids.get(b.get("notion_id"))
            if q:
                out.append(f'<ul class="link-list"><li><a href="culture-{esc(q["slug"])}.html">{B(q["title_en"], q["title_ja"])} &gt;</a></li></ul>\n')
        elif t == "image" and b.get("photo_query") and n_img < 2:
            n_img += 1
            x = h["item_photo"]("culture-" + p["slug"], f"img{n_img}")
            if x:
                out.append(h["item_figure"](x))
    out.append(worksheet(p, lines))
    out.append(support_box())
    out.append('<p class="credit kanji-credit">Kanji dictionary: <a href="https://www.edrdg.org/wiki/index.php/KANJIDIC_Project" target="_blank" rel="noopener">KANJIDIC2</a> by the Electronic Dictionary Research and Development Group, used under its '
               '<a href="https://www.edrdg.org/edrdg/licence.html" target="_blank" rel="noopener">licence</a> (CC BY-SA 4.0).</p>\n')
    nav = ['<nav class="culture-nav">']
    if hm:
        nav.append(f'<a class="all" href="{esc(hm["href"])}">&lt; {B("Back to " + hm["en"], hm["ja"] + "にもどる")}</a>')
    elif prev:
        nav.append(f'<a href="culture-{esc(prev["slug"])}.html">&lt; {B(prev["title_en"], prev["title_ja"])}</a>')
    if not hm:
        nav.append(f'<a class="all" href="japanese-culture.html">{B("All Japanese culture lessons", "日本の文化のレッスン一覧")}</a>')
    if nxt and not hm:
        nav.append(f'<a href="culture-{esc(nxt["slug"])}.html">{B(nxt["title_en"], nxt["title_ja"])} &gt;</a>')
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
    rows = "".join(f'<li><p class="ja" lang="ja">{_rich(b.get("ja_r") or b["ja"])}</p><p class="write">______________________________________________</p></li>' for b in pick)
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
    import kid_art
    kid_art.write_all([(p["slug"], p["title_ja"]) for p in pages()])
    ps = ordered(cards)
    for i, p in enumerate(ps):
        doc = page_html(p, cards, ps[i - 1] if i else None, ps[i + 1] if i + 1 < len(ps) else None, h)
        with open(os.path.join(ROOT, f'culture-{p["slug"]}.html'), "w", encoding="utf-8") as f:
            f.write(doc)
    for p in pages():
        if p.get("home"):
            with open(os.path.join(ROOT, f'culture-{p["slug"]}.html'), "w", encoding="utf-8") as f:
                f.write(page_html(p, cards, None, None, h))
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


def matcha_art(n):
    """Original watercolor-style matcha bowl, bamboo whisk and two tea leaves."""
    return (
        f'<svg class="bowl" viewBox="0 0 300 240" aria-hidden="true">'
        '<defs>'
        f'<filter id="wc{n}" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="{n + 3}" result="t"/>'
        '<feDisplacementMap in="SourceGraphic" in2="t" scale="5" xChannelSelector="R" yChannelSelector="G" result="d"/><feGaussianBlur in="d" stdDeviation="0.6"/></filter>'
        f'<filter id="grain{n}"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7"/><feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.38  0 0 0 0 0.25  0 0 0 0.10 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>'
        f'<linearGradient id="cr{n}" x1="0" x2="1"><stop offset="0" stop-color="#f6efdf"/><stop offset=".55" stop-color="#eadfc4"/><stop offset="1" stop-color="#cdbd98"/></linearGradient>'
        f'<radialGradient id="mt{n}" cx=".45" cy=".4" r=".7"><stop offset="0" stop-color="#b8d47a"/><stop offset=".6" stop-color="#93b552"/><stop offset="1" stop-color="#6f923a"/></radialGradient>'
        f'<linearGradient id="lf{n}" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#b6d48a"/><stop offset="1" stop-color="#6e9a4a"/></linearGradient>'
        f'<linearGradient id="bb{n}" x1="0" x2="1"><stop offset="0" stop-color="#f3e9c2"/><stop offset="1" stop-color="#d9c88e"/></linearGradient>'
        f'<clipPath id="rim{n}"><ellipse cx="160" cy="112" rx="104" ry="24"/></clipPath>'
        '</defs>'
        '<g class="steam"><path d="M130 70c-8-10 8-16 0-28"/><path d="M162 64c-8-10 8-16 0-28"/><path d="M194 70c-8-10 8-16 0-28"/></g>'
        f'<g filter="url(#wc{n})">'
        f'<path d="M56 112c0 58 46 100 104 100s104-42 104-100z" fill="url(#cr{n})" opacity=".96"/>'
        '<path d="M70 130c10 40 40 66 82 72" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".55"/>'
        '<path d="M236 128c-8 38-34 64-70 74" fill="none" stroke="#b9a77c" stroke-width="5" stroke-linecap="round" opacity=".35"/>'
        '<ellipse cx="160" cy="112" rx="108" ry="27" fill="#efe5cd"/>'
        '<ellipse cx="160" cy="112" rx="104" ry="24" fill="#ddd0b0"/>'
        f'<g clip-path="url(#rim{n})"><g class="liquid">'
        f'<ellipse cx="160" cy="114" rx="104" ry="24" fill="url(#mt{n})"/>'
        '<g class="foam" fill="#d7e8a6" opacity=".9"><circle cx="118" cy="110" r="5"/><circle cx="140" cy="118" r="4"/><circle cx="176" cy="106" r="6"/>'
        '<circle cx="200" cy="116" r="4.5"/><circle cx="222" cy="108" r="3.5"/><circle cx="98" cy="116" r="3"/><circle cx="160" cy="122" r="3"/><circle cx="188" cy="122" r="2.5"/></g>'
        '</g></g>'
        '<path d="M58 110c30 10 170 10 204 0" fill="none" stroke="#c9b78e" stroke-width="2" opacity=".5"/>'
        '</g>'
        f'<g class="chasen" filter="url(#wc{n})">'
        f'<path d="M66 22l18-10 64 92-16 10z" fill="url(#bb{n})"/>'
        '<path d="M72 30l14-8" stroke="#c4ad6c" stroke-width="3" opacity=".7"/>'
        '<path d="M120 92l18-10" stroke="#3b3326" stroke-width="3"/>'
        '<path d="M128 98c-8 10-6 18 10 24M132 96c-2 12 2 20 18 22M136 94c4 12 10 18 26 18M140 90c8 10 16 14 30 12M126 100c-14 6-16 16-4 24" fill="none" stroke="#e6d59c" stroke-width="3.2" stroke-linecap="round"/>'
        '<path d="M130 98c-4 12 0 20 14 24M138 92c6 12 14 18 28 16" fill="none" stroke="#cbb672" stroke-width="1.6" stroke-linecap="round"/>'
        '</g>'
        f'<g class="leaves" filter="url(#wc{n})">'
        f'<path d="M34 196c18-40 62-46 86-30-14 30-54 46-86 30z" fill="url(#lf{n})" opacity=".92"/>'
        '<path d="M38 194c26-10 52-18 80-28" fill="none" stroke="#e7f1d2" stroke-width="1.6" opacity=".8"/>'
        f'<path d="M24 172c4-40 40-62 70-56-2 32-32 58-70 56z" fill="url(#lf{n})" opacity=".8"/>'
        '<path d="M28 168c18-18 38-34 62-48" fill="none" stroke="#e7f1d2" stroke-width="1.4" opacity=".8"/>'
        '</g>'
        '</svg>')


NEWPAGE = ('<svg class="newpage" viewBox="0 0 64 64" aria-hidden="true"><path d="M16 6h22l12 12v40H16z" fill="#fff" stroke="#111" stroke-width="2.5"/>'
           '<path d="M38 6v12h12" fill="none" stroke="#111" stroke-width="2.5"/><circle cx="33" cy="36" r="7" fill="#bc002d"/></svg>')


def _support_cfg():
    try:
        cfg = json.load(open(os.path.join(ROOT, "data", "support.json"), encoding="utf-8"))
    except Exception:
        return None
    return cfg if cfg.get("url", "").startswith("https://") else None


def _amounts():
    amounts = [("1", "$3", "A sip", "ひとくち"), ("2", "$5", "A nice bowl", "いい一杯"),
               ("3", "$15", "3 bowls = 1 new page!", "3杯で新ページ1つ！")]
    return ('<div class="m-amts" role="group" aria-label="Amount">'
            + "".join(f'<button type="button" class="m-amt{" on" if k == "2" else ""}" data-level="{k}" aria-pressed="{"true" if k == "2" else "false"}">'
                      f'<b>{a}</b><span>{B(en, ja)}</span></button>' for k, a, en, ja in amounts) + '</div>')


def support_box():
    """Short matcha box at the end of the page. The link is in data/support.json."""
    cfg = _support_cfg()
    if not cfg:
        return ""
    return ('<aside class="matcha mini reveal" id="support" data-level="2" aria-label="Support this site">'
            f'<div class="m-art">{matcha_art(1)}</div>'
            '<div class="m-text">'
            f'<h2>{B("Buy me a matcha", "抹茶で応援")}</h2>'
            f'<p>{B("Most of this site is free. 3 bowls of matcha = 1 new culture page.", "このサイトのほとんどは無料です。抹茶3杯で、新しいページが1つ増えます。")}</p>'
            f'<a class="btn-buy" href="{esc(cfg["url"])}" target="_blank" rel="noopener">{B("Buy me a matcha", "抹茶で応援する")} <span aria-hidden="true">&gt;</span></a>'
            '</div></aside>\n')


def listen_box(p):
    """Audio of the lesson (read in Japanese) and, once the show is on Spotify, a Listen on Spotify button."""
    st = os.path.join(ROOT, "data", "podcast-audio.json")
    audio = json.load(open(st, encoding="utf-8")).get(p["slug"]) if os.path.exists(st) else None
    cfg = json.load(open(os.path.join(ROOT, "data", "podcast.json"), encoding="utf-8")) if os.path.exists(os.path.join(ROOT, "data", "podcast.json")) else {}
    sp = (cfg.get("spotify_episodes") or {}).get(p["slug"]) or cfg.get("spotify_url")
    if not audio and not sp:
        return ""
    mins = f' · {max(1, round(audio["seconds"] / 60))} min' if audio else ""
    return ('<section class="listen no-print" aria-label="Listen">'
            f'<p class="listen-h">{B("Listen to this lesson" + mins, "このレッスンを聞く" + mins)}</p>'
            + (f'<audio controls preload="none" src="assets/podcast/audio/{esc(p["slug"])}.mp3"></audio>' if audio else "")
            + (f'<a class="btn-spotify" href="{esc(sp)}" target="_blank" rel="noopener">Listen on Spotify &gt;</a>' if sp else "")
            + '<p class="listen-note">Voice: VOICEVOX:冥鳴ひまり</p></section>\n')


def float_html():
    """The small box at the bottom right of every page: sign up for news about the prefectures you like (free)."""
    try:
        cfg = json.load(open(os.path.join(ROOT, "data", "newsletter.json"), encoding="utf-8"))
    except Exception:
        return ""
    try:
        prefs = json.load(open(os.path.join(ROOT, "data", "japan-map.json"), encoding="utf-8"))["prefs"]
    except Exception:
        prefs = {}
    opts = '<option value="All of Japan">All of Japan / 日本全国</option>' + "".join(
        f'<option value="{esc(x["en"])}">{esc(x["en"])} / {esc(x["ja"])}</option>' for c, x in prefs.items())
    act = cfg.get("action") or ""
    hidden = "".join(f'<input type="hidden" name="{esc(k)}" value="{esc(v)}">' for k, v in (cfg.get("extra") or {}).items())
    hp = cfg.get("honeypot")
    hp_html = (f'<input class="nl-hp" type="text" name="{esc(hp)}" value="" tabindex="-1" autocomplete="off" aria-hidden="true">' if hp else "")
    return ('<div class="m-float nl-float no-print">'
            '<div class="nl-card">'
            '<button type="button" class="nl-tab" aria-expanded="false" aria-controls="nl-form">'
            f'<span class="nl-k">{B("Newsletter", "ニュースレター")}</span>'
            f'<span class="nl-t"><i class="nl-dot" aria-hidden="true"></i>{B("News from the prefecture you choose", "好きな県のお知らせを受け取る")}</span>'
            f'<span class="nl-s">{B("(Free · seasonal spots and events, once a month)", "（無料・季節の見どころやイベントを月に1回）")}</span></button>'
            '<button type="button" class="nl-x" aria-label="Close / 閉じる">×</button>'
            f'<form class="nl-form" id="nl-form" method="post" action="{esc(act)}" target="_blank" data-ready="{"1" if act else ""}" hidden>'
            f'<label class="nl-l" for="nl-pref">{B("Prefecture", "都道府県")}</label>'
            f'<select id="nl-pref" name="{esc(cfg.get("pref_field", "PREFECTURE"))}">{opts}</select>'
            f'<label class="nl-l" for="nl-mail">{B("Email", "メールアドレス")}</label>'
            f'<div class="nl-row"><input id="nl-mail" type="email" name="{esc(cfg.get("email_field", "EMAIL"))}" required autocomplete="email" placeholder="you@example.com">'
            f'<button type="submit" class="nl-go">{B("Sign up", "登録")}</button></div>'
            f'{hp_html}{hidden}'
            f'<p class="nl-note">{B("Free. Unsubscribe any time. Sent by Nihongo Michi.", "無料・いつでも解除できます。配信：Nihongo Michi")}</p>'
            '<p class="nl-msg" role="status"></p>'
            '</form></div></div>\n')



def matcha_float():
    """The small "Buy me a matcha" box at the bottom right (same simple look as the newsletter box)."""
    cfg = _support_cfg()
    if not cfg:
        return ""
    return ('<div class="m-float mt-float no-print"><div class="nl-card">'
            '<button type="button" class="nl-tab mt-tab" aria-expanded="false" aria-controls="mt-pop">'
            f'<span class="mt-thumb" aria-hidden="true">{matcha_art(7)}</span>'
            f'<span class="nl-k">{B("Support", "応援")}</span>'
            f'<span class="nl-t"><i class="nl-dot" aria-hidden="true"></i>{B("Buy me a matcha", "抹茶で応援する")}</span>'
            f'<span class="nl-s">{B("(Once, from $3 · 3 bowls = 1 new page)", "（1回だけ・3ドルから・抹茶3杯で新しいページ1つ）")}</span></button>'
            '<button type="button" class="nl-x mt-x" aria-label="Close / 閉じる">×</button>'
            '<section class="mt-pop matcha" id="mt-pop" data-level="2" hidden>'
            f'<div class="m-art mt-art">{matcha_art(8)}</div>'
            + _amounts() +
            f'<a class="btn-buy mt-buy" href="{esc(cfg["url"])}" target="_blank" rel="noopener">{B("Buy me a matcha", "抹茶で応援する")} <span aria-hidden="true">&gt;</span></a>'
            f'<p class="nl-note">{B("Any amount from $3. You choose it on the secure " + cfg.get("provider", "") + " page.", "金額は3ドルから自由です。" + cfg.get("provider", "") + "の安全な画面で選べます。")}</p>'
            '</section></div></div>\n')

def support_float(cfg):
    """A small floating matcha button (bottom right) that opens the box. Shown only after reading a while."""
    return ('<div class="m-float no-print" hidden>'
            f'<button type="button" class="m-fab" aria-expanded="false" aria-controls="m-pop" aria-label="Buy me a matcha">'
            f'<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M7 22c0 10 8 18 17 18s17-8 17-18z" fill="#f1e8d3"/><ellipse cx="24" cy="22" rx="17" ry="5" fill="#9bbd5a"/>'
            '<circle cx="19" cy="21" r="1.6" fill="#d7e8a6"/><circle cx="27" cy="23" r="1.3" fill="#d7e8a6"/><path d="M12 6l4-2 11 15-4 2z" fill="#e3d29a"/></svg>'
            f'<span class="m-fab-label">{B("Matcha?", "抹茶？")}</span></button>'
            '<div class="m-pop matcha" id="m-pop" role="dialog" aria-label="Buy me a matcha" data-level="2" hidden>'
            f'<button type="button" class="m-close" aria-label="Close">×</button>'
            f'<p class="m-cheer" hidden>{B("Nice work! How about a matcha?", "よくできました！抹茶を1杯どうですか？")}</p>'
            f'<div class="m-art">{matcha_art(2)}<span class="m-plus">{NEWPAGE}<b>+1</b></span></div>'
            f'<h2>{B("Buy me a matcha", "抹茶で応援")}</h2>'
            f'<p>{B("3 bowls = 1 new culture page.", "抹茶3杯で、新しいページが1つ。")}</p>'
            + _amounts() +
            f'<a class="btn-buy" href="{esc(cfg["url"])}" target="_blank" rel="noopener">{B("Buy me a matcha", "抹茶で応援する")} <span aria-hidden="true">&gt;</span></a>'
            f'<p class="m-note">{B("Once, any amount from $3. You choose it on the secure " + cfg.get("provider", "") + " page.", "1回だけ、金額は3ドルから自由です。" + cfg.get("provider", "") + "の安全な画面で選べます。")}</p>'
            '</div></div>\n')
