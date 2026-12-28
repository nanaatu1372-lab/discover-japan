"""Fetch the latest note articles from the RSS feed and write data/notes.json.
Runs on GitHub Actions once a day. Uses only the Python standard library."""
import json, re, sys, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://note.com/nihongomichi/rss"
OUT = "data/notes.json"
MAX = 12
MEDIA = "{http://search.yahoo.com/mrss/}"

def safe(u):
    return u if isinstance(u, str) and u.startswith("https://") else ""

def main():
    req = urllib.request.Request(FEED, headers={"User-Agent": "discover-japan-site-notes/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    notes = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        url = safe((item.findtext("link") or "").strip())
        if not title or not url.startswith("https://note.com/"):
            continue
        img = ""
        th = item.find(MEDIA + "thumbnail")
        if th is not None:
            img = safe((th.text or th.get("url") or "").strip())
        date = ""
        try:
            date = parsedate_to_datetime(item.findtext("pubDate")).strftime("%Y-%m-%d")
        except Exception:
            pass
        notes.append({"title": title, "url": url, "image": img, "date": date})
        if len(notes) >= MAX:
            break
    if not notes:
        print("No articles found; keeping the old file.")
        return 0
    with open(OUT, encoding="utf-8") as f:
        data = json.load(f)
    data["notes"] = notes
    data["updated"] = notes[0]["date"] or data.get("updated", "")
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"Wrote {len(notes)} articles.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
