"""Makes the silent background clips for the Lessons by level page from free Wikimedia Commons
videos (data/hero-videos.json): assets/hero/<id>.mp4 (720p, H.264, no sound) and <id>.jpg (first
frame), plus tmp/hero-check/<id>.jpg (9 frames from the whole original, to choose a start).
A clip is made again only when its file, start or length changes. Needs ffmpeg. Own code."""
import json, os, subprocess, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "DiscoverNipponBuild/1.0 (GitHub Actions; static site build)"


def run(cmd):
    print(" ".join(cmd)[:200]); subprocess.run(cmd, check=True)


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
            url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(c["file"].replace(" ", "_"))
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=300) as r, open(src, "wb") as f:
                f.write(r.read())
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(c["start"]), "-i", src, "-t", str(c["dur"]), "-an",
             "-vf", "scale=-2:720,fps=30", "-c:v", "libx264", "-preset", "slow", "-crf", "30", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", mp4])
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-frames:v", "1", "-vf", "scale=-2:720", "-q:v", "5",
             os.path.join(out, c["id"] + ".jpg")])
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                                   capture_output=True, text=True).stdout.strip() or 30)
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", f"fps=9/{dur:.2f},scale=320:-2,tile=3x3", "-frames:v", "1",
             "-q:v", "6", os.path.join(chk, c["id"] + ".jpg")])
        stamp[c["id"]] = key
        json.dump(stamp, open(stamp_p, "w"), indent=1)
    print("hero clips ready")


if __name__ == "__main__":
    main()
