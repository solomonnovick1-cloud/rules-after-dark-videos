"""Trial scenes for the new story: followers are the money (1 follower = $1) for building a military base against a zombie horde.
Views: base_view (the base, tower, wall, gun, soldiers, horde), big_view (1 FOLLOW = $1), radar_view (the horde approaching / the clock), shop_view (prices and the bank),
army_view (soldiers), choice_view (tower or gate). frame_fn(trial, k) -> f(t) returns a 1080x1920 PIL image."""
import math, os
from scenes18 import *
import scenes18 as S18
from tscript import TR

START = {}; SD_DUR = {}; SD_LINES = {}
_k = {}
GY = 1330
WOOD, WOOD_D = (150, 104, 62), (88, 58, 34)
LAST = "s11"
CUR = [1]


def W_(k, i):
    ls = SD_LINES.get(k, [])
    if len(ls) <= i:
        return [(0.06 + 0.3 * j, 0.36 + 0.3 * j) for j in range(16)]
    st, du, text = ls[i]
    ws = text.split()
    wts = [len(w) + 3 + (5 if w[-1] in ".,?…:" else 0) for w in ws]
    tot = sum(wts)
    t, out = st, []
    for wd, wt in zip(ws, wts):
        d = du * wt / tot
        out.append((t, t + d))
        t += d
    return out


def tw(k, word, nth=0):
    """scene time of the word (first one matching, ignoring case/punctuation); 0.1 when the scene text lacks it"""
    ls = SD_LINES.get(k, [])
    if not ls:
        return 0.5
    ws = [w.strip(".,?!:;'").lower() for w in ls[0][2].split()]
    word = word.strip(".,?!:;'").lower()
    idx = [i for i, w in enumerate(ws) if w == word]
    if len(idx) <= nth:
        return W_(k, 0)[0][0]
    return W_(k, 0)[idx[nth]][0]


def shakes():
    c = TR[CUR[0]]
    out = {}
    for k, hs in c["HITS"].items():
        out[k] = [tw(k, w) for w, kind in hs if kind in ("crack", "boom", "gun")]
    return out


# --------------------------------------------------------------- drawing parts
def sky():
    if "sky" not in _k:
        c = C(backdrop(top=(22, 12, 40), mid=(116, 50, 54), bot=(18, 12, 18), vignette=0.55))
        c.poly([(0, 1190), (160, 1120), (330, 1180), (520, 1100), (760, 1170), (940, 1110), (1080, 1160), (1080, GY), (0, GY)], (40, 22, 34))
        c.circ(850, 690, 70, fill=(244, 232, 200))
        c.rect(0, GY, W, Y1, (42, 36, 32))
        c.rect(0, GY, W, GY + 10, (74, 70, 46))
        _k["sky"] = c.done()
    return _k["sky"].copy()


def zombie(lc, x, fy, s=1.0, ph=0.0, face=1, col=(112, 172, 112)):
    hy, sy, cy = fy - 130 * s, fy - 262 * s, fy - 316 * s
    cloth, legc = (84, 72, 96), (62, 58, 72)
    for sg in (-1, 1):
        fx = x + sg * 22 * s + sg * 14 * s * math.sin(ph + (0 if sg < 0 else math.pi))
        lc.limb([(x + sg * 9 * s, hy), (x + sg * 16 * s, (hy + fy) / 2), (fx, fy)], legc, 20 * s)
    lc.limb([(x, hy), (x + face * 8 * s, sy + 10 * s)], cloth, 54 * s)
    for dy in (0, 16):
        lc.limb([(x + face * 8 * s, sy + 22 * s + dy * s), (x + face * 64 * s, sy + 40 * s + dy * s), (x + face * 120 * s, sy + 36 * s + dy * s)], col, 16 * s)
    lc.circ(x + face * 12 * s, cy, 34 * s, fill=col)
    lc.circ(x + face * 24 * s, cy - 6 * s, 7 * s, fill=(236, 236, 120))
    lc.line([(x + face * 14 * s, cy + 14 * s), (x + face * 36 * s, cy + 14 * s)], (40, 20, 26), max(2, 5 * s))


