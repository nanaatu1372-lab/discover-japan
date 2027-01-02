"""Phone screenshots for the Google Play listing (1080x1920, the app's view with ?source=play).
Needs Chrome and ffmpeg (GitHub Actions). Writes store/screenshots/*.png. Own code."""
import os, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://nanaatu1372-lab.github.io/discover-japan/"
PAGES = [("01-home", "index.html", 0), ("02-levels", "japanese-beginner.html", 0),
         ("03-furigana", "culture-kimono.html", 640), ("04-hiragana", "culture-hiragana.html", 560),
         ("05-conjunctions", "japanese-conjunctions.html", 0), ("06-map", "japan-travel-guide.html", 0)]


def main():
    out = os.path.join(ROOT, "store", "screenshots"); os.makedirs(out, exist_ok=True)
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    for name, page, top in PAGES:
        raw = f"/tmp/{name}.raw.png"
        subprocess.run([chrome, "--headless=new", "--hide-scrollbars", "--disable-gpu", "--no-sandbox",
                        "--force-device-scale-factor=2", f"--window-size=540,{top + 1100}", "--virtual-time-budget=9000",
                        f"--screenshot={raw}", SITE + page + "?source=play"], check=True, timeout=120)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-vf", f"crop=1080:1920:0:{top * 2}",
                        os.path.join(out, name + ".png")], check=True)
    print("store screenshots ready")


if __name__ == "__main__":
    main()
