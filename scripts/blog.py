"""Japan Blog: content/blog/<slug>.json becomes blog-<slug>.html, the list page japan-blog.html,
and data/blog.json for the top page. Files whose names start with "_" (the template) and posts
with "draft": true are left out. Each post carries its search words in the title, headings,
first lines, meta description and hashtags."""
import glob
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://nanaatu1372-lab.github.io/discover-japan/"


def e(t):
    return html.escape(str(t or ""), quote=True)


def b(en, ja):
    return f'<span data-lang="en">{e(en)}</span><span data-lang="ja">{e(ja)}</span>'


def posts():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "content", "blog", "*.json"))):
        if os.path.basename(f).startswith("_"):
            continue
        p = json.load(open(f, encoding="utf-8"))
        if p.get("draft"):
            continue
        p.setdefault("slug", os.path.basename(f)[:-5])
        out.append(p)
    out.sort(key=lambda p: p.get("date", ""), reverse=True)
    return out


def card(p):
    c = p.get("cover") or {}
    thumb = (f'<img src="{e(c["src"])}" alt="{e(c.get("alt"))}" loading="lazy">' if c.get("src")
             else f'<span class="placeholder">{e(p["title"]["en"])}</span>')
    cat = p.get("category") or {"en": "", "ja": ""}
    return (f'<a class="card blog-card" href="blog-{e(p["slug"])}.html"><div class="thumb">{thumb}</div><div class="meta">'
            f'<div class="code">{b(cat["en"].upper(), cat["ja"])} · {e(p.get("date", ""))}</div>'
            f'<h3 class="name">{b(p["title"]["en"], p["title"]["ja"])}</h3>'
            f'<p class="sub">{b(p["description"]["en"], p["description"]["ja"])}</p></div></a>')


def block(x):
    t = x.get("t")
    if t == "h2":
        return f'<h2>{b(x["en"], x["ja"])}</h2>'
    if t == "p":
        return f'<p>{b(x["en"], x["ja"])}</p>'
    if t == "list":
        return ('<ul>' + "".join(f'<li>{b(a, c)}</li>' for a, c in zip(x["en"], x["ja"])) + '</ul>')
    if t == "img":
        cr = (f' · <a href="{e(x["credit_url"])}" target="_blank" rel="noopener noreferrer">{e(x["credit"])}</a>'
              if x.get("credit") else "")
        return (f'<figure class="blog-fig"><img src="{e(x["src"])}" alt="{e(x.get("alt"))}" loading="lazy">'
                f'<figcaption>{b(x.get("cap_en", ""), x.get("cap_ja", ""))}{cr}</figcaption></figure>')
    if t == "link":
        return f'<p><a class="btn-out" href="{e(x["href"])}" target="_blank" rel="noopener noreferrer">{b(x["en"], x["ja"])} &gt;</a></p>'
    return ""


def build(head, FOOT):
    ps = posts()
    # the list for the top page
    with open(os.path.join(ROOT, "data", "blog.json"), "w", encoding="utf-8") as f:
        json.dump({"posts": [{"slug": p["slug"], "date": p.get("date", ""), "title": p["title"], "description": p["description"],
                              "category": p.get("category"), "cover": (p.get("cover") or {}).get("src", "")} for p in ps]},
                  f, ensure_ascii=False, indent=1)
    # each post
    for p in ps:
        kw = (p.get("keywords") or {})
        doc = head(p["title"]["en"] + " | " + p["title"]["ja"], p["description"]["en"] + " " + p["description"]["ja"])
        doc = doc.replace("</head>", f'<meta name="keywords" content="{e(", ".join(kw.get("en", []) + kw.get("ja", [])))}">\n'
                          '<script type="application/ld+json">' + json.dumps({
                              "@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"]["en"],
                              "datePublished": p.get("date", ""), "inLanguage": ["en", "ja"],
                              "author": {"@type": "Organization", "name": "Nihongo Michi"},
                              "publisher": {"@type": "Organization", "name": "Nihongo Michi"},
                              "url": SITE + f'blog-{p["slug"]}.html'}, ensure_ascii=False) + '</script>\n</head>', 1)
        c = p.get("cover") or {}
        cover = ""
        if c.get("src"):
            cr = (f'<a class="blog-credit" href="{e(c.get("credit_url"))}" target="_blank" rel="noopener noreferrer">{e(c["credit"])}</a>'
                  if c.get("credit") else "")
            cover = f'<figure class="blog-cover"><img src="{e(c["src"])}" alt="{e(c.get("alt"))}" fetchpriority="high">{cr}</figure>'
        cat = p.get("category") or {"en": "", "ja": ""}
        tags = "".join(f'<li>{e(h)}</li>' for h in p.get("hashtags", []))
        doc += ('<article class="blog-post">'
                f'<header class="wrap blog-head"><p class="eyebrow"><a href="japan-blog.html">Japan Blog</a> · {b(cat["en"], cat["ja"])} · <time datetime="{e(p.get("date"))}">{e(p.get("date"))}</time></p>'
                f'<h1>{b(p["title"]["en"], p["title"]["ja"])}</h1>'
                f'<p class="lead">{b(p["description"]["en"], p["description"]["ja"])}</p></header>'
                f'{cover}<div class="wrap blog-body prose">{"".join(block(x) for x in p.get("blocks", []))}'
                + (f'<ul class="blog-tags">{tags}</ul>' if tags else "")
                + f'<p><a class="btn-out" href="japan-blog.html">{b("All blog posts", "ブログ記事の一覧")} &gt;</a></p></div></article>\n' + FOOT)
        with open(os.path.join(ROOT, f'blog-{p["slug"]}.html'), "w", encoding="utf-8") as f:
            f.write(doc)
    # the list page
    doc = head("Japan Blog: convenience store finds, brand stories and life in Japan",
               "Japan Blog by Discover Nippon: what to buy at Japanese convenience stores, the stories behind Japanese brands, and everyday life in Japan. 日本のコンビニ、ブランドの話、日本の暮らしのブログ。")
    body = ('<div class="grid three blog-grid">' + "".join(card(p) for p in ps) + '</div>') if ps else (
        f'<div class="blog-empty"><p class="blog-empty-h">{b("The first posts are on their way.", "最初の記事を準備中です。")}</p>'
        f'<p>{b("Convenience store finds, the stories behind Japanese brands, and everyday Japan.", "コンビニの新作、日本のブランドの生まれた話、日本の毎日のこと。")}</p></div>')
    doc += ('<div class="wrap blog-index">'
            f'<p class="eyebrow">{b("Discover Nippon", "Discover Nippon")}</p>'
            f'<h1>{b("Japan Blog", "Japan Blog（日本のブログ）")}</h1>'
            f'<p class="lead">{b("Things to buy, try and know in Japan right now: konbini sweets, Japanese brands and daily life.", "いま日本で買いたいもの、試したいこと、知りたいこと。コンビニスイーツ、日本のブランド、暮らしの話。")}</p>'
            + body + '</div>\n' + FOOT)
    with open(os.path.join(ROOT, "japan-blog.html"), "w", encoding="utf-8") as f:
        f.write(doc)
    return len(ps)