def hero(lc, x=990, fy=GY + 4, s=0.85, t=0.0):
    person(lc, x, fy, s, "mia", -1, hands=[(x - 70 * s, fy - 200 * s + 8 * math.sin(t * 6)), None], mouth=0.0)
    cy = fy - 316 * s
    lc.rect(x - 33 * s, cy - 34 * s - 8 * s, x + 33 * s, cy - 14 * s, fill=(250, 200, 40), r=int(10 * s))


def soldier(lc, x, fy, s=0.5, flash=0.0):
    person(lc, x, fy, s, "soldier", -1, hands=[(x - 52 * s * 2, fy - 124 * s * 2), (x - 36 * s * 2, fy - 112 * s * 2)], mouth=0.0)
    lc.line([(x - 90 * s * 2, fy - 122 * s * 2), (x - 14 * s * 2, fy - 108 * s * 2)], (36, 38, 46), max(3, 7 * s * 2))
    if flash > 0.05:
        lc.circ(x - 96 * s * 2, fy - 122 * s * 2, 16 * flash, fill=(255, 224, 120))


def base_view(t, wall=0.0, tower=0.0, gun=0.0, gate=1.0, horde=None, nz=6, sold=0, flash=0.0, crack=0.0, far=0, farp=0.0, hero_on=True, hammer=False):
    img = sky()
    img = glow(img, 850, 700, 380, (240, 220, 180), 0.12)

    def fn(lc):
        for j in range(far):
            xx = 30 + (j * 53) % 470 + farp * 70
            fyy = GY - 40 - ((j * 31) % 90)
            zombie(lc, xx, fyy, 0.28 + 0.03 * (j % 3), t * 4 + j, 1, (62, 96, 70))
        if horde is not None:
            p = max(0.0, min(1.0, horde))
            for i in range(nz):
                row, col = i % 3, i // 3
                xend = 490 - 52 * col - 16 * row
                xs = -140 - 95 * i
                x = lerp(xs, xend, p) + 4 * math.sin(t * 5 + i)
                zombie(lc, x, GY + 10 * row - 2, 0.74 - 0.05 * row, t * 6 + i)
        if wall > 0.01:
            h = 380 * wall
            for i, xx in enumerate(range(540, 660, 15)):
                lc.rect(xx, GY - h, xx + 13, GY, fill=WOOD if i % 2 else (132, 90, 54), out=WOOD_D, w=2)
            if wall > 0.95:
                for xx in range(540, 660, 15):
                    lc.poly([(xx, GY - h), (xx + 13, GY - h), (xx + 6, GY - h - 24)], WOOD_D)
            lc.rect(532, GY - h * 0.7, 668, GY - h * 0.7 + 14, fill=WOOD_D)
            lc.rect(532, GY - h * 0.3, 668, GY - h * 0.3 + 14, fill=WOOD_D)
            if gate < 0.5 and wall > 0.9:
                lc.rect(560, GY - 190, 640, GY, fill=(42, 36, 32))
                lc.line([(566, GY - 20), (620, GY - 70)], WOOD_D, 12)
                lc.line([(634, GY - 10), (590, GY - 34)], WOOD, 10)
            elif wall > 0.9:
                lc.rect(566, GY - 190, 634, GY, fill=(104, 70, 42), out=WOOD_D, w=3)
                lc.circ(620, GY - 90, 5, fill=(230, 200, 90))
            if crack > 0.05:
                lc.line([(600, GY - 330), (574, GY - 270), (620, GY - 232), (584, GY - 176)], (24, 14, 10), 6)
                if crack > 0.5:
                    lc.line([(620, GY - 232), (650, GY - 200)], (24, 14, 10), 5)
                    lc.line([(574, GY - 270), (556, GY - 292)], (24, 14, 10), 5)
        if tower > 0.01:
            th = 430 * tower
            lc.line([(800, GY), (812, GY - th)], WOOD_D, 14)
            lc.line([(884, GY), (872, GY - th)], WOOD_D, 14)
            for q in range(0, int(th), 90):
                lc.line([(804 + q * 0.03, GY - q), (880 - q * 0.03, GY - q - 90)], WOOD_D, 7)
            lc.rect(784, GY - th - 16, 902, GY - th, fill=WOOD, out=WOOD_D, w=3)
            if tower > 0.95:
                lc.line([(790, GY - th - 16), (790, GY - th - 70)], WOOD_D, 7)
                lc.line([(896, GY - th - 16), (896, GY - th - 70)], WOOD_D, 7)
        if gun > 0.01:
            th = 430 * max(tower, 1.0)
            lc.rect(812, GY - th - 62, 872, GY - th - 16, fill=(60, 66, 76), r=8)
            lc.line([(820, GY - th - 40), (690, GY - th - 58)], (46, 50, 60), 16)
            if flash > 0.05:
                lc.circ(682, GY - th - 58, 38 * flash, fill=(255, 224, 120))
        for i in range(min(sold, 16)):
            col, row = i % 8, i // 8
            soldier(lc, 676 + col * 46 + row * 22, GY + 6 + row * 20, 0.46, flash if (i % 3 == int(t * 9) % 3) else 0.0)
        if hero_on:
            hero(lc, 1010, GY + 6, 0.85, t if hammer else 0.0)
    return lay_a(img, (0, Y0, W, 1500), fn)


