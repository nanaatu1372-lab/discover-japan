"""Builds the crafts page title 日本の手仕事 as an SVG that writes itself stroke by stroke (her ask 12-31).
Each character is the real Mincho glyph, uncovered by wide brush paths drawn in the usual stroke order.
The paths are my own rough centre lines; they only reveal the glyph, so they need not be exact. Own code."""
import math

S = {  # stroke centre lines per character, in a 100 x 100 box, in stroke order
 "日": ["M26,12 L26,92", "M26,12 L74,12 L74,92", "M26,51 L74,51", "M26,88 L74,88"],
 "本": ["M8,30 L92,30", "M50,6 L50,96", "M49,34 Q34,62 8,80", "M51,34 Q66,62 92,80", "M30,72 L70,72"],
 "の": ["M56,22 C52,48 44,72 30,82 C17,90 9,70 14,52 C21,30 44,17 66,22 C89,28 96,56 82,73 C74,83 63,89 52,91"],
 "手": ["M74,8 Q50,18 22,22", "M14,40 L86,40", "M8,61 L92,61", "M50,16 L50,93 L39,86"],
 "仕": ["M40,6 Q28,32 8,52", "M24,36 L24,96", "M38,37 L96,37", "M67,8 L67,88", "M38,88 L96,88"],
 "事": ["M10,13 L90,13", "M28,22 L28,40", "M28,22 L72,22 L72,40", "M28,40 L72,40", "M6,53 L94,53",
        "M18,63 L82,63 L82,80", "M18,80 L82,80", "M50,4 L50,95 L39,88"],
}

def _len(d):
    """Length of a path made of M/L/Q/C pieces with absolute coordinates."""
    toks = d.replace(",", " ").replace("M", " M ").replace("L", " L ").replace("Q", " Q ").replace("C", " C ").split()
    i, cur, total, cmd = 0, None, 0.0, None
    while i < len(toks):
        if toks[i] in "MLQC":
            cmd = toks[i]; i += 1
        n = {"M": 1, "L": 1, "Q": 2, "C": 3}[cmd]
        pts = [(float(toks[i + 2 * k]), float(toks[i + 2 * k + 1])) for k in range(n)]
        i += 2 * n
        if cmd == "M":
            cur = pts[0]; continue
        ctrl = [cur] + pts
        prev = cur
        for s in range(1, 41):
            t = s / 40
            if cmd == "L":
                p = (cur[0] + (pts[0][0] - cur[0]) * t, cur[1] + (pts[0][1] - cur[1]) * t)
            else:
                q = ctrl[:]
                while len(q) > 1:
                    q = [(q[j][0] + (q[j + 1][0] - q[j][0]) * t, q[j][1] + (q[j + 1][1] - q[j][1]) * t) for j in range(len(q) - 1)]
                p = q[0]
            total += math.dist(prev, p); prev = p
        cur = pts[-1]
    return total

def svg(text="日本の手仕事"):
    defs, body, n, prev = [], [], 0, None
    for ci, ch in enumerate(text):
        paths = []
        for d in S[ch]:
            L = round(_len(d) + 2, 1)
            dur = max(0.035, min(0.16, L / 1500))          # quick, like a confident hand
            begin = "indefinite" if prev is None else (prev + (".end+0.04s" if paths == [] else ".end"))
            aid = f"bw{n}"
            paths.append(f'<path d="{d}" stroke-dasharray="{L} {L}" stroke-dashoffset="{L}">'
                         f'<animate id="{aid}" attributeName="stroke-dashoffset" from="{L}" to="0" dur="{dur:.3f}s" begin="{begin}" fill="freeze"/></path>')
            prev, n = aid, n + 1
        defs.append(f'<mask id="bm{ci}" maskUnits="userSpaceOnUse" x="0" y="{ci*100}" width="100" height="100">'
                    f'<g transform="translate(0 {ci*100})" fill="none" stroke="#fff" stroke-width="32" stroke-linecap="round" stroke-linejoin="round" filter="url(#bink)">'
                    + "".join(paths) + '</g></mask>')
        body.append(f'<text x="50" y="{ci*100+87}" mask="url(#bm{ci})">{ch}</text>')
    return ('<svg class="bc-svg" viewBox="0 0 100 600" aria-hidden="true" focusable="false"><defs>'
            '<filter id="bink" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves="2" seed="3"/>'
            '<feDisplacementMap in="SourceGraphic" scale="5" xChannelSelector="R" yChannelSelector="G"/></filter>'
            + "".join(defs) + '</defs><g class="bc-glyphs">' + "".join(body) + '</g></svg>')

if __name__ == "__main__":
    print(svg())
