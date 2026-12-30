/*
 * Discover Nippon shop: a small Cloudflare Worker between the site, Stripe and Printful.
 *
 *  GET  /products  -> the goods from your Printful store (name, photos, sizes, prices)
 *  POST /checkout  -> makes a Stripe Checkout page for one item and returns its address
 *  POST /webhook   -> Stripe calls this after a payment; the order goes to Printful automatically
 *
 * Secrets (set in Cloudflare, never in this file):
 *  STRIPE_SECRET_KEY      sk_live_... (or sk_test_... to try it)
 *  STRIPE_WEBHOOK_SECRET  whsec_...
 *  PRINTFUL_TOKEN         Printful private token for the store
 * Plain settings (wrangler.toml [vars]):
 *  SITE_URL, ALLOWED_ORIGIN, COUNTRIES, SHIPPING_FEE, STORE_NAME, PRINTFUL_STORE_ID (only for an account-level token)
 */

const PF = "https://api.printful.com";
const ST = "https://api.stripe.com/v1";

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    const cors = corsHeaders(req, env);
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    try {
      if (url.pathname === "/products" && req.method === "GET") return json(await products(env, ctx), 200, cors, 300);
      if (url.pathname === "/checkout" && req.method === "POST") return json(await checkout(req, env), 200, cors);
      if (url.pathname === "/webhook" && req.method === "POST") return await webhook(req, env);
      return json({ error: "not found" }, 404, cors);
    } catch (e) {
      return json({ error: String(e.message || e) }, 500, cors);
    }
  },
};

/* ---------- helpers ---------- */
function corsHeaders(req, env) {
  const origin = req.headers.get("Origin") || "";
  const ok = (env.ALLOWED_ORIGIN || "").split(",").map((s) => s.trim()).filter(Boolean);
  return {
    "Access-Control-Allow-Origin": ok.includes(origin) ? origin : ok[0] || "",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    Vary: "Origin",
  };
}
function json(data, status, headers, maxAge) {
  const h = { "Content-Type": "application/json; charset=utf-8", ...headers };
  if (maxAge) h["Cache-Control"] = `public, max-age=${maxAge}`;
  return new Response(JSON.stringify(data), { status, headers: h });
}
async function pf(env, path, init = {}) {
  const headers = { Authorization: `Bearer ${env.PRINTFUL_TOKEN}`, "Content-Type": "application/json" };
  if (env.PRINTFUL_STORE_ID) headers["X-PF-Store-Id"] = env.PRINTFUL_STORE_ID;
  const r = await fetch(PF + path, { ...init, headers: { ...headers, ...(init.headers || {}) } });
  const data = await r.json();
  if (!r.ok) throw new Error(`Printful ${r.status}: ${(data.error && data.error.message) || data.result || "error"}`);
  return data.result;
}
async function stripe(env, path, form) {
  const r = await fetch(ST + path, {
    method: form ? "POST" : "GET",
    headers: { Authorization: `Bearer ${env.STRIPE_SECRET_KEY}`, "Content-Type": "application/x-www-form-urlencoded" },
    body: form ? new URLSearchParams(form).toString() : undefined,
  });
  const data = await r.json();
  if (!r.ok) throw new Error(`Stripe ${r.status}: ${(data.error && data.error.message) || "error"}`);
  return data;
}
const cents = (s) => Math.round(parseFloat(s) * 100);

/* ---------- GET /products: what is in the Printful store ---------- */
async function products(env, ctx) {
  const cache = caches.default;
  const key = new Request("https://cache.local/products");
  const hit = await cache.match(key);
  if (hit) return hit.json();
  const list = await pf(env, "/store/products?limit=100");
  const out = [];
  for (const p of list) {
    if (p.is_ignored) continue;
    const d = await pf(env, `/store/products/${p.id}`);
    const vs = (d.sync_variants || []).filter((v) => !v.is_ignored && v.retail_price);
    if (!vs.length) continue;
    out.push({
      id: d.sync_product.id,
      name: d.sync_product.name,
      image: d.sync_product.thumbnail_url,
      variants: vs.map((v) => ({
        id: v.id,
        name: v.name,
        size: v.size || "",
        color: v.color || "",
        price: v.retail_price,
        currency: (v.currency || "USD").toUpperCase(),
        image: ((v.files || []).find((f) => f.type === "preview") || {}).preview_url || d.sync_product.thumbnail_url,
      })),
    });
  }
  ctx.waitUntil(cache.put(key, new Response(JSON.stringify(out), { headers: { "Cache-Control": "max-age=300" } })));
  return out;
}

