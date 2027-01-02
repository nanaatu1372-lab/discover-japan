"""A vertical (9:16) silent video for Instagram from the same free clips as the Lessons by level
opening (data/hero-videos.json): the words, each clip with its theme, then an end card.
Writes tmp/insta/discover-nippon-learn-japanese.mp4 and a credits text. Needs ffmpeg and Noto CJK.
Reuses the originals that make_hero_videos.py downloaded to /tmp. Own code."""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from make_hero_videos import fetch  # noqa: E402

FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
W, H, X = 1080, 1920, 0.6


def txt(name, s):
    p = f"/tmp/insta-{name}.txt"
    open(p, "w", encoding="utf-8").write(s)
    return p


def main():
    cfg = json.load(open(os.path.join(ROOT, "data", "hero-videos.json"), encoding="utf-8"))
    clips = cfg["clips"]
    out_dir = os.path.join(ROOT, "tmp", "insta"); os.makedirs(out_dir, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for c in clips:
        src = "/tmp/hero-src-" + c["id"]
        if not os.path.exists(src):
            fetch(c["file"], src)
        cmd += ["-ss", str(c["start"]), "-t", str(c["dur"]), "-i", src]
    END = 3.2
    cmd += ["-f", "lavfi", "-t", str(END), "-i", f"color=c=white:s={W}x{H}:r=30"]
    parts, starts = [], []
    for i, c in enumerate(clips):
        parts.append(f"[{i}:v]scale=-2:{H},crop={W}:{H},fps=30,format=yuv420p,setsar=1,trim=duration={c['dur']},setpts=PTS-STARTPTS[v{i}]")
    parts.append(f"[{len(clips)}:v]format=yuv420p,setsar=1[vend]")
    t, prev = 0.0, "v0"
    starts.append(0.0)
    for i in range(1, len(clips) + 1):
        t += (clips[i - 1]["dur"] if i == 1 else clips[i - 1]["dur"]) - X
        nxt = f"v{i}" if i < len(clips) else "vend"
        parts.append(f"[{prev}][{nxt}]xfade=transition=fade:duration={X}:offset={t:.2f}[x{i}]")
        prev = f"x{i}"
        starts.append(t)
    total = t + END
    draw = [f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.28:t=fill:enable='lt(t,{starts[-1]:.2f})'"]
    fb, fr = FONT, FONT_R
    # opening words on the first clip
    draw.append(f"drawtext=fontfile={fb}:textfile={txt('t1', 'Learn Japanese')}:fontcolor=white:fontsize=92:x=70:y=h-560:enable='between(t,0.4,{starts[1]:.2f})'")
    draw.append(f"drawtext=fontfile={fb}:textfile={txt('t2', 'through Japan.')}:fontcolor=white:fontsize=92:x=70:y=h-450:enable='between(t,0.9,{starts[1]:.2f})'")
    draw.append(f"drawtext=fontfile={fr}:textfile={txt('t3', '日本を通して、日本語を学ぶ。')}:fontcolor=white:fontsize=46:x=74:y=h-330:enable='between(t,1.4,{starts[1]:.2f})'")
    # theme of each clip
    for i, c in enumerate(clips):
        a = starts[i] + (0.3 if i else 0.3)
        b = starts[i + 1]
        draw.append(f"drawtext=fontfile={fb}:textfile={txt('l' + c['id'], c['en'])}:fontcolor=white:fontsize=54:x=70:y=h-230:enable='between(t,{a:.2f},{b:.2f})'")
        draw.append(f"drawtext=fontfile={fr}:textfile={txt('j' + c['id'], c['ja'])}:fontcolor=white:fontsize=40:x=72:y=h-160:enable='between(t,{a:.2f},{b:.2f})'")
    # end card on white
    e = starts[-1] + 0.3
    draw.append(f"drawtext=fontfile={fb}:textfile={txt('e1', 'Discover Nippon')}:fontcolor=black:fontsize=96:x=70:y=h/2-160:enable='gte(t,{e:.2f})'")
    draw.append(f"drawtext=fontfile={fr}:textfile={txt('e2', 'Free Japanese lessons, zero to JLPT N1')}:fontcolor=black:fontsize=44:x=74:y=h/2-20:enable='gte(t,{e:.2f})'")
    draw.append(f"drawtext=fontfile={fr}:textfile={txt('e3', '0からJLPT N1まで、無料の日本語レッスン')}:fontcolor=black:fontsize=40:x=74:y=h/2+50:enable='gte(t,{e:.2f})'")
    draw.append(f"drawtext=fontfile={fb}:textfile={txt('e4', 'Link in bio >')}:fontcolor=0xbc002d:fontsize=48:x=74:y=h/2+160:enable='gte(t,{e:.2f})'")
    parts.append(f"[{prev}]" + ",".join(draw) + f",trim=duration={total:.2f}[out]")
    mp4 = os.path.join(out_dir, "discover-nippon-learn-japanese.mp4")
    cmd += ["-filter_complex", ";".join(parts), "-map", "[out]", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4]
    print(" ".join(cmd)[:300]); subprocess.run(cmd, check=True)
    credits = ["Video clips from Wikimedia Commons:"] + [f"- {c['en']} ({c['ja']}): {c['artist']}, {c['license']}" for c in clips]
    if any("SA" in c["license"] for c in clips):
        credits.append("This video is shared under CC BY-SA 4.0.")
    open(os.path.join(out_dir, "credits.txt"), "w", encoding="utf-8").write("\n".join(credits) + "\n")
    print("instagram video ready", round(total, 1), "s")


if __name__ == "__main__":
    main()
