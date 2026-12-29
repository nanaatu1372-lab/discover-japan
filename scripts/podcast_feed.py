"""The podcast RSS feed (podcast.xml) for Spotify, Apple Podcasts and other apps.
English titles and notes, so learners all over the world can find it; the audio is the lesson read in Japanese.
Every episode's notes open with a link to its lesson page (furigana, English, quiz), so listeners come to the site."""
import datetime, email.utils, html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://nanaatu1372-lab.github.io/discover-japan/"
esc = html.escape
SHOW = {
    "title": "Learn Japanese with Japanese Culture | Discover Nippon",
    "author": "Nihongo Michi",
    "email": "nihongomichi.support@gmail.com",
    "summary": ("Learn Japanese by listening to short stories about Japanese culture, read slowly in natural Japanese. "
                "Each episode is one lesson from Discover Nippon: tea ceremony, festivals, food, manners and everyday life in Japan, "
                "for JLPT N5 to N1 learners. At the end, the key sentences are read again slowly. "
                "Read along with furigana, English translations, a kanji dictionary and a quick quiz on the website. "
                "Japanese listening practice / Japanese podcast for beginners and intermediate learners. "
                "日本語 リスニング・日本文化・やさしい日本語。 Voice: VOICEVOX:冥鳴ひまり"),
}


def rfc(d):
    return email.utils.format_datetime(d)


def build():
    eps = json.load(open(os.path.join(ROOT, "data", "podcast.json"), encoding="utf-8"))["episodes"]
    st_path = os.path.join(ROOT, "data", "podcast-audio.json")
    state = json.load(open(st_path, encoding="utf-8")) if os.path.exists(st_path) else {}
    start = datetime.datetime(2026, 12, 29, 9, 0, tzinfo=datetime.timezone.utc)
    items = []
    for e in eps:
        a = state.get(e["slug"])
        if not a:
            continue
        lv = f" (JLPT {e['level']})" if e.get("level") else ""
        title = f"#{e['n']} {e['title']} | Learn Japanese through culture{lv}"
        page = e["page"]
        notes = (f"Read along with furigana, English translation and a quick quiz: {page}\n\n"
                 f"{e.get('summary', '')}\n\n"
                 f"In this episode: the lesson \"{e['title']}\" ({e['title_ja']}) read in natural Japanese, then the key sentences again, slowly.\n\n"
                 "Learn Japanese · Japanese listening practice · Japanese culture · JLPT"
                 + (f" {e['level']}" if e.get("level") else "") + "\n"
                 f"日本語リスニング・日本文化・{e['title_ja']}\n\n"
                 "Voice: VOICEVOX:冥鳴ひまり · Discover Nippon by Nihongo Michi")
        url = f"{SITE}assets/podcast/audio/{e['slug']}.mp3"
        img = f"{SITE}assets/podcast/ep-{e['slug']}.jpg"
        pub = start - datetime.timedelta(hours=len(eps) - e["n"])      # keeps episode order in apps
        items.append(f"""<item>
<title>{esc(title)}</title>
<link>{esc(page)}</link>
<guid isPermaLink="false">discover-nippon-{esc(e['slug'])}</guid>
<pubDate>{rfc(pub)}</pubDate>
<description><![CDATA[{notes.replace(']]>', '')}]]></description>
<enclosure url="{esc(url)}" length="{a['bytes']}" type="audio/mpeg"/>
<itunes:duration>{a['seconds']}</itunes:duration>
<itunes:episode>{e['n']}</itunes:episode>
<itunes:episodeType>full</itunes:episodeType>
<itunes:image href="{esc(img)}"/>
<itunes:explicit>false</itunes:explicit>
</item>""")
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
<title>{esc(SHOW['title'])}</title>
<link>{SITE}japanese-culture.html</link>
<atom:link href="{SITE}podcast.xml" rel="self" type="application/rss+xml"/>
<language>ja</language>
<description><![CDATA[{SHOW['summary']}]]></description>
<itunes:summary><![CDATA[{SHOW['summary']}]]></itunes:summary>
<itunes:author>{SHOW['author']}</itunes:author>
<itunes:owner><itunes:name>{SHOW['author']}</itunes:name><itunes:email>{SHOW['email']}</itunes:email></itunes:owner>
<itunes:image href="{SITE}assets/podcast/cover.jpg"/>
<itunes:category text="Education"><itunes:category text="Language Learning"/></itunes:category>
<itunes:explicit>false</itunes:explicit>
<itunes:type>episodic</itunes:type>
<copyright>© Nihongo Michi</copyright>
{chr(10).join(reversed(items))}
</channel>
</rss>
"""
    with open(os.path.join(ROOT, "podcast.xml"), "w", encoding="utf-8") as f:
        f.write(feed)
    return len(items)


if __name__ == "__main__":
    print("episodes in feed:", build())