def hud_t(img, label, value, col=(245, 245, 250)):
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([63, 253, 81, 271], fill=RED)
    d.text((94, 262), label, font=font(F_HUD, 30), fill=(232, 232, 240, 230), anchor="lm")
    d.text((64, 292), value, font=font(F_HUD, 92), fill=col, anchor="la")
    return img


def dark_bg(key, top=(14, 18, 30), mid=(40, 30, 54), bot=(8, 10, 16)):
    if key not in _k:
        _k[key] = C(backdrop(top=top, mid=mid, bot=bot, vignette=0.55)).done()
    return _k[key].copy()


def big_view(t, a, b, sub, bcol=(70, 220, 140), soldier_icon=False):
    img = dark_bg("bg_big")
    pop = lambda s0: 1.0 + 0.18 * max(0.0, 1 - (t - s0) * 5)
    img = glow(img, 540, 1060, 520, bcol, 0.22 * (0.85 + 0.15 * math.sin(t * 5)))
    img = ftext(img, 540, 780, a, int(170 * pop(0.0)), (245, 245, 250), stroke=0)
    if t > 0.5:
        img = ftext(img, 540, 960, "=", 130, AMBER, stroke=0)
    if t > 0.9:
        img = ftext(img, 540, 1160, b, int(260 * pop(0.9)) if len(b) < 5 else int(130 * pop(0.9)), bcol, stroke=0)
    if soldier_icon and t > 0.9:
        def fn(lc):
            person(lc, 540, 1560, 0.9, "soldier", 1, hands=[(600, 1330), (640, 1350)], mouth=0.0)
        img = lay_a(img, (0, 1200, W, 1600), fn)
    img = ftext(img, 540, 1400 if not soldier_icon else 1130 + 150, sub, 52, (200, 205, 225), stroke=0) if not soldier_icon else img
    return img


def radar_view(t, p, value, label, dots=14):
    img = dark_bg("bg_radar", (8, 14, 18), (14, 34, 40), (6, 10, 12))
    cx, cy, R = 540, 1120, 285

    def fn(lc):
        for r in (R, R * 0.66, R * 0.33):
            lc.circ(cx, cy, r, out=(40, 150, 110, 255), w=4)
        lc.line([(cx - R, cy), (cx + R, cy)], (30, 100, 80), 3)
        lc.line([(cx, cy - R), (cx, cy + R)], (30, 100, 80), 3)
        a = t * 2.4
        lc.line([(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a))], (90, 255, 170), 6)
        for i in range(dots):
            ang = i * 2.399 + 0.5
            rad = lerp(R * (0.80 + 0.14 * ((i * 7) % 5) / 4), R * 0.16, max(0.0, min(1.0, p)))
            lc.circ(cx + rad * math.cos(ang), cy + rad * math.sin(ang), 11, fill=(236, 64, 64))
        lc.circ(cx, cy, 16, fill=(90, 255, 170))
    img = lay_a(img, (0, 640, W, 1560), fn)
    img = ftext(img, 540, 715, label, 38, (200, 235, 220), stroke=0)
    img = ftext(img, 540, 805, value, 140, (255, 96, 96), stroke=0)
    return img


