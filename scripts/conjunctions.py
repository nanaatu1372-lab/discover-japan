"""Japanese conjunctions (接続詞カード): Nihongo Michi's practice set on its own Learn page (her ask, 1-2).

The content is data/conjunctions.json, taken from her own 接続詞カード page and split by level.
The list of practices is built here; assets/js/conj.js opens each practice in place (#quiz, #news-2 ...)."""
import json
import os
import re
from html import escape as esc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = "japanese-conjunctions"
ORDER = ["n4", "n3", "n2"]
LV_NAME = {"n4": ("Upper beginner", "初級の後半"), "n3": ("Intermediate", "中級"), "n2": ("Upper intermediate", "中級の後半")}


def B(en, ja):
    return f'<span data-lang="en">{esc(en)}</span><span data-lang="ja">{esc(ja or en)}</span>'


def plain(h):
    return re.sub(r"<[^>]+>", "", re.sub(r"<rt>.*?</rt>", "", h or ""))


def build(head, FOOT):
    with open(os.path.join(ROOT, "data", "conjunctions.json"), encoding="utf-8") as f:
        D = json.load(f)
    secs = D["sections"]
    count = {"cards": len(D["cards"]), "quiz": len(D["questions"]), "level": len(D["level"]), "apguide": 1,
             "sum": len(D["passages"]), "tsu": len(D["tsu"]), "kono": len(D["kono"]), "kek": len(D["kek"]),
             "story": len(D["story"]), "fix": len(D["fix"]), "news": len(D["news"]), "culture": len(D["culture"]),
             "books": len(D["books"]), "apmail": len(D["ap"]["emails"]), "apstory": len(D["ap"]["stories"]), "appres": len(D["ap"]["pres"])}
    def key(s):
        lv = s["lv"].split()
        return (min(ORDER.index(x) for x in lv), 0 if s["id"] == "cards" else 1)
    secs = sorted(secs, key=key)
    total = sum(count[s["id"]] for s in secs)
    title = "Japanese conjunctions: から, でも, つまり, 結局 with quizzes (JLPT N4–N2) | 接続詞カード"
    desc = ("Learn Japanese conjunctions (setsuzokushi) such as kara, dakara, demo, jitsu wa, sarani, tsumari, yosuru ni, kono yo ni and kekkyoku, "
            "with cards, quizzes, summaries, news, culture, famous stories and AP Japanese practice, by JLPT level N4, N3 and N2. "
            "日本語の接続詞（から・だから・でも・さらに・実は・つまり・要するに・このように・結局）をカード、クイズ、要約、ニュース、文化、名作、AP日本語の練習で学べます。")
    out = [head(title, desc)]
    out.append('<div id="cj-home">'
               '<header class="lx-hero wrap level-hero cj-hero"><div class="lx-head">'
               f'<p class="eyebrow">{B("Learn Japanese · Conjunctions · JLPT N4–N2", "日本語を学ぶ · 接続詞 · JLPT N4〜N2")}</p>'
               f'<h1 class="lx-title"><span data-lang="en">Japanese conjunctions</span><span data-lang="ja">接続詞カード</span></h1>'
               f'<p class="lx-sub" lang="ja"><span data-lang="en">接続詞カード</span><span data-lang="ja">Japanese conjunctions</span></p>'
               f'<p class="lead">{B("Linking words make Japanese easy to follow: から, だから, でも, 実は, さらに, つまり, 要するに, このように and 結局. Learn them with cards, then use them in quizzes, summaries, news, culture, famous stories and AP Japanese practice.", "接続詞を使うと、日本語の文がわかりやすくなります。から・だから、でも、実は、さらに、つまり、要するに、このように、結局。カードで覚えて、クイズ・要約・ニュース・文化・名作・AP日本語の練習で使いましょう。")}</p>'
               f'<ul class="lx-meta"><li><b>{len(secs)}</b> {B("practices", "の練習")}</li><li><b>{total}</b> {B("questions and readings", "問題と読みもの")}</li><li><b>N4–N2</b> {B("levels", "レベル")}</li></ul>'
               '</div></header>\n<div class="wrap cj-body">'
               f'<section class="level-pick"><h2>{B("Choose your level", "レベルを選ぶ")}</h2><div class="level-grid level-grid-4">'
               + "".join(f'<button type="button" class="chip level" data-filter="{lv}" aria-pressed="false"><b>{lv.upper()}</b><span>{B(*LV_NAME[lv])}</span></button>' for lv in ORDER)
               + f'<button type="button" class="chip level on" data-filter="all" aria-pressed="true"><b>{B("All", "すべて")}</b><span>{B("Every practice", "全部の練習")}</span></button>'
               '</div></section>\n'
               '<div class="cj-tools"><button type="button" class="cj-btn cj-fg" aria-pressed="true">'
               '<span data-lang="en" data-fg data-on="Furigana on" data-off="Furigana off">Furigana on</span>'
               '<span data-lang="ja" data-fg data-on="ふりがな ON" data-off="ふりがな OFF">ふりがな ON</span></button></div>\n'
               '<ol class="cj-list" data-filter-list>')
    for s in secs:
        lvs = s["lv"].split()
        search = f'{s["en"]} {plain(s["title"])} {s["den"]} {plain(s["desc"])}'.lower()
        out.append(f'<li class="cj-row" data-tags="{esc(s["lv"])}" data-search="{esc(search)}">'
                   f'<a href="#/{esc(s["id"])}"><span class="cj-lvs">' + "".join(f'<span class="lv-pill">{x.upper()}</span>' for x in lvs) + '</span>'
                   f'<span class="cj-name"><b>{esc(s["en"])}</b><span class="ja" lang="ja">{s["title"]}</span>'
                   f'<span class="d">{B(s["den"], plain(s["desc"]))}</span></span>'
                   f'<span class="cj-count">{count[s["id"]]}</span><span class="go" aria-hidden="true">&gt;</span></a></li>')
    out.append('</ol>\n'
               f'<p class="level-note">{B("Levels are a guide. The news is from October and November 2026. All texts were written for this page.", "レベルは目安です。ニュースは2026年10〜11月のできごとです。文章はすべてこのページのオリジナルです。")}</p>'
               '</div></div>\n'
               '<section class="wrap cj-view" id="cj-view" hidden aria-live="polite"></section>\n'
               '<script src="assets/js/conj.js" defer></script>\n')
    out.append(FOOT)
    with open(os.path.join(ROOT, SLUG + ".html"), "w", encoding="utf-8") as f:
        f.write("".join(out))
    return len(secs)
