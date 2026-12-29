"""Original hand-drawn icons for word pictures on the learning pages (same pen-line style as kids.py)."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from kids import wob, circle, line, shape, heart, star, kid, INK, SKIN, PAL, F

Y, P, PU, G, B, O = PAL["yellow"], PAL["pink"], PAL["purple"], PAL["green"], PAL["blue"], PAL["orange"]
RED = "#ff5a5a"


def R(n=1): return random.Random(n)


def box(pts, fill, n=1, w=2.2): return shape(wob(pts, R(n), 1.0), fill, w)


def rect(x, y, w, h, fill, n=1): return box([(x, y), (x + w / 2, y - .5), (x + w, y), (x + w + .5, y + h / 2), (x + w, y + h), (x + w / 2, y + h + .5), (x, y + h), (x - .5, y + h / 2)], fill, n)


def circ(cx, cy, r, fill, n=1): return shape(circle(cx, cy, r, R(n), 16, .8), fill)


def ln(pts, n=1, w=2.2, col=INK): return line(pts, R(n), w, col, .5)


def txt(x, y, t, size=22, col=INK): return f'<text x="{x}" y="{y}" {F} font-size="{size}" font-weight="800" fill="{col}" text-anchor="middle">{t}</text>'


def apple(x, y, s=1):
    return (f'<g transform="translate({x} {y}) scale({s})">' + circ(0, 0, 13, RED, 3) + ln([(0, -12), (2, -20)], 4) +
            box([(2, -16), (10, -22), (12, -16), (4, -13)], G, 5, 1.8) + '<circle cx="-5" cy="-4" r="2.5" fill="#fff"/></g>')


def clock(h, m=0, fill="#ffffff"):
    a = ((h % 12) + m / 60) * 30 * math.pi / 180; b = m * 6 * math.pi / 180
    s = circ(40, 42, 28, fill, 7)
    for i in range(12):
        t = i * math.pi / 6; s += ln([(40 + 23 * math.sin(t), 42 - 23 * math.cos(t)), (40 + 26 * math.sin(t), 42 - 26 * math.cos(t))], i, 1.8)
    s += ln([(40, 42), (40 + 13 * math.sin(a), 42 - 13 * math.cos(a))], 2, 3.2) + ln([(40, 42), (40 + 20 * math.sin(b), 42 - 20 * math.cos(b))], 3, 2.2, "#e0405e")
    return s + '<circle cx="40" cy="42" r="2.6" fill="#2a2a2a"/>'


def person(pose="wave", cloth="pink", hair=0, style="bob", seed=1, extra="", grey=False):
    k = kid(40, 78, .52, pose, cloth, hair, style, seed, extra)
    if grey:
        k = k.replace(f'fill="#3a2a20"', 'fill="#d8d8d8"').replace('fill="#5a3a22"', 'fill="#d8d8d8"').replace('fill="#2a2a2a" stroke', 'fill="#d8d8d8" stroke')
    return k


I = {}
# people
I["woman"] = person("wave", "pink", 1, "bob", 11)
I["grandma"] = person("hold", "purple", 0, "bob", 12, grey=True)
I["man"] = person("wave", "blue", 0, "short", 13)
I["grandpa"] = person("hold", "green", 0, "short", 14, grey=True)
I["teacher"] = person("point", "orange", 0, "bob", 15)
I["student"] = person("cheer", "yellow", 2, "short", 16)
I["husband"] = person("hold", "#555b6e", 1, "short", 17)
I["ok"] = person("cheer", "green", 1, "pigtails", 18)
I["no"] = person("hold", "pink", 0, "bob", 19) + ln([(26, 34), (54, 62)], 1, 4, "#e0405e") + ln([(54, 34), (26, 62)], 2, 4, "#e0405e")
I["wave"] = person("wave", "yellow", 3, "short", 20)
I["strong"] = person("cheer", "orange", 0, "short", 21) + star(66, 16, .7)
I["walk"] = person("run", "blue", 2, "pigtails", 22)
I["haircut"] = person("hold", "pink", 1, "bob", 23) + ln([(58, 18), (68, 30)], 1) + ln([(68, 18), (58, 30)], 2) + circ(56, 16, 3, "#fff") + circ(70, 16, 3, "#fff")
I["eyes"] = circ(26, 40, 14, "#fff", 1) + circ(54, 40, 14, "#fff", 2) + circ(28, 42, 6, INK, 3) + circ(56, 42, 6, INK, 4)
# things
I["coffee"] = box([(18, 30), (58, 30), (54, 68), (22, 68)], "#fff", 1) + box([(58, 38), (70, 40), (68, 54), (56, 56)], "#fff", 2) + rect(20, 32, 36, 6, "#8a5a2e", 3) + ln([(32, 24), (30, 14)], 4, 2, "#e0405e") + ln([(42, 24), (44, 12)], 5, 2, "#e0405e")
I["tv"] = rect(12, 22, 56, 40, B, 1) + rect(18, 28, 44, 28, "#e9f7ff", 2) + ln([(30, 22), (22, 10)], 3) + ln([(50, 22), (58, 10)], 4) + ln([(28, 62), (24, 70)], 5) + ln([(52, 62), (56, 70)], 6)
I["bread"] = box([(14, 50), (16, 26), (40, 16), (64, 26), (66, 50), (40, 58)], "#f2b65a", 1) + ln([(28, 30), (34, 44)], 2) + ln([(42, 28), (48, 42)], 3)
I["hotel"] = rect(18, 14, 44, 56, P, 1) + txt(40, 40, "H", 20) + rect(34, 52, 12, 18, "#fff", 2) + ''.join(rect(22 + i * 26, 18, 10, 10, "#fff", 4 + i) for i in range(2))
I["camera"] = rect(12, 26, 56, 36, PU, 1) + rect(22, 18, 16, 10, PU, 2) + circ(40, 44, 12, "#fff", 3) + circ(40, 44, 6, B, 4)
I["icecream"] = box([(28, 40), (52, 40), (40, 72)], "#f2b65a", 1) + circ(40, 32, 14, P, 2) + circ(40, 18, 9, "#fff", 3)
I["snow"] = "".join(ln([(40 - 24 * math.cos(t), 40 - 24 * math.sin(t)), (40 + 24 * math.cos(t), 40 + 24 * math.sin(t))], i, 3, "#5aa8e6") for i, t in enumerate([0, math.pi / 3, 2 * math.pi / 3])) + circ(40, 40, 5, "#fff", 9)
I["postbox"] = rect(24, 18, 32, 52, RED, 1) + rect(30, 28, 20, 5, "#fff", 2) + txt(40, 54, "〒", 18, "#fff")
I["bell"] = box([(24, 56), (26, 30), (40, 18), (54, 30), (56, 56)], Y, 1) + ln([(20, 58), (60, 58)], 2, 3) + circ(40, 64, 5, Y, 3)
I["hospital"] = rect(16, 20, 48, 50, "#fff", 1) + rect(34, 28, 12, 26, RED, 2) + rect(27, 35, 26, 12, RED, 3)
I["shopbag"] = rect(18, 30, 44, 40, P, 1) + ln([(30, 30), (30, 20), (50, 20), (50, 30)], 2) + heart(40, 50, 1.1, "#fff")
I["book"] = rect(18, 16, 44, 54, RED, 1) + rect(24, 22, 32, 12, "#fff", 2)
I["openbook"] = box([(10, 24), (40, 30), (70, 24), (70, 62), (40, 68), (10, 62)], "#fff", 1) + ln([(40, 30), (40, 68)], 2) + ln([(18, 38), (32, 40)], 3, 1.6) + ln([(48, 40), (62, 38)], 4, 1.6)
I["japan"] = box([(54, 12), (62, 18), (56, 30), (48, 42), (40, 52), (28, 60), (18, 64), (14, 58), (26, 50), (38, 40), (46, 28)], G, 1) + circ(62, 10, 5, G, 2) + circ(18, 70, 5, G, 3)
I["question"] = circ(40, 40, 28, Y, 1) + txt(40, 52, "?", 34)
I["bag"] = rect(16, 30, 48, 36, O, 1) + ln([(28, 30), (30, 18), (50, 18), (52, 30)], 2, 3)
I["car"] = box([(10, 50), (14, 36), (26, 34), (34, 22), (54, 22), (62, 34), (70, 38), (70, 50)], RED, 1) + circ(24, 54, 8, "#fff", 2) + circ(56, 54, 8, "#fff", 3) + rect(38, 26, 12, 8, "#e9f7ff", 4)
I["car2"] = I["car"].replace(RED, B)
I["school"] = box([(10, 40), (40, 18), (70, 40)], RED, 1) + rect(16, 40, 48, 30, "#fff", 2) + rect(34, 52, 12, 18, Y, 3) + circ(40, 32, 5, "#fff", 4)
for n in range(1, 5):
    I[f"apple{n}"] = "".join(apple(18 + 15 * i if n > 2 else 28 + 24 * i, 44 if n < 4 else 44, .8 if n > 2 else 1) for i in range(n))
I["apples3"] = apple(24, 44, .9) + apple(40, 34, .9) + apple(56, 44, .9)
I["apple"] = apple(40, 44, 1.6)


def dots(n):
    s = ""
    for i in range(n):
        r, c = divmod(i, 5)
        s += f'<circle cx="{12 + c * 14}" cy="{30 + r * 22}" r="5.8" fill="{RED}" stroke="{INK}" stroke-width="1.8"/>'
    return s


for n in range(5, 11):
    I[f"n{n}"] = dots(n)
I["n100"] = circ(40, 40, 28, Y, 1) + txt(40, 48, "100", 20)
I["yen"] = rect(10, 24, 60, 32, G, 1) + txt(40, 48, "¥", 22)
I["yen2"] = rect(6, 18, 54, 30, G, 1) + rect(20, 32, 54, 30, G, 2) + txt(47, 55, "¥", 22)
I["moon"] = shape(wob([(50, 14), (36, 20), (30, 40), (36, 60), (50, 66), (34, 66), (20, 54), (16, 40), (20, 24), (34, 14)], R(1), .8), Y)
I["fire"] = box([(40, 12), (54, 30), (58, 50), (48, 66), (32, 66), (22, 50), (28, 34), (34, 40)], O, 1) + box([(40, 38), (48, 52), (44, 62), (36, 62), (32, 52)], Y, 2)
I["drop"] = box([(40, 12), (54, 40), (52, 58), (40, 66), (28, 58), (26, 40)], B, 1) + circ(34, 46, 3, "#fff", 2)
I["tree"] = circ(40, 32, 22, G, 1) + rect(34, 50, 12, 20, "#b07a46", 2)
I["coin"] = circ(40, 40, 26, Y, 1) + circ(40, 40, 18, Y, 2) + txt(40, 48, "金", 18)
I["earth"] = box([(10, 60), (20, 40), (36, 32), (52, 36), (66, 46), (70, 60)], "#c8955a", 1) + "".join(circ(22 + i * 14, 52, 2.5, "#8a5a2e", i + 3) for i in range(4))
I["sun"] = circ(40, 40, 16, Y, 1) + "".join(ln([(40 + 22 * math.cos(i * math.pi / 4), 40 + 22 * math.sin(i * math.pi / 4)), (40 + 30 * math.cos(i * math.pi / 4), 40 + 30 * math.sin(i * math.pi / 4))], i, 2.4, O) for i in range(8))
I["newyear"] = rect(22, 50, 36, 20, "#b07a46", 1) + "".join(box([(28 + i * 10, 50), (32 + i * 10, 14 + i * 6), (36 + i * 10, 50)], G, i + 2) for i in range(3))
I["sakura"] = "".join(circ(40 + 13 * math.cos(i * 2 * math.pi / 5 - math.pi / 2), 40 + 13 * math.sin(i * 2 * math.pi / 5 - math.pi / 2), 11, P, i + 1) for i in range(5)) + circ(40, 40, 6, Y, 9)
I["tanabata"] = ln([(30, 70), (34, 10)], 1, 3, G) + box([(34, 24), (56, 18), (50, 28)], G, 2) + rect(44, 32, 10, 18, P, 3) + rect(20, 38, 10, 18, Y, 4) + star(58, 14, .7)
I["fullmoon"] = circ(40, 40, 26, Y, 1) + circ(32, 34, 4, "#f2c200", 2) + circ(48, 48, 3, "#f2c200", 3)
I["xmas"] = box([(40, 10), (64, 60), (16, 60)], G, 1) + rect(34, 60, 12, 12, "#b07a46", 2) + star(40, 10, .8) + circ(32, 46, 3, RED, 3) + circ(48, 40, 3, Y, 4)
I["koinobori"] = ln([(14, 74), (14, 8)], 1, 3) + box([(14, 16), (60, 14), (70, 22), (60, 30), (14, 28)], B, 2) + box([(14, 34), (56, 32), (66, 40), (56, 48), (14, 46)], RED, 3) + circ(24, 22, 2.5, "#fff", 4)
for k, c in {"red": "#ff5a5a", "blue": "#5aa8e6", "white": "#ffffff", "black": "#2a2a2a", "yellow": "#ffd84a", "green": "#6cc04a", "pink": "#ff8fc0", "purple": "#a07ae0"}.items():
    I["c_" + k] = shape(wob([(40, 12), (62, 20), (68, 42), (58, 64), (36, 68), (16, 56), (12, 34), (22, 18)], R(len(k)), 2.0), c)
I["cat"] = box([(16, 66), (18, 44), (30, 36), (50, 36), (62, 44), (64, 66)], "#fff", 1) + circ(40, 30, 16, "#fff", 2) + box([(26, 20), (28, 6), (36, 16)], "#fff", 3) + box([(44, 16), (52, 6), (54, 20)], "#fff", 4) + ln([(33, 29), (36, 27), (39, 29)], 5, 1.8) + ln([(41, 29), (44, 27), (47, 29)], 6, 1.8) + circ(40, 36, 2, "#ff8fc0", 7)
I["shirt"] = box([(26, 14), (40, 20), (54, 14), (70, 26), (62, 36), (56, 32), (56, 68), (24, 68), (24, 32), (18, 36), (10, 26)], "#6cc04a", 1)


def arrow(deg, col=RED):
    return f'<g transform="rotate({deg} 40 40)">' + box([(40, 10), (62, 34), (48, 34), (48, 68), (32, 68), (32, 34), (18, 34)], col, deg + 1) + "</g>"


I["up"] = arrow(0); I["down"] = arrow(180); I["right"] = arrow(90); I["left"] = arrow(270)
I["both"] = box([(8, 40), (24, 26), (24, 34), (56, 34), (56, 26), (72, 40), (56, 54), (56, 46), (24, 46), (24, 54)], RED, 1)
I["front"] = arrow(90, O); I["back"] = arrow(270, PU)
I["box"] = rect(16, 30, 44, 36, "#e8c08a", 1) + box([(16, 30), (28, 18), (72, 18), (60, 30)], "#f2d3a2", 2) + star(38, 48, .8)
I["door"] = rect(22, 10, 36, 60, "#c8955a", 1) + circ(50, 42, 3, Y, 2)
I["station"] = rect(10, 24, 60, 36, G, 1) + "".join(rect(16 + i * 18, 30, 12, 12, "#e9f7ff", i + 2) for i in range(3)) + circ(22, 62, 6, "#fff", 6) + circ(58, 62, 6, "#fff", 7)
for h in (1, 4, 7, 9, 10):
    I[f"clock{h}"] = clock(h)
I["clock330"] = clock(3, 30)
I["timer"] = clock(0, 15, "#fff7d6") + rect(34, 6, 12, 8, RED, 9)
I["morning"] = box([(6, 60), (74, 60), (74, 70), (6, 70)], G, 1) + circ(40, 60, 18, Y, 2) + rect(4, 60, 72, 12, G, 3)
I["evening"] = rect(4, 60, 72, 12, "#5aa8e6", 1) + circ(40, 60, 18, O, 2) + rect(4, 60, 72, 12, "#5aa8e6", 3)
I["drink"] = box([(24, 22), (56, 22), (52, 70), (28, 70)], P, 1) + ln([(44, 22), (52, 6)], 2, 3) + rect(26, 30, 28, 6, "#fff", 3)
I["meal"] = circ(40, 46, 24, "#fff", 1) + circ(40, 46, 14, Y, 2) + ln([(10, 20), (12, 70)], 3) + ln([(70, 20), (68, 70)], 4)
I["alarm"] = clock(7) + circ(16, 18, 8, RED, 8) + circ(64, 18, 8, RED, 9)
I["film"] = rect(10, 30, 60, 36, "#2a2a2a", 1) + box([(10, 30), (14, 16), (70, 16), (70, 30)], "#fff", 2) + "".join(ln([(22 + i * 14, 17), (16 + i * 14, 29)], i, 3) for i in range(4))
I["heart"] = heart(40, 42, 2.6, "#ff6fa3")

EMOJI = {"☕": "coffee", "📺": "tv", "🍞": "bread", "🏨": "hotel", "📷": "camera", "🍨": "icecream", "👩": "woman", "👵": "grandma", "❄️": "snow", "💪": "strong",
         "👋": "wave", "📮": "postbox", "🔔": "bell", "🤵": "husband", "🏥": "hospital", "💇": "haircut", "👨": "man", "👴": "grandpa", "🙆": "ok", "🛍": "shopbag",
         "📕": "book", "🗾": "japan", "🧑‍🏫": "teacher", "🧑‍🎓": "student", "📖": "openbook", "🙅": "no", "❓": "question", "👜": "bag", "🚗": "car", "🏫": "school",
         "🍎": "apple", "🍎🍎": "apple2", "🍎🍎🍎": "apple3", "🍎🍎🍎🍎": "apple4", "✋": "n5", "✋☝️": "n6", "✋✌️": "n7", "✋🤟": "n8", "✋🖖": "n9", "🙌": "n10",
         "💯": "n100", "💴": "yen", "💴💴": "yen2", "🌙": "moon", "🔥": "fire", "💧": "drop", "🌳": "tree", "💰": "coin", "🌏": "earth", "☀️": "sun", "🎍": "newyear",
         "🌸": "sakura", "🎋": "tanabata", "🌕": "fullmoon", "🎄": "xmas", "🎏": "koinobori", "🔴": "c_red", "🔵": "c_blue", "⚪": "c_white", "⚫": "c_black",
         "🟡": "c_yellow", "🟢": "c_green", "🩷": "c_pink", "🟣": "c_purple", "🐈": "cat", "🚙": "car2", "👕": "shirt", "⬆️": "up", "⬇️": "down", "📦": "box",
         "🚪": "door", "👉": "front", "🔙": "back", "➡️": "right", "⬅️": "left", "↔️": "both", "🚉": "station", "🕐": "clock1", "🕓": "clock4", "🕖": "clock7",
         "🕘": "clock9", "⏱": "timer", "🕞": "clock330", "🌅": "morning", "🌇": "evening", "🕙": "clock10", "🥤": "drink", "🚶": "walk", "🍽": "meal", "👀": "eyes",
         "⏰": "alarm", "🎬": "film"}


def write(outdir):
    os.makedirs(outdir, exist_ok=True)
    for k, body in I.items():
        with open(os.path.join(outdir, k + ".svg"), "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80" width="80" height="80">{body}</svg>')
    return len(I)


if __name__ == "__main__":
    print(write(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "kids", "i")))