def shop_view(t, bought, bank, hi, goal):
    img = dark_bg("bg_shop", (12, 16, 28), (32, 36, 58), (8, 10, 18))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([80, 650, 1000, 1400], radius=44, fill=(14, 18, 40, 238), outline=(150, 162, 190, 255), width=5)
    items = [("WALL", 10), ("TOWER", 25), ("GUN", 50)]
    for i, (nm, pr) in enumerate(items):
        y0 = 690 + i * 150
        on = (hi == i)
        d.rounded_rectangle([110, y0, 970, y0 + 130], radius=26, fill=(26, 30, 60, 230), outline=(AMBER if on else (80, 90, 120)) + (255,), width=7 if on else 3)
        d.text((150, y0 + 65), nm, font=font(F_HUD, 62), fill=(245, 245, 250), anchor="lm")
        d.text((930, y0 + 65), "$%d" % pr, font=font(F_HUD, 70), fill=LAB_GREEN if i in bought else AMBER, anchor="rm")
        if i in bought:
            d.line([(560, y0 + 66), (600, y0 + 100), (680, y0 + 30)], fill=LAB_GREEN + (255,), width=14)
    d.text((540, 1190), "BANK", font=font(F_HUD, 40), fill=(200, 205, 225), anchor="mm")
    d.text((540, 1252), "$%d / $%d" % (bank, goal), font=font(F_HUD, 84), fill=(AMBER if bank < goal else LAB_GREEN), anchor="mm")
    d.rounded_rectangle([140, 1310, 940, 1360], radius=22, outline=(150, 162, 190, 255), width=4)
    fw = int(792 * max(0.0, min(1.0, bank / float(goal))))
    if fw > 10:
        d.rounded_rectangle([144, 1314, 144 + fw, 1356], radius=18, fill=(AMBER if bank < goal else LAB_GREEN) + (255,))
    return img


def army_view(t, n, total=60):
    img = dark_bg("bg_army", (10, 16, 20), (26, 40, 44), (6, 10, 12))

    def fn(lc):
        for i in range(total):
            r, c_ = divmod(i, 10)
            x, y = 130 + c_ * 92, 720 + r * 100
            on = i < n
            col = (120, 230, 160, 255) if on else (70, 80, 90, 255)
            lc.circ(x, y, 15, fill=col)
            lc.line([(x, y + 15), (x, y + 52)], col, 8)
            lc.line([(x - 18, y + 30), (x + 18, y + 30)], col, 7)
            lc.line([(x, y + 52), (x - 14, y + 76)], col, 7)
            lc.line([(x, y + 52), (x + 14, y + 76)], col, 7)
    return lay_a(img, (0, 640, W, 1480), fn)


