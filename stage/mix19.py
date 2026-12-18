"""FINALE audio (Night 8 cage/cure story resolved): lab hum + cage lock + needle and vial + machine beeps + scanner whine + the doctor at the door + cage door + tension layer + ducked voice.
VOTE=1 -> YouTube version (vote line over the end card), otherwise plain (TikTok)."""
import numpy as np, wave, json, os
import ep19 as ep9
SR = 44100
T = ep9.TOTAL
n = int(SR * T)
t = np.arange(n) / SR
rng = np.random.default_rng(303)
S = ep9.START
LAST = ep9.LAST
SD = ep9.SD
END = S[LAST] + ep9.END_AT


def env_at(t0, dur, a=0.01, d=0.2):
    e = np.zeros(n)
    i0, i1 = max(0, int(t0 * SR)), min(n, int((t0 + dur) * SR))
    if i1 <= i0:
        return e
    x = np.arange(i1 - i0) / SR
    e[i0:i1] = np.minimum(1, x / a) * np.exp(-x / d)
    return e


def lowpass(x, k):
    c = np.cumsum(np.insert(x, 0, 0))
    y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(k - 1)])[: len(x)]


def highpass(x, k):
    return x - lowpass(x, k)


def win(a, b, fi=0.05, fo=0.05):
    return np.clip((t - a) / fi, 0, 1) * np.clip((b - t) / fo, 0, 1) * ((t >= a) & (t <= b))


NOISE = rng.standard_normal(n)
LP2, LP4, LP5, LP8, LP10 = (lowpass(NOISE, k) for k in (2, 4, 5, 8, 10))
HP3 = highpass(NOISE, 3)
HP6 = highpass(NOISE, 6)


def thump(t0, amp):
    e = env_at(t0, 0.4, 0.004, 0.09)
    return np.sin(2 * np.pi * (48 + 20 * np.exp(-(t - t0).clip(0) * 25)) * (t - t0).clip(0)) * e * amp


def click(t0, amp=1.0):
    e = env_at(t0, 0.12, 0.001, 0.02)
    return (HP6 * 0.8 + np.sin(2 * np.pi * 2300 * (t - t0).clip(0)) * 0.5) * e * amp \
        + np.sin(2 * np.pi * 90 * (t - t0).clip(0)) * env_at(t0, 0.2, 0.002, 0.05) * 0.6 * amp


def tick(t0, amp=0.12, f=1800):
    return np.sin(2 * np.pi * f * (t - t0).clip(0)) * env_at(t0, 0.05, 0.001, 0.012) * amp


def creak(a, b, f0=150, f1=210, level=0.07):
    m = ((t >= a) & (t <= b)).astype(float)
    u = np.clip((t - a) / max(0.01, b - a), 0, 1)
    fr = f0 + (f1 - f0) * u + 6 * np.sin(2 * np.pi * 7 * t)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    return (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sign(np.sin(3 * ph))) * m * level * np.sin(np.pi * u)


def beep(t0, f=1000, dur=0.14, amp=0.16):
    m = ((t >= t0) & (t <= t0 + dur)).astype(float)
    return np.sin(2 * np.pi * f * t) * m * amp


def step(t0, amp=0.22):
    e = env_at(t0, 0.12, 0.002, 0.03)
    return (np.sin(2 * np.pi * 70 * (t - t0).clip(0)) * 0.9 + LP10 * 0.9) * e * amp


def steps(a, b, per=0.23, amp=0.22):
    out = np.zeros(n)
    x = a
    while x < b:
        out += step(x, amp)
        x += per
    return out


def scratch(a, b, level=0.10, rate=38):
    return LP2 * win(a, b) * (0.5 + 0.5 * np.sin(t * rate)) * level


def whoosh(a, b, level=0.10):
    u = np.clip((t - a) / max(0.01, b - a), 0, 1)
    return highpass(NOISE, 4) * win(a, b, (b - a) * 0.4, (b - a) * 0.5) * level * np.sin(np.pi * u)


def breath(a, b, period=2.0, level=0.05, k=10):
    m = win(a, b, 0.3, 0.3)
    ph = (t - a) / period
    inh = np.clip(np.sin(2 * np.pi * ph), 0, 1) ** 1.4
    exh = np.clip(-np.sin(2 * np.pi * ph), 0, 1) ** 1.4
    return lowpass(NOISE, k) * (inh * 0.9 + exh * 0.55) * m * level


