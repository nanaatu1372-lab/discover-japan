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
        links = ""
        if s.get("guide"):
            links += f'<a class="sz-btn" href="{e(s["guide"][0])}">{b(s["guide"][1:])} →</a>'
        if s.get("map"):
            links += (f'<a class="sz-btn sz-btn-line" href="{e(s["map"])}" target="_blank" rel="noopener noreferrer">'
                      f'{b(["Open in Google Maps", "Googleマップで見る"])} ↗</a>')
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
             f'<p><a class="btn-out" href="seasons.html">{b(["Back to the seasons picture", "季節の絵にもどる"])} →</a></p></div>')
    head = d["head"]
    if "assets/js/seasons.js" not in head:
        head = head.replace("</head>", '<script src="assets/js/seasons.js" defer></script>\n</head>')
    return head + f'<main id="main" class="sz-page">{hero}{folio}{after}' + d["tail"]


def build():
    if os.path.exists(DATA):
        data = json.load(open(DATA, encoding="utf-8"))
    else:
        data = extract()
    for k in SEASONS:
        with open(os.path.join(ROOT, f"japan-in-{k}.html"), "w", encoding="utf-8") as f:
            f.write(render(k, data[k]))
    return len(data)


if __name__ == "__main__":
    print(build())