def choice_view(t, hi, final=False):
    img = dark_bg("bg_choice", (12, 16, 28), (34, 36, 58), (8, 10, 18))
    d = ImageDraw.Draw(img, "RGBA")
    cards = [("1", "WATCHTOWER", "SEES THEM COMING", "tower"), ("2", "STEEL GATE", "STOPS THEM COLD", "gate")]
    for i, (num, nm, sub, ic) in enumerate(cards):
        y0 = 650 + i * 370
        on = (hi == i + 1) or final
        dim_ = (hi not in (0, i + 1)) and not final
        d.rounded_rectangle([80, y0, 1000, y0 + 330], radius=44, fill=(20, 26, 58, 150 if dim_ else 240),
                            outline=(AMBER if on else (90, 100, 130)) + (255 if not dim_ else 120,), width=9 if on else 4)
        d.ellipse([120, y0 + 100, 240, y0 + 220], fill=AMBER + (255 if not dim_ else 120,))
        d.text((180, y0 + 160), num, font=font(F_HUD, 86), fill=(30, 24, 10, 255), anchor="mm")
        d.text((290, y0 + 120), nm, font=font(F_HUD, 72), fill=(245, 245, 250, 255 if not dim_ else 130), anchor="lm")
        d.text((290, y0 + 200), sub, font=font(F_HUD, 44), fill=(200, 205, 225, 255 if not dim_ else 120), anchor="lm")
        d.text((290, y0 + 268), "$50", font=font(F_HUD, 54), fill=AMBER + (255 if not dim_ else 120,), anchor="lm")
        if ic == "tower":
            d.rectangle([870, y0 + 110, 940, y0 + 130], fill=(150, 104, 62, 255))
            d.line([(880, y0 + 130), (870, y0 + 290)], fill=(120, 80, 48, 255), width=10)
            d.line([(930, y0 + 130), (940, y0 + 290)], fill=(120, 80, 48, 255), width=10)
        else:
            d.rounded_rectangle([850, y0 + 100, 950, y0 + 290], radius=10, outline=(190, 200, 215, 255), width=8)
            for xx in (875, 900, 925):
                d.line([(xx, y0 + 104), (xx, y0 + 286)], fill=(190, 200, 215, 255), width=7)
    return img


# --------------------------------------------------------------- timelines
def chips_for(img, t, k, items):
    """items: [(word or None, text, col, size)]; shows the last whose word time <= t"""
    cur = None
    for w, text, col, size in items:
        tt = 0.04 if w is None else tw(k, w)
        if t >= tt:
            cur = (tt, text, col, size)
    if cur:
        tt, text, col, size = cur
        img = chip(img, text, col, ease((t - tt) / 0.1), size, y=600)
    return img


def ramp(t, a, b, v0, v1):
    if b <= a:
        return v1
    return v0 + (v1 - v0) * max(0.0, min(1.0, (t - a) / (b - a)))


def money(v):
    return "$%d" % int(round(v))


def frame_fn(trial, k):
    CUR[0] = trial
    f = FR[trial](k)

    def g(t):
        return f(t)
    return g


