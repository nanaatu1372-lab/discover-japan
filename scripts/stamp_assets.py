"""Add a version to the CSS and JS links in every page, so browsers load
the newest design right after a change instead of an old saved copy."""
import glob, hashlib, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def stamp():
    fixed = ["assets/css/style.css", "assets/js/app.js", "assets/js/intro.js", "assets/js/learn.js", "assets/js/atlas.js", "assets/js/seasons.js", "assets/js/play.js", "assets/js/kana-play.js"]
    # every other script of ours too (brush.js, ride.js, intro-gate.js ...), so a phone never keeps an old one
    others = sorted("assets/js/" + os.path.basename(x) for x in glob.glob(os.path.join(ROOT, "assets", "js", "*.js")))
    for asset in fixed + [a for a in others if a not in fixed]:
        with open(os.path.join(ROOT, asset), "rb") as f:
            v = hashlib.sha1(f.read()).hexdigest()[:8]
        pat = re.compile(re.escape(asset) + r'(\?v=[0-9a-f]+)?"')
        for page in glob.glob(os.path.join(ROOT, "*.html")):
            with open(page, encoding="utf-8") as f:
                s = f.read()
            n = pat.sub(f'{asset}?v={v}"', s)
            if n != s:
                with open(page, "w", encoding="utf-8") as f:
                    f.write(n)


if __name__ == "__main__":
    stamp()