/* ---------- POST /checkout: a Stripe Checkout page for one item ---------- */
async function checkout(req, env) {
  const body = await req.json();
  const variantId = parseInt(body.variant, 10);
  const qty = Math.min(10, Math.max(1, parseInt(body.quantity, 10) || 1));
  if (!variantId) throw new Error("no item chosen");
  // the price always comes from Printful, never from the browser
  const v = (await pf(env, `/store/variants/${variantId}`));
  if (!v || v.is_ignored || !v.retail_price) throw new Error("this item is not for sale");
  const site = env.SITE_URL.replace(/\/$/, "");
  const countries = (env.COUNTRIES || "US,CA,GB,AU,JP").split(",").map((s) => s.trim()).filter(Boolean);
  const form = {
    mode: "payment",
    "line_items[0][quantity]": String(qty),
    "line_items[0][price_data][currency]": (v.currency || "USD").toLowerCase(),
    "line_items[0][price_data][unit_amount]": String(cents(v.retail_price)),
    "line_items[0][price_data][product_data][name]": v.name,
    "metadata[pf_variant]": String(v.id),
    "metadata[quantity]": String(qty),
    "phone_number_collection[enabled]": "true",
    success_url: `${site}/goods.html?thanks=1`,
    cancel_url: `${site}/goods.html`,
  };
  const img = ((v.files || []).find((f) => f.type === "preview") || {}).preview_url;
  if (img) form["line_items[0][price_data][product_data][images][0]"] = img;
  countries.forEach((c, i) => (form[`shipping_address_collection[allowed_countries][${i}]`] = c));
  const fee = parseFloat(env.SHIPPING_FEE || "0");
  if (fee > 0) {
    form["shipping_options[0][shipping_rate_data][type]"] = "fixed_amount";
    form["shipping_options[0][shipping_rate_data][display_name]"] = "Shipping";
    form["shipping_options[0][shipping_rate_data][fixed_amount][amount]"] = String(Math.round(fee * 100));
    form["shipping_options[0][shipping_rate_data][fixed_amount][currency]"] = (v.currency || "USD").toLowerCase();
  }
  const s = await stripe(env, "/checkout/sessions", form);
  return { url: s.url };
}

/* ---------- POST /webhook: paid -> Printful order ---------- */
async function webhook(req, env) {
  const raw = await req.text();
  if (!(await verifyStripe(raw, req.headers.get("Stripe-Signature") || "", env.STRIPE_WEBHOOK_SECRET))) {
    return new Response("bad signature", { status: 400 });
  }
  const evt = JSON.parse(raw);
  if (evt.type !== "checkout.session.completed") return new Response("ignored", { status: 200 });
  const s = evt.data.object;
  if (s.payment_status !== "paid") return new Response("not paid", { status: 200 });
  const variant = parseInt((s.metadata || {}).pf_variant, 10);
  const qty = parseInt((s.metadata || {}).quantity, 10) || 1;
  if (!variant) return new Response("no item", { status: 200 });
  const ship = (s.collected_information && s.collected_information.shipping_details) || s.shipping_details || {};
  const a = ship.address || {};
  const c = s.customer_details || {};
  const v = await pf(env, `/store/variants/${variant}`);
  const order = {
    external_id: s.id.slice(-32).replace(/[^A-Za-z0-9_-]/g, ""),   // one order per payment, even if Stripe calls twice
    recipient: {
      name: ship.name || c.name || "",
      address1: a.line1 || "",
      address2: a.line2 || "",
      city: a.city || "",
      state_code: a.state || "",
      country_code: a.country || "",
      zip: a.postal_code || "",
      email: c.email || "",
      phone: c.phone || "",
    },
    items: [{ sync_variant_id: variant, quantity: qty, retail_price: v.retail_price }],
    packing_slip: { store_name: env.STORE_NAME || "Discover Nippon", custom_order_id: s.id.slice(-12) },
  };
  try {
    // with Stripe test keys the Printful order stays a draft, so a test never prints or charges your card
    const live = !String(env.STRIPE_SECRET_KEY || "").startsWith("sk_test") && !String(env.STRIPE_SECRET_KEY || "").startsWith("rk_test");
    await pf(env, live ? "/orders?confirm=true" : "/orders", { method: "POST", body: JSON.stringify(order) });
  } catch (e) {
    // Printful refuses a second order with the same id: that means it is already there
    if (/external|already/i.test(String(e.message))) return new Response("already sent", { status: 200 });
    return new Response(String(e.message), { status: 500 });   // Stripe tries again later
  }
  return new Response("ok", { status: 200 });
}

async function verifyStripe(payload, header, secret) {
  if (!secret || !header) return false;
  const parts = Object.fromEntries(header.split(",").map((kv) => kv.split("=")).filter((x) => x.length === 2).map(([k, v]) => [k.trim(), v]));
  const sigs = header.split(",").filter((p) => p.trim().startsWith("v1=")).map((p) => p.trim().slice(3));
  const t = parts.t;
  if (!t || !sigs.length) return false;
  if (Math.abs(Date.now() / 1000 - parseInt(t, 10)) > 300) return false;   // older than 5 minutes
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const mac = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(`${t}.${payload}`));
  const hex = [...new Uint8Array(mac)].map((b) => b.toString(16).padStart(2, "0")).join("");
  return sigs.some((s) => timingSafeEqual(s, hex));
}
function timingSafeEqual(a, b) {
  if (a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}
