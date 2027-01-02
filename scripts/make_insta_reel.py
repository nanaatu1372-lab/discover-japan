"""The beat video for Instagram (9:16, 24 s, with sound): the title lands word by word on the first
four beats, then 12 one-second shots of people and places (hands, food, dance, drums) each open
out of the red circle on the beat, labelled with the Japanese word, then the site's lesson
screens, and an end card whose one ask is "Save this". Music: scripts/make_beat.py (own, 120 BPM).
Writes tmp/insta/discover-nippon-reel.mp4 and tmp/insta/reel-credits.txt. Own code."""
import hashlib, json, math, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import make_insta_video as base  # noqa: E402
from make_hero_videos import fetch  # noqa: E402

W, H, FPS, ENC, FB, FR = base.W, base.H, base.FPS, base.ENC, base.FB, base.FR
dt, run, dur = base.dt, base.run, base.dur
TMP, BEAT = base.TMP, 0.5
INTRO, SHOT, OPEN = 2.0, 1.0, 0.4          # seconds: title, one shot, the circle opening
SCREENS = [("japanese-beginner.html", "Lessons by level", "レベル別のレッスン　N5〜N1", 0, 2.0),
           ("culture-kimono.html", "Easy Japanese with furigana", "ふりがな・英語・音声つき", 640, 1.0),
           ("culture-hiragana.html", "Start free with hiragana", "ひらがなから無料で始める", 560, 1.0)]
END = 6.0


def src(file):
    p = "/tmp/reel-src-" + hashlib.md5(file.encode()).hexdigest()[:10]
    if not os.path.exists(p):
        fetch(file, p)
    return p


def intro(path):
    """The four title words land one per beat, big, from the very first frame; the rider crosses."""
    rider = os.path.join(ROOT, "tmp", "insta", "rider.png")
    words = [("Learn", 0.0, "h/2-430"), ("Japanese", BEAT, "h/2-300"), ("through", 2 * BEAT, "h/2-170"),
             ("Japan.", 3 * BEAT, "h/2-40")]
    d = [dt(w, FB, 128, 70, y, "black", a) for w, a, y in words]
    d.append(dt("日本を通して、日本語を学ぶ。", FR, 48, 74, "h/2+110", "black", 2 * BEAT))
    f = ["[1:v]scale=-1:520[r]",
         f"[0:v][r]overlay=x='-w+(W+w)*min(t/{INTRO + 0.4}\\,1)':y=H-520-90[b]",
         "[b]" + ",".join(d) + "[v]"]
    run(["-f", "lavfi", "-t", str(INTRO + 1), "-i", f"color=c=white:s={W}x{H}:r={FPS}", "-loop", "1", "-t", str(INTRO + 1),
         "-i", rider, "-filter_complex", ";".join(f), "-map", "[v]"] + ENC + [path])


def shot(s, hero, path, length):
    if "hero" in s:
        h = hero[s["hero"]]
        file, start, cx, image = h["file"], h.get("start", 0), s.get("cx", 0.5), h.get("image")
    else:
        file, start, cx, image = s["file"], s["start"], s.get("cx", 0.5), False
    p = src(file)
    inp = ["-loop", "1", "-framerate", str(FPS), "-t", str(length), "-i", p] if image else \
        ["-ss", str(start), "-t", str(length), "-i", p]
    vf = [f"scale=-2:{H}:flags=lanczos", f"crop={W}:{H}:'min(max(iw*{cx}-{W / 2}\\,0)\\,iw-{W})':0",
          "unsharp=3:3:0.4", f"eq=brightness={s.get('bright', 0)}:contrast={1 + s.get('bright', 0)}", f"fps={FPS}", "setsar=1",
          f"scale=w='2*trunc({W}*(1+0.06*t/{length})/2)':h=-2:eval=frame", f"crop={W}:{H}",
          f"drawbox=x=0:y=0:w=iw:h=ih:color=black@{0.22 - s.get('bright', 0):.2f}:t=fill",
          dt(s["en"], FB, 76, 70, "h-300", "white", OPEN * 0.4), dt(s["ja"], FR, 46, 72, "h-200", "white", OPEN * 0.4)]
    run(inp + ["-vf", ",".join(vf)] + ENC + [path])