def T1(k):
    D = SD_DUR.get(k, 4.0)
    w = lambda x, n=0: tw(k, x, n)
    if k == "s1":
        def f(t):
            img = big_view(t, "1 FOLLOW", "$1", "TO BUILD MY BASE")
            img = hud_t(img, "BANK", money(1 if t > w("dollar") else 0))
            return chips_for(img, t, k, [(None, "EVERY FOLLOWER", AMBER, 70), ("is", "IS ONE DOLLAR", GREEN, 70)])
        return f
    if k == "s2":
        def f(t):
            img = radar_view(t, ease(t / D) * 0.9, "1:00:00", "ZOMBIES REACH MY CAMP IN")
            img = hud_t(img, "BANK", "$0")
            return chips_for(img, t, k, [(None, "THE DEAD ARE COMING", RED, 60), ("one", "IN ONE HOUR", RED, 72)])
        return f
    if k == "s3":
        def f(t):
            img = base_view(t, far=14, farp=0.1)
            img = hud_t(img, "BANK", "$0")
            return chips_for(img, t, k, [(None, "NO WALLS", AMBER, 80), ("guns,", "NO GUNS", AMBER, 80), ("zero", "ZERO DOLLARS", RED, 72)])
        return f
    if k == "s4":
        def f(t):
            img = shop_view(t, [], int(ramp(t, w("ten"), D - 0.2, 0, 10)), 0, 10)
            img = hud_t(img, "BANK", money(ramp(t, w("ten"), D - 0.2, 0, 10)))
            return chips_for(img, t, k, [(None, "A WALL COSTS $10", AMBER, 62), ("just", "10 FOLLOWERS", GREEN, 66)])
        return f
    if k == "s5":
        tb = w("builds")

        def f(t):
            img = base_view(t, wall=ease((t - tb + 0.2) / 1.4), hammer=True, hero_on=True)
            img = hud_t(img, "BANK", money(10 if t < tb else 0))
            return chips_for(img, t, k, [(None, "YOU FOLLOW", GREEN, 76), ("builds", "THE WALL GOES UP", GREEN, 60)])
        return f
    if k == "s6":
        tp = w("paid")

        def f(t):
            img = base_view(t, wall=1.0, tower=ease((t - tp) / 1.0), hammer=True)
            img = hud_t(img, "BANK", money(ramp(t, 0.1, tp, 0, 25) if t < tp else 0))
            return chips_for(img, t, k, [(None, "TOWER = $25", AMBER, 74), ("paid", "YOU PAID FOR IT", GREEN, 64)])
        return f
    if k == "s7":
        def f(t):
            img = base_view(t, wall=1.0, tower=1.0, horde=ease(t / (D * 0.8)), nz=9, crack=0.0)
            img = hud_t(img, "BANK", money(ramp(t, 0, D, 0, 10)))
            return chips_for(img, t, k, [(None, "THE DEAD ARRIVE", RED, 70), ("slam", "THEY HIT THE WALL", RED, 60)])
        return f
    if k == "s8":
        def f(t):
            img = base_view(t, wall=1.0, tower=1.0, horde=1.0, nz=10, crack=ease((t - 0.1) / 0.3))
            img = hud_t(img, "BANK", money(ramp(t, 0, D, 10, 30)))
            return chips_for(img, t, k, [(None, "THE WALL CRACKS", RED, 68), ("gun,", "I NEED A GUN", AMBER, 70), ("fifty", "GUN = $50", AMBER, 74)])
        return f
    if k == "s9":
        def f(t):
            img = shop_view(t, [0, 1], int(ramp(t, 0, w("eight") if w("eight") > 0.5 else D * 0.6, 30, 42)), 2, 50)
            img = hud_t(img, "BANK", money(ramp(t, 0, D * 0.6, 30, 42)))
            return chips_for(img, t, k, [(None, "$42 OF $50", AMBER, 74), ("eight", "8 DOLLARS SHORT", RED, 64)])
        return f
    if k == "s10":
        def f(t):
            img = base_view(t, wall=1.0, tower=1.0, horde=1.0, nz=11, crack=1.0, gate=ease(1 - (t - w("breaks")) / 0.2) if t > w("breaks") else 1.0)
            img = hud_t(img, "BANK", "$42")
            return chips_for(img, t, k, [(None, "THE GATE BREAKS", RED, 70), ("pour", "THEY POUR IN", RED, 76)])
        return f
    if k == "s11":
        def f(t):
            img = base_view(t, wall=1.0, tower=1.0, gate=0.0, horde=1.0, nz=11, crack=1.0)
            img = hud_t(img, "BANK", "$42", (255, 210, 90))
            return chips_for(img, t, k, [(None, "8 MORE FOLLOWERS", AMBER, 68), ("save", "SAVE MY CAMP", GREEN, 72)])
        return f
    raise KeyError(k)


