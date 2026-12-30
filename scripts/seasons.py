"""The four season pages (japan-in-spring/summer/autumn/winter.html).

Top: the season's own animation (petals, fireworks, leaves, snow) behind the title.
Below: one full-screen photo per place, no frame, darkening from top to bottom, with the text over it.
On a computer the names stay in a list on the left (like a folio) and the photos scroll on the right.
The content lives in data/season-pages.json (made once from the old pages)."""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "season-pages.json")
SEASONS = ["spring", "summer", "autumn", "winter"]
NAMES = {"spring": ("Spring", "春"), "summer": ("Summer", "夏"), "autumn": ("Autumn", "秋"), "winter": ("Winter", "冬")}


def pair(m):
    en = re.search(r'<span data-lang="en">(.*?)</span>', m, re.S)
    ja = re.search(r'<span data-lang="ja">(.*?)</span>', m, re.S)
    return [html.unescape(en.group(1)) if en else "", html.unescape(ja.group(1)) if ja else ""]


def extract():
    out = {}
    for k in SEASONS:
        s = open(os.path.join(ROOT, f"japan-in-{k}.html"), encoding="utf-8").read()
        head = s[:s.index("<main")]
        tail = s[s.index("</main>"):]
        main = s[s.index("<main"):s.index("</main>")]
        d = {"head": head, "tail": tail}
        d["h1"] = pair(re.search(r"<h1>(.*?)</h1>", main, re.S).group(1))
        d["lead"] = pair(re.search(r'<p class="lead">(.*?)</p>', main, re.S).group(1))
        spots = []
        for sec in re.findall(r'<section class="anime-spot season-spot" id="([^"]+)">(.*?)</section>', main, re.S):
            sid, body = sec
            img = re.search(r'<img src="([^"]+)" alt="([^"]*)"', body)
            cap = re.search(r'<figcaption>(.*?)</figcaption>', body, re.S)
            credit = re.search(r'<a href="([^"]+)"[^>]*>(.*?)</a>', cap.group(1)) if cap else None
            paras = re.findall(r'<p>(.*?)</p>', body, re.S)
            guide = re.search(r'<a class="btn-out" href="([^"]+)">(.*?)</a>', body, re.S)
            gmap = re.search(r'<a class="btn-map" href="([^"]+)"', body)
            spots.append({
                "id": sid,
                "name": pair(re.search(r"<h2>(.*?)</h2>", body, re.S).group(1)),
                "pref": pair(re.search(r'<p class="spot-pref">(.*?)</p>', body, re.S).group(1)),
                "img": html.unescape(img.group(1)) if img else "", "alt": html.unescape(img.group(2)) if img else "",
                "credit": [html.unescape(credit.group(1)), html.unescape(credit.group(2))] if credit else None,
                "text": pair(paras[0]) if paras else ["", ""],
                "guide": [html.unescape(guide.group(1))] + pair(guide.group(2)) if guide else None,
                "map": html.unescape(gmap.group(1)) if gmap else None,
            })
        d["spots"] = spots
        a8 = re.search(r'<section class="a8-box".*?</section>', main, re.S)
        d["a8"] = a8.group(0) if a8 else ""
        note = re.search(r'<p class="note">(.*?)</p>', main, re.S)
        d["note"] = pair(note.group(1)) if note else ["", ""]
        out[k] = d
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return out


def e(t):
    return html.escape(t or "", quote=True)


def b(p, tag="span"):
    return f'<span data-lang="en">{e(p[0])}</span><span data-lang="ja">{e(p[1])}</span>'