def buzz(a, b, level=0.06):
    g = np.where(np.sin(t * 41) + np.sin(t * 23.7 + 1) > -0.1, 1.0, 0.15)
    return (np.sin(2 * np.pi * 120 * t) * 0.6 + HP3 * 0.3) * g * win(a, b, 0.05, 0.05) * level


def chime(t0, f=523.0, amp=0.07, d=0.9):
    e = env_at(t0, d * 3, 0.005, d)
    return (np.sin(2 * np.pi * f * (t - t0).clip(0)) + 0.5 * np.sin(2 * np.pi * f * 1.5 * (t - t0).clip(0))) * e * amp


def crackle(a, b, level=0.2):
    g = (rng.random(n) > 0.985).astype(float)
    return HP3 * g * win(a, b, 0.005, 0.005) * level * 4


def wind(a, b, level=0.07):
    m = win(a, b, 0.4, 0.4)
    return LP8 * m * level * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t + 1))


def powerdown(t0, dur=0.5, amp=0.25):
    fr = 420 * np.exp(-(t - t0).clip(0) * 6)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env_at(t0, dur, 0.003, 0.18) * amp


def powerup(t0, dur=0.4, amp=0.22):
    u = np.clip((t - t0) / dur, 0, 1)
    fr = 90 + 600 * u ** 2
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * win(t0, t0 + dur, 0.01, 0.05) * amp * u


def L(k, i):
    """absolute start of the i-th spoken line of scene k"""
    return S[k] + SD[k]["lines"][i][0]


def D_(k):
    return SD[k]["dur"]



def knock(t0, amp=1.0):
    """a fist on a wooden door: low thud + a dry wood 'tok'"""
    x = (t - t0).clip(0)
    low = np.sin(2 * np.pi * (95 + 40 * np.exp(-x * 30)) * x) * env_at(t0, 0.3, 0.002, 0.07)
    tok = (LP2 * 0.9 + np.sin(2 * np.pi * 420 * x) * 0.5) * env_at(t0, 0.15, 0.001, 0.02)
    return (low * 0.9 + tok * 0.55) * amp


def vib(t0, dur=0.35, amp=0.16):
    """phone vibration buzz"""
    m = win(t0, t0 + dur, 0.01, 0.03)
    return (np.sin(2 * np.pi * 175 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 26 * t)) + HP3 * 0.25) * m * amp


def typing(a, b, cps=14.0, amp=0.07):
    out = np.zeros(n)
    x = a
    while x < b:
        out += tick(x, amp, 2000 + 300 * ((int(x * 97) % 5) / 5.0))
        x += 1.0 / cps
    return out


def siren(a, b, level=0.025):
    m = win(a, b, 0.8, 0.8)
    fr = 640 + 160 * np.sin(2 * np.pi * 0.22 * t)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    return (np.sin(ph) + 0.3 * np.sin(2 * ph)) * lowpass(np.abs(NOISE) * 0 + 1, 2) * m * level * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t + 2))


def deadbolt(t0, amp=0.9):
    return click(t0, amp) + thump(t0 + 0.05, amp * 0.5) + tick(t0 + 0.12, 0.25, 900)


def moan(a, b, level=0.05):
    """distant, low, wavering voice-like groan"""
    m = win(a, b, 0.5, 0.5)
    fr = 110 + 25 * np.sin(2 * np.pi * 0.7 * t) + 8 * np.sin(2 * np.pi * 5.3 * t)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    return (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * m * level * (0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * t))




# ---------------- ambience: a deep drone that swells, the room hum, a far siren early on ----------------
lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.09 * t)
drone = (np.sin(2 * np.pi * 55 * t) * 0.18 + np.sin(2 * np.pi * 82.4 * t + 1) * 0.09
         + np.sin(2 * np.pi * 110.0 * t + 2) * 0.05) * lfo
drone *= 1 + 0.9 * np.clip((t - 30) / 45, 0, 1)
mix = drone + LP4 * 0.035
mix += np.sin(2 * np.pi * 60 * t) * 0.012 + LP8 * 0.02

