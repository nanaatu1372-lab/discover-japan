"""Writes the 'Before you write' and 'test manners' drawings: an original cute kabuki actor
(big head, white face with red kumadori, red kimono, thick brown outlines, flat colours)."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "writing")
FONT = 'Inter, Helvetica, &quot;Hiragino Sans&quot;, &quot;Noto Sans JP&quot;, &quot;Yu Gothic&quot;, Meiryo, sans-serif'
LINE, RED, GREY, WHITE = "#5b3413", "#d6223a", "#666", "#fff"
KIMONO, KIMONO_D, WIG, WOOD, WOOD_D, GOLD, BLADE = "#e5262d", "#a8121b", "#4a2c0e", "#e4a861", "#c98a45", "#f5c341", "#c9d3dc"
W = 4  # outline width


def t(x, y, s, size=21, bold=True, fill=RED, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{700 if bold else 400}" '
            f'fill="{fill}" text-anchor="{anchor}">{s}</text>')


def label(x, y, ja_lines, en_lines):
    out, yy = [], y
    for s in ja_lines:
        out.append(t(x, yy, s)); yy += 26
    yy -= 4
    for s in en_lines:
        out.append(t(x, yy, s, 14, False, GREY)); yy += 20
    return "".join(out)


def P(d, fill=WHITE, stroke=LINE, w=W, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{extra}/>'


def L(d, color=LINE, w=W):
    return P(d, "none", color, w)


def C(cx, cy, r, fill=WHITE, stroke=LINE, w=W):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'


def E(cx, cy, rx, ry, fill=WHITE, stroke=LINE, w=W):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'


def limb(d, w=16, fill=WHITE):
    """A rounded arm or leg: brown outline under a white (or coloured) stroke."""
    return L(d, LINE, w + 2 * W) + L(d, fill, w)


def dash(d, w=2.5):
    return P(d, "none", RED, w, ' stroke-dasharray="7 7"')


def g(x, y, inner, s=1.0, rot=0):
    r = f" rotate({rot})" if rot else ""
    return f'<g transform="translate({x} {y}) scale({s}){r}">{inner}</g>'


# ---------- side view: sitting up straight ----------
def posture():
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 530" width="800" height="530">',
         '<rect width="800" height="530" fill="#fff"/>']
    o.append(L("M30 470 H770", LINE, 3))
    # desk and paper
    o.append(P("M80 270 H360 V470 H346 V286 H94 V470 H80 Z", WOOD))
    o.append(P("M60 256 H372 V272 H60 Z", WOOD))
    o.append(P("M130 251 H312 V257 H130 Z", WHITE, LINE, 2.5))
    # chair
    o.append(P("M584 196 H600 V470 H584 Z", WOOD))
    o.append(P("M454 338 H600 V354 H454 Z", WOOD))
    o.append(P("M466 354 H480 V470 H466 Z", WOOD))
    # leg down to the floor, foot flat in a zori
    o.append(limb("M420 352 L422 448", 22))
    o.append(P("M384 452 H450 Q456 452 456 460 V468 H380 V460 Q380 452 384 452 Z", GOLD))
    o.append(L("M410 452 Q420 444 432 452", KIMONO, 3))
    # kimono: thigh on the seat, body with a straight back, white obi
    o.append(P("M542 318 L542 352 L418 354 Q398 352 398 336 Q400 318 420 318 Z", KIMONO))
    o.append(P("M542 330 L542 252 Q540 236 522 234 L474 234 Q454 236 454 254 L450 330 Z", KIMONO))
    o.append(P("M450 300 H542 V320 H450 Z", WHITE))
    o.append(L("M494 238 L474 296", WHITE, 9))
    # big sleeve, arm on the desk, hand with the brush
    o.append(P("M506 244 Q470 246 454 286 Q474 306 506 296 Q520 270 506 244 Z", KIMONO_D))
    o.append(limb("M470 270 L366 262", 15))
    o.append(C(356, 258, 14))
    o.append(L("M368 214 L346 254", LINE, 7))
    o.append(P("M348 248 L338 258 L352 254 Z", "#222", "#222", 2))
    # big head: white face in profile, brown wig and topknot, red kumadori
    o.append(C(490, 174, 66))
    o.append(P("M440 134 Q452 102 498 104 Q556 108 556 166 Q554 206 532 226 Q522 186 510 172 Q490 142 440 134 Z", WIG))
    o.append(P("M474 108 Q470 78 496 76 Q520 80 512 108 Z", WIG))
    o.append(L("M440 172 Q458 158 482 152", RED, 5))
    o.append(E(446, 182, 6, 4, LINE, LINE, 1))
    o.append(L("M450 196 Q460 206 462 220", RED, 4))
    o.append(L("M432 214 Q438 218 444 214", RED, 3.5))
    o.append(L("M428 192 Q420 198 430 202", LINE, 3))
    # teaching marks
    o.append(dash("M556 40 V470"))
    o.append(dash("M440 184 L300 250"))
    o.append(f'<circle cx="406" cy="300" r="22" fill="none" stroke="{RED}" stroke-width="3"/>')
    o.append(f'<circle cx="563" cy="300" r="19" fill="none" stroke="{RED}" stroke-width="3"/>')
    o.append(f'<ellipse cx="418" cy="462" rx="50" ry="14" fill="none" stroke="{RED}" stroke-width="3"/>')
    o.append(L("M582 296 L612 270", RED, 2))
    o.append(L("M468 468 L500 482", RED, 2))
    o.append(label(580, 70, ["背すじをピンと"], ["Sit up straight"]))
    o.append(label(620, 250, ["おなかと机、", "背中といすの間は", "グー1つ"], ["One fist in front", "and one behind"]))
    o.append(label(130, 170, ["目と紙は30cm"], ["30 cm from your eyes"]))
    o.append(label(508, 496, ["足のうらは床にぺったり"], ["Feet flat on the floor"]))
    o.append("</svg>")
    return "".join(o)


# ---------- top view: paper straight in front ----------
def paper():
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 520" width="800" height="520">',
         '<rect width="800" height="520" fill="#fff"/>']
    o.append(P("M80 40 H460 Q470 40 470 50 V290 Q470 300 460 300 H80 Q70 300 70 290 V50 Q70 40 80 40 Z", WOOD))
    o.append(P("M190 66 H350 V270 H190 Z", WHITE, LINE, 2.5))
    for x in (214, 242, 270, 298, 326):
        o.append(L(f"M{x} 82 V254", "#ccc", 1.5))
    o.append(t(326, 116, "あ", 26, True, "#333", "middle"))
    o.append(t(326, 150, "い", 26, True, "#333", "middle"))
    # body and big sleeves seen from above
    o.append(P("M150 340 Q150 300 196 300 H344 Q390 300 390 340 L384 420 Q270 444 156 420 Z", KIMONO))
    o.append(P("M122 330 Q118 296 150 292 L196 300 L188 372 Q140 380 122 330 Z", KIMONO_D))
    o.append(P("M418 330 Q422 296 390 292 L344 300 L352 372 Q400 380 418 330 Z", KIMONO_D))
    # arms to the hands: the left one holds the paper, the right one writes
    o.append(limb("M168 318 Q164 280 186 240", 16))
    o.append(limb("M372 318 Q376 270 330 232", 16))
    o.append(E(186, 230, 24, 18))
    o.append(L("M176 224 v10 M186 222 v12 M196 224 v10", LINE, 2))
    o.append(C(328, 222, 15))
    o.append(L("M322 214 L352 164", LINE, 7))
    o.append(P("M322 214 L314 226 L326 218 Z", "#222", "#222", 2))
    # big head from above: brown wig, topknot pointing forward
    o.append(C(270, 352, 62, WIG))
    o.append(E(270, 312, 14, 26, WIG))
    o.append(L("M250 368 Q270 380 290 368", "#6b4320", 3))
    o.append(dash("M270 50 V292"))
    o.append(label(510, 110, ["紙はまっすぐ、"], ["Paper straight,"]))
    o.append(label(510, 160, ["体の正面に"], ["in front of you"]))
    o.append(L("M164 244 Q92 330 70 460", RED, 2))
    o.append(label(40, 486, ["反対の手で紙をおさえる"], ["Your other hand holds the paper"]))
    o.append("</svg>")
    return "".join(o)


# ---------- test manners ----------
def head(dx=0, dy=0, cross=False):
    """Front-view head centred on 0,0 (radius about 62). dx/dy move the eyes; cross = glaring mie eyes."""
    o = [P("M-70 6 Q-78 -50 -40 -72 Q0 -92 40 -72 Q78 -50 70 6 Q72 34 58 44 L44 10 L-44 10 L-58 44 Q-72 34 -70 6 Z", WIG),
         E(0, 6, 52, 58),
         P("M-52 -6 Q-50 -62 0 -64 Q50 -62 52 -6 Q34 -30 0 -30 Q-34 -30 -52 -6 Z", WIG),
         P("M-14 -70 Q-18 -100 0 -104 Q18 -100 14 -70 Z", WIG),
         L("M-10 -12 Q-26 -22 -40 -40", RED, 5), L("M10 -12 Q26 -22 40 -40", RED, 5),
         L("M-40 10 Q-44 26 -32 40", RED, 4.5), L("M40 10 Q44 26 32 40", RED, 4.5),
         L("M-34 -6 L-12 0", LINE, 5), L("M34 -6 L12 0", LINE, 5)]
    lx, rx = (-15, 15) if cross else (-22 + dx, 22 + dx)
    o.append(E(-22, 9, 12, 7, WHITE, LINE, 3) + E(22, 9, 12, 7, WHITE, LINE, 3))
    o.append(C(lx, 9 + dy, 4.5, LINE, LINE, 1) + C(rx, 9 + dy, 4.5, LINE, LINE, 1))
    o.append(L("M-14 40 Q0 32 14 40", RED, 4))
    return "".join(o)


def bust():
    return (P("M-62 54 Q-60 44 -40 44 H40 Q60 44 62 54 L76 190 H-76 Z", KIMONO) +
            P("M-18 46 L0 86 L18 46", WHITE, LINE, 3) +
            P("M-72 136 H72 L74 160 H-74 Z", WHITE))


def panel(x, y, w, h, cid):
    return (f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18"/></clipPath>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="#faf8f5" stroke="#9a9a9a" stroke-width="2"/>')


def desk(x0, x1, y, cx):
    return (P(f"M{x0 - 10} {y} H{x1 + 10} V{y + 60} H{x0 - 10} Z", WOOD) +
            P(f"M{cx - 62} {y - 18} H{cx + 62} L{cx + 76} {y + 4} H{cx - 76} Z", WHITE, LINE, 3) +
            L(f"M{cx - 50} {y - 10} H{cx + 40} M{cx - 56} {y - 3} H{cx + 50}", "#bbb", 1.5) +
            E(cx - 72, y - 2, 18, 12) + C(cx + 64, y - 4, 13) +
            L(f"M{cx + 58} {y - 8} L{cx + 78} {y - 46}", LINE, 6))


def tx(x, y, s, size, bold, fill):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{700 if bold else 400}" '
            f'fill="{fill}">{s}</text>')


def manners():
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 900" width="800" height="900">',
         '<rect width="800" height="900" fill="#fff"/>']
    # 1. eyes on your own paper
    o.append(panel(40, 40, 340, 310, "c1"))
    o.append(f'<g clip-path="url(#c1)">{g(210, 160, bust() + head(0, 3))}{desk(40, 380, 300, 210)}</g>')
    o.append(f'<circle cx="92" cy="90" r="24" fill="none" stroke="#111" stroke-width="5"/>')
    # 2. looking around
    o.append(panel(420, 40, 340, 310, "c2"))
    o.append(f'<g clip-path="url(#c2)">{g(580, 160, bust() + head(8, -1))}{desk(420, 760, 300, 580)}</g>')
    o.append('<rect x="708" y="84" width="34" height="50" rx="3" fill="#fff" stroke="#9a9a9a" stroke-width="2"/>')
    o.append(dash("M612 168 Q664 150 714 140", 3))
    o.append(L("M454 68 L494 108 M494 68 L454 108", "#bc002d", 6))
    o.append(tx(40, 392, "自分の紙だけを見る", 24, True, "#111"))
    o.append(tx(40, 420, "Eyes on your own paper", 18, False, "#555"))
    o.append(tx(420, 392, "キョロキョロ見る", 24, True, "#bc002d"))
    o.append(tx(420, 420, "Looking around = suspected cheating", 18, False, "#555"))
    # 3. phone off: holds the phone up and presses the power button
    o.append(panel(40, 470, 340, 310, "c3"))
    phone = (P("M22 74 Q22 66 30 66 H70 Q78 66 78 74 V160 Q78 168 70 168 H30 Q22 168 22 160 Z", "#333") +
             f'<rect x="29" y="78" width="42" height="74" rx="3" fill="{WHITE}"/>'
             f'<circle cx="50" cy="118" r="12" fill="none" stroke="{RED}" stroke-width="4"/>' +
             L("M50 100 V116", RED, 4) +
             E(40, 166, 24, 16) +
             P("M74 92 Q92 90 90 104 Q86 114 74 110 Z"))
    o.append(f'<g clip-path="url(#c3)">{g(176, 592, bust() + head(6, 6) + phone)}</g>')
    o.append(tx(40, 822, "電源を切る", 24, True, "#111"))
    o.append(tx(40, 850, "Phone and smartwatch off, breaks too", 18, False, "#555"))
    # 4. stop on the signal: frozen in a mie pose, sword drawn, glaring
    o.append(panel(420, 470, 340, 310, "c4"))
    legs = (limb("M-30 150 L-92 212", 18) + limb("M30 150 L92 212", 18) +
            P("M-112 206 H-70 V218 H-116 Z", GOLD) + P("M70 206 H112 L116 218 H70 Z", GOLD) +
            P("M-56 112 H56 L92 176 Q0 196 -92 176 Z", KIMONO))
    upper = (P("M-46 50 Q-44 40 -30 40 H30 Q44 40 46 50 L56 124 H-56 Z", KIMONO) +
             P("M-14 42 L0 74 L14 42", WHITE, LINE, 3) +
             P("M-58 106 H58 L60 124 H-60 Z", WHITE) +
             limb("M-40 62 L-112 34", 16, KIMONO) + C(-124, 28, 15) +                    # palm out
             P("M66 104 L162 -90 L170 -86 L76 108 Z", BLADE, LINE, 3) +                    # blade
             L("M54 132 L68 104", "#333", 10) + L("M52 100 L84 112", GOLD, 7) +
             limb("M40 62 L62 100", 16, KIMONO) + C(64, 108, 14) +
             g(-4, -34, head(cross=True), 1.0))
    mie = legs + f'<g transform="rotate(-7 0 120)">{upper}</g>'
    o.append(f'<g clip-path="url(#c4)">{g(586, 570, mie, 0.92)}</g>')
    o.append(tx(420, 822, "合図で始める・止める", 24, True, "#111"))
    o.append(tx(420, 850, "Start and stop on the signal", 18, False, "#555"))
    o.append("</svg>")
    return "".join(o)


if __name__ == "__main__":
    for name, svg in (("posture.svg", posture()), ("paper-position.svg", paper()), ("test-manners.svg", manners())):
        open(os.path.join(OUT, name), "w").write(svg)
    print("ok")
