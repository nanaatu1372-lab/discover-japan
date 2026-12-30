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


def art(ch, sx, sy, sr, extra):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" width="400" height="300">',
         f'<rect width="400" height="300" fill="{PAPER}"/>',
         f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{RED}"/>']
    if extra == "vertical":
        for i, c in enumerate(ch):
            o.append(f'<text x="140" y="{92 + i * 82}" font-family="{MINCHO}" font-size="84" font-weight="600" fill="{INK}" text-anchor="middle">{c}</text>')
    else:
        size = 190 if len(ch) == 1 else 116
        o.append(f'<text x="{150 if len(ch) == 1 else 138}" y="{232 if len(ch) == 1 else 210}" font-family="{MINCHO}" font-size="{size}" '
                 f'font-weight="600" fill="{INK}" text-anchor="middle">{ch}</text>')
    if extra == "waves":
        for i in range(3):
            r = 26 + i * 18
            o.append(f'<path d="M{262 + r} {200 - r * .6} A{r} {r} 0 0 1 {262 + r} {200 + r * .6}" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')
    if extra == "swatches":
        for i, c in enumerate((RED, INK, "#2e4a7d", "#c9a227")):
            o.append(f'<circle cx="{270 + i * 30}" cy="236" r="11" fill="{c}"/>')
    if extra == "arrow":
        o.append(f'<path d="M318 250 V196 M298 214 L318 194 L338 214" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append("</svg>")
    return "".join(o)


def main():
    os.makedirs(OUT, exist_ok=True)
    for slug, (ch, sx, sy, sr, ex) in LESSONS.items():
        open(os.path.join(OUT, slug + ".svg"), "w", encoding="utf-8").write(art(ch, sx, sy, sr, ex))


if __name__ == "__main__":
    main()
    print("ok")
