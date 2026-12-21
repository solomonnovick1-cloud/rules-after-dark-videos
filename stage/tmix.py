"""Trial audio: synthesized background music per mood + hit sounds timed to key words + ducked voice. TRIAL=n python3 tmix.py"""
import numpy as np, wave, os
import tep
N = tep.N; C_ = tep.C_; TS = tep.TS
SR = 44100
T = tep.TOTAL; n = int(SR * T); t = np.arange(n) / SR
S = tep.START; END = S[tep.LAST] + tep.END_AT
rng = np.random.default_rng(100 + N)
NOISE = rng.standard_normal(n)


def lowpass(x, k):
    c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(k - 1)])[: len(x)]


LP4, LP10, LP30 = lowpass(NOISE, 4), lowpass(NOISE, 10), lowpass(NOISE, 30)
HP4 = NOISE - lowpass(NOISE, 4)


def env(t0, dur, a=0.005, d=0.2):
    e = np.zeros(n); i0, i1 = max(0, int(t0 * SR)), min(n, int((t0 + dur) * SR))
    if i1 > i0:
        x = np.arange(i1 - i0) / SR; e[i0:i1] = np.minimum(1, x / a) * np.exp(-x / d)
    return e


def win(a, b, fi=0.05, fo=0.05):
    return np.clip((t - a) / fi, 0, 1) * np.clip((b - t) / fo, 0, 1) * ((t >= a) & (t <= b))


def sine(t0, f, dur, amp, d=0.15, a=0.003):
    x = (t - t0).clip(0); return np.sin(2 * np.pi * f * x) * env(t0, dur, a, d) * amp


def thump(t0, amp=1.0, f=52):
    x = (t - t0).clip(0)
    return np.sin(2 * np.pi * (f + 22 * np.exp(-x * 24)) * x) * env(t0, 0.5, 0.003, 0.11) * amp


def glide(a, b, f0, f1, amp, fade=0.04):
    u = np.clip((t - a) / max(0.01, b - a), 0, 1)
    return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * u) / SR) * win(a, b, fade, fade * 2) * amp


# ------------------------------------------------ hit sounds
def coin(t0, amp=1.0):
    return sine(t0, 1568, 0.5, 0.16 * amp, 0.12) + sine(t0 + 0.07, 2093, 0.6, 0.15 * amp, 0.2) + sine(t0 + 0.07, 4186, 0.3, 0.04 * amp, 0.08)


def boom(t0, amp=1.0):
    return thump(t0, 1.6 * amp, 44) + LP10 * env(t0, 0.7, 0.003, 0.2) * 0.5 * amp


def down(t0, amp=1.0):
    return glide(t0, t0 + 0.55, 420, 95, 0.22 * amp) + thump(t0 + 0.3, 0.8 * amp, 40)


def up(t0, amp=1.0):
    return glide(t0 - 0.35, t0, 300, 900, 0.14 * amp) + sine(t0, 784, 1.2, 0.12 * amp, 0.5) + sine(t0, 1046, 1.4, 0.09 * amp, 0.6) + sine(t0, 1318, 1.4, 0.06 * amp, 0.6)


def hammer(t0, amp=1.0):
    out = np.zeros(n)
    for i in range(3):
        a = t0 + i * 0.17
        out += (HP4 * 0.7 + np.sin(2 * np.pi * 1800 * (t - a).clip(0)) * 0.4) * env(a, 0.08, 0.001, 0.015) * 0.5 * amp + thump(a, 0.5 * amp, 90)
    return out


def crack(t0, amp=1.0):
    return HP4 * env(t0, 0.25, 0.001, 0.06) * 0.9 * amp + LP4 * env(t0 + 0.02, 0.4, 0.002, 0.12) * 0.8 * amp + thump(t0, 1.5 * amp, 60)


def growl(t0, amp=1.0):
    fr = 75 + 14 * np.sin(2 * np.pi * 7 * t)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    return (np.sign(np.sin(ph)) * 0.35 + np.sin(2 * ph) * 0.3 + LP10 * 0.5) * win(t0, t0 + 1.1, 0.05, 0.5) * 0.22 * amp


def gun(t0, amp=1.0):
    out = np.zeros(n)
    for i in range(3):
        a = t0 + i * 0.12
        out += HP4 * env(a, 0.15, 0.001, 0.035) * 0.8 * amp + thump(a, 0.9 * amp, 70)
    return out


KINDS = dict(coin=coin, boom=boom, down=down, up=up, hammer=hammer, crack=crack, growl=growl, thump=lambda a, amp=1.0: thump(a, 1.2 * amp), gun=gun)

sfx = np.zeros(n)
for k, hs in C_["HITS"].items():
    for w, kind in hs:
        sfx += KINDS[kind](S[k] + TS.tw(k, w), 1.0)
# scene change ticks
for k in list(S)[1:]:
    sfx += thump(S[k], 0.35, 70)

