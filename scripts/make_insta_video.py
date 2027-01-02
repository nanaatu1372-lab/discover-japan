"""A vertical (9:16) silent video for Instagram: the kabuki rider crosses a white screen, the words
appear letter by letter, the lesson-theme clips play (data/hero-videos.json), then the site's lesson
screens show that you can learn Japanese there, and an end card. Writes
tmp/insta/discover-nippon-learn-japanese.mp4 and tmp/insta/credits.txt. Needs ffmpeg, Noto CJK
and Chrome (for the screen pictures). Reuses the originals make_hero_videos.py downloaded. Own code."""
import json, math, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from make_hero_videos import fetch  # noqa: E402

FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
W, H, X, FPS = 1080, 1920, 0.5, 30
SITE = "https://nanaatu1372-lab.github.io/discover-japan/"
TMP = "/tmp/insta"
ENC = ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-tune", "film", "-pix_fmt", "yuv420p", "-r", str(FPS), "-an"]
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


CX, CY, CR = W - 200, H // 2, 150          # the red circle of the flag, at the right edge
STEP, OPEN = 2.0, 0.9                          # a new clip every 2 seconds, each opening out of the flag


def sun_open():
    """An xfade transition: the red circle pops up at the right edge over the old picture, then the
    new picture opens out of it and fills the screen (the same in every plane of yuv420p)."""
    k = "(W/1080)"
    q = "(1-P)"
    d = f"hypot(X-W*{CX / W:.4f}\\,Y-H*{CY / H:.4f})"
    red = "if(eq(PLANE\\,0)\\,69\\,if(eq(PLANE\\,1)\\,120\\,207))"
    r1 = f"{CR}*{k}*min(1\\,{q}/0.35)"
    r2 = f"{CR}*{k}+1500*{k}*pow(max(0\\,({q}-0.35)/0.65)\\,2)"
    e = f"if(lt({q}\\,0.35)\\,if(lte({d}\\,{r1})\\,{red}\\,A)\\,if(lte({d}\\,{r2})\\,B\\,A))"
    return f"custom:expr='{e}'"


def src_of(c):
    src = "/tmp/hero-src-" + c["id"]
    if not os.path.exists(src):
        fetch(c["file"], src)
    return src


def look(c, d, src=None):
    """Fill the screen sharply, push in slowly for rhythm, dim a little."""
    small = src and subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=height",
                                    "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split("\n")[0]
    sharp = ["unsharp=5:5:0.9"] if small and small.isdigit() and int(small) < 1080 else ["unsharp=3:3:0.4"]
    return [f"scale=-2:{H}:flags=lanczos", f"crop={W}:{H}"] + sharp + [f"fps={FPS}", "setsar=1",
            f"scale=w='2*trunc({W}*(1+0.08*t/{d})/2)':h=-2:eval=frame", f"crop={W}:{H}",
            "drawbox=x=0:y=0:w=iw:h=ih:color=black@0.28:t=fill"]


def label(c, a):
    return [dt(c["en"], FB, 58, 70, "h-260", "white", a), dt(c["ja"], FR, 42, 72, "h-185", "white", a)]


def clip(c, path, d):
    src = src_of(c)
    inp = ["-loop", "1", "-framerate", str(FPS), "-t", str(d), "-i", src] if c.get("image") else \
        ["-ss", str(c["start"]), "-t", str(d), "-i", src]
    run(inp + ["-vf", ",".join(look(c, d, src) + label(c, OPEN * 0.5))] + ENC + [path])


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
    D = 2.3
    f = [f"[1:v]scale={W - 120}:-2:flags=lanczos[s]", f"[0:v][s]overlay=x=60:y=330[b]",
         "[b]" + ",".join([dt(en, FB, 62, 60, 110, "black", 0.2), dt(ja, FR, 44, 62, 200, "black", 0.2)]) + "[v]"]
    run(["-f", "lavfi", "-t", str(D), "-i", f"color=c=white:s={W}x{H}:r={FPS}", "-loop", "1", "-t", str(D), "-i", png,
         "-filter_complex", ";".join(f), "-map", "[v]"] + ENC + [path])


