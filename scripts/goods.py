"""Goods page (goods.html): T-shirts and other goods, made to order and shipped by SUZURI.
Data: data/goods.json. While an item has no SUZURI link it shows "Coming soon"."""
import html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
esc = html.escape


def B(en, ja):
    return f'<span data-lang="en">{esc(en)}</span><span data-lang="ja">{esc(ja)}</span>'


def build(head, FOOT):
    try:
        cfg = json.load(open(os.path.join(ROOT, "data", "goods.json"), encoding="utf-8"))
    except Exception:
        return 0
    shop = cfg.get("shop") or ""
    cards = []
    for it in cfg["items"]:
        url = it.get("url") or ""
        btn = (f'<a class="btn-buy" href="{esc(url)}" target="_blank" rel="noopener">{B("Buy on SUZURI", "SUZURIで買う")} <span aria-hidden="true">&gt;</span></a>'
               if url.startswith("https://") else f'<span class="goods-soon">{B("Coming soon", "準備中")}</span>')
        cards.append(f'<article class="goods-card"><figure><img src="{esc(it["img"])}" alt="{esc(it["name"][0])}" loading="lazy"></figure>'
                     f'<p class="goods-type">{B(*it["type"])}</p><h3>{B(*it["name"])}</h3>{btn}</article>')
    shop_btn = (f'<p><a class="btn-buy" href="{esc(shop)}" target="_blank" rel="noopener">{B("See the whole shop on SUZURI", "SUZURIのお店をすべて見る")} <span aria-hidden="true">&gt;</span></a></p>'
                if shop.startswith("https://") else
                f'<p class="goods-note">{B("The shop opens soon. Each item will link to its page on SUZURI.", "お店はもうすぐ開きます。各商品からSUZURIの商品ページへ行けるようになります。")}</p>')
    doc = head("Japanese T-shirts & Goods: Kappa and Tengu Merch | 日本語Tシャツ・グッズ",
               "Japanese T-shirts, tote bags, keychains and stickers with Kappa and Tengu from the Japanese textbook series. "
               "Made to order. 日本語Tシャツ、トートバッグ、キーホルダー、ステッカー。カッパとテングのグッズ。")
    doc += ('<div class="wrap goods">'
            f'<p class="eyebrow">{B("Discover Nippon · Goods", "Discover Nippon · グッズ")}</p>'
            f'<h1 class="goods-title">{B("Japanese T-shirts and goods", "日本語Tシャツとグッズ")}</h1>'
            f'<p class="lead">{B("T-shirts, tote bags, keychains and stickers with Kappa and Tengu, the two guides of our Japanese textbooks. Every item is made after you order.", "日本語の教科書の案内役、カッパとテングのTシャツ・トートバッグ・キーホルダー・ステッカー。どれも注文を受けてから作ります。")}</p>'
            f'<div class="goods-grid">{"".join(cards)}</div>'
            + shop_btn +
            f'<h2>{B("How ordering works", "注文のしかた")}</h2><ul>'
            f'<li>{B("You buy on SUZURI, a Japanese print-on-demand shop. SUZURI takes the payment, prints the item and ships it.", "購入は日本のオンデマンド印刷サービスSUZURIで。支払い・印刷・発送はSUZURIが行います。")}</li>'
            f'<li>{B("Orders from outside Japan go through WorldShopping, a buying service SUZURI works with. Fees and delivery times depend on your country.", "海外からの注文は、SUZURIが提携する購入代行サービスWorldShoppingを通します。手数料や届くまでの日数は国によって変わります。")}</li>'
            f'<li>{B("Questions about this site: nihongomichi.support@gmail.com", "このサイトについてのお問い合わせ：nihongomichi.support@gmail.com")}</li></ul>'
            '</div>\n' + FOOT)
    with open(os.path.join(ROOT, "goods.html"), "w", encoding="utf-8") as f:
        f.write(doc)
    return len(cards)
