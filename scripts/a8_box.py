"""Booking links from A8.net (affiliate) shown on prefecture and season pages.
The a8mat codes belong to the site "Discover Japan" in A8.net and carry no personal name."""
import html

LINKS = {
    "jalan": ("3THDEG+ASS3KQ+14CS+64JTE",
              "Search hotels and ryokan on Jalan", "じゃらんnetで宿・旅館を探す"),
    "jalan_onsen": ("3THDEG+ASS3KQ+14CS+63WO2",
                    "Hot-spring ryokan on Jalan", "じゃらんnetで温泉宿を探す"),
    "ikyu": ("45C32D+EJXHWA+1OK+5YJRM",
             "Luxury hotels and ryokan on Ikyu.com", "一休.comで上質なホテル・旅館を探す"),
    "nta": ("3THDEG+A9Q87U+Z9G+NZ4J6",
            "Shinkansen + hotel sets on Nippon Travel Agency", "日本旅行で新幹線＋宿のセットプランを探す"),
}


def _b(en, ja):
    return f'<span data-lang="en">{html.escape(en)}</span><span data-lang="ja">{html.escape(ja)}</span>'


def box(keys=("jalan", "ikyu", "nta")):
    items = []
    pixels = []
    for k in keys:
        code, en, ja = LINKS[k]
        items.append(f'<li><a class="btn-out a8" href="https://px.a8.net/svt/ejp?a8mat={code}" '
                     f'target="_blank" rel="nofollow sponsored noopener">{_b(en, ja)} ↗</a></li>')
        pixels.append(f'<img class="a8-px" width="1" height="1" src="https://www10.a8.net/0.gif?a8mat={code}" alt="">')
    return ('<section class="a8-box" aria-label="Booking links (advertisement)">'
            f'<p class="a8-label">PR</p>'
            f'<h2>{_b("Plan your stay", "宿と旅の予約")}</h2>'
            f'<ul class="link-list">{"".join(items)}</ul>'
            f'<p class="a8-note">{_b("Advertisement (affiliate links via A8.net). These booking sites are in Japanese.", "広告（A8.netのアフィリエイトリンク）です。予約サイトは日本語です。")}</p>'
            + "".join(pixels) + '</section>\n')