def render(k, d):
    en, ja = NAMES[k]
    n = len(d["spots"])
    hero = (f'<section class="sz-hero sz-{k}" aria-label="{en}">'
            f'<canvas class="sz-anim" data-season="{k}" aria-hidden="true"></canvas>'
            '<div class="sz-hero-in">'
            f'<p class="sz-eyebrow">{b(["Japan by season", "季節の日本"])}</p>'
            f'<h1 class="sz-title">{b(d["h1"])}</h1>'
            f'<p class="sz-lead">{b(d["lead"])}</p>'
            f'<p class="sz-count">{b([f"{n} places to go", f"おすすめ{n}か所"])} ↓</p>'
            '</div></section>')
    names, slides = [], []
    for i, s in enumerate(d["spots"]):
        num = f"{i + 1:02d}"
        names.append(f'<li><a href="#{e(s["id"])}" data-i="{i}"><span class="sz-n">{b(s["name"])}</span>'
                     f'<span class="sz-meta">{b(s["pref"])}</span></a></li>')
        links = f'<a class="sz-btn" href="{k}-{e(s["id"])}.html">{b(["About " + s["name"][0], s["name"][1] + "のくわしい情報"])} &gt;</a>'
        if s.get("guide"):
            links += f'<a class="sz-btn" href="{e(s["guide"][0])}">{b(s["guide"][1:])} &gt;</a>'
        if s.get("map"):
            links += (f'<a class="sz-btn sz-btn-line" href="{e(s["map"])}" target="_blank" rel="noopener noreferrer">'
                      f'{b(["Open in Google Maps", "Googleマップで見る"])} &gt;</a>')
        credit = (f'<a class="sz-credit" href="{e(s["credit"][0])}" target="_blank" rel="noopener noreferrer">'
                  f'{b(["Photo", "写真"])}: {e(s["credit"][1])}</a>') if s.get("credit") else ""
        slides.append(
            f'<section class="sz-slide" id="{e(s["id"])}" data-i="{i}">'
            f'<img class="sz-img" src="{e(s["img"])}" alt="{e(s["alt"])}" loading="{"eager" if i == 0 else "lazy"}">'
            '<div class="sz-shade" aria-hidden="true"></div>'
            f'<div class="sz-text"><p class="sz-num">{num} / {n:02d} · {b(s["pref"])}</p>'
            f'<h2 class="sz-name">{b(s["name"])}</h2>'
            f'<p class="sz-desc">{b(s["text"])}</p>'
            f'<p class="sz-links">{links}</p></div>{credit}</section>')
    others = "".join(f'<li><a href="japan-in-{o}.html">{b([f"Japan in {NAMES[o][0]}", f"{NAMES[o][1]}の日本"])}</a></li>'
                     for o in SEASONS if o != k)
    folio = ('<div class="sz-folio">'
             f'<nav class="sz-list" aria-label="{en} places"><p class="sz-counter"><span class="sz-cur">01</span> / {n:02d}<i></i></p>'
             f'<ol>{"".join(names)}</ol></nav>'
             f'<div class="sz-slides">{"".join(slides)}</div></div>')
    after = ('<div class="wrap sz-after">'
             + (f'<p class="note">{b(d["note"])}</p>' if d["note"][0] else "")
             + d["a8"]
             + f'<h2>{b(["Other seasons", "ほかの季節"])}</h2><ul class="season-links">{others}</ul>'
             f'<p><a class="btn-out" href="seasons.html">{b(["All seasons", "すべての季節"])} &gt;</a></p></div>')
    head = d["head"]
    if "assets/js/seasons.js" not in head:
        head = head.replace("</head>", '<script src="assets/js/seasons.js" defer></script>\n</head>')
    return head + f'<main id="main" class="sz-page">{hero}{folio}{after}' + d["tail"]


LEADS = {
    "spring": ("Cherry blossoms move from south to north, late March to May.", "桜は3月下旬から5月にかけて、南から北へ咲き進みます。"),
    "summer": ("Festivals, fireworks, cool highlands and blue islands.", "夏祭り、花火、涼しい高原、青い海の島。"),
    "autumn": ("Red and gold leaves, from Hokkaido in September to Kyoto in late November.", "紅葉は9月の北海道から、11月下旬の京都へ。"),
    "winter": ("Snow villages, hot springs and winter festivals.", "雪の村、温泉、冬のお祭り。"),
}


