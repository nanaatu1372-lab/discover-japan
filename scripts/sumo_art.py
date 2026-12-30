"""Original cute sumo wrestler (rikishi) drawings for the Lessons by level page (assets/sumo/*.svg).
Big round head with a topknot, thick dark outlines, flat colours."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "sumo")
LN, SKIN, SKIN_D, HAIR, BLUSH = "#3b302b", "#fdd9c1", "#f3b896", "#3f3532", "#f6a59a"
BLUE, BLUE_D, RED, RED_D, RING = "#2f6db5", "#24548c", "#d8333b", "#a8222a", "#c9a96b"
W = 6


def P(d, fill=SKIN, stroke=LN, w=W):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def L(d, color=LN, w=W):
    return P(d, "none", color, w)


def E(cx, cy, rx, ry, fill=SKIN, stroke=LN, w=W):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'


def C(cx, cy, r, fill=SKIN, stroke=LN, w=W):
    return E(cx, cy, r, r, fill, stroke, w)


def svg(w, h, inner):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{inner}</svg>'


def g(x, y, inner, s=1.0, flip=False):
    sx = -s if flip else s
    return f'<g transform="translate({x} {y}) scale({sx} {s})">{inner}</g>'


def face_front(mood="smile"):
    """Head centred on 0,0: ears, round face, hair with the topknot (chonmage)."""
    o = [C(-74, 10, 17), C(74, 10, 17), E(0, 6, 76, 66)]
    o.append(P("M-84 -2 Q-86 -46 -40 -64 Q0 -76 40 -64 Q86 -46 84 -2 Q74 -12 62 -16 Q40 -34 0 -24 Q-40 -34 -62 -16 Q-74 -12 -84 -2 Z", HAIR))
    o.append(P("M-30 -66 Q-34 -98 0 -100 Q34 -98 30 -66 Q16 -76 0 -74 Q-16 -76 -30 -66 Z", HAIR))
    o.append(L("M-22 -82 Q0 -90 22 -82", "#6b5d57", 3))
    o.append(E(-44, 26, 14, 9, BLUSH, "none", 0) + E(44, 26, 14, 9, BLUSH, "none", 0))
    if mood == "fight":
        o.append(L("M-42 -4 L-18 4", LN, 6) + L("M42 -4 L18 4", LN, 6))
        o.append(C(-28, 14, 5, LN, LN, 1) + C(28, 14, 5, LN, LN, 1))
        o.append(L("M-14 40 H14", LN, 5))
    else:
        o.append(C(-28, 10, 6, LN, LN, 1) + C(28, 10, 6, LN, LN, 1))
        o.append(L("M-14 34 Q0 46 14 34", LN, 5))
    return "".join(o)


def mawashi(y, half, color, dark, apron=True):
    o = P(f"M-{half} {y} Q0 {y - 8} {half} {y} L{half - 4} {y + 30} Q0 {y + 24} -{half - 4} {y + 30} Z", color)
    if apron:
        o += P(f"M-18 {y + 26} L18 {y + 26} L12 {y + 68} Q0 {y + 74} -12 {y + 68} Z", dark)
    return o


def guide():
    """Front view, legs apart, one hand up to say hello and point at the levels."""
    o = []
    o.append(P("M-52 150 Q-96 172 -110 226 L-70 226 Q-66 196 -34 186 Z"))            # left leg
    o.append(P("M52 150 Q96 172 110 226 L70 226 Q66 196 34 186 Z"))                   # right leg
    o.append(P("M-122 226 H-62 V238 H-126 Z") + P("M62 226 H122 L126 238 H62 Z"))     # feet
    o.append(P("M-92 96 Q-100 40 -40 30 H40 Q100 40 92 96 L86 160 Q0 182 -86 160 Z"))  # body
    o.append(L("M-30 74 Q-20 82 -10 74", SKIN_D, 4) + L("M30 74 Q20 82 10 74", SKIN_D, 4))
    o.append(mawashi(138, 90, BLUE, BLUE_D))
    o.append(P("M-86 60 Q-120 100 -100 150 Q-84 156 -80 140 Q-92 108 -70 80 Z"))       # left arm down
    o.append(P("M84 58 Q120 30 132 -20 Q140 -34 152 -24 Q150 20 104 82 Z"))             # right arm up
    o.append(C(146, -30, 16))
    o.append(g(0, -36, face_front(), 0.92))
    return "".join(o)


def back():
    """Back view: the knot of the mawashi, walking into the ring."""
    o = []
    o.append(P("M-50 150 Q-62 196 -68 226 L-34 226 Q-30 196 -16 176 Z"))
    o.append(P("M50 150 Q62 196 68 226 L34 226 Q30 196 16 176 Z"))
    o.append(P("M-78 226 H-30 V238 H-82 Z") + P("M30 226 H78 L82 238 H30 Z"))
    o.append(P("M-92 96 Q-100 40 -40 30 H40 Q100 40 92 96 L86 164 Q0 186 -86 164 Z"))
    o.append(L("M-36 56 Q-24 60 -14 56", SKIN_D, 4) + L("M36 56 Q24 60 14 56", SKIN_D, 4))
    o.append(P("M-88 60 Q-124 110 -112 150 Q-98 152 -96 140 Q-102 110 -78 84 Z"))
    o.append(P("M88 60 Q124 110 112 150 Q98 152 96 140 Q102 110 78 84 Z"))
    o.append(mawashi(138, 90, BLUE, BLUE_D, apron=False))
    o.append(P("M-14 132 L14 132 L10 196 Q0 202 -10 196 Z", BLUE_D))
    o.append(P("M-24 126 L22 120 L28 156 L-18 162 Z", BLUE_D))
    o.append(L("M-40 186 Q-24 192 -8 188", SKIN_D, 4) + L("M40 186 Q24 192 8 188", SKIN_D, 4))
    # head from behind
    head = (C(-74, 10, 17) + C(74, 10, 17) + E(0, 6, 76, 66) +
            P("M-82 8 Q-86 -46 -40 -64 Q0 -76 40 -64 Q86 -46 82 8 Q70 58 0 64 Q-70 58 -82 8 Z", HAIR) +
            P("M-30 -66 Q-34 -98 0 -100 Q34 -98 30 -66 Q16 -76 0 -74 Q-16 -76 -30 -66 Z", HAIR) +
            C(0, -52, 14, HAIR) + L("M-22 -82 Q0 -90 22 -82", "#6b5d57", 3))
    o.append(g(0, -36, head, 0.92))
    return "".join(o)


def stance():
    """Hands on the knees, low and steady (the shiko stance)."""
    o = []
    o.append(P("M-50 140 Q-120 140 -130 176 Q-130 196 -112 196 L-112 230 L-80 230 L-84 192 Q-70 176 -30 176 Z"))
    o.append(P("M50 140 Q120 140 130 176 Q130 196 112 196 L112 230 L80 230 L84 192 Q70 176 30 176 Z"))
    o.append(P("M-128 228 H-76 V240 H-132 Z") + P("M76 228 H128 L132 240 H76 Z"))
    o.append(P("M-92 96 Q-100 40 -40 30 H40 Q100 40 92 96 L86 154 Q0 176 -86 154 Z"))
    o.append(mawashi(130, 90, RED, RED_D))
    o.append(P("M-86 60 Q-132 90 -128 170 L-104 172 Q-104 112 -72 86 Z"))
    o.append(P("M86 60 Q132 90 128 170 L104 172 Q104 112 72 86 Z"))
    o.append(C(-116, 176, 15) + C(116, 176, 15))
    o.append(g(0, -36, face_front("fight"), 0.92))
    return "".join(o)


def crouch():
    """Side view, low at the start line, fists down (the moment before the charge)."""
    o = []
    o.append(P("M40 150 Q90 160 96 210 L70 214 Q64 186 20 182 Z"))                       # back leg
    o.append(P("M-30 150 Q-60 170 -60 214 L-30 214 Q-30 186 -8 178 Z"))                  # front leg
    o.append(P("M-74 212 H-24 V224 H-78 Z") + P("M58 208 H106 L110 220 H58 Z"))
    o.append(E(10, 116, 82, 62))                                                          # round body
    o.append(P("M-70 112 Q-60 106 72 108 Q92 110 90 140 Q20 150 -64 142 Z", BLUE))       # mawashi
    o.append(P("M-50 92 Q-104 130 -112 204 L-90 208 Q-82 150 -36 116 Z"))               # arm to the ground
    o.append(C(-102, 210, 15))
    # head turned to the left, looking ahead
    head = (E(0, 6, 72, 62) + C(40, 14, 15) +
            P("M-58 -18 Q-44 -66 10 -66 Q68 -60 74 0 Q74 30 62 46 Q54 14 34 2 Q2 -24 -58 -18 Z", HAIR) +
            E(6, -70, 22, 15, HAIR) + L("M-8 -74 Q6 -80 20 -74", "#6b5d57", 3) +
            L("M-52 4 L-30 10", LN, 6) + C(-38, 20, 5, LN, LN, 1) + E(-30, 36, 12, 8, BLUSH, "none", 0) +
            L("M-60 46 H-40", LN, 5))
    o.append(g(-60, 30, head, 0.88))
    return "".join(o)


def bout():
    """Two wrestlers pushing chest to chest on the ring."""
    ring = E(0, 226, 230, 34, RING, LN, 5)
    left = g(-118, 0, crouch(), 0.88, flip=True)
    right = g(118, 0, crouch().replace(BLUE, RED), 0.88)
    return ring + left + right


def main():
    os.makedirs(OUT, exist_ok=True)
    files = {"guide": (380, 400, g(190, 140, guide())),
             "back": (300, 400, g(150, 140, back())),
             "stance": (340, 400, g(170, 140, stance())),
             "crouch": (300, 320, g(170, 70, crouch())),
             "bout": (520, 300, g(260, 50, bout()))}
    for name, (w, h, inner) in files.items():
        open(os.path.join(OUT, name + ".svg"), "w").write(svg(w, h, inner))


if __name__ == "__main__":
    main()
    print("ok")
