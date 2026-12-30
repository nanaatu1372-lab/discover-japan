# Discover Nippon グッズ販売のしくみ（Printful＋Stripe、全自動）

お客さんがサイトで商品とサイズを選ぶ → Stripeで支払う → 注文が自動でPrintfulへ → Printfulが印刷・発送、という流れです。
サイトに出る名前は「Discover Nippon」だけです。

## なおみさんがすること（順番どおり）

### 1. Printful
1. Printfulで無料アカウントを作る（規約への同意はなおみさん）
2. 「Stores」→「Add store」→「Manual order platform / API」を選び、お店の名前を「Discover Nippon」にする
3. 「Billing」で支払い用のカードを登録する（注文ごとに、商品代と送料がこのカードから引き落とされます）
4. 「Settings」→「Stores」→「Branding」→「Packing slip」で、お店の名前を「Discover Nippon」にする
5. そのお店に商品を作る：Tシャツなどを選んでデザイン（なおみさんのオリジナルの絵だけ）をのせ、売値（Retail price）を決める
   - いまの設定では送料を別に取らないので、売値に送料を含めてください（送料を別にしたいときは教えてください）
6. Developers（developers.printful.com）で、そのお店用の「Private token」を作る
   - 権限：Orders、Sync products（またはStore）、Stores の読み書き
   - トークンはチャットに貼らず、次の Cloudflare にだけ入れてください

### 2. Cloudflare（注文をPrintfulに送る小さな仕組み。無料）
1. Cloudflareで無料アカウントを作る
2. 「Workers & Pages」→「Create」→「Create Worker」→ 名前を「discover-nippon-shop」にして作る
3. 「Edit code」を開き、中身を全部消して `worker/shop-worker.js` の中身を貼り、「Deploy」
4. 「Settings」→「Variables and Secrets」で、次を追加
   - 変数（Text）：
     - `SITE_URL` = `https://nanaatu1372-lab.github.io/discover-japan`
     - `ALLOWED_ORIGIN` = `https://nanaatu1372-lab.github.io`
     - `STORE_NAME` = `Discover Nippon`
     - `COUNTRIES` = 送る国（例：`US,CA,GB,AU,NZ,IE,DE,FR,NL,IT,ES,SE,DK,NO,FI,BE,AT,CH,SG,HK,TW,KR,JP`）
     - `SHIPPING_FEE` = `0`
   - 秘密の値（Secret）：
     - `PRINTFUL_TOKEN` = 1-6 のトークン
     - `STRIPE_SECRET_KEY` = 3-1 のキー
     - `STRIPE_WEBHOOK_SECRET` = 3-2 の whsec_ で始まる値
5. Worker の住所（`https://discover-nippon-shop.〇〇.workers.dev`）をメモする

### 3. Stripe
1. 「開発者」→「APIキー」で、制限付きキーを作る（権限：Checkout Sessions を「書き込み」）。これを Cloudflare の `STRIPE_SECRET_KEY` に入れる
2. 「開発者」→「Webhook」→「エンドポイントを追加」
   - URL：`https://discover-nippon-shop.〇〇.workers.dev/webhook`
   - イベント：`checkout.session.completed`
   - 表示される署名シークレット（whsec_…）を Cloudflare の `STRIPE_WEBHOOK_SECRET` に入れる
3. 「設定」→「公開ビジネス情報」で、お店の表示名を「Discover Nippon」、問い合わせ先を nihongomichi.support@gmail.com にする（支払い画面と領収書に出ます）

### 4. 送ってほしいもの
- Worker の住所（`https://〜.workers.dev`）だけ。これは秘密ではありません。サイトに入れると、Printfulの商品がページに出て買えるようになります
- キーやトークン、パスワードは送らないでください

## ためし方
- まず Stripe のテスト用キー（`sk_test_`／`rk_test_`）で入れると、注文は Printful に「下書き」で入るだけで、印刷も引き落としもされません
- テスト用カード 4242 4242 4242 4242 で買ってみて、Printful の Orders に下書きが入れば成功です
- 本番のキーに替えると、支払いのあと自動で Printful に注文が確定します