def T2(k):
    D = SD_DUR.get(k, 4.0)
    w = lambda x, n=0: tw(k, x, n)
    if k == "s1":
        def f(t):
            img = big_view(t, "1 FOLLOW", "1 SOLDIER", "", soldier_icon=True)
            img = hud_t(img, "SOLDIERS", "1" if t > w("soldier") else "0")
            return chips_for(img, t, k, [(None, "EVERY FOLLOWER", AMBER, 70), ("is", "IS ONE SOLDIER", GREEN, 66)])
        return f
    if k == "s2":
        def f(t):
            img = base_view(t, wall=0.0)
            img = hud_t(img, "SOLDIERS", "0")
            return chips_for(img, t, k, [(None, "THE LAST SURVIVOR", AMBER, 66), ("alone.", "ALONE", RED, 90)])
        return f
    if k == "s3":
        def f(t):
            img = base_view(t, far=26, farp=ease(t / D))
            img = hud_t(img, "SOLDIERS", "0")
            return chips_for(img, t, k, [(None, "A ZOMBIE HORDE", RED, 70), ("marching", "MARCHING TO MY CAMP", RED, 56)])
        return f
    if k == "s4":
        def f(t):
            img = big_view(t, "ME + YOU", "A DEAL", "", AMBER)
            img = hud_t(img, "SOLDIERS", "0")
            return chips_for(img, t, k, [(None, "I CAN'T FIGHT ALONE", RED, 56), ("deal", "SO I MADE A DEAL", AMBER, 62)])
        return f
    if k == "s5":
        def f(t):
            img = big_view(t, "$1", "1 SOLDIER", "", soldier_icon=True)
            img = hud_t(img, "SOLDIERS", "1" if t > w("hires") else "0")
            return chips_for(img, t, k, [(None, "$1 HIRES A SOLDIER", AMBER, 58), ("follower", "1 FOLLOW = $1", GREEN, 66)])
        return f
    if k == "s6":
        def f(t):
            n = int(ramp(t, 0.3, D - 0.2, 0, 6))
            img = base_view(t, wall=1.0, sold=n)
            img = hud_t(img, "SOLDIERS", str(n))
            return chips_for(img, t, k, [(None, "YOU FOLLOW", GREEN, 76), ("soldier", "A SOLDIER APPEARS", GREEN, 62)])
        return f
    if k == "s7":
        def f(t):
            n = int(ramp(t, 0, w("holds") if w("holds") > 0.8 else D * 0.8, 6, 10))
            img = base_view(t, wall=1.0, tower=1.0, gun=1.0, sold=n)
            img = hud_t(img, "SOLDIERS", str(n))
            return chips_for(img, t, k, [(None, "10 FOLLOWERS", AMBER, 70), ("soldiers.", "10 SOLDIERS", GREEN, 74), ("holds", "THE LINE HOLDS", GREEN, 66)])
        return f
    if k == "s8":
        def f(t):
            img = base_view(t, wall=1.0, tower=1.0, gun=1.0, sold=10, horde=0.35 + 0.4 * ease(t / D), nz=18, far=40, farp=ease(t / D))
            img = hud_t(img, "SOLDIERS", "10")
            return chips_for(img, t, k, [(None, "THE HORDE ARRIVES", RED, 66), ("thousands", "THOUSANDS", RED, 90)])
        return f
    if k == "s9":
        fl = lambda t: 1.0 if int(t * 12) % 2 == 0 else 0.4

        def f(t):
            img = base_view(t, wall=1.0, tower=1.0, gun=1.0, sold=10, horde=1.0, nz=20, far=30, flash=fl(t), crack=0.3)
            img = hud_t(img, "SOLDIERS", "10")
            return chips_for(img, t, k, [(None, "10 SOLDIERS FIRE", AMBER, 68), ("many", "TOO MANY", RED, 90)])
        return f
    if k == "s10":
        def f(t):
            n = 10
            img = army_view(t, n)
            img = hud_t(img, "SOLDIERS", "10 / 60")
            return chips_for(img, t, k, [(None, "1 FOLLOWER = 1 SOLDIER", GREEN, 52), ("fifty", "I NEED 50 MORE", AMBER, 70)])
        return f
    if k == "s11":
        def f(t):
            img = base_view(t, wall=1.0, tower=1.0, gun=1.0, sold=10, horde=1.0, nz=20, far=34, flash=0.6, crack=1.0)
            img = hud_t(img, "SOLDIERS", "10", (255, 210, 90))
            return chips_for(img, t, k, [(None, "THE HORDE IS AT THE WALL", RED, 54), ("climbing", "CLIMBING IN", RED, 76)])
        return f
    raise KeyError(k)