# ---------------- sound design, scene by scene ----------------
QUIET = []            # (a, b, depth): stretches where everything but the voice drops away


def rotor(a, b, level=0.05):
    """the helicopter: chopped low noise"""
    m = win(a, b, 0.5, 0.4)
    chop = 0.5 + 0.5 * np.sin(2 * np.pi * 11.5 * t)
    return (LP10 * 1.0 + np.sin(2 * np.pi * 62 * t) * 0.25) * chop ** 2 * m * level


def clang(t0, amp=0.5):
    """a shoe or a hand on an iron ladder"""
    x = (t - t0).clip(0)
    ring = (np.sin(2 * np.pi * 523 * x) + 0.6 * np.sin(2 * np.pi * 1318 * x) + 0.35 * np.sin(2 * np.pi * 2141 * x)) * env_at(t0, 0.5, 0.001, 0.09)
    return ring * 0.16 * amp + click(t0, 0.22 * amp) + thump(t0, 0.25 * amp)


def clangs(a, b, per=0.23, amp=0.5):
    out = np.zeros(n)
    x, i = a, 0
    while x < b:
        out += clang(x, amp * (0.85 + 0.15 * ((i * 37) % 5) / 4))
        x += per
        i += 1
    return out


def rattle_snd(t0, amp=0.5):
    return click(t0 + 0.05, 0.35 * amp) + click(t0 + 0.13, 0.25 * amp) + creak(t0 + 0.03, t0 + 0.3, 180, 240, 0.06 * amp)





import scenes19 as S16


def at(k, i, j):
    """absolute time of word j of the i-th voice line of scene k (the caption timing)"""
    return S[k] + S16.tm(k, i, j)


def laser(a, b, level=0.05):
    """a thin rising electronic whine for the rifle's laser sight"""
    u = np.clip((t - a) / max(0.01, b - a), 0, 1)
    fr = 1500 + 900 * u
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * win(a, b, 0.05, 0.05) * level * (0.4 + 0.6 * u)


def bubbles(a, b, level=0.06):
    out = np.zeros(n)
    x = a
    i = 0
    while x < b:
        out += tick(x, level, 900 + 140 * ((i * 7) % 5))
        x += 0.17 + 0.05 * ((i * 3) % 4)
        i += 1
    return out


def hum(a, b, level=0.05):
    """cold lab hum"""
    return (np.sin(2 * np.pi * 100 * t) * 0.7 + np.sin(2 * np.pi * 150 * t) * 0.3) * win(a, b, 0.4, 0.4) * level


rot = lambda a, b, lv=0.08: rotor(a, b, lv)

# ---------------- FINALE sound design ----------------
s1 = S["s1"]
mix += thump(0.04, 1.1) + HP3 * env_at(0.04, 0.25, 0.001, 0.07) * 0.3
mix += hum(0.0, S["s9"] + 0.3, 0.045)
for i_ in range(5):
    mix += tick(0.25 + i_ * 0.17, 0.10, 2600 + 220 * (i_ % 3))
tLk = at("s1", 0, 2)
mix += creak(tLk - 0.35, tLk, 120, 70, 0.09) + whoosh(tLk - 0.15, tLk + 0.05, 0.14)
mix += clang(tLk, 1.0) + deadbolt(tLk + 0.02, 1.0) + thump(tLk, 1.5) + crackle(tLk, tLk + 0.1, 0.25)
tNr, tCg = at("s1", 0, 3), at("s1", 0, 6)
mix += thump(tNr, 0.9) + thump(tCg, 1.3) + chime(tCg, 147.0, 0.09, 1.3)
s2 = S["s2"]
mix += whoosh(s2 + 0.03, s2 + 0.25, 0.12)
tHd, tDi = at("s2", 0, 2), at("s2", 0, 6)
mix += thump(tHd, 1.1) + chime(tHd, 330.0, 0.08, 1.0) + thump(tDi, 1.1) + chime(tDi, 262.0, 0.07, 0.9)
s3 = S["s3"]
tDr, tBl, tGl = at("s3", 0, 0), at("s3", 0, 4), at("s3", 0, 7)
mix += thump(tDr, 1.0) + click(tDr + 0.05, 0.5) + bubbles(tDr + 0.1, tGl - 0.05, 0.05)
mix += thump(tBl, 1.1) + powerup(tGl - 0.3, 0.35, 0.18) + thump(tGl, 1.2) + chime(tGl, 659.0, 0.09, 1.4)
s4 = S["s4"]
tMa, tOn, tHe = at("s4", 0, 1), at("s4", 0, 3), at("s4", 0, 7)
mix += thump(tMa, 1.0) + beep(tMa + 0.1, 700, 0.10, 0.10) + thump(tOn, 1.3) + crackle(tOn, tOn + 0.1, 0.2)
x_ = tOn + 0.2
while x_ < s4 + D_("s4") - 0.1:
    mix += beep(x_, 880, 0.12, 0.07)
    x_ += 0.5
