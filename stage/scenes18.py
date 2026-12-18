"""Night 8 (40 s): "The Cure Needs Two" - the harbor lab.
New drawing here: lab_bg, cage_pic (Nora in a cage, the doctor locks the door), tag_img (name tags on the cages), machine (two sample slots),
tube_view (blood into a vial), cage grid (nine empty cages with crossed tags), scanner_view, match_screen, door_pic (soldiers block the exit),
two_cages (the cage next to Nora opens: tag MIA), result_panel18 (the Night 7 vote: 1 to 0), samples_chip (the running element: CURE SAMPLES 1 / 2).
Reuses person / rifle / soldier_at / relabel (scenes17), arm_view / woman_head_big / head_bg / mia_inset (scenes15).
Word times come from the caption formula (tm(scene, line, word)). The HUD label is re-lettered "HARBOR LAB" (relabel) in every frame."""
import math
from scenes17 import *            # person, rifle, soldier_at, relabel, vote_row, COAT, SKIN_DR, GREY_HAIR, ... and everything of scenes15
import scenes17 as S17
from scenes15 import S14, comp, font, F_HUD, F_CAP, AMBER, GREEN, RED, np, lerp, arc_pts, head_bg, mia_inset, arm_view, woman_head_big

CLK = {k: "12:23 AM" for k in ("s1", "s2", "s3", "s4")}
CLK.update({k: "12:24 AM" for k in ("s5", "s6", "s7")})
CLK.update({k: "12:25 AM" for k in ("s8", "s9", "s10", "s11")})
START = {}
EA = 2.47
SD_DUR = {}
SD_LINES = {}
LAST = "s11"
_k = {}

BAR, RAIL = (150, 164, 176), (96, 108, 124)
STEEL, STEEL_D = (58, 66, 84), (128, 140, 160)
LAB_GREEN = (70, 220, 140)


def W_(k, i):
    """(start, end) scene times of every word of the i-th line of scene k: the same formula as build.words_timing (the captions)"""
    ls = SD_LINES.get(k, [])
    if len(ls) <= i:
        return [(0.06 + 3.0 * i + 0.3 * j, 0.06 + 3.0 * i + 0.3 * j + 0.3) for j in range(14)]
    st, du, text = ls[i]
    ws = text.split()
    wts = [len(w) + 3 + (5 if w[-1] in ".,?…" else 0) for w in ws]
    tot = sum(wts)
    t, out = st, []
    for wd, wt in zip(ws, wts):
        d = du * wt / tot
        out.append((t, t + d))
        t += d
    return out


def tm(k, i, j):
    w = W_(k, i)
    return w[min(j, len(w) - 1)][0]


def shakes():
    return {"s1": [tm("s1", 0, 2)], "s5": [tm("s5", 0, 3)], "s6": [tm("s6", 0, 5)], "s7": [tm("s7", 0, 5)],
            "s8": [tm("s8", 0, 2), tm("s8", 0, 4)], "s9": [tm("s9", 0, 5)], "s10": [tm("s10", 0, 2)], "s11": [tm("s11", 0, 5), tm("s11", 0, 10)]}


# ------------------------------------------------------------------ backgrounds and small parts
def lab_bg(clk):
    key = ("lab18", clk)
    if key not in _k:
        c = C(backdrop(top=(10, 14, 24), mid=(36, 46, 58), bot=(8, 10, 16), vignette=0.55))
        c.rect(0, Y0, W, 1300, (58, 68, 82))                                          # the back wall
        for x in range(0, W, 180):
            c.line([(x, Y0), (x, 1300)], (46, 54, 66), 5)
        c.rect(0, 1300, W, Y1, (26, 30, 38))                                           # the floor
        c.rect(0, 1294, W, 1306, (92, 102, 122))
        for x in range(-200, W + 300, 160):
            c.line([(x, 1306), (x - 70, Y1)], (36, 40, 50), 4)
        c.rect(120, 506, 440, 524, (214, 236, 240), r=8)                               # ceiling lights
        c.rect(640, 506, 960, 524, (214, 236, 240), r=8)
        im = c.done()
        hud7(im, clk)
        _k[key] = im
    return _k[key]


