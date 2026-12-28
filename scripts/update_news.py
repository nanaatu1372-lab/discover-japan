"""Fetch bright travel news about Japan from two feeds and write data/news.json.
Sources: Japan Travel (japantravel.com) and JNTO (Japan National Tourism Organization).
Runs on GitHub Actions once a day. Uses only the Python standard library.
Only the title, date and link are kept; visitors read the article on the source site."""
import json, re, sys, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

FEEDS = [
    {"name": "Japan Travel", "urls": ["https://en.japantravel.com/feed/latest/en/latest.rss",
                                      "https://en.japantravel.com/rss",
                                      "https://en.jt2.japantravel.com/feed/latest/en/latest.rss"],
     "hosts": ("en.japantravel.com", "japantravel.com")},
    {"name": "JNTO", "urls": ["https://www.jnto.go.jp/en/news/rss.xml"],
     "hosts": ("www.jnto.go.jp",)},
]
OUT = "data/news.json"
MAX = 6
UA = {"User-Agent": "discover-japan-site-news/1.0"}

# Leave out dark or worrying news (the site shows only bright topics).
DARK = re.compile(r"\b(death|dead|dies|died|kill|killed|killing|murder|crime|criminal|arrest|police|"
                  r"earthquake|quake|tsunami|typhoon|storm|flood|landslide|eruption|disaster|emergency|"
                  r"evacuat\w*|warning|alert|accident|crash|collision|injur\w*|fire|blaze|bear attack|"
                  r"attack|scam|fraud|theft|stolen|missing|suspend\w*|cancel\w*|closure|closed|strike|"
                  r"outbreak|virus|infection|pandemic|war|protest|lawsuit|fine[sd]?|ban|banned|"
                  r"price increase|prices rise|surcharge|overtourism|complain\w*)\b", re.I)


def text(el, tag):
    n = el.find(tag)
    return (n.text or "").strip() if n is not None and n.text else ""


def read_feed(feed):
    """Try each address of a source until one gives a feed."""
    last = None
    for url in feed["urls"]:
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=40) as r:
                root = ET.fromstring(r.read())
            if root.find(".//item") is not None:
                return root
            last = f"{url}: no items"
        except Exception as e:
            last = f"{url}: {e}"
        print("  tried", last, file=sys.stderr)
    raise RuntimeError(last)


def fetch(feed):
    root = read_feed(feed)
    items = []
    for it in root.iter("item"):
        title = re.sub(r"\s+", " ", text(it, "title"))[:160]
        link = text(it, "link")
        u = urllib.parse.urlparse(link)
        if not title or u.scheme != "https" or u.netloc not in feed["hosts"]:
            continue
        if DARK.search(title) or DARK.search(text(it, "category")):
            continue
        try:
            when = parsedate_to_datetime(text(it, "pubDate")).astimezone(timezone.utc)
        except Exception:
            continue
        items.append({"title": title, "link": link, "date": when.strftime("%Y-%m-%d"),
                      "source": feed["name"], "_t": when.timestamp()})
    return items[:20]


def main():
    try:
        with open(OUT, encoding="utf-8") as f:
            old = json.load(f)
    except Exception:
        old = {"items": []}
    items, ok = [], 0
    for feed in FEEDS:
        try:
            got = fetch(feed)
            items += got
            ok += 1
            print(f"{feed['name']}: {len(got)} items")
        except Exception as e:
            print(f"{feed['name']}: skipped ({e})", file=sys.stderr)
            # keep this source's earlier items so the list doesn't empty out
            items += [dict(i, _t=0) for i in old.get("items", []) if i.get("source") == feed["name"]]
    if not ok:
        print("No feed could be read; keeping the old list.")
        return
    items.sort(key=lambda i: (i["date"], i["_t"]), reverse=True)
    # mix both sources: no more than 4 from one source
    out, count = [], {}
    for i in items:
        if count.get(i["source"], 0) >= 4:
            continue
        count[i["source"]] = count.get(i["source"], 0) + 1
        out.append({k: v for k, v in i.items() if k != "_t"})
        if len(out) >= MAX:
            break
    data = {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "items": out}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"Wrote {len(out)} news items")


if __name__ == "__main__":
    main()
