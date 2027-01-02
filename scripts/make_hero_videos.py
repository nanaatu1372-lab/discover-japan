"""Makes the silent background clips for the Lessons by level page from free Wikimedia Commons
videos (data/hero-videos.json): assets/hero/<id>.mp4 (720p, H.264, no sound) and <id>.jpg (first
frame), plus tmp/hero-check/<id>.jpg (9 frames from the whole original, to choose a start).
A clip is made again only when its file, start or length changes. Needs ffmpeg. Own code."""
import json, os, subprocess, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "DiscoverJapanSite/1.0 (https://github.com/nanaatu1372-lab/discover-japan)"
import time


def run(cmd):
    print(" ".join(cmd)[:200]); subprocess.run(cmd, check=True)


def fetch(name, path):
    """The original file, found through the Commons API; waits and tries again when asked to slow down."""
    api = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url", "titles": "File:" + name})
    for wait in (0, 20, 60, 120, 240):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(urllib.request.Request(api, headers={"User-Agent": UA}), timeout=60) as r:
                url = next(iter(json.load(r)["query"]["pages"].values()))["imageinfo"][0]["url"]
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=600) as r, open(path, "wb") as f:
                f.write(r.read())
            return
        except Exception as e:
            print("fetch failed, waiting:", name, e)
    raise SystemExit("could not fetch " + name)


def height(src):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=height",
                          "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip()
    try:
        return int(out.splitlines()[0])
    except Exception:
        return 1080


def strip(src, out, image=False, n=3):
    """9 frames from the whole original (or the photo itself), to choose a start point."""
    if image:
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", "scale=600:-2", "-q:v", "5", out]); return
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                               capture_output=True, text=True).stdout.strip() or 30)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", f"fps={n * n}/{dur:.2f},scale=320:-2,tile={n}x{n}", "-frames:v", "1",
         "-q:v", "6", out])


def candidates(cfg, chk):
    """Check strips for clips we might use (data/hero-videos.json "candidates"); not used on the site."""
    for i, name in enumerate(cfg.get("candidates", [])):
        out = os.path.join(chk, f"cand-{i + 1}.jpg")
        mark = out + ".txt"
        if os.path.exists(mark) and open(mark, encoding="utf-8").read() == name:
            continue
        src = "/tmp/hero-cand"
        fetch(name, src)
        strip(src, out, n=5)
        open(mark, "w", encoding="utf-8").write(name)
        os.remove(src)
        time.sleep(10)


def main():
    cfg = json.load(open(os.path.join(ROOT, "data", "hero-videos.json"), encoding="utf-8"))
    out = os.path.join(ROOT, "assets", "hero"); chk = os.path.join(ROOT, "tmp", "hero-check")
    os.makedirs(out, exist_ok=True); os.makedirs(chk, exist_ok=True)
    stamp_p = os.path.join(out, "made.json")
    stamp = json.load(open(stamp_p)) if os.path.exists(stamp_p) else {}
    for c in cfg["clips"]:
        key = f'{c["file"]}|{c["start"]}|{c["dur"]}'
        mp4 = os.path.join(out, c["id"] + ".mp4")
        if stamp.get(c["id"]) == key and os.path.exists(mp4):
            continue
        src = "/tmp/hero-src-" + c["id"]
        if not os.path.exists(src):
            fetch(c["file"], src)
        enc = ["-c:v", "libx264", "-preset", "slow", "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4]
        if c.get("image"):
            # a sharp photo, pushed in slowly: y = where the 16:9 window sits in the picture (0 top, 1 bottom)
            d, y = float(c["dur"]), float(c.get("y", 0.3))
            vf = (f"scale=2112:-2:flags=lanczos,crop=2112:1188:0:(ih-1188)*{y},fps=30,"
                  f"scale=w='2*trunc(1920*(1+0.08*t/{d})/2)':h=-2:eval=frame:flags=lanczos,crop=1920:1080,setsar=1")
            run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-t", str(d), "-i", src,
                 "-an", "-vf", vf] + enc)
        else:
            sharp = ",unsharp=5:5:0.8" if height(src) < 1080 else ""
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(c["start"]), "-i", src, "-t", str(c["dur"]), "-an",
                 "-vf", f"scale=-2:1080:flags=lanczos{sharp},fps=30"] + enc)
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-frames:v", "1", "-q:v", "4",
             os.path.join(out, c["id"] + ".jpg")])
        strip(src, os.path.join(chk, c["id"] + ".jpg"), c.get("image"))
        stamp[c["id"]] = key
        json.dump(stamp, open(stamp_p, "w"), indent=1)
        time.sleep(10)
    candidates(cfg, chk)
    print("hero clips ready")


if __name__ == "__main__":
    main()
