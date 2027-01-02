"""Original background music for the Instagram video: 120 BPM, 12 bars (24 s), made from scratch
(no samples, no one else's music): taiko-style drums, claps, a shaker, a plucked koto-like melody
on a Japanese pentatonic scale, and a bass. The cuts in make_insta_video.py fall on its beats.
Writes tmp/insta/beat.wav. Needs numpy. Own code."""
import os, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, BPM, BARS = 44100, 120, 12
BEAT = 60 / BPM
N = int(SR * BEAT * 4 * BARS) + SR * 2
rng = np.random.default_rng(7)


def env(n, decay):
    return np.exp(-np.arange(n) / (SR * decay))


def taiko(f0=110, f1=48, decay=0.32, n=0.7):
    k = int(SR * n); t = np.arange(k) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 28)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(k, decay)
    skin = rng.standard_normal(k) * env(k, 0.012) * 0.35
    return np.tanh(1.6 * (body + skin))


def rim():
    k = int(SR * 0.08)
    x = rng.standard_normal(k) * env(k, 0.01)
    return np.diff(np.concatenate([[0], x])) * 0.9 + np.sin(2 * np.pi * 1800 * np.arange(k) / SR) * env(k, 0.008) * 0.4


def clap():
    k = int(SR * 0.25); x = np.zeros(k)
    for d in (0, 0.011, 0.022):
        s = int(SR * d); m = k - s
        x[s:] += rng.standard_normal(m) * env(m, 0.03 if d == 0.022 else 0.006)
    return np.diff(np.concatenate([[0], x])) * 0.6


def shaker():
    k = int(SR * 0.06)
    x = rng.standard_normal(k) * np.sin(np.linspace(0, np.pi, k)) ** 2
    return np.diff(np.concatenate([[0], x])) * 0.25


def pluck(freq, n=1.2, bright=0.5):
    """Karplus-Strong plucked string: sounds like a koto or shamisen."""
    k = int(SR * n); p = int(SR / freq)
    buf = rng.uniform(-1, 1, p)
    out = np.empty(k)
    for i in range(k):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * (0.992 + 0.006 * bright)
    return out * env(k, 0.6)


def bass(freq, n):
    k = int(SR * n); t = np.arange(k) / SR
    x = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t)
    a = np.minimum(1, t / 0.01) * env(k, 0.35)
    return np.tanh(1.2 * x) * a


def gong(n=3.0):
    k = int(SR * n); t = np.arange(k) / SR
    x = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f, a in
            ((110, 1), (167, .6), (231, .5), (298, .35), (419, .25), (553, .15)))
    return x * env(k, 1.1) * np.minimum(1, t / 0.005) * 0.35


def add(track, x, at, gain=1.0):
    s = int(at * SR)
    e = min(len(track), s + len(x))
    track[s:e] += x[:e - s] * gain


# D minor pentatonic with a Japanese colour (miyako-bushi: D Eb G A Bb)
NOTE = {"D3": 146.83, "Eb3": 155.56, "G3": 196.0, "A3": 220.0, "Bb3": 233.08,
        "D4": 293.66, "Eb4": 311.13, "G4": 392.0, "A4": 440.0, "Bb4": 466.16, "D5": 587.33}
RIFF = [("D4", 0), ("A4", 1), ("G4", 1.5), ("A4", 2), ("Bb4", 2.5), ("A4", 3), ("G4", 3.5),
        ("D4", 4), ("Eb4", 5), ("D4", 5.5), ("A3", 6), ("D4", 7)]            # 2 bars, in beats
RIFF2 = [("D5", 0), ("Bb4", 1), ("A4", 1.5), ("G4", 2), ("A4", 3), ("D4", 3.5),
         ("Eb4", 4), ("G4", 5), ("A4", 5.5), ("D5", 6), ("A4", 7)]
BASS = [("D3", 0), ("D3", 1.5), ("Bb3", 2), ("A3", 3)]

drums, mel, low = np.zeros(N), np.zeros(N), np.zeros(N)
for bar in range(BARS):
    b0 = bar * 4 * BEAT
    if bar == 0:
        # intro: four big taiko hits, one per word of the title
        for i in range(4):
            add(drums, taiko(decay=0.45), b0 + i * BEAT, 1.0)
        add(drums, rim(), b0 + 3.5 * BEAT, 0.6)
        continue
    if bar == BARS - 1:
        add(drums, taiko(f0=90, f1=40, decay=0.9, n=2.0), b0, 1.1)
        add(drums, gong(), b0, 0.9)
        continue
    for i in range(4):
        add(drums, taiko(), b0 + i * BEAT, 0.95 if i in (0, 2) else 0.7)
        add(drums, taiko(f0=80, f1=40), b0 + (i + 0.75) * BEAT, 0.35 if i == 3 else 0)
    for i in (1, 3):
        add(drums, clap(), b0 + i * BEAT, 0.8)
    for i in range(8):
        add(drums, shaker(), b0 + i * BEAT / 2, 0.9 if i % 2 else 0.5)
    if bar in (6, 8):                        # fills before the site screens and the end card
        for j in range(4):
            add(drums, rim(), b0 + (3 + j / 4) * BEAT, 0.7)
    if bar % 2 == 1:
        riff = RIFF if bar < 8 else RIFF2
        for n, at in riff:
            add(mel, pluck(NOTE[n]), b0 + at * BEAT, 0.55)
    for n, at in BASS:
        add(low, bass(NOTE[n] / 2, BEAT * 1.4), b0 + at * BEAT, 0.5)
# the end card: the melody once more over the last held bars, softer
for n, at in RIFF2:
    add(mel, pluck(NOTE[n]), 10 * 4 * BEAT + at * BEAT, 0.4)


def verb(x, mix=0.18):
    """A small room: a few echoes that fade."""
    out = x.copy()
    for d, g in ((0.031, .5), (0.047, .4), (0.071, .32), (0.113, .25), (0.173, .18), (0.251, .12)):
        s = int(SR * d)
        out[s:] += x[:-s] * g * mix * 2
    return out


mix_l = drums + verb(mel) * 1.0 + low
mix_r = drums + verb(np.roll(mel, int(SR * 0.012))) * 1.0 + low
st = np.stack([mix_l, mix_r], 1)
st = st[: int(SR * BEAT * 4 * BARS)]
fade = int(SR * 0.4)
st[-fade:] *= np.linspace(1, 0, fade)[:, None]
st = np.tanh(st / (np.abs(st).max() + 1e-9) * 1.4) * 0.89
out = os.path.join(ROOT, "tmp", "insta", "beat.wav")
os.makedirs(os.path.dirname(out), exist_ok=True)
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes())
print("beat ready", round(len(st) / SR, 1), "s")