INTER = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def endcard(path):
    """The red circle comes back from the right edge into the o of Discover Nippon and glows, the
    words come in, then the kabuki rider rides in and stops at the right edge. Drawn frame by frame."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    D = 6.0
    red, bright, ink = (188, 0, 45), (230, 20, 60), (17, 17, 17)
    tfont = ImageFont.truetype(INTER if os.path.exists(INTER) else FB, 124)
    sub1, sub2 = ImageFont.truetype(FR, 44), ImageFont.truetype(FR, 40)
    link = ImageFont.truetype(FB, 50)
    x0, base = 66, H // 2 - 80                                   # left edge and baseline of the title
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w_pre, w_o = probe.textlength("Disc", font=tfont), probe.textlength("o", font=tfont)
    l, t, r, b = probe.textbbox((0, 0), "o", font=tfont, anchor="ls")
    ox, oy, ro = x0 + w_pre + w_o / 2, base + (t + b) / 2, (r - l) / 2 * 1.02
    rider = Image.open(os.path.join(ROOT, "tmp", "insta", "rider.png")).convert("RGBA")
    rider = rider.resize((round(rider.width * 560 / rider.height), 560), Image.LANCZOS)
    rx_end, ry = W - rider.width - 20, H - 560 - 70
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + ENC + [path], stdin=subprocess.PIPE)
    for n in range(round(D * FPS)):
        tt = n / FPS
        im = Image.new("RGB", (W, H), "white")
        # the circle: pops at the right edge, travels into the o, then glows once
        if tt >= 0.4:
            pop, go = ease((tt - 0.4) / 0.3), ease((tt - 0.7) / 0.8)
            cx, cy = CX + (ox - CX) * go, CY + (oy - CY) * go
            rad = (CR * pop) + (ro - CR) * go
            g = max(0.0, min(1.0, (tt - 1.5) / 1.0))
            glow = math.sin(math.pi * g) if 0 < g < 1 else 0.0
            if glow > 0.01:
                halo = Image.new("L", (W, H), 0)
                hr = rad * (1.6 + 1.4 * glow)
                ImageDraw.Draw(halo).ellipse((cx - hr, cy - hr, cx + hr, cy + hr), fill=round(150 * glow))
                halo = halo.filter(ImageFilter.GaussianBlur(rad * 0.9))
                im.paste(Image.new("RGB", (W, H), bright), (0, 0), halo)
            col = tuple(round(a + (c - a) * glow) for a, c in zip(red, bright))
            ImageDraw.Draw(im).ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=col)
        d = ImageDraw.Draw(im, "RGBA")

        def text(xy, s, f, fill, a0, anchor="ls"):
            a = max(0.0, min(1.0, (tt - a0) / 0.3))
            if a > 0:
                d.text(xy, s, font=f, fill=fill + (round(255 * a),), anchor=anchor)
        text((x0, base), "Disc", tfont, ink, 1.3)
        text((x0 + w_pre + w_o, base), "ver Nippon", tfont, ink, 1.3)
        text((x0 + 4, base + 110), "Free Japanese lessons, zero to JLPT N1", sub1, ink, 1.8)
        text((x0 + 4, base + 180), "0からJLPT N1まで、無料の日本語レッスン", sub2, ink, 1.9)
        text((x0 + 4, base + 300), "Link in bio >", link, red, 2.2)
        # the rider rides in from the left and stops at the right edge
        if tt >= 2.5:
            k = 1 - (1 - min((tt - 2.5) / 1.8, 1.0)) ** 3
            im.paste(rider, (round(-rider.width + (rx_end + rider.width) * k), ry), rider)
        proc.stdin.write(im.tobytes())
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("end card failed")


def main():
    os.makedirs(TMP, exist_ok=True)
    clips = json.load(open(os.path.join(ROOT, "data", "hero-videos.json"), encoding="utf-8"))["clips"]
    out_dir = os.path.join(ROOT, "tmp", "insta"); os.makedirs(out_dir, exist_ok=True)
    segs, trans = [f"{TMP}/s0.mp4"], []
    intro(segs[0])
    for i, c in enumerate(clips):
        p = f"{TMP}/c{i}.mp4"; clip(c, p, STEP + OPEN); segs.append(p); trans.append((sun_open(), OPEN))
    screens = [("japanese-beginner.html", "Lessons by level", "レベル別のレッスン　N5〜N1", 0),
               ("culture-kimono.html", "Easy Japanese with furigana", "ふりがな・英語・音声つき", 640),
               ("culture-hiragana.html", "Start free with hiragana", "ひらがなから無料で始める", 560)]
    first_screen = len(segs)
    for i, (u, en, ja, top) in enumerate(screens):
        p = f"{TMP}/p{i}.mp4"; screen(SITE + u, en, ja, p, top); segs.append(p)
        trans.append(("fade", 0.5) if i == 0 else ("slideleft", 0.3))
    p = f"{TMP}/end.mp4"; endcard(p); segs.append(p); trans.append(("fade", X))
    inputs, f, t, prev, starts = [], [], 0.0, "0:v", [0.0]
    for s in segs:
        inputs += ["-i", s]
    for i in range(1, len(segs)):
        kind, d = trans[i - 1]
        t += dur(segs[i - 1]) - d
        starts.append(t)
        tr = f"transition={kind}" if not kind.startswith("custom:") else "transition=custom:" + kind[len("custom:"):]
        f.append(f"[{prev}][{i}:v]xfade={tr}:duration={d}:offset={t:.2f}[x{i}]")
        prev = f"x{i}"
    # the kabuki rider turns round and rides back (right to left) over the site screens
    ts, RIDE = starts[first_screen] + 0.2, 2.6
    rider = os.path.join(ROOT, "tmp", "insta", "rider.png")
    inputs += ["-loop", "1", "-t", f"{t + 10:.2f}", "-i", rider]
    f.append(f"[{len(segs)}:v]hflip,scale=-1:560[rb]")
    f.append(f"[{prev}][rb]overlay=x='W-(W+w)*min(max(t-{ts:.2f}\\,0)/{RIDE}\\,1)':y=H-560-60:"
             f"enable='between(t,{ts:.2f},{ts + RIDE:.2f})':shortest=1[ride]")
    prev = "ride"
    mp4 = os.path.join(out_dir, "discover-nippon-learn-japanese.mp4")
    run(inputs + ["-filter_complex", ";".join(f), "-map", f"[{prev}]", "-movflags", "+faststart"] + ENC + [mp4])
    credits = ["Video clips from Wikimedia Commons:"] + [f"- {c['en']} ({c['ja']}): {c['artist']}, {c['license']}" for c in clips]
    if any("SA" in c["license"] for c in clips):
        credits.append("This video is shared under CC BY-SA 4.0.")
    open(os.path.join(out_dir, "credits.txt"), "w", encoding="utf-8").write("\n".join(credits) + "\n")
    print("instagram video ready", round(dur(mp4), 1), "s")


if __name__ == "__main__":
    main()