def render_all(data, head, FOOT):
    """seasons.html: one screen like a folio. Big place names (spring to winter) scroll past a line;
    the name on the line turns red, the photo below changes to that place, and the background
    animation follows its season."""
    names, photos, total = [], [], sum(len(data[k]["spots"]) for k in SEASONS)
    i = 0
    for k in SEASONS:
        en, ja = NAMES[k]
        for s in data[k]["spots"]:
            num = f"{i + 1:02d}"
            names.append(f'<li><a class="szf-name" href="#{k}-{e(s["id"])}" data-i="{i}" data-season="{k}">'
                         f'<span class="szf-s">{b([en, ja])}</span><span class="szf-n">{b(s["name"])}</span><span class="szf-p">{b(s["pref"])}</span></a></li>')
            links = f'<a class="szf-btn" href="{k}-{e(s["id"])}.html">{b(["About this place", "くわしく見る"])} &gt;</a>'
            if s.get("guide"):
                links += f'<a class="szf-btn" href="{e(s["guide"][0])}">{b(s["guide"][1:])} &gt;</a>'
            if s.get("map"):
                links += (f'<a class="szf-btn" href="{e(s["map"])}" target="_blank" rel="noopener noreferrer">'
                          f'{b(["Google Maps", "Googleマップ"])} &gt;</a>')
            credit = (f'<a class="szf-credit" href="{e(s["credit"][0])}" target="_blank" rel="noopener noreferrer">'
                      f'{b(["Photo", "写真"])}: {e(s["credit"][1])}</a>') if s.get("credit") else ""
            photos.append(
                f'<figure class="szf-ph{" on" if i == 0 else ""}" data-i="{i}" aria-hidden="{"false" if i == 0 else "true"}">'
                f'<img {"src" if i < 2 else "data-src"}="{e(s["img"])}" alt="{e(s["alt"])}">'
                '<div class="szf-shade" aria-hidden="true"></div>'
                f'<figcaption class="szf-text"><p class="szf-num">{b([en, ja])} · {num} / {total:02d} · {b(s["pref"])}</p>'
                f'<h2 class="szf-title">{b(s["name"])}</h2>'
                f'<p class="szf-desc">{b(s["text"])}</p>'
                f'<p class="szf-links">{links}</p></figcaption>{credit}</figure>')
            i += 1
    doc = head("Best Time to Visit Japan by Season: Spring, Summer, Autumn & Winter Places",
               "When to visit Japan: the best places in spring (cherry blossoms), summer (festivals, fireworks), autumn (autumn leaves) and winter (snow, hot springs). 季節ごとの日本のおすすめ観光地：春の桜、夏祭り・花火、秋の紅葉、冬の雪と温泉。")
    doc = doc.replace("</head>", '<script src="assets/js/seasons.js" defer></script>\n</head>', 1)
    a8 = data["spring"].get("a8", "")
    more = "".join(f'<li><a href="japan-in-{k}.html">{b([f"Japan in {NAMES[k][0]}", f"{NAMES[k][1]}の日本"])} &gt;</a></li>' for k in SEASONS)
    doc += ('<div class="sza" data-season="spring"><canvas class="sz-anim" data-season="spring" aria-hidden="true"></canvas>'
            f'<section class="szf" aria-label="Places by season"><div class="szf-stage">'
            f'<p class="szf-count"><span class="szf-cur">01</span> / {total:02d}</p>'
            f'<div class="szf-names"><ol class="szf-list">{"".join(names)}</ol></div>'
            f'<div class="szf-photos">{"".join(photos)}</div>'
            '</div></section>'
            f'<div class="sza-end"><div class="wrap sz-after"><h2 class="szf-more-h">{b(["Each season in detail", "季節ごとにくわしく"])}</h2>'
            f'<ul class="szf-more">{more}</ul><p class="note">{b(data["spring"]["note"])}</p>{a8}</div></div>'
            '</div>\n' + FOOT)
    with open(os.path.join(ROOT, "seasons.html"), "w", encoding="utf-8") as f:
        f.write(doc)



