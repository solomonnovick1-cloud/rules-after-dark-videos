"""Night 8, 40 s: timeline + renderer.
Usage: [CTA=SUBSCRIBE VOTE=1 OPT="a|b"] python3 ep18.py <scene> [preview seconds ...]"""
import os, sys, math, json, subprocess
from script18 import *
os.environ["NIGHT"] = NIGHT
os.environ.setdefault("NEXT_NIGHT", NEXT_NIGHT)
os.environ.setdefault("NEXT_CLOCK", NEXT_CLOCK)
from lib import *
from anim import *
import scenes as sc
import build as B
import pacing as P
import scenes18 as S8

DURS = {int(k): v for k, v in json.load(open("/home/claude/work/vo13/durs.json")).items()}
FADE = float(os.environ.get("FADE", "0"))
CAP_BASE = 1565   # caption baseline: below the floor line so no limb or set piece runs behind the letters
PUNCH = os.environ.get("PUNCH", "1") == "1"
VOTE = os.environ.get("VOTE") == "1"

EP, START, TOTAL, END_AT = P.layout(SCRIPT, DURS, total=float(os.environ.get("TOTAL", "40")), vote_id=VOTE_ID,
                                    vote_on=VOTE, vote_text=VOTE_TEXT)
LAST = EP[-1][0]
S8.START = START
S8.EA = END_AT
S8.SD_DUR = {k: d for k, d, _ in EP}
SCENES = [dict(k=k, dur=d, lines=[(o, DURS[i], txt) for o, i, txt in ls]) for k, d, ls in EP]
SD = {s["k"]: s for s in SCENES}
S8.SD_LINES = {s["k"]: s["lines"] for s in SCENES}

SHAKES = S8.shakes()
ZOOM = {"s1": 0.03, "s2": 0.04, "s3": 0.04, "s4": 0.04, "s5": 0.04, "s6": 0.04, "s7": 0.04, "s8": 0.04, "s9": 0.04, "s10": 0.04, "s11": 0.05}


def render_frame(sdef, getter, chunks, t):
    k = sdef["k"]
    img = getter(t)
    z = 1.0 + ZOOM.get(k, 0.05) * (t / sdef["dur"])
    if PUNCH:
        z += P.punch(t, P.punch_times(chunks))
    cw, chh = W / z, H / z
    x0, y0 = (W - cw) / 2, (H - chh) / 2
    x0 += 6 * math.sin(t * 0.9 + 1)
    y0 += 5 * math.sin(t * 1.1)
    for st in SHAKES.get(k, []):
        if 0 <= t - st < 0.14:
            x0 += 14 * math.sin((t - st) * 120)
            y0 += 8 * math.cos((t - st) * 140)
    x0 = max(0, min(W - cw, x0)); y0 = max(0, min(H - chh, y0))
    img = img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + chh))
    if k == LAST and t > END_AT:
        q = min(1, (t - END_AT) / 0.6)
        img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 0.95 * q)   # the old picture and HUD fade away behind the card
        img = sc.end_card(img, q, os.environ.get("CTA", "FOLLOW"))
    else:
        for ch in chunks:
            if ch["t0"] <= t < ch["t1"]:
                act = 0
                for i, (a, b) in enumerate(ch["wt"]):
                    if t >= a:
                        act = i
                ch2 = dict(ch, words=[w.replace("'", "’") for w in ch["words"]])
                ci = B.cap_img(ch2, act)
                img = img.convert("RGBA")
                img.alpha_composite(ci, (0, CAP_BASE - 170))
                img = img.convert("RGB")
                break
    if FADE > 0:
        fi = min(1, t / FADE)
        fo = min(1, (sdef["dur"] - t) / FADE) if k != LAST else 1
        f = min(fi, fo)
        if f < 1:
            img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, max(0, f))
    return img


def run(k, only=None):
    sdef = SD[k]
    getter = S8.frame_fn(k)
    chunks = B.words_timing(sdef["lines"])
    n = int(round(sdef["dur"] * FPS))
    if only is not None:
        for t in only:
            render_frame(sdef, getter, chunks, t).save(f"/home/claude/work/prev18_{k}_{t:.1f}.png")
        return
    cta = os.environ.get("CTA", "FOLLOW")
    os.makedirs("/home/claude/work/scenes18", exist_ok=True)
    name = k if k != LAST else f"{k}_{cta}"
    tmp = f"/home/claude/work/scenes18/{name}.tmp.mp4"
    out = f"/home/claude/work/scenes18/{name}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp],
                         stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(render_frame(sdef, getter, chunks, i / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.rename(tmp, out)
        print("done", name, n)
    else:
        print("FAILED", name)
        sys.exit(1)


if __name__ == "__main__":
    k = sys.argv[1]
    if len(sys.argv) > 2:
        run(k, [float(x) for x in sys.argv[2:]])
    else:
        run(k)
