"""TRIAL renderer. Usage: TRIAL=1 python3 tep.py <scene> [preview seconds ...]  (scene k = s1..s11)"""
import os, sys, math, json, subprocess
os.environ.setdefault("NIGHT", "1")
from tscript import TR
N = int(os.environ.get("TRIAL", "1"))
C_ = TR[N]
from lib import *
from anim import *
import scenes as sc
import build as B
import pacing as P
import tscenes as TS
VAR = os.environ.get("VARIANT")
TSV = None
if VAR:
    import t3v as TSV
    if VAR in 'DEF':
        import t3w as TSV
    if VAR in 'GHJK':
        import t3x as TSV

DURS = {int(k): v for k, v in json.load(open(f"/home/claude/work/{os.environ.get('VO') or 'vot'+str(N)}/durs.json")).items()}
FADE = 0.0
CAP_BASE = 1565
EP, START, TOTAL, END_AT = P.layout(C_["SCRIPT"], DURS, total=40.0, vote_id=C_["VOTE_ID"], vote_on=True, vote_text=C_["VOTE_TEXT"])
LAST = EP[-1][0]
TS.CUR[0] = N
TS.START = START
TS.SD_DUR = {k: d for k, d, _ in EP}
SCENES = [dict(k=k, dur=d, lines=[(o, DURS[i], txt) for o, i, txt in ls]) for k, d, ls in EP]
SD = {s["k"]: s for s in SCENES}
TS.SD_LINES = {s["k"]: s["lines"] for s in SCENES}
SHAKES = TS.shakes()
EXTRA = "+ 10 LIKES = $1 TOO" if N == 3 else None
ZOOM = {k: 0.03 for k in SD}


def render_frame(sdef, getter, chunks, t):
    k = sdef["k"]
    img = getter(t)
    z = 1.0 + ZOOM.get(k, 0.03) * (t / sdef["dur"]) + P.punch(t, P.punch_times(chunks))
    cw, chh = W / z, H / z
    x0, y0 = (W - cw) / 2 + 5 * math.sin(t * 0.9 + 1), (H - chh) / 2 + 4 * math.sin(t * 1.1)
    for st in SHAKES.get(k, []):
        if 0 <= t - st < 0.16:
            x0 += 16 * math.sin((t - st) * 120)
            y0 += 9 * math.cos((t - st) * 140)
    x0 = max(0, min(W - cw, x0)); y0 = max(0, min(H - chh, y0))
    img = img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + chh))
    if k == LAST and t > END_AT:
        q = min(1, (t - END_AT) / 0.6)
        img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 0.95 * q)
        img = TS.end_card(img, q, C_["END_BIG"], C_["END_SUB"], "COMMENT" if N == 3 else "FOLLOW", EXTRA)
    else:
        for ch in chunks:
            if ch["t0"] <= t < ch["t1"]:
                act = 0
                for i, (a, b) in enumerate(ch["wt"]):
                    if t >= a:
                        act = i
                ch2 = dict(ch, words=[w.replace("'", "’") for w in ch["words"]])
                ci = B.cap_img(ch2, act)
                img = img.convert("RGBA"); img.alpha_composite(ci, (0, CAP_BASE - 170)); img = img.convert("RGB")
                break
    return img


def run(k, only=None):
    sdef = SD[k]
    getter = TSV.frame_fn(VAR, k) if VAR else TS.frame_fn(N, k)
    chunks = B.words_timing(sdef["lines"])
    n = int(round(sdef["dur"] * FPS))
    if only is not None:
        for t in only:
            render_frame(sdef, getter, chunks, t).save(f"/home/claude/work/tprev{N}{VAR or ''}_{k}_{t:.1f}.png")
        return
    d = f"/home/claude/work/scenes_t{N}{VAR or ''}"
    os.makedirs(d, exist_ok=True)
    tmp, out = f"{d}/{k}.tmp.mp4", f"{d}/{k}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(render_frame(sdef, getter, chunks, i / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.rename(tmp, out); print("done", N, k, n)
    else:
        print("FAILED", N, k); sys.exit(1)


if __name__ == "__main__":
    k = sys.argv[1]
    run(k, [float(x) for x in sys.argv[2:]] if len(sys.argv) > 2 else None)
