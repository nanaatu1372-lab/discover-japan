"""Writes the two 'Before you write' drawings as a kabuki actor in black ink-silhouette style.
Original art: flat black shapes, white face with red kumadori, red teaching labels."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "writing")
FONT = 'Inter, Helvetica, &quot;Hiragino Sans&quot;, &quot;Noto Sans JP&quot;, &quot;Yu Gothic&quot;, Meiryo, sans-serif'
INK, RED, GREY, PAPER = "#111", "#d6223a", "#666", "#fff"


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


def P(d, fill=INK, stroke="none", w=0, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{extra}/>'


def dash(d, w=2.5):
    return P(d, "none", RED, w, ' stroke-dasharray="7 7"')


def posture():
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 530" width="800" height="530">',
         '<rect width="800" height="530" fill="#fff"/>']
    # floor: one brush stroke, thick in the middle and tapered at both ends
    o.append(P("M30 472 Q400 462 770 470 Q400 478 30 472 Z"))
    # desk
    o.append(P("M60 240 H360 V256 H60 Z"))
    o.append(P("M78 256 H92 V470 H78 Z M330 256 H344 V470 H330 Z M92 300 H330 V308 H92 Z"))
    # paper on the desk, and the brush pot
    o.append(P("M130 235 H310 V240 H130 Z", PAPER, INK, 1.5))
    # chair
    o.append(P("M455 330 H600 V344 H455 Z"))
    o.append(P("M584 190 H598 V470 H584 Z M466 344 H480 V470 H466 Z"))
    # body: kimono with a straight back, belt line in white
    o.append(P("M530 326 L530 210 Q528 196 512 194 L474 194 Q456 196 454 212 L446 322 Z"))
    o.append(P("M450 296 L530 296", "none", PAPER, 4))
    # hakama: thigh along the seat, then wide straight down to the floor
    o.append(P("M532 318 L532 352 L456 354 L462 456 L372 456 L382 352 Q384 318 412 316 Z"))
    o.append(P("M446 322 L532 320", "none", PAPER, 3))
    # tabi (white socks), flat on the floor
    o.append(P("M370 454 H460 Q466 454 464 466 H364 Q360 458 370 454 Z", PAPER, INK, 2.5))
    # kamishimo: the stiff shoulder panel
    o.append(P("M446 198 L540 190 L546 204 L448 212 Z"))
    # arm in a wide sleeve, forearm resting on the desk
    o.append(P("M484 210 L438 244 L366 232", "none", INK, 22))
    o.append(P("M474 222 Q482 274 458 300 Q438 292 436 252 Z"))
    o.append(P("M486 214 L440 248", "none", PAPER, 3))
    # writing hand and an upright brush, tip on the paper
    o.append(f'<circle cx="354" cy="228" r="13" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>')
    o.append(P("M364 192 L340 230", "none", INK, 6))
    o.append(P("M342 226 L332 238 L346 232 Z"))
    # head: white face in profile with red kumadori, big black wig, topknot
    o.append(P("M454 100 Q440 108 438 122 L426 140 Q424 145 432 147 L432 156 Q434 168 442 172 "
               "Q456 180 476 176 L494 166 L494 110 Q476 98 454 100 Z", PAPER, INK, 2.5))
    o.append(P("M448 106 Q466 74 504 80 Q532 92 528 130 Q526 160 502 176 L486 170 L492 116 Q472 104 448 106 Z"))
    o.append(P("M478 80 Q472 56 494 54 Q512 58 504 82 Z"))
    o.append(P("M496 64 Q524 58 544 70 Q522 74 500 76 Z"))
    o.append(P("M438 124 Q448 117 460 121", "none", INK, 4))                      # brow
    o.append(P("M440 129 Q458 118 482 112", "none", RED, 5))                     # kumadori over the eye
    o.append(P("M436 135 Q446 131 456 135", "none", INK, 3.5))                   # eye, looking down
    o.append(P("M452 144 Q468 152 474 170", "none", RED, 4.5))                   # kumadori on the cheek
    o.append(P("M432 157 Q437 160 442 157", "none", RED, 3))                     # mouth
    # teaching marks
    o.append(dash("M556 40 V470"))                                                # straight back
    o.append(dash("M440 136 L300 234"))                                           # eyes to paper
    o.append(f'<circle cx="404" cy="282" r="22" fill="none" stroke="{RED}" stroke-width="3"/>')   # fist: stomach-desk
    o.append(f'<circle cx="556" cy="292" r="22" fill="none" stroke="{RED}" stroke-width="3"/>')   # fist: back-chair
    o.append(f'<ellipse cx="412" cy="464" rx="50" ry="13" fill="none" stroke="{RED}" stroke-width="3"/>')
    o.append(P("M578 292 L612 270", "none", RED, 2))
    o.append(P("M462 466 L500 482", "none", RED, 2))
    o.append(label(580, 70, ["背すじをピンと"], ["Sit up straight"]))
    o.append(label(620, 250, ["おなかと机、", "背中といすの間は", "グー1つ"], ["One fist in front", "and one behind"]))
    o.append(label(150, 160, ["目と紙は30cm"], ["30 cm from your eyes"]))
    o.append(label(508, 496, ["足のうらは床にぺったり"], ["Feet flat on the floor"]))
    o.append("</svg>")
    return "".join(o)


def paper():
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 520" width="800" height="520">',
         '<rect width="800" height="520" fill="#fff"/>']
    # desk from above: thick ink outline so the black figure stands out
    o.append(P("M80 40 H460 Q470 40 470 50 V290 Q470 300 460 300 H80 Q70 300 70 290 V50 Q70 40 80 40 Z", "#f1efe9", INK, 6))
    o.append(P("M190 66 H350 V270 H190 Z", PAPER, INK, 2))
    for x in (214, 242, 270, 298, 326):
        o.append(P(f"M{x} 82 V254", "none", "#ccc", 1.5))
    o.append(t(326, 116, "あ", 26, True, INK, "middle"))
    o.append(t(326, 150, "い", 26, True, INK, "middle"))
    # body and the kamishimo shoulder panels, wide and straight
    o.append(P("M150 368 Q166 436 270 442 Q374 436 390 368 Z", INK, PAPER, 4))
    o.append(P("M92 352 L448 352 L456 376 L84 376 Z", INK, PAPER, 4))
    # arms in wide sleeves
    o.append(P("M150 360 Q142 300 172 246 L200 256 Q178 304 188 360 Z", INK, PAPER, 4))
    o.append(P("M390 360 Q398 296 346 236 L324 252 Q366 300 352 360 Z", INK, PAPER, 4))
    # hands: the left one holds the paper down, the right one writes with a brush
    o.append(P("M162 232 Q162 212 186 210 Q210 212 210 232 Q208 248 186 250 Q164 248 162 232 Z", PAPER, INK, 2.5))
    o.append(P("M174 224 v12 M186 221 v14 M198 224 v12", "none", INK, 1.6))
    o.append(P("M314 224 Q314 206 330 206 Q346 208 344 224 Q342 240 328 240 Q314 238 314 224 Z", PAPER, INK, 2.5))
    o.append(P("M318 210 L350 160", "none", INK, 6))
    o.append(P("M318 210 L310 222 L322 214 Z"))
    # head from above: round wig with the folded topknot down the middle
    o.append(f'<ellipse cx="270" cy="352" rx="48" ry="42" fill="{INK}" stroke="{PAPER}" stroke-width="4"/>')
    o.append(P("M264 318 Q270 308 276 318 L276 370 Q270 378 264 370 Z", INK, PAPER, 2))
    o.append(dash("M270 50 V292"))
    o.append(label(510, 110, ["紙はまっすぐ、"], ["Paper straight,"]))
    o.append(label(510, 160, ["体の正面に"], ["in front of you"]))
    o.append(P("M162 240 Q90 330 70 460", "none", RED, 2))
    o.append(label(40, 486, ["反対の手で紙をおさえる"], ["Your other hand holds the paper"]))
    o.append("</svg>")
    return "".join(o)


# ---------- test manners panel ----------
TFONT = 'Inter, Helvetica, &quot;Hiragino Sans&quot;, &quot;Noto Sans JP&quot;, &quot;Yu Gothic&quot;, Meiryo, sans-serif'


def head(dx=0, dy=0, cross=False):
    """Front-view kabuki head, centred on 0,0. dx/dy move the eyes; cross makes the glaring mie eyes."""
    o = [P("M-64 -6 Q-74 -60 -32 -80 Q0 -92 32 -80 Q74 -60 64 -6 Q68 22 52 38 L38 12 L-38 12 L-52 38 Q-68 22 -64 -6 Z"),
         f'<ellipse cx="0" cy="4" rx="36" ry="44" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>',
         P("M-38 -18 Q-36 -54 0 -56 Q36 -54 38 -18 Q20 -32 0 -28 Q-20 -32 -38 -18 Z"),
         P("M-10 -64 Q-14 -96 0 -100 Q14 -96 10 -64 Z"),
         P("M-8 -12 Q-22 -22 -34 -38", "none", RED, 4.5), P("M8 -12 Q22 -22 34 -38", "none", RED, 4.5),
         P("M-31 4 Q-36 18 -26 30", "none", RED, 3.5), P("M31 4 Q36 18 26 30", "none", RED, 3.5),
         P("M-27 -9 L-8 -4", "none", INK, 4.5), P("M27 -9 L8 -4", "none", INK, 4.5),
         P("M-27 3 Q-17 -5 -7 3 Q-17 8 -27 3 Z", PAPER, INK, 2), P("M27 3 Q17 -5 7 3 Q17 8 27 3 Z", PAPER, INK, 2)]
    lx, rx = (-12, 12) if cross else (-17 + dx, 17 + dx)
    o.append(f'<circle cx="{lx}" cy="{2 + dy}" r="3.4" fill="{INK}"/><circle cx="{rx}" cy="{2 + dy}" r="3.4" fill="{INK}"/>')
    o.append(P("M-12 32 Q0 24 12 32", "none", INK, 3))
    return "".join(o)


def bust():
    """Shoulders and body under the head: kimono with the kamishimo shoulder panels."""
    return (P("M-48 46 L48 46 L66 170 L-66 170 Z") +
            P("M-122 50 L122 50 L112 76 L-112 76 Z") +
            P("M-16 46 L0 80 L16 46", "none", PAPER, 3))


def g(x, y, inner, s=1.0):
    return f'<g transform="translate({x} {y}) scale({s})">{inner}</g>'


def panel(x, y, w, h, cid):
    return (f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18"/></clipPath>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="#faf8f5" stroke="#9a9a9a" stroke-width="2"/>')


def desk(x0, x1, y, paper_cx):
    return (P(f"M{x0} {y} H{x1} V{y + 40} H{x0} Z") +
            P(f"M{paper_cx - 62} {y - 18} H{paper_cx + 62} L{paper_cx + 76} {y + 4} H{paper_cx - 76} Z", PAPER, INK, 2.5) +
            P(f"M{paper_cx - 50} {y - 10} H{paper_cx + 40} M{paper_cx - 56} {y - 3} H{paper_cx + 50}", "none", "#bbb", 1.5) +
            f'<ellipse cx="{paper_cx - 70}" cy="{y - 2}" rx="16" ry="11" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
            f'<ellipse cx="{paper_cx + 62}" cy="{y - 4}" rx="13" ry="10" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>' +
            P(f"M{paper_cx + 56} {y - 8} L{paper_cx + 76} {y - 44}", "none", INK, 5))


def tx(x, y, s, size, bold, fill):
    return (f'<text x="{x}" y="{y}" font-family="{TFONT}" font-size="{size}" font-weight="{700 if bold else 400}" '
            f'fill="{fill}">{s}</text>')


def manners():
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 900" width="800" height="900">',
         '<rect width="800" height="900" fill="#fff"/>']
    # 1. eyes on your own paper
    o.append(panel(40, 40, 340, 310, "c1"))
    o.append(f'<g clip-path="url(#c1)">{g(210, 150, head(0, 3) + bust())}{desk(40, 380, 300, 210)}</g>')
    o.append(f'<circle cx="92" cy="90" r="24" fill="none" stroke="{INK}" stroke-width="5"/>')
    # 2. looking around
    o.append(panel(420, 40, 340, 310, "c2"))
    o.append(f'<g clip-path="url(#c2)">{g(580, 150, head(7, -1) + bust())}{desk(420, 760, 300, 580)}</g>')
    o.append('<rect x="708" y="84" width="34" height="50" rx="3" fill="#fff" stroke="#9a9a9a" stroke-width="2"/>')
    o.append(dash("M604 152 Q660 140 714 140", 3))
    o.append(P("M454 68 L494 108 M494 68 L454 108", "none", "#bc002d", 6))
    o.append(tx(40, 392, "自分の紙だけを見る", 24, True, INK))
    o.append(tx(40, 420, "Eyes on your own paper", 18, False, "#555"))
    o.append(tx(420, 392, "キョロキョロ見る", 24, True, "#bc002d"))
    o.append(tx(420, 420, "Looking around = suspected cheating", 18, False, "#555"))
    # 3. phone off: he holds the phone up and presses the power button
    o.append(panel(40, 470, 340, 310, "c3"))
    phone = (f'<rect x="20" y="70" width="52" height="88" rx="9" fill="{INK}"/>'
             f'<rect x="26" y="80" width="40" height="66" rx="3" fill="{PAPER}"/>'
             f'<circle cx="46" cy="116" r="11" fill="none" stroke="{RED}" stroke-width="3.5"/>' +
             P("M46 100 V114", "none", RED, 3.5) +
             f'<ellipse cx="34" cy="160" rx="22" ry="15" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>' +
             P("M68 92 Q84 92 80 104 Q76 112 66 108", PAPER, INK, 2.5))
    o.append(f'<g clip-path="url(#c3)">{g(176, 584, head(5, 5) + bust() + phone)}</g>')
    o.append(tx(40, 822, "電源を切る", 24, True, INK))
    o.append(tx(40, 850, "Phone and smartwatch off, breaks too", 18, False, "#555"))
    # 4. stop on the signal: frozen in a mie pose, sword drawn, glaring
    o.append(panel(420, 470, 340, 310, "c4"))
    legs = P("M-50 116 L50 116 L124 214 L-124 214 Z") + P("M0 128 L0 214", "none", PAPER, 3)   # crouched, wide hakama
    upper = (P("M-46 44 L46 44 L56 124 L-56 124 Z") +
             P("M-122 48 L122 48 L112 74 L-112 74 Z") +
             P("M-16 44 L0 78 L16 44", "none", PAPER, 3) +
             P("M-62 64 L-118 30", "none", INK, 20) +                                     # left arm out, palm open
             P("M-132 14 Q-146 22 -138 38 Q-126 44 -116 34 L-112 20 Q-120 8 -132 14 Z", PAPER, INK, 2.5) +
             P("M58 70 L64 108", "none", INK, 20) +                                       # right arm holds the sword
             P("M66 106 L150 -96", "none", INK, 7) +                                       # blade
             P("M56 128 L66 106", "none", PAPER, 10) + P("M56 128 L66 106", "none", INK, 2) +
             P("M54 100 L80 112", "none", INK, 6) +
             f'<ellipse cx="62" cy="112" rx="15" ry="12" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>' +
             g(-4, 6, head(cross=True)))
    mie = legs + f'<g transform="rotate(-7 0 120)">{upper}</g>'
    o.append(f'<g clip-path="url(#c4)">{g(584, 560, mie, 0.96)}</g>')
    o.append(tx(420, 822, "合図で始める・止める", 24, True, INK))
    o.append(tx(420, 850, "Start and stop on the signal", 18, False, "#555"))
    o.append("</svg>")
    return "".join(o)


if __name__ == "__main__":
    for name, svg in (("posture.svg", posture()), ("paper-position.svg", paper()), ("test-manners.svg", manners())):
        open(os.path.join(OUT, name), "w").write(svg)
    print("ok")
