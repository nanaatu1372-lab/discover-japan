"""A vertical (9:16) silent video for Instagram: the kabuki rider crosses a white screen, the words
appear letter by letter, the lesson-theme clips play (data/hero-videos.json), then the site's lesson
screens show that you can learn Japanese there, and an end card. Writes
tmp/insta/discover-nippon-learn-japanese.mp4 and tmp/insta/credits.txt. Needs ffmpeg, Noto CJK
and Chrome (for the screen pictures). Reuses the originals make_hero_videos.py downloaded. Own code."""
import json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from make_hero_videos import fetch  # noqa: E402

FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
W, H, X, FPS = 1080, 1920, 0.5, 30
SITE = "https://nanaatu1372-lab.github.io/discover-japan/"
TMP = "/tmp/insta"
ENC = ["-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS), "-an"]
_n = [0]


def tf(s):
    _n[0] += 1
    p = f"{TMP}/t{_n[0]}.txt"
    open(p, "w", encoding="utf-8").write(s)
    return p


def dt(text, font, size, x, y, color, a, b=None):
    en = f"gte(t,{a:.2f})" if b is None else f"between(t,{a:.2f},{b:.2f})"
    return f"drawtext=fontfile={font}:textfile={tf(text)}:fontcolor={color}:fontsize={size}:x={x}:y={y}:enable='{en}'"


def typed(text, font, size, x, y, color, t0, step, end):
    """One drawtext per growing prefix, so the words appear a letter at a time."""
    out, chars = [], list(text)
    for i in range(1, len(chars) + 1):
        a = t0 + (i - 1) * step
        b = (t0 + i * step) if i < len(chars) else end
        if chars[i - 1] == " " and i < len(chars):
            continue
        out.append(dt("".join(chars[:i]), font, size, x, y, color, a, b))
    return out, t0 + len(chars) * step


def run(cmd):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + cmd, check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


def intro(path):
    D = 5.6
    rider = os.path.join(ROOT, "tmp", "insta", "rider.png")
    f = [f"[1:v]scale=-1:720[r]", f"[0:v][r]overlay=x='-w+(W+w)*min(t/2.6\\,1)':y=430:enable='lt(t,2.65)'[b]"]
    d, t = typed("Learn Japanese", FB, 104, 70, "h-820", "black", 1.9, 0.06, D)
    d2, t = typed("through Japan.", FB, 104, 70, "h-690", "black", t + 0.05, 0.06, D)
    d3, t = typed("日本を通して、日本語を学ぶ。", FR, 50, 74, "h-540", "black", t + 0.1, 0.07, D)
    f.append("[b]" + ",".join(d + d2 + d3) + "[v]")
    run(["-f", "lavfi", "-t", str(D), "-i", f"color=c=white:s={W}x{H}:r={FPS}", "-loop", "1", "-t", str(D), "-i", rider,
         "-filter_complex", ";".join(f), "-map", "[v]"] + ENC + [path])


def clip(c, path):
    src = "/tmp/hero-src-" + c["id"]
    if not os.path.exists(src):
        fetch(c["file"], src)
    d = [f"scale=-2:{H}", f"crop={W}:{H}", f"fps={FPS}", "setsar=1",
         "drawbox=x=0:y=0:w=iw:h=ih:color=black@0.28:t=fill",
         dt(c["en"], FB, 58, 70, "h-260", "white", 0.3), dt(c["ja"], FR, 42, 72, "h-185", "white", 0.3)]
    run(["-ss", str(c["start"]), "-t", str(c["dur"]), "-i", src, "-vf", ",".join(d)] + ENC + [path])


def shot(url, png, top=0):
    """A phone-size picture of the page from `top` px down, 850 px tall. The window is taller so the
    floating matcha box (fixed at the bottom) stays outside the picture."""
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    raw = png + ".raw.png"
    subprocess.run([chrome, "--headless=new", "--hide-scrollbars", "--disable-gpu", "--no-sandbox",
                    "--force-device-scale-factor=2", f"--window-size=540,{top + 1100}", "--virtual-time-budget=6000",
                    f"--screenshot={raw}", url], check=True, timeout=120)
    run(["-i", raw, "-vf", f"crop=1080:1700:0:{top * 2}", png])


def screen(url, en, ja, path, top=0):
    png = path + ".png"
    shot(url, png, top)
    D = 3.0
    f = [f"[1:v]scale={W - 120}:-2[s]", f"[0:v][s]overlay=x=60:y=330[b]",
         "[b]" + ",".join([dt(en, FB, 62, 60, 110, "black", 0.2), dt(ja, FR, 44, 62, 200, "black", 0.2)]) + "[v]"]
    run(["-f", "lavfi", "-t", str(D), "-i", f"color=c=white:s={W}x{H}:r={FPS}", "-loop", "1", "-t", str(D), "-i", png,
         "-filter_complex", ";".join(f), "-map", "[v]"] + ENC + [path])


def endcard(path):
    D = 3.4
    d = [dt("Discover Nippon", FB, 100, 70, "h/2-180", "black", 0.2),
         dt("Free Japanese lessons, zero to JLPT N1", FR, 44, 74, "h/2-30", "black", 0.2),
         dt("0からJLPT N1まで、無料の日本語レッスン", FR, 40, 74, "h/2+40", "black", 0.2),
         dt("Link in bio >", FB, 50, 74, "h/2+160", "0xbc002d", 0.2)]
    run(["-f", "lavfi", "-t", str(D), "-i", f"color=c=white:s={W}x{H}:r={FPS}", "-vf", ",".join(d)] + ENC + [path])


def main():
    os.makedirs(TMP, exist_ok=True)
    clips = json.load(open(os.path.join(ROOT, "data", "hero-videos.json"), encoding="utf-8"))["clips"]
    out_dir = os.path.join(ROOT, "tmp", "insta"); os.makedirs(out_dir, exist_ok=True)
    segs = [f"{TMP}/s0.mp4"]
    intro(segs[0])
    for i, c in enumerate(clips):
        p = f"{TMP}/c{i}.mp4"; clip(c, p); segs.append(p)
    screens = [("japanese-beginner.html", "Lessons by level", "レベル別のレッスン　N5〜N1", 0),
               ("culture-kimono.html", "Easy Japanese with furigana", "ふりがな・英語・音声つき", 640),
               ("culture-hiragana.html", "Start free with hiragana", "ひらがなから無料で始める", 560)]
    for i, (u, en, ja, top) in enumerate(screens):
        p = f"{TMP}/p{i}.mp4"; screen(SITE + u, en, ja, p, top); segs.append(p)
    p = f"{TMP}/end.mp4"; endcard(p); segs.append(p)
    inputs, f, t, prev = [], [], 0.0, "0:v"
    for s in segs:
        inputs += ["-i", s]
    for i in range(1, len(segs)):
        t += dur(segs[i - 1]) - X
        f.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={X}:offset={t:.2f}[x{i}]")
        prev = f"x{i}"
    mp4 = os.path.join(out_dir, "discover-nippon-learn-japanese.mp4")
    run(inputs + ["-filter_complex", ";".join(f), "-map", f"[{prev}]", "-movflags", "+faststart"] + ENC + [mp4])
    credits = ["Video clips from Wikimedia Commons:"] + [f"- {c['en']} ({c['ja']}): {c['artist']}, {c['license']}" for c in clips]
    if any("SA" in c["license"] for c in clips):
        credits.append("This video is shared under CC BY-SA 4.0.")
    open(os.path.join(out_dir, "credits.txt"), "w", encoding="utf-8").write("\n".join(credits) + "\n")
    print("instagram video ready", round(dur(mp4), 1), "s")


if __name__ == "__main__":
    main()