mix += thump(tHe, 1.3) + chime(tHe, 196.0, 0.09, 1.3)
s5 = S["s5"]
tPt, tSn, tSw, tTn, tMt = at("s5", 0, 2), at("s5", 0, 4), at("s5", 0, 7), at("s5", 0, 9), at("s5", 0, 10)
mix += thump(tPt, 1.0) + typing(tPt, tSw, 12.0, 0.06) + laser(tPt, tSw + 0.1, 0.07) + thump(tSn, 1.1)
x_ = tSw
while x_ < tTn - 0.05:
    mix += beep(x_, 700, 0.07, 0.10)
    x_ += 0.17
QUIET.append((tTn - 0.4, tTn - 0.02, 0.5))
mix += powerup(tTn - 0.02, 0.3, 0.2) + thump(tTn, 1.4) + chime(tTn, 523.0, 0.11, 1.4) + chime(tTn, 784.0, 0.07, 1.2)
mix += thump(tMt, 1.6) + chime(tMt, 392.0, 0.12, 1.6) + chime(tMt + 0.02, 659.0, 0.08, 1.4) + crackle(tMt, tMt + 0.12, 0.25)
s6 = S["s6"]
tB6, tR6, tN6 = at("s6", 0, 3), at("s6", 0, 6), at("s6", 0, 9)
mix += thump(at("s6", 0, 1), 1.0) + click(at("s6", 0, 1) + 0.05, 0.5) + bubbles(at("s6", 0, 1) + 0.1, tB6, 0.06) + thump(tB6, 1.2)
mix += powerup(tR6 - 0.3, 0.3, 0.2) + thump(tR6, 1.5) + chime(tR6, 523.0, 0.12, 1.6) + chime(tR6, 659.0, 0.09, 1.6) + chime(tR6, 784.0, 0.07, 1.6)
mix += beep(tR6 + 0.3, 1200, 0.1, 0.08) + beep(tR6 + 0.5, 1200, 0.1, 0.08)
mix += thump(tN6, 1.0) + chime(tN6, 392.0, 0.09, 1.4)
s7 = S["s7"]
tK7 = at("s7", 0, 5)
mix += thump(at("s7", 0, 0), 0.7) + hum(s7, s7 + D_("s7"), 0.03)
mix += whoosh(tK7 - 0.1, tK7 + 0.3, 0.09) + click(tK7 + 0.05, 0.6) + thump(tK7, 1.1)
for i_ in range(6):
    mix += tick(tK7 + 0.12 + i_ * 0.06, 0.12, 2800 + 300 * (i_ % 3))
