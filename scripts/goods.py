"""Goods page (goods.html): Discover Nippon T-shirts and goods, made to order.
Data: data/goods.json. When "worker" holds the shop Worker's address, the page shows the
products from the Printful store and sells them through Stripe Checkout (see worker/)."""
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
    worker = (cfg.get("worker") or "").rstrip("/")
    cards = "".join(
        f'<article class="goods-card"><figure><img src="{esc(it["img"])}" alt="{esc(it["name"][0])}" loading="lazy"></figure>'
        f'<p class="goods-type">{B(*it["type"])}</p><h3>{B(*it["name"])}</h3>'
        f'<span class="goods-soon">{B("Coming soon", "準備中")}</span></article>' for it in cfg["items"])
    doc = head("Shop: Japanese T-shirts & Goods, Kappa and Tengu Merch | ショップ：日本語Tシャツ・グッズ",
               "Japanese T-shirts, tote bags, keychains and stickers with Kappa and Tengu, from Discover Nippon. "
               "Made to order and shipped worldwide. 日本語Tシャツ、トートバッグ、キーホルダー、ステッカー。カッパとテングのグッズ。")
    if worker:
        doc = doc.replace("connect-src 'self'", f"connect-src 'self' {esc(worker)}", 1)
        doc = doc.replace("img-src 'self'", "img-src 'self' https://files.cdn.printful.com https://*.printful.com", 1)
    doc = doc.replace("</head>", '<script src="assets/js/goods.js" defer></script>\n</head>', 1)
    doc += (f'<div class="wrap goods" data-worker="{esc(worker)}">'
            f'<p class="eyebrow">{B("Discover Nippon · Shop", "Discover Nippon · ショップ")}</p>'
            f'<h1 class="goods-title">{B("Japanese T-shirts and goods", "日本語Tシャツとグッズ")}</h1>'
            f'<p class="lead">{B("T-shirts, tote bags, keychains and stickers with Kappa and Tengu, the two guides of our Japanese textbooks. Every item is made after you order and shipped to you.", "日本語の教科書の案内役、カッパとテングのTシャツ・トートバッグ・キーホルダー・ステッカー。どれも注文を受けてから作り、お届けします。")}</p>'
            f'<p class="goods-thanks" hidden>{B("Thank you for your order! A confirmation email is on its way, and we will email you the tracking number when it ships.", "ご注文ありがとうございます！確認のメールをお送りします。発送したら追跡番号もメールでお知らせします。")}</p>'
            f'<div class="goods-grid" data-goods-grid>{cards}</div>'
            f'<p class="goods-msg" role="status" hidden></p>'
            f'<h2>{B("Ordering and shipping", "注文と配送")}</h2><ul>'
            f'<li>{B("Pay securely by card on the Stripe checkout page.", "お支払いはStripeの安全な画面でカード決済です。")}</li>'
            f'<li>{B("Each item is printed after you order. It usually ships within about a week, and delivery time depends on your country.", "ご注文のあとに印刷します。発送までの目安は約1週間で、届くまでの日数は国によって変わります。")}</li>'
            f'<li>{B("Made to order, so we cannot take returns for a change of mind or size. If your item arrives damaged or misprinted, email us with a photo within 30 days and we will replace it.", "受注生産のため、お客様のご都合（サイズ違いなど）による返品はお受けできません。傷や印刷の不良があった場合は、30日以内に写真をつけてメールでご連絡ください。交換いたします。")}</li>'
            f'<li>{B("Questions: nihongomichi.support@gmail.com", "お問い合わせ：nihongomichi.support@gmail.com")}</li></ul>'
            '</div>\n' + FOOT)
    with open(os.path.join(ROOT, "goods.html"), "w", encoding="utf-8") as f:
        f.write(doc)
    return len(cfg["items"])
