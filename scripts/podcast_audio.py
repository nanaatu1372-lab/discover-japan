"""Reads each culture lesson aloud with VOICEVOX (voice: 冥鳴ひまり) and saves an MP3 per episode.
Runs in GitHub Actions next to the VOICEVOX engine (docker). Credit needed: "VOICEVOX:冥鳴ひまり".
Readings come from the lesson's own furigana, so kanji are read the way the lesson teaches them.
Only episodes whose text changed are made again (data/podcast-audio.json keeps a hash per episode)."""
import hashlib, json, os, re, subprocess, sys, tempfile, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import culture  # noqa: E402

ENGINE = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
OUT = os.path.join(ROOT, "assets", "podcast", "audio")
STATE = os.path.join(ROOT, "data", "podcast-audio.json")
VOICE, STYLE = "冥鳴ひまり", "ノーマル"
RUBY = re.compile(r"⟦([^|⟧]+)\|([^⟧]+)⟧")
DROP = re.compile(r"[^\w\s\u3000-\u303f\u3040-\u30ff\u4e00-\u9fff\uff01-\uff5e、。！？「」『』（）・ー〜～,.!?%％]")


def speak_text(raw):
    """Furigana ⟦漢字|よみ⟧ becomes the reading; emoji, arrows and marks are dropped."""
    t = RUBY.sub(lambda m: m.group(2), raw or "")
    t = re.sub(r"[（(][ぁ-んァ-ンー\s]+[）)]", "", t)       # readings written after a word
    t = re.sub(r"＿+|_+", "、なになに、", t)                 # a blank in a practice question
    t = t.replace("❌", "まちがい。").replace("→", "、")
    t = DROP.sub("", t)
    return re.sub(r"\s+", " ", t).strip(" ・")


def script(p):
    parts = [("ディスカバー・ニッポン、日本の文化レッスン。", 0.5), (f"きょうのテーマは、「{speak_text(p['title_ja'])}」です。", 1.2)]
    for b in p["blocks"]:
        t = b["t"]
        if t in ("h2", "h3"):
            s = speak_text(b.get("text_r") or b.get("text"))
            if s:
                parts.append((s, 1.0))
        elif t == "line":
            s = speak_text(b.get("ja_r") or b.get("ja"))
            if s:
                parts.append((s, 0.9))
        elif t == "p":
            s = speak_text(b.get("text_r") or b.get("text"))
            if s and re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", s):
                parts.append((s, 0.7))
        elif t == "list":
            for it in (b.get("items_r") or b.get("items") or []):
                s = speak_text(it)
                if s and re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", s):
                    parts.append((s, 0.6))
        elif t == "qa":
            s = speak_text(b.get("a_r") or b.get("a"))
            if s:
                parts.append((s, 0.8))
    # Like the best-loved learner podcasts: hear the key sentences once more, slowly.
    keys = [speak_text(b.get("ja_r") or b.get("ja")) for b in p["blocks"] if b["t"] == "line" and (b.get("ja") or "").strip()][:3]
    if keys:
        parts.append(("もう一度、きょうの大事な文を、ゆっくり読みます。", 1.0))
        for k in keys:
            parts.append((k, 1.4, 0.8))
    parts.append(("きょうのレッスンは、ここまでです。本文とふりがな、英語の訳は、ディスカバー・ニッポンのサイトで読めます。またね。", 0.5))
    # split long paragraphs into sentences so the voice keeps a natural pace
    out = []
    for item in parts:
        s, pause, speed = (item + (0.95,))[:3] if len(item) == 2 else item
        sents = [x for x in re.split(r"(?<=[。！？!?])", s) if x.strip()]
        for i, x in enumerate(sents):
            out.append((x.strip(), pause if i == len(sents) - 1 else 0.35, speed))
    return out


def api(path, params=None, body=None):
    url = ENGINE + path + ("?" + urllib.parse.urlencode(params) if params else "")
    data = json.dumps(body).encode() if body is not None else (b"" if path != "/speakers" else None)
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="GET" if data is None else "POST")
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def speaker_id():
    for sp in json.loads(api("/speakers")):
        if sp["name"] == VOICE:
            for st in sp["styles"]:
                if st["name"] == STYLE:
                    return st["id"]
    raise SystemExit(f"{VOICE} not found in this VOICEVOX engine")


def wav(text, sid, path, speed=0.95):
    q = json.loads(api("/audio_query", {"text": text, "speaker": sid}))
    q.update({"speedScale": speed, "prePhonemeLength": 0.1, "postPhonemeLength": 0.1, "outputSamplingRate": 24000, "outputStereo": False})
    with open(path, "wb") as f:
        f.write(api("/synthesis", {"speaker": sid}, q))


def main():
    for _ in range(60):
        try:
            urllib.request.urlopen(ENGINE + "/version", timeout=5).read()
            break
        except Exception:
            time.sleep(5)
    sid = speaker_id()
    eps = json.load(open(os.path.join(ROOT, "data", "podcast.json"), encoding="utf-8"))["episodes"]
    pages = {p["slug"]: p for p in culture.pages()}
    state = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    os.makedirs(OUT, exist_ok=True)
    limit = int(os.environ.get("MAX_EPISODES", "999"))
    made = 0
    for e in eps:
        p = pages.get(e["slug"])
        if not p:
            continue
        lines = script(p)
        h = hashlib.sha1(json.dumps([lines, VOICE, STYLE]).encode()).hexdigest()[:12]
        mp3 = os.path.join(OUT, f"{e['slug']}.mp3")
        if state.get(e["slug"], {}).get("hash") == h and os.path.exists(mp3):
            continue
        if made >= limit:
            break
        with tempfile.TemporaryDirectory() as td:
            lst = []
            sil = {}
            for i, (text, pause, speed) in enumerate(lines):
                w = os.path.join(td, f"{i:04d}.wav")
                wav(text, sid, w, speed)
                lst.append(w)
                key = f"{pause:.2f}"
                if key not in sil:
                    sil[key] = os.path.join(td, f"sil{key}.wav")
                    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", f"anullsrc=r=24000:cl=mono", "-t", key, sil[key]], check=True)
                lst.append(sil[key])
            with open(os.path.join(td, "list.txt"), "w") as f:
                f.writelines(f"file '{x}'\n" for x in lst)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(td, "list.txt"),
                            "-ac", "1", "-ar", "24000", "-b:a", "64k", "-metadata", f"title={e['title']}",
                            "-metadata", "artist=Nihongo Michi", "-metadata", "album=Discover Nippon: Japanese Culture in Easy Japanese",
                            "-metadata", "comment=VOICEVOX:冥鳴ひまり", mp3], check=True)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3],
                                   capture_output=True, text=True, check=True).stdout.strip())
        state[e["slug"]] = {"hash": h, "bytes": os.path.getsize(mp3), "seconds": round(dur), "made": time.strftime("%Y-%m-%d")}
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=1)
        made += 1
        print("made", e["slug"], round(dur), "s")
    print("episodes made:", made)


if __name__ == "__main__":
    main()
