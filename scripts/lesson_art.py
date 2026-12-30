"""Pictures for the lessons from zero (assets/lessons/<slug>.svg), original art:
washi paper, a red sun and one big brush-style kana or kanji, in the site's black-and-red look."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "lessons")
MINCHO = "&quot;Hiragino Mincho ProN&quot;, &quot;Yu Mincho&quot;, YuMincho, &quot;Noto Serif JP&quot;, serif"
PAPER, INK, RED = "#f3ecdf", "#141414", "#bc002d"

# slug: (characters, sun x, sun y, sun r, extra)
LESSONS = {
    "hiragana":      ("あ", 300, 118, 78, ""),
    "katakana":      ("ア", 300, 118, 78, ""),
    "pronunciation": ("ん", 300, 118, 78, "waves"),
    "basic-grammar": ("は", 300, 118, 78, ""),
    "numbers":       ("一二三", 300, 118, 78, "vertical"),
    "calendar":      ("月", 300, 118, 78, ""),
    "colours":       ("色", 300, 118, 78, "swatches"),
    "position":      ("上", 300, 118, 78, "arrow"),
    "time":          ("時", 300, 118, 78, ""),
    "verbs":         ("行く", 300, 118, 78, ""),
}


SANS = "Helvetica, &quot;Hiragino Sans&quot;, &quot;Noto Sans JP&quot;, Arial, sans-serif"
# the colour each lesson turns into (modern side)
MODERN = {"hiragana": "#ff5a5f", "katakana": "#2d5bd7", "pronunciation": "#16a085", "basic-grammar": "#f39c12",
          "numbers": "#8e44ad", "calendar": "#e84393", "colours": "#00a8e8", "position": "#27ae60",
          "time": "#ff7f11", "verbs": "#c0392b"}


def art(ch, sx, sy, sr, extra, modern=None):
    """old = ink kana on aged paper, grey sun (an old print); modern = bold sans kana on a bright colour."""
    old = modern is None
    bg, ink, sun = ("#e6e1d6", "#1e1e1e", "#8c8c8c") if old else (modern, "#ffffff", "#bc002d")
    font = MINCHO if old else SANS
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" width="400" height="300">',
         f'<rect width="400" height="300" fill="{bg}"/>']
    if old:   # paper fibres
        for i in range(14):
            x, y = (37 * i * 7) % 400, (53 * i * 5) % 300
            o.append(f'<path d="M{x} {y} q12 -6 24 2" fill="none" stroke="#c9c2b2" stroke-width="1.2"/>')
    o.append(f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{sun}"' + ('' if old else ' stroke="#ffffff" stroke-width="6"') + '/>')
    weight = 600 if old else 800
    if extra == "vertical":
        for i, c in enumerate(ch):
            o.append(f'<text x="140" y="{92 + i * 82}" font-family="{font}" font-size="84" font-weight="{weight}" fill="{ink}" text-anchor="middle">{c}</text>')
    else:
        size = 190 if len(ch) == 1 else 116
        o.append(f'<text x="{150 if len(ch) == 1 else 138}" y="{232 if len(ch) == 1 else 210}" font-family="{font}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{ink}" text-anchor="middle">{ch}</text>')
    if extra == "waves":
        for i in range(3):
            r = 26 + i * 18
            o.append(f'<path d="M{262 + r} {200 - r * .6} A{r} {r} 0 0 1 {262 + r} {200 + r * .6}" fill="none" stroke="{ink}" stroke-width="5" stroke-linecap="round"/>')
    if extra == "swatches":
        cols = ("#6f6f6f", "#1e1e1e", "#9a9a9a", "#b5b5b5") if old else ("#bc002d", "#141414", "#ffd23f", "#ffffff")
        for i, c in enumerate(cols):
            o.append(f'<circle cx="{270 + i * 30}" cy="236" r="11" fill="{c}"/>')
    if extra == "arrow":
        o.append(f'<path d="M318 250 V196 M298 214 L318 194 L338 214" fill="none" stroke="{ink}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append("</svg>")
    return "".join(o)


def main():
    os.makedirs(OUT, exist_ok=True)
    for slug, (ch, sx, sy, sr, ex) in LESSONS.items():
        open(os.path.join(OUT, slug + ".svg"), "w", encoding="utf-8").write(art(ch, sx, sy, sr, ex))
        open(os.path.join(OUT, slug + "-new.svg"), "w", encoding="utf-8").write(art(ch, sx, sy, sr, ex, MODERN[slug]))


if __name__ == "__main__":
    main()
    print("ok")