def T3(k):
    D = SD_DUR.get(k, 4.0)
    w = lambda x, n=0: tw(k, x, n)
    if k == "s1":
        def f(t):
            img = big_view(t, "$50", "BASE", "", AMBER)
            img = hud_t(img, "BANK", "$50")
            return chips_for(img, t, k, [(None, "$50 DECIDES", AMBER, 76), ("lives", "IF MY BASE LIVES", GREEN, 60)])
        return f
    if k == "s2":
        def f(t):
            img = big_view(t, "1 FOLLOW", "$1", "FOR MY BASE")
            img = hud_t(img, "BANK", "$50")
            return chips_for(img, t, k, [(None, "EVERY FOLLOWER", AMBER, 70), ("dollar.", "IS ONE DOLLAR", GREEN, 70)])
        return f
    if k == "s3":
        def f(t):
            img = radar_view(t, ease(t / D) * 0.85, "11:50 PM", "ATTACK AT MIDNIGHT", 18)
            img = hud_t(img, "BANK", "$50")
            return chips_for(img, t, k, [(None, "THE DEAD ATTACK AT 12:00", RED, 52), ("close.", "THEY ARE CLOSE", RED, 70)])
        return f
    if k == "s4":
        def f(t):
            img = base_view(t, far=16, farp=0.2, hammer=True)
            img = hud_t(img, "BANK", "$50")
            return chips_for(img, t, k, [(None, "WOOD", AMBER, 80), ("steel,", "STEEL", AMBER, 80), ("worker.", "ONE WORKER: ME", AMBER, 62)])
        return f
    if k == "s5":
        def f(t):
            img = choice_view(t, 1)
            img = hud_t(img, "BANK", "$50")
            return chips_for(img, t, k, [(None, "OPTION 1", AMBER, 80), ("tall", "A WATCHTOWER", GREEN, 66)])
        return f
    if k == "s6":
        def f(t):
            img = choice_view(t, 2)
            img = hud_t(img, "BANK", "$50")
            return chips_for(img, t, k, [(None, "OPTION 2", AMBER, 80), ("heavy", "A STEEL GATE", GREEN, 66)])
        return f
    if k == "s7":
        def f(t):
            img = choice_view(t, 0)
            img = hud_t(img, "BANK", "$50")
            return chips_for(img, t, k, [(None, "$50 BUYS ONLY ONE", RED, 64)])
        return f
    if k == "s8":
        def f(t):
            img = base_view(t, wall=0.6, far=30, farp=ease(t / D), horde=0.2 + 0.4 * ease(t / D), nz=8)
            img = hud_t(img, "BANK", "$50")
            return chips_for(img, t, k, [(None, "LISTEN", AMBER, 84), ("groans", "THE GROANS", RED, 80)])
        return f
    if k == "s9":
        def f(t):
            img = base_view(t, wall=0.6, horde=1.0, nz=12, far=26, crack=0.4)
            img = hud_t(img, "BANK", "$50")
            return chips_for(img, t, k, [(None, "THEIR HANDS", RED, 76), ("fence.", "ON MY FENCE", RED, 76)])
        return f
    if k == "s10":
        def f(t):
            img = big_view(t, "1 FOLLOW", "$1", "COULD SAVE MY LIFE")
            img = hud_t(img, "BANK", "$50")
            return chips_for(img, t, k, [(None, "THE NEXT DOLLAR", AMBER, 70), ("life", "COULD SAVE MY LIFE", RED, 56)])
        return f
    if k == "s11":
        def f(t):
            img = choice_view(t, 0, final=True)
            img = hud_t(img, "BANK", "$50", (255, 210, 90))
            return chips_for(img, t, k, [(None, "COMMENT 1 OR 2", AMBER, 70), ("gate.", "TOWER OR GATE?", GREEN, 64)])
        return f
    raise KeyError(k)


FR = {1: T1, 2: T2, 3: T3}


def end_card(img, k, big, sub, label="FOLLOW", extra=None):
    dark = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 0.9 * k)
    d = ImageDraw.Draw(dark, "RGBA")
    a = int(255 * k)
    wh = (240, 240, 248, a)
    d.text((W / 2, 700), big, font=font(F_CAP, 150 if len(big) < 14 else 112), fill=(90, 230, 150, a), anchor="mm")
    d.text((W / 2, 860), sub, font=font(F_HUD, 48), fill=(255, 210, 90, a), anchor="mm")
    if extra:
        d.text((W / 2, 940), extra, font=font(F_HUD, 46), fill=(255, 130, 180, a), anchor="mm")
    d.rounded_rectangle([170, 1010, 910, 1120], radius=55, outline=wh, width=5)
    d.text((W / 2, 1065), label + " TO BUILD MY BASE", font=font(F_HUD, 38), fill=wh, anchor="mm")
    return dark
