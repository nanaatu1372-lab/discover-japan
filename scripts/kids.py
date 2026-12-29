"""Original hand-drawn style children for the learning pages (thin pen line, big smiling faces, bright colours, hearts)."""
import math, random

INK = "#2a2a2a"; BG = "#fbf3e4"; SKIN = "#ffe3cf"; CHEEK = "#ff9db5"
PAL = {"yellow": "#ffd84a", "pink": "#ff8fc0", "purple": "#b48cf0", "green": "#b6e35a", "blue": "#7ec8f5", "orange": "#ffb35c"}
HAIR = ["#3a2a20", "#5a3a22", "#2a2a2a", "#8a5a2e"]
F = 'font-family="Inter, Helvetica, &quot;Hiragino Sans&quot;, &quot;Noto Sans JP&quot;, &quot;Yu Gothic&quot;, Meiryo, sans-serif"'


def wob(points, rng, j=1.2, closed=True):
    """Smooth hand-drawn path through points with a little jitter."""
    pts = [(x + rng.uniform(-j, j), y + rng.uniform(-j, j)) for x, y in points]
    if closed:
        pts = pts + pts[:3]
    else:
        pts = [pts[0]] + pts + [pts[-1]]
    d = f"M{pts[1][0]:.1f} {pts[1][1]:.1f}"
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d + (" Z" if closed else "")


def circle(cx, cy, r, rng, n=18, j=1.0):
    return wob([(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)], rng, j)


def line(pts, rng, w=2.2, col=INK, j=0.8):
    return f'<path d="{wob(pts, rng, j, closed=False)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def shape(d, fill, w=2.2):
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round"/>'


def heart(x, y, s=1.0, col="#ff6fa3", rot=0):
    return (f'<path transform="translate({x} {y}) rotate({rot}) scale({s})" d="M0 6 C-10 -2 -8 -12 0 -6 C8 -12 10 -2 0 6 Z" '
            f'fill="{col}" stroke="{INK}" stroke-width="{1.6 / s:.2f}" stroke-linejoin="round"/>')


def star(x, y, s=1.0, col="#ffd84a"):
    pts = " ".join(f"{x + s * (10 if i % 2 == 0 else 4.5) * math.sin(i * math.pi / 5):.1f},{y - s * (10 if i % 2 == 0 else 4.5) * math.cos(i * math.pi / 5):.1f}" for i in range(10))
    return f'<polygon points="{pts}" fill="{col}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'


POSES = {
    # (left arm end, right arm end) relative to shoulders, legs (left foot, right foot) relative to hips
    "wave": ((-26, 22), (24, -30), (-12, 44), (12, 44)),
    "cheer": ((-26, -30), (26, -30), (-16, 42), (16, 42)),
    "jump": ((-30, -18), (30, -18), (-22, 34), (22, 34)),
    "point": ((-22, 26), (40, -4), (-12, 44), (12, 44)),
    "hold": ((-6, 20), (6, 20), (-12, 44), (12, 44)),
    "run": ((-30, 6), (24, -16), (-26, 36), (20, 44)),
}


def kid(x, y, s=1.0, pose="wave", cloth="yellow", hair=0, style="bob", seed=1, prop=""):
    """A child standing with feet at (x, y). Returns an SVG group."""
    rng = random.Random(seed)
    c = PAL.get(cloth, cloth)
    hc = HAIR[hair % len(HAIR)]
    la, ra, ll, rl = POSES[pose]
    g = [f'<g transform="translate({x} {y}) scale({s})">']
    # legs
    hip_y = -58
    for (fx, fy), hx in ((ll, -7), (rl, 7)):
        g.append(line([(hx, hip_y), (hx + fx * .5, hip_y + fy * .55), (hx + fx * .8, hip_y + fy)], rng))
        g.append(shape(circle(hx + fx * .8 + (3 if fx >= 0 else -3), hip_y + fy + 2, 5, rng, 10, .6), "#ffffff", 2))
    # body (dress / shirt)
    if style in ("bob", "pigtails"):
        body = wob([(-10, -100), (10, -100), (22, -56), (0, -54), (-22, -56)], rng, 1.2)
    else:
        body = wob([(-13, -100), (13, -100), (15, -60), (0, -58), (-15, -60)], rng, 1.2)
    # arms (behind body edge)
    for (ax, ay), sx in ((la, -10), (ra, 10)):
        g.append(line([(sx, -94), (sx + ax * .55, -94 + ay * .5), (sx + ax, -94 + ay)], rng))
        g.append(shape(circle(sx + ax, -94 + ay, 4.5, rng, 10, .5), SKIN, 1.8))
    g.append(shape(body, c))
    # a few dots or stripes on clothes
    for i in range(3):
        g.append(f'<circle cx="{rng.uniform(-8, 8):.1f}" cy="{rng.uniform(-90, -66):.1f}" r="1.8" fill="#ffffff" opacity=".9"/>')
    # head
    hy = -128
    g.append(shape(circle(0, hy, 30, rng, 20, 1.0), SKIN))
    # hair
    if style == "bob":
        g.append(shape(wob([(-29, hy + 6), (-27, hy - 16), (-12, hy - 30), (8, hy - 31), (25, hy - 20), (29, hy + 6), (20, hy - 6), (6, hy - 14), (-10, hy - 10), (-20, hy - 2)], rng, 1.0), hc))
    elif style == "pigtails":
        g.append(shape(wob([(-27, hy - 2), (-22, hy - 22), (0, hy - 31), (22, hy - 22), (27, hy - 2), (14, hy - 14), (-12, hy - 14)], rng, 1.0), hc))
        g.append(shape(circle(-31, hy - 12, 8, rng, 10, .8), hc) + shape(circle(31, hy - 12, 8, rng, 10, .8), hc))
    else:  # short
        g.append(shape(wob([(-27, hy - 4), (-20, hy - 24), (0, hy - 30), (20, hy - 24), (27, hy - 4), (16, hy - 16), (4, hy - 12), (-10, hy - 16)], rng, 1.0), hc))
    # face: closed smiling eyes, open smile, cheeks
    g.append(line([(-13, hy + 1), (-9, hy - 3), (-5, hy + 1)], rng, 2.2, INK, .3))
    g.append(line([(5, hy + 1), (9, hy - 3), (13, hy + 1)], rng, 2.2, INK, .3))
    g.append(f'<path d="M-6 {hy + 9} Q0 {hy + 19} 6 {hy + 9} Z" fill="#e8536f" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>')
    g.append(f'<circle cx="-16" cy="{hy + 8}" r="4.5" fill="{CHEEK}" opacity=".75"/><circle cx="16" cy="{hy + 8}" r="4.5" fill="{CHEEK}" opacity=".75"/>')
    g.append(prop)
    g.append("</g>")
    return "".join(g)


def svg(w, h, body, bg=BG):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="{bg}"/>{body}</svg>'


def big_text(x, y, t, size=150, col=INK, fill="#ffffff", anchor="middle"):
    return (f'<text x="{x}" y="{y}" {F} font-size="{size}" font-weight="800" text-anchor="{anchor}" fill="{fill}" stroke="{col}" '
            f'stroke-width="{max(2, size / 45):.1f}" paint-order="stroke" stroke-linejoin="round">{t}</text>')


def label(x, y, t, size=28, col=INK, anchor="start"):
    return f'<text x="{x}" y="{y}" {F} font-size="{size}" font-weight="700" fill="{col}" text-anchor="{anchor}">{t}</text>'
