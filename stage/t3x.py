"""Trial 3, round 3: three illustrated looks built from vector sprites (art3.py).
G = glossy game cartoon, H = comic book, J = paper-cut diorama. Same story and timeline as t3v."""
import math, random
import numpy as np, cv2
from PIL import Image
import t3v, art3
from t3v import *   # W, H, ftext, glow, TB, lerp, Style, ...

GYX = 1360
LOOK = {"G": "G", "H": "C", "J": "P", "K": "K"}
_CACHE = {}


def get_assets(v):
    if v not in _CACHE:
        m = LOOK[v]
        sp = art3.build_sprites(m)
        bg = art3.build_bg(m, GYX)
        _CACHE[v] = (sp, bg)
    return _CACHE[v]


_SC = {}


def scaled(name, spr, s):
    key = (name, round(s, 3))
    if key not in _SC:
        h, w = spr.shape[:2]
        _SC[key] = cv2.resize(spr, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
    return _SC[key]


def blit(dst, name, spr, ax, ay, x, y, s=1.0, ang=0.0, shadow=None, alpha=1.0):
    """draw sprite scaled by s, rotated by ang degrees about its anchor (ax,ay), so the anchor lands on (x,y)"""
    sc = scaled(name, spr, s)
    h, w = sc.shape[:2]
    px, py = int(w * 0.3), int(h * 0.3)
    pad = cv2.copyMakeBorder(sc, py, py, px, px, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    cx, cy = px + ax * s, py + ay * s
    if abs(ang) > 0.01:
        M = cv2.getRotationMatrix2D((cx, cy), ang, 1.0)
        pad = cv2.warpAffine(pad, M, (pad.shape[1], pad.shape[0]), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    X0, Y0 = int(round(x - cx)), int(round(y - cy))
    ph, pw = pad.shape[:2]
    x0, y0, x1, y1 = max(0, X0), max(0, Y0), min(W, X0 + pw), min(H, Y0 + ph)
    if x1 <= x0 or y1 <= y0:
        return
    src = pad[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]
    roi = dst[y0:y1, x0:x1]
    a = src[..., 3:4].astype(np.uint16)
    if shadow == "paper":
        sh = cv2.GaussianBlur(src[..., 3], (0, 0), 9)
        M2 = np.float32([[1, 0, 10], [0, 1, 16]])
        sh = cv2.warpAffine(sh, M2, (sh.shape[1], sh.shape[0]))
        k = (sh.astype(np.uint16) * 140 // 255)[..., None]
        roi[:] = (roi.astype(np.uint16) * (255 - k) // 255).astype(np.uint8)
    elif shadow == "ground":
        tmp = roi.copy()
        cv2.ellipse(tmp, (int(x - x0), int(y - y0 + 4)), (int(w * 0.34), max(6, int(h * 0.045))), 0, 0, 360, (10, 10, 20), -1, cv2.LINE_AA)
        cv2.addWeighted(tmp, 0.38, roi, 0.62, 0, roi)
    if alpha < 1.0:
        a = (a * int(alpha * 255) // 255)
    roi[:] = ((roi.astype(np.uint16) * (255 - a) + src[..., :3].astype(np.uint16) * a) // 255).astype(np.uint8)


AX_W, AY_W = 330, 566     # hero anchor
AX_Z, AY_Z = 210, 566     # zombie anchor
AX_T, AY_T = 180, 696
AX_F, AY_F = 110, 300


class Look(Style):
    shadow = "ground"
    stroke = 6
    mode_name = "G"
    musical = "drums"

    def assets(self):
        return get_assets(self.v)

    def base(self):
        sp, bg = self.assets()
        return Image.fromarray(cv2.cvtColor(bg, cv2.COLOR_BGR2RGB))

    def extras(self, dst, t, p, mode):
        pass

    def world(self, t, p, mode="none", clock=None, k="s3"):
        sp, bg = self.assets()
        dst = bg.copy()
        sh = self.shadow
        pp = max(0.0, min(1.0, p))
        # zombies, back row first
        order = sorted(range(9), key=lambda i: -(i % 3))
        zpos = []
        for i in order:
            row, col = i % 3, i // 3
            s = (0.54, 0.60, 0.66)[2 - row] if False else (0.66, 0.60, 0.54)[row]
            xend = 150 - col * 105 - row * 22
            x = lerp(-300 - i * 120, xend, ease(pp)) + 5 * math.sin(t * 3 + i)
            y = GYX + (30, 8, -14)[row]
            pose = int(t * 3.4 + i * 0.37) % 2
            bob = abs(math.sin(t * 6.5 + i)) * 7
            sway = 3.0 * math.sin(t * 4 + i * 1.3)
            blit(dst, f"z{pose}_{i%3}", sp[f"zombie{pose}_{i % 3}"], AX_Z, AY_Z, x, y - bob, s, sway, sh)
            zpos.append((x, y, s, row))
        # fence (left) and, further back, the tower
        if mode == "tower":
            blit(dst, "tower", sp["tower"], AX_T, AY_T, 790, GYX + 6, 0.80, 0, sh)
        blit(dst, "fence", sp["fence"], AX_F, AY_F, 455, GYX + 6, 0.80, 0, sh)
        blit(dst, "fence", sp["fence"], AX_F, AY_F, 745, GYX + 6, 0.80, 0, sh)
        if mode == "gate":
            shake = 3 * math.sin(t * 38) if pp > 0.5 else 0
            blit(dst, "gate", sp["gate"], 110, 300, 600 + shake, GYX + 8, 0.92, 0, sh)
        if mode == "tower":
            topy = GYX + 6 - (696 - 232) * 0.80
            blit(dst, "wt", sp["worker0"], AX_W, AY_W, 790, topy + 4, 0.30, 0, None)
        # hero
        hammer = mode != "none"
        pose = int(t * 5.5) % 2 if hammer else 0
        breathe = 3 * math.sin(t * 3)
        blit(dst, f"w{pose}", sp[f"worker{pose}"], AX_W, AY_W, 935, GYX + 16 + (0 if hammer else breathe), 0.80, 0, sh)
        if mode == "tower":   # vision beam + alert marks
            ov = dst.copy()
            tx, ty = 770, GYX + 6 - (696 - 232) * 0.80 - 10
            ang = math.radians(8 * math.sin(t * 2.2))
            pts = np.array([[tx, ty], [60, GYX - 40 + 90 * math.sin(ang)], [60, GYX + 120]], np.int32)
            cv2.fillPoly(ov, [pts], (140, 235, 255))
            cv2.addWeighted(ov, 0.22, dst, 0.78, 0, dst)
            for (x, y, s, row) in zpos:
                if row == 0 and -80 < x < 420:
                    cv2.circle(dst, (int(x + 30), int(y - 410 * s - 6)), 26, (40, 40, 230), -1, cv2.LINE_AA)
                    cv2.putText(dst, "!", (int(x + 21), int(y - 410 * s + 8)), cv2.FONT_HERSHEY_DUPLEX, 1.4, (255, 255, 255), 4, cv2.LINE_AA)
        if mode == "gate" and pp > 0.5 and int(t * 8) % 2 == 0:
            rng = random.Random(int(t * 8))
            for _ in range(10):
                sx, sy = 520 + rng.randrange(-20, 30), GYX - rng.randrange(40, 230)
                cv2.line(dst, (sx, sy), (sx - rng.randrange(10, 40), sy + rng.randrange(-20, 20)), (60, 215, 255), 4, cv2.LINE_AA)
        self.extras(dst, t, pp, mode)
        img = Image.fromarray(cv2.cvtColor(dst, cv2.COLOR_BGR2RGB))
        if clock:
            img = ftext(img, 540, 745, clock, 64, self.clockcol, stroke=7)
        return img


class StyleG(Look):
    v = "G"; shadow = "ground"; clockcol = (255, 236, 170)
    cardfill = (38, 18, 70); cardcol = (255, 205, 60); thick = 6; txt = (255, 248, 235); numcol = (255, 150, 60)
    stroke = 7

    def extras(self, dst, t, p, mode):
        if "ff" not in TB._k:
            rng = random.Random(4)
            TB._k["ff"] = [(rng.uniform(0, W), rng.uniform(700, 1330), rng.uniform(0, 6.28), rng.uniform(.6, 1.6)) for _ in range(26)]
        ov = dst.copy()
        for (x, y, ph, sp_) in TB._k["ff"]:
            xx = x + 40 * math.sin(t * 0.7 * sp_ + ph); yy = y + 24 * math.sin(t * 0.9 * sp_ + ph * 2)
            r = 4 + 2 * (0.5 + 0.5 * math.sin(t * 3 * sp_ + ph))
            cv2.circle(ov, (int(xx), int(yy)), int(r * 3.2), (120, 235, 255), -1, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.30, dst, 0.70, 0, dst)
        for (x, y, ph, sp_) in TB._k["ff"]:
            xx = x + 40 * math.sin(t * 0.7 * sp_ + ph); yy = y + 24 * math.sin(t * 0.9 * sp_ + ph * 2)
            cv2.circle(dst, (int(xx), int(yy)), 3, (200, 250, 255), -1, cv2.LINE_AA)


class StyleH(Look):
    v = "H"; shadow = None; clockcol = (255, 255, 255)
    cardfill = (18, 18, 20); cardcol = (255, 210, 63); thick = 8; txt = (255, 255, 255); numcol = (255, 80, 60)
    stroke = 9

    def extras(self, dst, t, p, mode):
        if mode != "none" and p > 0.82:
            k = 1.0 + 0.08 * math.sin(t * 20)
            cx, cy = 470, GYX - 430
            pts = []
            for i in range(16):
                a = i * math.pi / 8
                r = (150 if i % 2 == 0 else 80) * k
                pts.append([cx + r * math.cos(a), cy + r * math.sin(a)])
            pts = np.array(pts, np.int32)
            cv2.fillPoly(dst, [pts], (60, 210, 255), cv2.LINE_AA)
            cv2.polylines(dst, [pts], True, (0, 0, 0), 9, cv2.LINE_AA)
            cv2.putText(dst, "GRRR!", (cx - 100, cy + 22), cv2.FONT_HERSHEY_DUPLEX, 2.0, (0, 0, 0), 8, cv2.LINE_AA)
            cv2.putText(dst, "GRRR!", (cx - 100, cy + 22), cv2.FONT_HERSHEY_DUPLEX, 2.0, (40, 40, 230), 3, cv2.LINE_AA)


class StyleJ(Look):
    v = "J"; shadow = "paper"; clockcol = (246, 239, 216)
    cardfill = (20, 30, 62); cardcol = (246, 239, 216); thick = 6; txt = (246, 239, 216); numcol = (255, 190, 90)
    stroke = 6

    def extras(self, dst, t, p, mode):
        if "fogJ" not in TB._k:
            rng = np.random.default_rng(2)
            f = np.zeros((300, W * 2), np.float32)
            for _ in range(14):
                cx, cy = rng.integers(0, W * 2), rng.integers(80, 220)
                cv2.ellipse(f, (int(cx), int(cy)), (int(rng.integers(160, 340)), int(rng.integers(40, 90))), 0, 0, 360, 1.0, -1)
            f = cv2.GaussianBlur(f, (0, 0), 38)
            TB._k["fogJ"] = (np.clip(f, 0, 1) * 70).astype(np.uint16)
        f = TB._k["fogJ"]
        off = int(t * 26) % W
        for (y0, k) in ((GYX - 320, 1.0), (GYX - 60, 0.8)):
            a = f[:, off:off + W][..., None]
            roi = dst[y0:y0 + 300]
            roi[:] = ((roi.astype(np.uint16) * (255 - a * k).astype(np.uint16) + np.array([232, 220, 200], np.uint16) * (a * k).astype(np.uint16)) // 255).astype(np.uint8)


class StyleK(Look):
    v = "K"; shadow = "ground"; clockcol = (255, 255, 255)
    cardfill = (20, 28, 70); cardcol = (90, 200, 255); thick = 7; txt = (255, 255, 255); numcol = (255, 190, 60)
    stroke = 7

    def extras(self, dst, t, p, mode):
        if "blk" not in TB._k:
            rng = random.Random(8)
            TB._k["blk"] = [(rng.uniform(0, W), rng.uniform(640, 1300), rng.uniform(0, 6.28), rng.choice([10, 14, 18]), rng.choice([(255, 200, 70), (90, 220, 120), (255, 110, 90), (255, 255, 255)])) for _ in range(22)]
        for (x, y, ph, sz, col) in TB._k["blk"]:
            xx = x + 30 * math.sin(t * 0.6 + ph); yy = y + 26 * math.sin(t * 0.8 + ph * 2)
            c = (col[2], col[1], col[0])
            cv2.rectangle(dst, (int(xx), int(yy)), (int(xx + sz), int(yy + sz)), c, -1)
            cv2.rectangle(dst, (int(xx), int(yy)), (int(xx + sz), int(yy + sz)), (40, 20, 20), 2)


t3v.STY.update({"G": StyleG(), "H": StyleH(), "J": StyleJ(), "K": StyleK()})
for _v in "GHJK":
    t3v.STY[_v].v = _v
    t3v.FRV[_v] = t3v.build(_v)
frame_fn = t3v.frame_fn
