"""Small Heian-lady pictures (in the spirit of her Murasaki Shikibu classroom art, drawn here from scratch)
for the example sentences on the lesson pages. One base figure; a pose or a prop shows what each sentence says.
Own art, no copied assets. Output: assets/kids/m/<icon>.svg (same names as assets/kids/i)."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS = os.path.join(ROOT, "assets", "kids", "i")
OUT = os.path.join(ROOT, "assets", "kids", "m")
INK = "#2a2a2a"
FILTER = ('<defs><filter id="wc" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.04" '
          'numOctaves="2" seed="3" result="t"/><feDisplacementMap in="SourceGraphic" in2="t" scale="2.2" xChannelSelector="R" yChannelSelector="G"/></filter></defs>')


def lady(pose="stand", left=None, right=None, face="smile"):
    """pose: stand | wave | think | walk | cross. left/right: extra SVG drawn at that hand."""
    s = []
    # long hair behind
    s.append(f'<path d="M66 70 C58 110 52 150 46 196 L154 196 C148 150 142 110 134 70 Z" fill="#1d1a1c" stroke="{INK}" stroke-width="2"/>')
    # robes: layered, outer purple, then green, orange, red hakama
    s.append(f'<path d="M100 104 C78 112 62 140 50 196 L150 196 C138 140 122 112 100 104 Z" fill="#8b6bb8" stroke="{INK}" stroke-width="2.4"/>')
    s.append(f'<path d="M100 106 L72 196 L84 196 L100 118 L116 196 L128 196 Z" fill="#c63b3b" stroke="{INK}" stroke-width="1.6"/>')
    s.append('<path d="M100 106 L78 196 M100 106 L122 196" stroke="#5e9a4a" stroke-width="5" fill="none"/>')
    s.append('<path d="M100 106 L82 196 M100 106 L118 196" stroke="#e8893a" stroke-width="3" fill="none"/>')
    # sleeves
    L = {"stand": "M84 116 C62 120 46 140 44 166 C56 172 72 170 82 160 Z",
         "wave": "M84 116 C62 120 46 140 44 166 C56 172 72 170 82 160 Z",
         "think": "M84 116 C62 120 46 140 44 166 C56 172 72 170 82 160 Z",
         "walk": "M84 116 C66 126 54 150 56 176 C68 178 80 170 86 158 Z",
         "cross": "M84 116 C70 126 66 140 74 156 C90 160 106 150 112 140 Z"}[pose]
    R = {"stand": "M116 116 C138 120 154 140 156 166 C144 172 128 170 118 160 Z",
         "wave": "M116 116 C134 106 150 86 160 62 C168 70 168 82 160 96 C150 112 132 122 118 128 Z",
         "think": "M116 116 C134 112 140 96 128 82 C118 84 112 96 112 108 Z",
         "walk": "M116 116 C134 126 146 150 144 176 C132 178 120 170 114 158 Z",
         "cross": "M116 116 C130 126 134 140 126 156 C110 160 94 150 88 140 Z"}[pose]
    s.append(f'<path d="{L}" fill="#8b6bb8" stroke="{INK}" stroke-width="2.4"/>')
    s.append(f'<path d="{R}" fill="#8b6bb8" stroke="{INK}" stroke-width="2.4"/>')
    # sleeve edges (layer colours)
    hands = {"stand": ((58, 166), (142, 166)), "wave": ((58, 166), (162, 70)), "think": ((58, 166), (124, 86)),
             "walk": ((66, 176), (134, 176)), "cross": ((96, 150), (104, 150))}[pose]
    for hx, hy in hands:
        for r, c in ((15, "#5e9a4a"), (12, "#e8893a"), (9.5, "#c63b3b")):
            s.append(f'<circle cx="{hx}" cy="{hy - 4}" r="{r}" fill="{c}" stroke="{INK}" stroke-width="1.4"/>')
        s.append(f'<circle cx="{hx}" cy="{hy}" r="6.5" fill="#f9e2d2" stroke="{INK}" stroke-width="2"/>')
    # collar V
    s.append(f'<path d="M88 104 L100 120 L112 104" fill="none" stroke="#fff" stroke-width="4"/><path d="M88 104 L100 120 L112 104" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    # head
    s.append(f'<circle cx="100" cy="74" r="35" fill="#fbe7da" stroke="{INK}" stroke-width="2.4"/>')
    # hair: rounded top, straight hime-cut fringe, side locks to the shoulders, a soft shine
    s.append(f'<path d="M64 80 C60 50 78 34 100 34 C122 34 140 50 136 80 C134 72 132 66 130 62 C120 58 110 63 100 60 C90 63 80 58 70 62 C68 66 66 72 64 80 Z" fill="#1d1a1c" stroke="{INK}" stroke-width="2"/>')
    s.append('<path d="M78 44 C86 38 96 37 104 38" fill="none" stroke="#5a5258" stroke-width="3" stroke-linecap="round"/>')
    s.append(f'<path d="M66 70 C64 86 66 100 70 110 L78 110 C75 98 74 86 75 72 Z M134 70 C136 86 134 100 130 110 L122 110 C125 98 126 86 125 72 Z" fill="#1d1a1c" stroke="{INK}" stroke-width="1.6"/>')
    # face
    if face == "smile":
        s.append(f'<path d="M84 79 q5 -5 10 0 M106 79 q5 -5 10 0" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>')
    elif face == "open":
        s.append(f'<ellipse cx="89" cy="78" rx="3.2" ry="4" fill="{INK}"/><ellipse cx="111" cy="78" rx="3.2" ry="4" fill="{INK}"/>')
    elif face == "sorry":
        s.append(f'<path d="M84 77 l10 3 M116 77 l-10 3" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>')
    s.append('<circle cx="81" cy="90" r="5" fill="#f4a7a7" opacity=".7"/><circle cx="119" cy="90" r="5" fill="#f4a7a7" opacity=".7"/>')
    mouth = {"smile": "M95 94 q5 5 10 0", "open": "M95 93 q5 6 10 0", "sorry": "M95 97 q5 -4 10 0"}[face]
    s.append(f'<path d="{mouth}" fill="#d94b4b" stroke="#a83232" stroke-width="1.6" stroke-linecap="round"/>')
    if left: s.append(left)
    if right: s.append(right)
    return s


def icon(name):
    """An existing example icon, as a prop."""
    txt = open(os.path.join(ICONS, name + ".svg"), encoding="utf-8").read()
    inner = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", txt.strip())
    return inner


def prop(name, x, y, size):
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 80 80">{icon(name)}</svg>'


def svg(parts):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">' + FILTER
            + '<g filter="url(#wc)">' + "".join(parts) + '</g></svg>')


BRUSH = f'<path d="M150 150 L170 112" stroke="#8a5a2b" stroke-width="5" stroke-linecap="round"/><path d="M150 150 l-3 8 l7 -4 z" fill="{INK}"/>'
SCROLL = (f'<rect x="20" y="150" width="46" height="30" rx="3" fill="#fbf6ea" stroke="{INK}" stroke-width="2"/>'
          f'<path d="M28 160 h28 M28 168 h22" stroke="{INK}" stroke-width="1.6"/>')
CROSS = '<path d="M66 118 L134 186 M134 118 L66 186" stroke="#d1263c" stroke-width="9" stroke-linecap="round"/>'
QMARK = f'<text x="150" y="58" font-size="46" font-family="Helvetica, Arial, sans-serif" font-weight="700" fill="{INK}">?</text>'
CIRCLE = '<circle cx="100" cy="150" r="36" fill="none" stroke="#d1263c" stroke-width="8"/>'

POSES = {
    "student": lambda: lady("stand", SCROLL, BRUSH),
    "no": lambda: lady("stand", face="sorry", right=CROSS),
    "question": lambda: lady("think", right=QMARK, face="open"),
    "ok": lambda: lady("stand", right=CIRCLE),
    "wave": lambda: lady("wave"),
    "walk": lambda: lady("walk"),
    "eyes": lambda: lady("think", face="open"),
}


def build(names):
    os.makedirs(OUT, exist_ok=True)
    for n in names:
        if n in POSES:
            parts = POSES[n]()
        else:
            parts = lady("stand", right=prop(n, 112, 118, 84))
        open(os.path.join(OUT, n + ".svg"), "w", encoding="utf-8").write(svg(parts))


if __name__ == "__main__":
    import sys
    build(sys.argv[1:] or [f[:-4] for f in os.listdir(ICONS) if f.endswith(".svg")])
