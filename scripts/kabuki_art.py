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


if __name__ == "__main__":
    for name, svg in (("posture.svg", posture()), ("paper-position.svg", paper())):
        open(os.path.join(OUT, name), "w").write(svg)
    print("ok")
