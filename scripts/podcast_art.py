"""Podcast artwork for Spotify (square, 3000 px): the show cover and one image per episode.
Original typography only, in the site's style: white, black Inter, Hinomaru red as the one accent."""
import json, os, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "podcast")
F = "/usr/share/fonts/opentype/inter/"
RED, INK, MUTED = (188, 0, 45), (17, 17, 17), (110, 110, 110)
S = 3000


def font(name, size):
    return ImageFont.truetype(F + name, size)


def wordmark(d, x, y, size):
    """Discover Nippon, with the o drawn as a red disc (the site's logo)."""
    f = font("InterDisplay-Bold.otf", size)
    pre, post = "Disc", "ver Nippon"
    d.text((x, y), pre, font=f, fill=INK)
    w = d.textlength(pre, font=f)
    ow = d.textlength("o", font=f)
    asc, desc = f.getmetrics()
    r = ow * 0.42
    cx, cy = x + w + ow / 2, y + asc - (asc * 0.36)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED)
    d.text((x + w + ow, y), post, font=f, fill=INK)


def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def cover():
    im = Image.new("RGB", (S, S), "white"); d = ImageDraw.Draw(im)
    m = 220
    d.ellipse((S - m - 520, m, S - m, m + 520), fill=RED)
    big = font("InterDisplay-Black.otf", 400)
    y = 760
    for line in ["Japanese", "culture", "in easy", "Japanese."]:
        d.text((m - 20, y), line, font=big, fill=INK); y += 390
    d.line((m, S - 520, S - m, S - 520), fill=INK, width=14)
    wordmark(d, m, S - 440, 170)
    d.text((m, S - 220), "Learn Japanese podcast · JLPT N5–N1 · by Nihongo Michi", font=font("Inter-Medium.otf", 82), fill=MUTED)
    im.save(os.path.join(OUT, "cover.jpg"), quality=90)


def episode(slug, title, level, n):
    im = Image.new("RGB", (S, S), "white"); d = ImageDraw.Draw(im)
    m = 220
    d.text((m, m), f"Episode {n}" + (f" · JLPT {level}" if level else ""), font=font("Inter-SemiBold.otf", 120), fill=MUTED)
    d.ellipse((S - m - 300, m - 20, S - m, m + 280), fill=RED)
    size = 380
    while True:
        f = font("InterDisplay-Black.otf", size)
        lines = wrap(d, title, f, S - 2 * m)
        if len(lines) * size * 0.95 < 1700 or size < 180:
            break
        size -= 20
    y = S - 640 - len(lines) * size * 0.95
    for line in lines:
        d.text((m - 10, y), line, font=f, fill=INK); y += size * 0.95
    d.line((m, S - 520, S - m, S - 520), fill=INK, width=14)
    wordmark(d, m, S - 440, 170)
    d.text((m, S - 220), "Japanese culture in easy Japanese", font=font("Inter-Medium.otf", 90), fill=MUTED)
    im = im.resize((1400, 1400), Image.LANCZOS)
    im.save(os.path.join(OUT, f"ep-{slug}.jpg"), quality=86)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    cover()
    eps = json.load(open(os.path.join(ROOT, "data", "podcast.json"), encoding="utf-8"))["episodes"] if os.path.exists(os.path.join(ROOT, "data", "podcast.json")) else []
    for e in eps:
        episode(e["slug"], e["title"], e.get("level", ""), e["n"])
    print("cover +", len(eps), "episodes")