def build_spots(data, head, FOOT, h):
    """One page for each seasonal place: <season>-<id>.html, in the format of the prefecture guides."""
    try:
        det = json.load(open(os.path.join(ROOT, "data", "spot-details.json"), encoding="utf-8"))
    except Exception:
        return 0
    n = 0
    for k in SEASONS:
        en, ja = NAMES[k]
        spots = data[k]["spots"]
        for s in spots:
            d = det.get(s["id"])
            if not d:
                continue
            slug = f'{k}-{s["id"]}'
            nm, pref = s["name"], s["pref"]
            title_en, title_ja = d["kw"]
            pslug = (s.get("guide") or [""])[0].replace(".html", "")
            code, x = h["pref"](pslug) if pslug else (None, None)
            doc = head(f"{title_en} | {title_ja}",
                       f'{nm[0]} ({pref[0]}, Japan) in {en.lower()}: {d["best"][0]} {s["text"][0]} '
                       f'{nm[1]}（{pref[1]}）{ja}の見どころ：{d["best"][1]}')
            rows = [(["Best time", "見頃・時期"], d["best"]),
                    (["Where", "場所"], [f'{pref[0]}, Japan · best in {en.lower()}', f'{pref[1]} · {ja}の名所']),
                    (["Getting there", "アクセス"], d["access"]),
                    (["Tip", "ひとこと"], d["tip"])]
            gal = ""
            for i in (1, 2):
                ph = h["item_photo"]("spots", f'{s["id"]}|{i}')
                if ph:
                    gal += (f'<figure class="photo item"><img src="{e(ph["local"])}" alt="{e(ph["en"])}" loading="lazy">'
                            f'<figcaption>{b([ph["en"], ph["ja"]])} · <a href="{e(ph["page"])}" target="_blank" rel="noopener noreferrer">{e(ph["author"])}, {e(ph["license"])}</a></figcaption></figure>')
            others = "".join(f'<li><a class="btn-out" href="{k}-{e(o["id"])}.html">{b(o["name"])} &gt;</a></li>' for o in spots if o["id"] != s["id"])
            btns = (f'<li><a class="btn-out" href="{e(s["map"])}" target="_blank" rel="noopener noreferrer">{b(["Open in Google Maps", "Googleマップで見る"])} &gt;</a></li>' if s.get("map") else "")
            if s.get("guide"):
                btns += f'<li><a class="btn-out" href="{e(s["guide"][0])}">{b(s["guide"][1:])} &gt;</a></li>'
            btns += (f'<li><a class="btn-out" href="japan-in-{k}.html">{b([f"Japan in {en}", f"{ja}の日本"])} &gt;</a></li>'
                     f'<li><a class="btn-out" href="seasons.html#{slug}">{b(["All seasons", "季節の日本"])} &gt;</a></li>')
            doc += ('<section class="hero hero-page"><figure>'
                    f'<img src="{e(s["img"])}" alt="{e(s["alt"])}" fetchpriority="high"></figure>'
                    f'<div class="caption"><h1>{b([title_en, title_ja])}</h1></div></section>\n'
                    '<div class="wrap"><article class="prose article spot-page">'
                    f'<p class="credit photo-credit">{b(["Photo", "写真"])}: <a href="{e(s["credit"][0])}" target="_blank" rel="noopener noreferrer">{e(s["credit"][1])}</a>, via Wikimedia Commons</p>'
                    f'<p class="eyebrow">{b([f"{en} in Japan · {pref[0]}", f"{ja}の日本 · {pref[1]}"])}</p>'
                    f'<p class="lead">{b([nm[0] + ": " + s["text"][0], nm[1] + "：" + s["text"][1]])}</p>'
                    + (h["pref_shape"](x, "pref-shape page-shape") if x else "")
                    + f'<section class="pref-intro"><h2>{b([f"{nm[0]} travel guide: when to go and how to get there", f"{nm[1]}の観光ガイド：見頃とアクセス"])}</h2><dl>'
                    + "".join(f'<div class="pi-row"><dt>{b(t)}</dt><dd>{b(v)}</dd></div>' for t, v in rows)
                    + '</dl></section>'
                    f'<h2>{b([f"Things to see at {nm[0]}", f"{nm[1]}の見どころ"])}</h2>'
                    '<ul>' + "".join(f'<li>{b(it)}</li>' for it in d["see"]) + '</ul>'
                    + (f'<div class="spot-gallery">{gal}</div>' if gal else "")
                    + f'<ul class="link-list">{btns}</ul>'
                    + f'<h2>{b([f"More places in {en.lower()}", f"{ja}のほかの名所"])}</h2><ul class="link-list">{others}</ul>'
                    + f'<p class="note">{b(data[k]["note"]) if isinstance(data[k].get("note"), list) else ""}</p>'
                    + data[k].get("a8", "")
                    + '</article></div>\n' + FOOT)
            with open(os.path.join(ROOT, slug + ".html"), "w", encoding="utf-8") as f:
                f.write(doc)
            n += 1
    return n

def build(head=None, FOOT=None, helpers=None):
    if os.path.exists(DATA):
        data = json.load(open(DATA, encoding="utf-8"))
    else:
        data = extract()
    for k in SEASONS:
        with open(os.path.join(ROOT, f"japan-in-{k}.html"), "w", encoding="utf-8") as f:
            f.write(render(k, data[k]))
    if head and FOOT:
        render_all(data, head, FOOT)
        if helpers:
            build_spots(data, head, FOOT, helpers)
    return len(data)


if __name__ == "__main__":
    print(build())