# ------------------------------------------------ music
def pad(freqs, lvl, lfo=0.15, det=0.004):
    out = np.zeros(n)
    for i, f in enumerate(freqs):
        for d_ in (1 - det, 1 + det):
            out += np.sin(2 * np.pi * f * d_ * t + i) * (0.55 + 0.45 * np.sin(2 * np.pi * lfo * t + i * 1.7))
    return out / len(freqs) * lvl


def music_tick():
    m = np.zeros(n)
    ramp = np.clip(t / (END - 0.3), 0, 1)
    m += pad([55.0, 82.4, 110.0], 0.16) * (0.5 + 0.5 * ramp)
    m += pad([220.0, 311.1], 0.05, 0.1) * ramp ** 1.5                 # tritone tension grows
    x = 0.5; i = 0
    while x < END - 0.2:
        acc = (i % 4 == 0)
        m += (sine(x, 2000 if acc else 1500, 0.06, 0.20 if acc else 0.12, 0.012, 0.001) + HP4 * env(x, 0.03, 0.001, 0.008) * 0.05)
        x += 1.0 - 0.35 * (x / END) ; i += 1                            # the clock speeds up
    return m


def music_drums():
    m = np.zeros(n)
    ramp = np.clip(t / (END - 0.3), 0, 1)
    m += pad([110.0, 130.8, 164.8], 0.15) * (0.5 + 0.7 * ramp)
    bpm0, bpm1 = 92, 128
    x = 0.3; i = 0
    while x < END - 0.1:
        fr = x / END
        beat = 60.0 / (bpm0 + (bpm1 - bpm0) * fr)
        m += thump(x, 0.75 + 0.5 * fr, 58)
        if i % 4 in (1, 3):
            m += (HP4 * 0.55 + LP10 * 0.6) * env(x, 0.16, 0.002, 0.05) * (0.18 + 0.2 * fr)
        if i % 4 == 2:
            m += thump(x + beat * 0.5, 0.5 + 0.4 * fr, 64)
        x += beat; i += 1
    return m


def music_pad():
    m = np.zeros(n)
    ramp = np.clip(t / (END - 0.3), 0, 1)
    m += pad([73.4, 110.0, 138.6], 0.17) * (0.55 + 0.5 * ramp)
    m += pad([293.7, 415.3], 0.045, 0.08) * ramp ** 1.3
    x = 0.4; i = 0
    while x < END - 0.2:                                              # heartbeat that speeds up
        fr = x / END
        m += thump(x, 0.45 + 0.8 * fr, 50) + thump(x + 0.2, 0.32 + 0.5 * fr, 46)
        x += 60.0 / (58 + 70 * fr); i += 1
    r = np.random.default_rng(7)
    for j in range(14):                                               # sparse high plinks
        m += sine(float(r.uniform(1, END - 1)), float(r.choice([880.0, 1108.7, 1318.5, 1480.0])), 1.2, 0.05, 0.4)
    return m


MUS = dict(tick=music_tick, drums=music_drums, pad=music_pad)[os.environ.get("MUSIC") or C_["MUSIC"]]()
# riser into the end card and a warm hit on it
u = np.clip((t - (END - 1.4)) / 1.4, 0, 1)
MUS += np.sin(2 * np.pi * np.cumsum(140 + 600 * u ** 2) / SR) * 0.07 * u ** 2 * (t < END) + LP4 * 0.12 * u ** 2 * (t < END)
tail = (t >= END)
MUS += (pad([130.8, 196.0, 261.6, 329.6], 0.15) * win(END, T, 0.6, 1.5)) + boom(END, 0.9)
mus = MUS / np.abs(MUS).max() * 0.55
fx = sfx / max(1e-6, np.abs(sfx).max()) * 0.9
bed = mus * 0.9 + fx * 0.8

voice = np.zeros(n)
for k, d, ls in tep.EP:
    for off, lid, txt in ls:
        y = np.load(f"/home/claude/work/{os.environ.get('VO') or 'vot'+str(N)}/v{lid:02d}.npy")
        i0 = int((S[k] + off + (0.2 if lid == 12 else 0.0)) * SR)
        voice[i0:i0 + len(y)] += y[: n - i0]
voice = voice / np.abs(voice).max() * 0.92
vl = lowpass(np.abs(voice), int(0.15 * SR))
duck = 1 - 0.5 * np.clip(vl / 0.12, 0, 1)
bed *= np.clip(t / 0.25, 0, 1) * np.clip((T - t) / 0.7, 0, 1)
final = voice * 0.85 + bed * 0.62 * duck
final = np.tanh(final * 1.1) / np.tanh(1.1)
final = final / np.abs(final).max() * 0.9
out = f"/home/claude/work/trial{N}{os.environ.get('VARIANT') or ''}_audio.wav"
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((final * 32767).astype("<i2").tobytes())
print("ok", out, round(len(final) / SR, 2))