mix += chime(tK7 + 0.1, 1318.0, 0.06, 0.8)
s8 = S["s8"]
tF8, tW8, tL8 = at("s8", 0, 1), at("s8", 0, 3), at("s8", 0, 4)
mix += click(tF8 - 0.05, 0.8) + creak(tF8, tF8 + 0.5, 110, 230, 0.09) + thump(tF8, 1.0) + chime(tF8 + 0.2, 523.0, 0.09, 1.0)
mix += whoosh(tW8 - 0.1, tW8 + 0.2, 0.12) + thump(tW8, 0.9)
mix += clang(tL8 + 0.2, 1.0) + deadbolt(tL8 + 0.2, 1.0) + thump(tL8 + 0.2, 1.6) + crackle(tL8 + 0.2, tL8 + 0.3, 0.25)
s9 = S["s9"]
t9a, t9b, t9c = at("s9", 0, 3), at("s9", 0, 6), at("s9", 0, 9)
mix += thump(t9a, 1.0) + clang(t9a + 0.05, 0.4) + thump(t9b, 1.1) + chime(t9b, 330.0, 0.08, 1.2) + thump(t9c, 1.2) + chime(t9c, 220.0, 0.08, 1.3)
s10 = S["s10"]
tO10, tN10 = at("s10", 0, 1), at("s10", 0, 4)
for i_ in range(9):
    mix += click(tO10 + i_ * 0.11, 0.55) + clang(tO10 + i_ * 0.11 + 0.03, 0.2) + chime(tO10 + i_ * 0.11, 392.0 * (1.0 + 0.05 * i_), 0.04, 0.6)
mix += whoosh(tN10 - 0.1, tN10 + 0.6, 0.12) + thump(tN10, 1.2) + steps(tN10 + 0.1, s10 + D_("s10"), 0.17, 0.2)
s11 = S["s11"]
tC11, tF11, tO11 = at("s11", 0, 3), at("s11", 0, 5), at("s11", 0, 8)
mix += chime(tC11, 523.0, 0.12, 1.6) + chime(tC11, 659.0, 0.08, 1.6) + chime(tF11, 784.0, 0.10, 1.8) + chime(tO11, 1046.0, 0.09, 2.0)
# warm resolve pad from the nine walking out
P0 = S["s10"]
pad = np.zeros(n)
for f_ in (130.8, 196.0, 261.6, 329.6, 392.0):
    pad += np.sin(2 * np.pi * f_ * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.2 * t + f_))
mix += pad * win(P0, T, 1.5, 2.0) * 0.045
END_ = END
mix += chime(END_, 262.0, 0.12, 2.5) + chime(END_, 392.0, 0.10, 2.5) + chime(END_, 523.0, 0.08, 2.5)

# ---- GENERIC TENSION LAYER: heartbeat that speeds up, cut hits, riser into the end card ----
HB0 = min(12.0, T * 0.15)
tt = HB0
bpm0, bpm1 = 64, 128
while tt < S['s8']:
    frac = (tt - HB0) / (S['s8'] - HB0)
    amp = 0.18 + 0.62 * frac
    mix += thump(tt, amp) + thump(tt + 0.22, amp * 0.7)
    tt += 60 / (bpm0 + (bpm1 - bpm0) * frac)
for k in list(S)[1:9]:
    mix += thump(S[k], 0.40)
rise_len = 0.01
x = np.clip((t - (END - rise_len)) / rise_len, 0, 1)
phase = 2 * np.pi * np.cumsum(180 + 700 * x ** 2) / SR
mix += (np.sin(phase) * 0.09 + LP5 * 0.12) * x ** 2 * (t < END)
for a_, b_, depth in QUIET:
    mix *= 1 - depth * win(a_, b_, 0.25, 0.04)
mix *= np.clip(t / 0.3, 0, 1) * np.clip((T - t) / 0.6, 0, 1)
mix = mix / np.abs(mix).max() * 0.8

# ---- voice ----
voice = np.zeros(n)
for k, d, ls in ep9.EP:
    for off, lid, txt in ls:
        y = np.load(f"/home/claude/work/vo14/v{lid:02d}.npy")
        i0 = int((S[k] + off + (0.2 if lid == 12 else 0.0)) * SR)      # the vote line starts a beat after the end card lands (keeps the final silence under 1.4 s)
        voice[i0:i0 + len(y)] += y[: n - i0]
voice = voice / np.abs(voice).max() * 0.92
vl = lowpass(np.abs(voice), int(0.15 * SR))
duck = 1 - 0.55 * np.clip(vl / 0.12, 0, 1)
final = voice * 0.85 + mix * 0.55 * duck
final = np.tanh(final * 1.1) / np.tanh(1.1)
final = final / np.abs(final).max() * 0.9
pcm = (final * 32767).astype("<i2")
out = "/home/claude/work/zombie8f_audio_" + ("vote" if os.environ.get("VOTE") == "1" else "plain") + ".wav"
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", out, len(pcm) / SR)