def endcard(path):
    """The circle comes back into the o of Discover and glows; one ask, "Save this", lands on the
    beat; the rider rides in and stops at the right edge on the last drum."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    red, bright, ink = (188, 0, 45), (230, 20, 60), (17, 17, 17)
    tfont = ImageFont.truetype(base.INTER if os.path.exists(base.INTER) else FB, 124)
    sub = ImageFont.truetype(FR, 44)
    ask = ImageFont.truetype(base.INTER if os.path.exists(base.INTER) else FB, 150)
    x0, base_y = 66, H // 2 - 260
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w_pre, w_o = probe.textlength("Disc", font=tfont), probe.textlength("o", font=tfont)
    l, t, r, b = probe.textbbox((0, 0), "o", font=tfont, anchor="ls")
    ox, oy, ro = x0 + w_pre + w_o / 2, base_y + (t + b) / 2, (r - l) / 2 * 1.02
    rider = Image.open(os.path.join(ROOT, "tmp", "insta", "rider.png")).convert("RGBA")
    rider = rider.resize((round(rider.width * 520 / rider.height), 520), Image.LANCZOS)
    rx_end, ry = W - rider.width - 20, H - 520 - 60
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + ENC + [path], stdin=subprocess.PIPE)
    for n in range(round(END * FPS)):
        tt = n / FPS
        im = Image.new("RGB", (W, H), "white")
        if tt >= 0.2:
            pop, go = base.ease((tt - 0.2) / 0.25), base.ease((tt - 0.45) / 0.55)
            cx, cy = base.CX + (ox - base.CX) * go, base.CY + (oy - base.CY) * go
            rad = base.CR * pop + (ro - base.CR) * go
            g = max(0.0, min(1.0, (tt - 1.0) / 1.0))
            glow = math.sin(math.pi * g) if 0 < g < 1 else 0.0
            if glow > 0.01:
                halo = Image.new("L", (W, H), 0)
                hr = rad * (1.6 + 1.4 * glow)
                ImageDraw.Draw(halo).ellipse((cx - hr, cy - hr, cx + hr, cy + hr), fill=round(150 * glow))
                im.paste(Image.new("RGB", (W, H), bright), (0, 0), halo.filter(ImageFilter.GaussianBlur(rad * 0.9)))
            col = tuple(round(a + (c - a) * glow) for a, c in zip(red, bright))
            ImageDraw.Draw(im).ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=col)
        d = ImageDraw.Draw(im, "RGBA")

        def text(xy, s, f, fill, a0, fade=0.25):
            a = max(0.0, min(1.0, (tt - a0) / fade))
            if a > 0:
                d.text(xy, s, font=f, fill=fill + (round(255 * a),), anchor="ls")
        text((x0, base_y), "Disc", tfont, ink, 0.9)
        text((x0 + w_pre + w_o, base_y), "ver Nippon", tfont, ink, 0.9)
        text((x0 + 4, base_y + 100), "Free Japanese lessons, zero to JLPT N1", sub, ink, 1.4)
        text((x0 + 4, base_y + 165), "0からJLPT N1まで、無料の日本語レッスン", sub, ink, 1.5)
        text((x0 - 6, base_y + 400), "Save this.", ask, red, 2.0, 0.08)      # the one ask, on the beat
        if tt >= 2.2:
            k = 1 - (1 - min((tt - 2.2) / 1.8, 1.0)) ** 3
            im.paste(rider, (round(-rider.width + (rx_end + rider.width) * k), ry), rider)
        proc.stdin.write(im.tobytes())
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("end card failed")


def main():
    os.makedirs(TMP, exist_ok=True)
    cfg = json.load(open(os.path.join(ROOT, "data", "insta-reel.json"), encoding="utf-8"))
    hero = {c["id"]: c for c in json.load(open(os.path.join(ROOT, "data", "hero-videos.json"), encoding="utf-8"))["clips"]}
    out_dir = os.path.join(ROOT, "tmp", "insta")
    # (file, start on the timeline, transition into it, its length)
    segs = [(f"{TMP}/r-intro.mp4", 0.0, None)]
    intro(segs[0][0])
    t = INTRO
    for i, s in enumerate(cfg["shots"]):
        p = f"{TMP}/r-shot{i}.mp4"
        shot(s, hero, p, SHOT + OPEN + 0.6)
        segs.append((p, t - OPEN * 0.35, ("sun", OPEN)))     # the circle pops just before the beat, opens on it
        t += SHOT
    for i, (u, en, ja, top, d) in enumerate(SCREENS):
        p = f"{TMP}/r-screen{i}.mp4"
        base.screen(base.SITE + u, en, ja, p, top)
        segs.append((p, t, ("slideleft", 0.2)))
        t += d
    p = f"{TMP}/r-end.mp4"; endcard(p); segs.append((p, t, ("fade", 0.2)))
    total = t + END
    inputs, f, prev = [], [], "0:v"
    for s in segs:
        inputs += ["-i", s[0]]
    for i in range(1, len(segs)):
        kind, d = segs[i][2]
        tr = "transition=" + (base.sun_open() if kind == "sun" else kind)
        f.append(f"[{prev}][{i}:v]xfade={tr}:duration={d}:offset={segs[i][1]:.3f}[x{i}]")
        prev = f"x{i}"
    # the rider turns round and rides back over the first site screen
    first = 1 + len(cfg["shots"])
    ts, ride = segs[first][1] + 0.2, 1.8
    inputs += ["-loop", "1", "-t", f"{total + 1:.2f}", "-i", os.path.join(out_dir, "rider.png")]
    f.append(f"[{len(segs)}:v]hflip,scale=-1:520[rb]")
    f.append(f"[{prev}][rb]overlay=x='W-(W+w)*min(max(t-{ts:.2f}\\,0)/{ride}\\,1)':y=H-520-60:"
             f"enable='between(t,{ts:.2f},{ts + ride:.2f})':shortest=1,trim=0:{total:.2f}[v]")
    inputs += ["-i", os.path.join(out_dir, "beat.wav")]
    mp4 = os.path.join(out_dir, "discover-nippon-reel.mp4")
    enc = [a for a in ENC if a != "-an"]
    run(inputs + ["-filter_complex", ";".join(f), "-map", "[v]", "-map", f"{len(segs) + 1}:a",
                  "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart"] + enc + [mp4])
    seen, lines = set(), ["Video clips from Wikimedia Commons:"]
    for s in cfg["shots"]:
        h = hero.get(s.get("hero"), {})
        key = (s["en"], s.get("artist") or h.get("artist"))
        if key in seen:
            continue
        seen.add(key)
        lines.append(f"- {s['en']} ({s['ja'].split()[0]}): {s.get('artist') or h['artist']}, {s.get('license') or h['license']}")
    lines.append("Music: original, made for this video (Nihongo Michi).")
    open(os.path.join(out_dir, "reel-credits.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("reel ready", round(dur(mp4), 1), "s")


if __name__ == "__main__":
    main()