def tag_img(text, w=170, h=84, size=48, cross=0.0, ang=0.0, bg=(244, 246, 250)):
    """a name tag on a string; returns (layer, hang point inside the layer)"""
    key = ("tag", text, w, h, size, round(cross, 1), round(ang * 2) / 2, bg)
    if key in _k:
        return _k[key]
    cx = (w + 40) // 2
    lyr = Image.new("RGBA", (w + 40, h + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(lyr)
    d.line([(cx, 0), (cx, 38)], fill=(190, 196, 210, 255), width=5)
    d.rounded_rectangle([20, 38, 20 + w, 38 + h], radius=12, fill=bg + (255,), outline=(120, 126, 146, 255), width=4)
    d.text((cx, 38 + h / 2 + 2), text, font=font(F_HUD, size), fill=(30, 34, 52, 255), anchor="mm")
    if cross > 0:
        e = int(cross * (w - 30))
        d.line([(34, 50), (34 + e, 38 + h - 12)], fill=(220, 40, 52, 255), width=10)
        d.line([(20 + w - 14, 50), (20 + w - 14 - e, 38 + h - 12)], fill=(220, 40, 52, 255), width=10)
    out = lyr.rotate(ang, resample=Image.BICUBIC, center=(cx, 0)) if abs(ang) > 0.01 else lyr
    _k[key] = (out, cx)
    return _k[key]


def put_tag(img, x, y, text, **kw):
    lyr, cx = tag_img(text, **kw)
    return comp(img, lyr, x - cx, y)


def bars_fg(lc, x0, x1, yt, yb, step=50, w=9):
    x = x0
    while x <= x1 + 1:
        lc.line([(x, yt), (x, yb)], BAR, w)
        x += step
    lc.rect(x0 - 8, yt - 12, x1 + 8, yt + 10, fill=RAIL, r=4)
    lc.rect(x0 - 8, yb - 6, x1 + 8, yb + 16, fill=RAIL, r=4)


def samples_chip(img, col=AMBER, a=1.0, pop=1.0):
    """the running element of this night: how many of the 2 cure samples the machine has"""
    if a <= 0.01:
        return img
    lyr = Image.new("RGBA", (430, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(lyr)
    d.rounded_rectangle([2, 2, 427, 125], radius=26, fill=(14, 16, 30, 244), outline=col + (255,), width=5)
    d.text((215, 30), "CURE SAMPLES", font=font(F_HUD, 30), fill=(235, 240, 250, 255), anchor="mm")
    d.text((215, 84), "1 / 2", font=font(F_CAP, 80), fill=col + (255,), anchor="mm")
    return comp(img, fade_layer(lyr, a), 620, 262)


def vial(lc, x, y, w, h, level=1.0, col=(206, 26, 50), glow_a=0.0):
    """a blood vial standing at (x, y) (top-left); level 0..1 of blood"""
    lc.rect(x, y, x + w, y + h, fill=(190, 215, 235, 60), out=(214, 232, 250, 240), w=6, r=int(w * 0.45))
    if level > 0.02:
        top = y + h - 10 - (h - 30) * level
        lc.rect(x + 8, top, x + w - 8, y + h - 8, fill=col + (238,), r=int(w * 0.4))
        lc.rect(x + 8, top, x + w - 8, top + 12, fill=tuple(min(255, c_ + 60) for c_ in col) + (240,), r=8)
    lc.rect(x - 8, y - 26, x + w + 8, y + 12, fill=(54, 60, 76), r=10)


def machine(img, x, y, w, h, t, vial1=True, pulse=0.0, lit2=0.0, col_cnt=AMBER, labels=True, big=True):
    """the cure machine: a screen and two sample slots (slot 1 holds Nora's vial, slot 2 is empty)"""
    def fn(lc):
        lc.rect(x, y, x + w, y + h, fill=STEEL, out=STEEL_D, w=6, r=int(0.035 * w))
        lc.rect(x + 0.06 * w, y + 0.05 * h, x + 0.94 * w, y + 0.31 * h, fill=(8, 16, 22), out=(70, 200, 170), w=4, r=14)
        for i, (a, b) in enumerate(((0.10, 0.44), (0.56, 0.90))):
            sx0, sx1 = x + a * w, x + b * w
            lc.rect(sx0, y + 0.37 * h, sx1, y + 0.82 * h, fill=(10, 14, 20), out=(120, 132, 150), w=5, r=int(0.025 * w))
            if i == 1:
                al = int(110 + 140 * pulse)
                lc.rect(sx0 - 6, y + 0.37 * h - 6, sx1 + 6, y + 0.82 * h + 6, out=(255, 200, 87, al), w=8, r=int(0.03 * w))
        if vial1:
            vx = x + 0.27 * w - 0.07 * w
            lc.rect(x + 0.10 * w + 8, y + 0.37 * h + 8, x + 0.44 * w - 8, y + 0.82 * h - 8, fill=(30, 140, 100, 70), r=10)
            vial(lc, vx, y + 0.44 * h, 0.14 * w, 0.34 * h, 1.0, (60, 200, 130))
    img = lay_a(img, (int(x - 40), int(y - 40), int(x + w + 40), int(y + h + 40)), fn)
    img = glow(img, x + 0.27 * w, y + 0.60 * h, 0.35 * w, (50, 220, 140), 0.25) if vial1 else img
    sz = 0.10 if big else 0.14
    img = ftext(img, x + w / 2, y + 0.115 * h, "CURE SAMPLES", int(w * (0.058 if big else 0.07)), (200, 235, 230), stroke=0)
    img = ftext(img, x + w / 2, y + 0.225 * h, "1 / 2", int(w * (0.115 if big else 0.14)), col_cnt, stroke=0)
    if labels:
        img = ftext(img, x + 0.27 * w, y + 0.91 * h, "BITTEN", int(w * 0.07), RED, stroke=0)
        img = ftext(img, x + 0.73 * w, y + 0.91 * h, "HEALTHY", int(w * 0.07), LAB_GREEN, stroke=0)
    if lit2 > 0.01:
        img = ftext(img, x + 0.73 * w, y + 0.60 * h, "?", int(w * 0.22), AMBER, a=0.5 + 0.5 * lit2, stroke=0)
    return img


# ------------------------------------------------------------------ s1 / s2: Nora in the cage, the doctor locks the door
def cage_pic(clk, t, u, door=True):
    """u = how open the cage door still is (1 open, 0 locked)"""
    img = lab_bg(clk).copy()
    img = glow(img, 330, 760, 520, (170, 220, 235), 0.12)
    xh = 630
    xf = xh + 130 * (1 - u) + 12 * u

    def back(lc):
        lc.rect(60, 700, 760, 1340, fill=(8, 14, 20, 140))
        person(lc, 330, 1334, 1.55, "nora", 1, hands=[(255, 1000), (405, 1000)], mouth=0.2 + 0.2 * abs(math.sin(t * 5)))
    img = lay_a(img, (0, Y0, W, 1400), back)

    def front(lc):
        bars_fg(lc, 60, 630, 700, 1340, 50)
        lc.line([(760, 700), (760, 1340)], BAR, 9)
        lc.rect(xh - 6, 690, xf + 6, 712, fill=RAIL, r=4)
        lc.rect(xh - 6, 1334, xf + 6, 1356, fill=RAIL, r=4)
        for i in range(3):
            lc.line([(xh + (xf - xh) * i / 2, 700), (xh + (xf - xh) * i / 2, 1340)], BAR, 9)
        if u < 0.05:                                                                      # the lock is closed
            lc.rect(xf - 22, 1018, xf + 22, 1076, fill=(214, 170, 70), out=(120, 90, 30), w=4, r=8)
            lc.ell(xf - 12, 984, xf + 12, 1030, out=(190, 196, 206), w=8)
        else:                                                                             # open: the shackle swung up
            lc.rect(xf + 6, 1018, xf + 50, 1076, fill=(214, 170, 70), out=(120, 90, 30), w=4, r=8)
            lc.line([(xf + 14, 1018), (xf + 14, 984), (xf + 36, 968)], (190, 196, 206), 8)
        person(lc, 975, 1334, 1.5, "doctor", -1, hands=[(xf + 26 if u < 0.05 else xf + 70, 1048), None], mouth=0.0)
        lc.rect(xf + (8 if u < 0.05 else 52), 1040, xf + (46 if u < 0.05 else 90), 1054, fill=(240, 208, 100), r=3)    # the key
    img = lay_a(img, (0, Y0, W, 1400), front)
    img = put_tag(img, 200, 712, "NORA", ang=4 * math.sin(t * 2.2))
    return img


# ------------------------------------------------------------------ s3: the wide lab
def lab_wide(clk, t):
    img = lab_bg(clk).copy()
    img = glow(img, 300, 780, 460, (170, 220, 235), 0.10)

    def back(lc):
        lc.rect(30, 760, 480, 1330, fill=(8, 14, 20, 140))
        person(lc, 255, 1330, 1.22, "nora", 1, hands=[(200, 1060), (310, 1060)], mouth=0.15)
    img = lay_a(img, (0, Y0, W, 1400), back)

    def front(lc):
        bars_fg(lc, 30, 480, 760, 1330, 45, 8)
    img = lay_a(img, (0, Y0, W, 1400), front)
    img = put_tag(img, 150, 770, "NORA", w=130, h=64, size=36, ang=3 * math.sin(t * 2.0))
    img = machine(img, 540, 930, 320, 380, t, vial1=True, pulse=0.0, labels=False, big=False)

    def doc(lc):
        person(lc, 960, 1334, 1.3, "doctor", -1, hands=[(870, 1000), None])
    img = lay_a(img, (0, Y0, W, 1400), doc)
    return img


# ------------------------------------------------------------------ s3: Nora's bitten arm behind the cage bars (bitten, but never turned)
def bite_view(clk, t, red, calm):
    """red = pulse of the red bite glow, calm = 0..1 the glow turns green ('never turned')"""
    img = arm_view(clk, t, tow=0.0, hot=0.0)
    if red * (1 - calm) > 0.01:
        img = glow(img, 435, 1095, 330, (255, 60, 60), 0.26 * red * (1 - calm))
    if calm > 0.01:
        img = glow(img, 435, 1095, 330, (50, 220, 140), 0.26 * calm * (0.85 + 0.15 * math.sin(t * 5)))

    def bars(lc):
        for x in (110, 300, 640, 990):
            lc.line([(x, 660), (x, 1380)], BAR, 20)
        lc.rect(0, 650, W, 678, fill=RAIL)
    img = lay_a(img, (0, Y0, W, 1400), bars, 0.9)
    return put_tag(img, 470, 690, "NORA", ang=4 * math.sin(t * 2.2))


# ------------------------------------------------------------------ s4: the blood goes into the vial; it glows green
def tube_view(clk, t, fill, green):
    img = arm_view(clk, t, tow=0.0, hot=0.0)
    img = glow(img, 435, 1095, 330, (255, 60, 60), 0.12)

    def fn(lc):
        pts = [(470, 1110), (560, 1195), (700, 1215), (800, 1150), (845, 1040)]
        col = (60, 200, 130) if green > 0.5 else (206, 26, 50)
        lc.line(pts, (30, 36, 50), 24)
        lc.line(pts, col, 14)
        for i in range(5):                                                                 # drops run along the tube
            u = ((t * 1.2 + i * 0.2) % 1.0) * (len(pts) - 1)
            j = min(int(u), len(pts) - 2)
            f = u - j
            lc.circ(lerp(pts[j][0], pts[j + 1][0], f), lerp(pts[j][1], pts[j + 1][1], f), 6, fill=(255, 200, 210, 220) if green < 0.5 else (200, 255, 225, 230))
        lc.line([(410, 1075), (500, 1130)], (210, 218, 230), 10)                           # the needle
        lc.circ(512, 1138, 14, fill=(190, 196, 210))
        vial(lc, 765, 1030, 160, 320, fill, (60, 200, 130) if green > 0.5 else (206, 26, 50))
    img = lay_a(img, (0, Y0, W, 1400), fn)
    if green > 0.01:
        img = glow(img, 845, 1200, 330, (50, 220, 140), 0.34 * green * (0.85 + 0.15 * math.sin(t * 5)))

    def bars(lc):
        for x in (110, 300, 640, 990):
            lc.line([(x, 660), (x, 1380)], BAR, 20)
        lc.rect(0, 650, W, 678, fill=RAIL)
    img = lay_a(img, (0, Y0, W, 1400), bars, 0.9)
    return img


# ------------------------------------------------------------------ s6: nine cages, nine tested
def cages_grid(clk, t, appear, tags, crosses):
    img = lab_bg(clk).copy()
    xs, ys = (50, 390, 730), (672, 912, 1152)
    cw, ch = 300, 205
    for i in range(9):
        r_, c_ = divmod(i, 3)
        a = max(0.0, min(1.0, (appear - i * 0.06) / 0.25))
        if a <= 0.01:
            continue
        x0, y0 = xs[c_], ys[r_]

        def fn(lc, x0=x0, y0=y0):
            lc.rect(x0, y0, x0 + cw, y0 + ch, fill=(8, 14, 18, 255), out=(70, 82, 96, 255), w=3, r=6)
            bars_fg(lc, x0 + 14, x0 + cw - 14, y0 + 8, y0 + ch - 12, 34, 6)
        img = lay_a(img, (x0 - 20, y0 - 20, x0 + cw + 20, y0 + ch + 30), fn, a)
    for i in range(9):
        r_, c_ = divmod(i, 3)
        a = max(0.0, min(1.0, (tags - i * 0.08) / 0.25))
        if a <= 0.01:
            continue
        cr = max(0.0, min(1.0, (crosses - i * 0.07) / 0.2))
        lyr, cx = tag_img(str(i + 1), w=84, h=56, size=36, cross=cr, ang=5 * math.sin(t * 2.3 + i))
        img = comp(img, fade_layer(lyr, a), xs[c_] + cw / 2 - cx, ys[r_] + 14)
    return img


# ------------------------------------------------------------------ s7 / s8: the scanner
def scanner_view(clk, t, prog):
    img = lab_bg(clk).copy()
    img = dim(img, 0.25)

    def fn(lc):
        lc.poly([(0, 1400), (30, 1120), (190, 1018), (470, 1018), (640, 1120), (660, 1400)], COAT)       # the doctor's coat
        lc.line([(330, 1030), (300, 1400)], COAT_D, 6)
        lc.circ(330, 850, 124, fill=SKIN_DR)
        lc.poly(arc_pts(330, 840, 132, 128, 190, 350) + arc_pts(330, 820, 116, 52, 346, 194), GREY_HAIR + (255,))
        for ex in (284, 378):
            lc.circ(ex, 862, 38, out=(60, 64, 80, 255), w=7)
            lc.circ(ex + 8, 866, 9, fill=(30, 30, 50))
        lc.line([(320, 862), (342, 862)], (60, 64, 80, 255), 6)
        lc.line([(292, 930), (370, 930)], (90, 40, 50), 7)
        lc.limb([(470, 1090), (640, 1085), (770, 1030)], COAT, 74)                                        # the arm that holds the scanner
        lc.circ(790, 1020, 46, fill=SKIN_DR)
        lc.rect(700, 790, 990, 1210, fill=(44, 52, 68), out=(150, 162, 182), w=6, r=34)                    # the scanner
        lc.rect(728, 822, 962, 990, fill=(8, 16, 22), out=(70, 200, 170), w=4, r=14)
        lc.circ(742, 1150, 34, fill=(255, 200, 87))
    img = lay_a(img, (0, Y0, W, 1420), fn)
    img = glow(img, 742, 1150, 260, (255, 200, 87), 0.40)
    lyr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lyr)
    sw = (t * 0.9) % 1.0
    d.polygon([(742, 1150), (-60, 1300), (160, 1560)], fill=(255, 200, 87, 56))                           # the beam, toward the camera = me
    for k_ in range(3):
        f = (sw + k_ / 3) % 1.0
        ax, ay = lerp(-60, 160, f), lerp(1300, 1560, f)
        d.line([(742, 1150), (ax, ay)], fill=(255, 224, 140, 120), width=5)
    img = comp(img, lyr, 0, 0)
    img = ftext(img, 845, 870, "SCANNING", 44, AMBER, stroke=0)
    d2 = ImageDraw.Draw(img, "RGBA")
    d2.rounded_rectangle([748, 930, 942, 962], radius=10, outline=(255, 200, 87, 255), width=4)
    d2.rounded_rectangle([752, 934, 752 + max(8, int(186 * prog)), 958], radius=8, fill=(255, 200, 87, 255))
    return img


def match_screen(clk, t, green, big_match):
    img = lab_bg(clk).copy()
    img = dim(img, 0.4)
    col = LAB_GREEN if green > 0.5 else AMBER
    fill = (8, 54, 34, 255) if green > 0.5 else (40, 30, 8, 255)

    def fn(lc):
        lc.rect(80, 690, 1000, 1330, fill=(36, 42, 56), out=(150, 162, 182), w=8, r=50)
        lc.rect(116, 726, 964, 1294, fill=fill, out=col + (255,), w=6, r=30)
        if green > 0.5:
            lc.line([(390, 940), (455, 1005), (610, 850)], LAB_GREEN, 30)
    img = lay_a(img, (0, Y0, W, 1400), fn)
    if green > 0.5:
        img = glow(img, 540, 1010, 560, (50, 220, 140), 0.30 * (0.85 + 0.15 * math.sin(t * 8)))
        img = ftext(img, 540, 782, "HEALTHY", 62, LAB_GREEN, stroke=0)
        if big_match > 0.01:
            z = 1.0 + 0.10 * (1 - min(1.0, big_match))
            img = ftext(img, 540, 1195, "MATCH", int(160 * z), (240, 255, 246), a=min(1.0, big_match * 3), stroke=6)
    else:
        img = ftext(img, 540, 900, "SCANNING", 96, AMBER, stroke=0)
        d2 = ImageDraw.Draw(img, "RGBA")
        d2.rounded_rectangle([220, 1000, 860, 1060], radius=20, outline=(255, 200, 87, 255), width=6)
        d2.rounded_rectangle([226, 1006, 226 + int(628 * min(1, 0.4 + 0.6 * ((t * 0.7) % 1.0))), 1054], radius=16, fill=(255, 200, 87, 255))
    return img


# ------------------------------------------------------------------ s10: the doctor blocks the door
def door_pic(clk, t, slide):
    key = ("door", clk)
    if key not in _k:
        c = C(backdrop(top=(10, 14, 24), mid=(36, 46, 58), bot=(8, 10, 16), vignette=0.55))
        c.rect(0, Y0, W, 1300, (58, 68, 82))
        for x in range(0, W, 180):
            c.line([(x, Y0), (x, 1300)], (46, 54, 66), 5)
        c.rect(0, 1300, W, Y1, (26, 30, 38))
        c.rect(0, 1294, W, 1306, (92, 102, 122))
        c.rect(400, 690, 800, 1300, (96, 106, 124), out=(60, 66, 80), w=8)                 # the only door
        for yy in range(740, 1300, 80):
            c.line([(400, yy), (800, yy)], (76, 84, 100), 5)
        c.rect(520, 706, 680, 762, (20, 80, 50), out=(70, 220, 140), w=4, r=8)
        c.text(600, 735, "EXIT", (F_HUD, 40), (170, 255, 205), "mm")
        c.circ(770, 1000, 16, fill=(236, 60, 60))
        im = c.done()
        hud7(im, clk)
        _k[key] = im
    img = _k[key].copy()

    def fn(lc):
        person(lc, 200, 1334, 1.4, "mia", 1, hands=[(130, 960), (290, 960)], mouth=0.1)
        dx = 600 + 560 * (1 - slide)
        person(lc, dx, 1334, 1.5, "doctor", -1, hands=[(dx - 175, 1010), (dx + 175, 1010)], walk=3.0 * (1 - slide), mouth=0.0)
    return lay_a(img, (0, Y0, W, 1400), fn)


# ------------------------------------------------------------------ s11: the cage next to Nora opens; the tag says MIA
def two_cages(clk, t, u, tag_a):
    img = lab_bg(clk).copy()
    img = glow(img, 790, 900, 520, (170, 220, 235), 0.14)

    def back(lc):
        lc.rect(30, 700, 500, 1340, fill=(8, 14, 20, 140))
        person(lc, 265, 1334, 1.45, "nora", 1, hands=[(190, 1010), (340, 1010)], mouth=0.1)
        lc.rect(560, 700, 1040, 1340, fill=(6, 10, 14, 255))                                 # the empty cage: dark inside
    img = lay_a(img, (0, Y0, W, 1400), back)
    img = glow(img, 800, 1010, 330, (160, 240, 210), 0.14 * (0.5 + 0.5 * u))

    def front(lc):
        bars_fg(lc, 30, 500, 700, 1340, 47, 9)
        lc.line([(560, 700), (560, 1340)], BAR, 9)
        lc.line([(1040, 700), (1040, 1340)], BAR, 9)
        lc.rect(552, 690, 1048, 712, fill=RAIL, r=4)
        lc.rect(552, 1334, 1048, 1356, fill=RAIL, r=4)
        fw = 480 * (1 - u) + 24 * u                                                          # the front panel swings open toward us
        xr = 560 + fw
        lc.rect(560 - 4 * u, 700, xr, 1340, out=BAR + (255,), w=9)
        if fw > 40:
            for xx in range(560, int(xr), 48):
                lc.line([(xx, 700), (xx, 1340)], BAR, 8)
    img = lay_a(img, (0, Y0, W, 1400), front)
    if tag_a > 0.01:
        lyr, cx = tag_img("MIA", w=250, h=110, size=84, ang=7 * math.sin(t * 3.0) * (0.4 + 0.6 * u), bg=(250, 236, 232))
        img = comp(img, fade_layer(lyr, tag_a), 790 - cx, 716)
    img = put_tag(img, 150, 716, "NORA", w=130, h=64, size=36, ang=3 * math.sin(t * 2.0))
    return img


# ------------------------------------------------------------------ the vote panel of Night 7 (1 to 0)
def result_panel18(img, a, hi):
    if a <= 0.01:
        return img
    lyr = Image.new("RGBA", (880, 620), (0, 0, 0, 0))
    d = ImageDraw.Draw(lyr)
    d.rounded_rectangle([0, 0, 879, 619], radius=44, fill=(12, 14, 34, 244), outline=AMBER + (255,), width=6)
    d.text((440, 62), "YOU VOTED", font=font(F_HUD, 58), fill=AMBER + (255,), anchor="mm")
    vote_row(d, 120, "1", "HAND HER OVER", "1", 1.0, hi > 0.01)
    vote_row(d, 330, "2", "RUN WITH HER", "0", 0.0, False)
    if hi > 0.01:
        d.line([(748, 270), (770, 292), (810, 246)], fill=GREEN + (255,), width=12)
    return comp(img, fade_layer(lyr, a), 100, 700)


# ------------------------------------------------------------------ scenes
def frame_fn(k):
    f = _frame(k)

    def g(t):
        return relabel(f(t), "HARBOR LAB")
    return g


def _frame(k):
    clk = CLK[k]
    D = SD_DUR.get(k, 4.0)

    # ---- s1 HOOK: the doctor locked Nora in a cage
    if k == "s1":
        t_lock = tm(k, 0, 2)

        def f(t):
            u = 1.0 - ease((t - (t_lock - 0.10)) / 0.14)
            img = cage_pic(clk, t, u)
            img = zoomed(img, 575, 1010, 1.0 + 0.14 * ease(t / D))
            if t < t_lock:
                img = chip(img, "THE DOCTOR", AMBER, ease((t + 0.2) / 0.1), 84, y=600)
            else:
                img = chip(img, "LOCKED NORA IN A CAGE", RED, ease((t - t_lock) / 0.1), 54, y=600)
            return dust(img, t, 20)
        return f

    # ---- s2 RECAP: you said: hand her over; so I did
    if k == "s2":
        t_hand, t_so = tm(k, 0, 2), tm(k, 0, 6)

        def f(t):
            img = cage_pic(clk, t, 0.0)
            img = dim(img, 0.52)
            img = result_panel18(img, ease(t / 0.1), 1.0 if t >= t_hand else 0.0)
            if t < t_hand:
                img = chip(img, "YOU SAID", AMBER, ease((t - 0.04) / 0.1), 84, y=600)
            elif t < t_so:
                img = chip(img, "HAND HER OVER", GREEN, ease((t - t_hand) / 0.1), 66, y=600)
            else:
                img = chip(img, "SO I DID", AMBER, ease((t - t_so) / 0.1), 84, y=600)
            return dust(img, t, 20)
        return f

    # ---- s3 SO FAR: Nora was bitten by a zombie, but never turned
    if k == "s3":
        t_bit, t_nev = tm(k, 0, 2), tm(k, 0, 6)

        def f(t):
            u = ease(t / D)
            calm = ease((t - t_nev) / 0.3)
            img = bite_view(clk, t, 0.6 + 0.4 * math.sin(t * 7), calm)
            img = zoomed(img, 540, 1050, 1.0 + 0.06 * u)
            if t < t_bit:
                img = chip(img, "NORA", AMBER, ease((t - 0.04) / 0.1), 84, y=600)
            elif t < t_nev:
                img = chip(img, "BITTEN BY A ZOMBIE", RED, ease((t - t_bit) / 0.1), 56, y=600)
            else:
                img = chip(img, "BUT NEVER TURNED", GREEN, ease((t - t_nev) / 0.1), 60, y=600)
            return dust(img, t, 20)
        return f

    # ---- s4: her blood is the cure; the vial glows green
    if k == "s4":
        t_cure, t_the, t_glow = tm(k, 0, 4), tm(k, 0, 5), tm(k, 0, 7)

        def f(t):
            fill = max(0.0, min(1.0, (t - 0.1) / max(0.3, t_cure - 0.1))) * 0.82
            green = ease((t - t_glow) / 0.25)
            img = tube_view(clk, t, fill, green)
            if t < t_the:
                img = chip(img, "HER BLOOD IS THE CURE", AMBER, ease((t - 0.04) / 0.1), 50, y=600)
            else:
                img = chip(img, "THE VIAL GLOWS GREEN", GREEN, ease((t - t_the) / 0.1), 52, y=600)
            return dust(img, t, 20)
        return f

    # ---- s5 PLANT: the machine needs one more sample, from a healthy match
    if k == "s5":
        t_one, t_hm = tm(k, 0, 3), tm(k, 0, 8)

        def f(t):
            img = lab_bg(clk).copy()
            pulse = 0.5 + 0.5 * math.sin(t * 6)
            img = machine(img, 110, 690, 860, 650, t, vial1=True, pulse=pulse, lit2=pulse if t > t_one else 0.0)
            img = samples_chip(img, AMBER, ease(t / 0.1))
            if t < t_one:
                img = chip(img, "THE MACHINE", AMBER, ease((t - 0.04) / 0.1), 76, y=600)
            elif t < t_hm:
                img = chip(img, "NEEDS ONE MORE SAMPLE", AMBER, ease((t - t_one) / 0.1), 52, y=600)
            else:
                img = chip(img, "A HEALTHY MATCH", GREEN, ease((t - t_hm) / 0.1), 66, y=600)
            return dust(img, t, 20)
        return f

    # ---- s6 BACKSTORY: nine cages, nine people tested, nobody matched
    if k == "s6":
        t_c, t_p, t_n = tm(k, 0, 0), tm(k, 0, 2), tm(k, 0, 5)

        def f(t):
            img = cages_grid(clk, t, (t - t_c) + 0.1, (t - t_p) + 0.1, (t - t_n))
            img = samples_chip(img, AMBER, 1.0)
            if t < t_p:
                img = chip(img, "NINE CAGES", AMBER, ease((t - 0.04) / 0.1), 84, y=600)
            elif t < t_n:
                img = chip(img, "NINE PEOPLE TESTED", AMBER, ease((t - t_p) / 0.1), 56, y=600)
            else:
                img = chip(img, "NOBODY MATCHED", RED, ease((t - t_n) / 0.1), 72, y=600)
            return dust(img, t, 20)
        return f

    # ---- s7: then he points the scanner at me
    if k == "s7":
        t_sc, t_me = tm(k, 0, 4), tm(k, 0, 6)

        def f(t):
            img = scanner_view(clk, t, min(1.0, t / D * 0.9))
            img = samples_chip(img, AMBER, 1.0)
            if t < t_sc:
                img = chip(img, "THE DOCTOR", AMBER, ease((t - 0.04) / 0.1), 76, y=600)
            elif t < t_me:
                img = chip(img, "THE SCANNER", AMBER, ease((t - t_sc) / 0.1), 76, y=600)
            else:
                img = chip(img, "POINTED AT ME", RED, ease((t - t_me) / 0.1), 66, y=600)
            return dust(img, t, 20)
        return f

    # ---- s8 TWIST: the screen turns green: match
    if k == "s8":
        t_turn, t_match = tm(k, 0, 2), tm(k, 0, 4)

        def f(t):
            green = 1.0 if t >= t_turn else 0.0
            img = match_screen(clk, t, green, ease((t - t_match) / 0.3) if t >= t_match else 0.0)
            img = samples_chip(img, LAB_GREEN if t >= t_turn else AMBER, 1.0)
            if t < t_turn:
                img = chip(img, "THE SCREEN", AMBER, ease((t - 0.04) / 0.1), 84, y=600)
            elif t < t_match:
                img = chip(img, "TURNS GREEN", GREEN, ease((t - t_turn) / 0.1), 84, y=600)
            else:
                img = chip(img, "A MATCH", GREEN, ease((t - t_match) / 0.08), 100, y=600)
            return dust(img, t, 20)
        return f

    # ---- s9 PAYOFF: Nora whispers: The nine never walked out.
    if k == "s9":
        t_warn, t_nob = tm(k, 0, 2), tm(k, 0, 4)

        def f(t):
            img = head_bg(clk, (50, 150, 120), "hb19")
            img = woman_head_big(img, 560, 980, 190, mouth=0.25 + 0.2 * abs(math.sin(t * 9)), look=-0.2, tears=0.9, t=t)

            def bars(lc):
                for x in (330, 800, 990):
                    lc.line([(x, 660), (x, 1380)], BAR, 22)
                lc.rect(0, 650, W, 684, fill=RAIL)
            img = lay_a(img, (0, Y0, W, 1400), bars)
            img = put_tag(img, 430, 690, "NORA", w=130, h=64, size=36, ang=3 * math.sin(t * 2.0))
            img = zoomed(img, 560, 1000, 1.0 + 0.08 * ease(t / D))
            img = S14.circ_inset(img, mia_inset(), 40, 700, 250, ease((t - 0.05) / 0.15), AMBER)
            img = samples_chip(img, LAB_GREEN, 1.0)
            if t < t_warn:
                img = chip(img, "NORA WHISPERS", AMBER, ease((t - 0.04) / 0.1), 64, y=600)
            elif t < t_nob:
                img = wquote(img, "\"THE NINE\"", ease((t - t_warn) / 0.1), 84, y=600)
            else:
                img = wquote(img, "\"NEVER WALKED OUT.\"", ease((t - t_nob) / 0.1), 54, y=600)
            return dust(img, t, 20)
        return f

    # ---- s10: the doctor blocks the only door
    if k == "s10":
        t_bl = tm(k, 0, 2)

        def f(t):
            slide = ease((t - 0.05) / 0.75)
            img = door_pic(clk, t, slide)
            img = zoomed(img, 560, 1000, 1.12 + 0.08 * ease(t / D))
            img = samples_chip(img, LAB_GREEN, 1.0)
            if t < t_bl:
                img = chip(img, "THE DOCTOR", AMBER, ease((t - 0.04) / 0.1), 84, y=600)
            else:
                img = chip(img, "BLOCKS THE ONLY DOOR", RED, ease((t - t_bl) / 0.1), 52, y=600)
            return dust(img, t, 20)
        return f

    # ---- s11 CLIFFHANGER: the cage next to Nora swings open; the tag says MIA (then the vote card)
    if k == "s11":
        t_sw, t_tag, t_my = tm(k, 0, 5), tm(k, 0, 8), tm(k, 0, 11)

        def f(t):
            u = ease((t - t_sw) / 0.8)
            img = two_cages(clk, t, u, ease((t - t_sw) / 0.25))
            z = lerp(1.0, 1.35, ease((t - t_sw) / 2.2))
            img = zoomed(img, lerp(540, 790, ease((t - t_sw) / 2.0)), 960, z)
            img = samples_chip(img, LAB_GREEN, 1.0)
            if t < t_sw:
                img = chip(img, "THE CAGE NEXT TO NORA", AMBER, ease((t - 0.04) / 0.1), 48, y=600)
            elif t < t_tag:
                img = chip(img, "SWINGS OPEN", RED, ease((t - t_sw) / 0.1), 72, y=600)
            elif t < t_my:
                img = chip(img, "THE TAG SAYS MIA", RED, ease((t - t_tag) / 0.1), 56, y=600)
            else:
                img = chip(img, "MY NAME", AMBER, ease((t - t_my) / 0.1), 84, y=600)
            return dust(img, t, 20)
        return f

    raise KeyError(k)
