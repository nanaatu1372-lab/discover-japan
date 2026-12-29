"""Cover art for the learning pages in the hand-drawn kids style (original drawings)."""
import os, sys, zlib, math
sys.path.insert(0, os.path.dirname(__file__))
from kids import kid, heart, star, svg, big_text, label, PAL, INK, F
import kid_icons as ki

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 600, 400


def hearts(seed=0):
    import random
    r = random.Random(seed)
    cols = ["#ff6fa3", "#ff8fc0", "#b48cf0", "#ffd84a"]
    return "".join(heart(r.uniform(20, 250), r.uniform(20, 110), r.uniform(.8, 1.4), cols[i % 4], r.uniform(-20, 20)) for i in range(4)) + star(r.uniform(30, 240), r.uniform(30, 100), .9)


def icon(name, x, y, s=1.0):
    body = ki.I[name]
    return f'<g transform="translate({x} {y}) scale({s})">{body}</g>'


def bubble(x, y, w, h, text, size=34):
    return (f'<path d="M{x} {y + h/2} Q{x} {y} {x + h/2} {y} H{x + w - h/2} Q{x + w} {y} {x + w} {y + h/2} Q{x + w} {y + h} {x + w - h/2} {y + h} H{x + 40} L{x + 18} {y + h + 22} L{x + 26} {y + h} H{x + h/2} Q{x} {y + h} {x} {y + h/2} Z" '
            f'fill="#fff" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<text x="{x + w/2}" y="{y + h/2 + size*0.36}" {F} font-size="{size}" font-weight="800" fill="{INK}" text-anchor="middle">{text}</text>')


COVERS = {
    "hiragana": lambda: big_text(380, 290, "あ", 230, INK, "#ffd84a") + kid(140, 375, 1.35, "cheer", "pink", 1, "pigtails", 1) + hearts(1),
    "katakana": lambda: big_text(380, 290, "ア", 230, INK, "#b48cf0") + kid(140, 375, 1.35, "wave", "yellow", 0, "short", 2) + icon("coffee", 470, 270, 1.4) + hearts(2),
    "pronunciation": lambda: label(250, 120, "おばさん", 40) + "".join(f'<rect x="{250+i*52}" y="140" width="44" height="34" rx="9" fill="#ffd84a" stroke="{INK}" stroke-width="2.4"/>' for i in range(4))
        + label(250, 240, "おばあさん", 40, "#e0405e") + "".join(f'<rect x="{250+i*52}" y="260" width="44" height="34" rx="9" fill="#ff8fc0" stroke="{INK}" stroke-width="2.4"/>' for i in range(5))
        + kid(130, 375, 1.35, "point", "green", 3, "bob", 3) + hearts(3),
    "basic-grammar": lambda: bubble(230, 60, 330, 90, "わたしは…", 40) + bubble(260, 200, 300, 90, "がくせいです", 36) + kid(120, 375, 1.35, "wave", "purple", 2, "short", 4) + hearts(4),
    "numbers": lambda: big_text(420, 300, "123", 170, INK, "#7ec8f5") + kid(130, 375, 1.35, "cheer", "orange", 1, "bob", 5) + hearts(5),
    "calendar": lambda: f'<rect x="300" y="70" width="230" height="250" rx="22" fill="#fff" stroke="{INK}" stroke-width="2.6"/><rect x="300" y="70" width="230" height="64" rx="22" fill="#ff8fc0" stroke="{INK}" stroke-width="2.6"/>'
        + label(415, 116, "五月", 36, INK, "middle") + big_text(415, 285, "5", 140, INK, "#ffd84a") + kid(140, 375, 1.35, "point", "blue", 0, "pigtails", 6) + hearts(6),
    "colours": lambda: "".join(icon(n, 230 + i * 85, 150 + (i % 2) * 70, 1.15) for i, n in enumerate(["c_red", "c_blue", "c_yellow", "c_green"])) + kid(120, 375, 1.35, "cheer", "pink", 1, "bob", 7) + hearts(7),
    "position": lambda: icon("box", 330, 170, 2.6) + icon("cat", 360, 112, 1.6) + kid(130, 375, 1.35, "point", "yellow", 3, "short", 8) + hearts(8),
    "time": lambda: icon("alarm", 300, 70, 3.4) + kid(130, 375, 1.35, "jump", "green", 2, "pigtails", 9) + hearts(9),
    "verbs": lambda: kid(150, 375, 1.35, "run", "orange", 0, "short", 10) + kid(330, 375, 1.35, "hold", "purple", 1, "bob", 11) + icon("meal", 430, 250, 1.3) + label(400, 120, "〜ます", 54, "#e0405e") + hearts(10),
}

POSES = ["wave", "cheer", "jump", "point", "run"]
CLOTH = ["yellow", "pink", "purple", "green", "blue", "orange"]
STYLE = ["bob", "short", "pigtails"]


def card(slug, title_ja):
    h = zlib.crc32(slug.encode())
    t = title_ja.split("：")[0].split("（")[0][:7]
    size = 40 if len(t) <= 5 else 32
    k = kid(150, 375, 1.35, POSES[h % 5], CLOTH[h % 6], h % 4, STYLE[h % 3], h)
    return svg(W, H, bubble(250, 90, 320, 100, t, size) + k + hearts(h))


def hub():
    b = "".join(kid(80 + i * 110, 375, 1.2, p, c, i, s, 30 + i) for i, (p, c, s) in enumerate([("wave", "yellow", "bob"), ("cheer", "pink", "short"), ("jump", "purple", "pigtails"), ("point", "green", "short"), ("run", "orange", "bob")]))
    return svg(W, H, big_text(300, 150, "あア日", 110, INK, "#ffd84a") + b + hearts(77))


def write_all(card_list=()):
    zd = os.path.join(ROOT, "assets", "zero"); kd = os.path.join(ROOT, "assets", "kids")
    os.makedirs(kd, exist_ok=True)
    for k, f in COVERS.items():
        open(os.path.join(zd, k + ".svg"), "w").write(svg(W, H, f()))
    open(os.path.join(kd, "hub.svg"), "w").write(hub())
    for slug, t in card_list:
        open(os.path.join(kd, f"card-{slug}.svg"), "w").write(card(slug, t))


if __name__ == "__main__":
    write_all()
