"""Download illustrations listed in data/external-art.json (only from sources whose terms allow use on this site)."""
import json, os, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for a in json.load(open(os.path.join(ROOT, "data", "external-art.json"))):
    p = os.path.join(ROOT, a["path"])
    if os.path.exists(p) and os.path.getsize(p) > 1000:
        continue
    os.makedirs(os.path.dirname(p), exist_ok=True)
    req = urllib.request.Request(a["url"], headers={"User-Agent": "Mozilla/5.0 (site build)"})
    with urllib.request.urlopen(req, timeout=60) as r, open(p, "wb") as f:
        f.write(r.read())
    print("saved", a["path"], os.path.getsize(p))
