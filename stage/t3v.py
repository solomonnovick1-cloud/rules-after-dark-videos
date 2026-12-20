"""Trial 3 ("YOU CHOOSE WHAT I BUILD") in three NON-stick-man visual styles. A = tactical map (no characters), B = cute chunky cartoon game, C = cinematic night silhouettes.
All show BANK, the amount still NEEDED, and the likes rule (10 likes = $1). frame_fn(variant, k) -> f(t)."""
import math
from scenes18 import *
import tscenes as TB
from tscenes import tw, chips_for, ramp, ease, lerp

GY = 1330
BANK, GOAL = 42, 50
INK = (30, 20, 40)


# ---------------------------------------------------------------- shared HUD
def hud3(img, col=(245, 245, 250)):
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([63, 253, 81, 271], fill=RED)
    d.text((94, 262), "BANK", font=font(F_HUD, 30), fill=(232, 232, 240, 230), anchor="lm")
    d.text((64, 292), "$%d" % BANK, font=font(F_HUD, 92), fill=col, anchor="la")
    d.text((236, 352), "/ $%d" % GOAL, font=font(F_HUD, 44), fill=(200, 205, 225, 220), anchor="la")
    d.rounded_rectangle([60, 412, 560, 464], radius=26, fill=(60, 24, 24, 230), outline=(255, 120, 96, 255), width=3)
    d.text((310, 438), "NEED $%d MORE FOLLOWERS" % (GOAL - BANK), font=font(F_HUD, 28), fill=(255, 226, 190, 255), anchor="mm")
    d.rounded_rectangle([60, 478, 560, 492], radius=7, outline=(200, 205, 225, 200), width=2)
    d.rounded_rectangle([62, 480, 62 + int(496 * BANK / GOAL), 490], radius=5, fill=(255, 200, 87, 255))
    # likes rule, top right
    d.rounded_rectangle([700, 252, 1020, 322], radius=35, fill=(60, 20, 48, 235), outline=(255, 110, 170, 255), width=3)
    hx, hy = 746, 286
    d.ellipse([hx - 17, hy - 17, hx, hy], fill=(255, 90, 150, 255)); d.ellipse([hx, hy - 17, hx + 17, hy], fill=(255, 90, 150, 255))
    d.polygon([(hx - 17, hy - 7), (hx + 17, hy - 7), (hx, hy + 18)], fill=(255, 90, 150, 255))
    d.text((870, 287), "10 LIKES = $1", font=font(F_HUD, 30), fill=(255, 232, 242, 255), anchor="mm")
    return img


def grad_bg(key, top, mid, bot):
    if key not in TB._k:
        TB._k[key] = C(backdrop(top=top, mid=mid, bot=bot, vignette=0.45)).done()
    return TB._k[key].copy()


def card(d, y0, h, title, sub, col, num=None, on=True, icon=None, thick=5, fill=(20, 26, 58), txt=(245, 245, 250), accent=AMBER, x0=70, x1=1010):
    a = 255 if on else 120
    d.rounded_rectangle([x0, y0, x1, y0 + h], radius=40, fill=fill + (min(a, 238),), outline=col + (a,), width=thick)
    tx = x0 + 50
    if num is not None:
        d.ellipse([x0 + 36, y0 + h / 2 - 56, x0 + 148, y0 + h / 2 + 56], fill=accent + (a,))
        d.text((x0 + 92, y0 + h / 2), str(num), font=font(F_HUD, 78), fill=(30, 24, 10, 255), anchor="mm")
        tx = x0 + 180
    d.text((tx, y0 + h / 2 - (22 if sub else 0)), title, font=font(F_HUD, 62), fill=txt + (a,), anchor="lm")
    if sub:
        d.text((tx, y0 + h / 2 + 40), sub, font=font(F_HUD, 38), fill=(200, 205, 225, a), anchor="lm")
    if icon:
        icon(d, x1 - 130, y0 + h / 2, a)


def ic_tower(d, x, y, a=255):
    d.rectangle([x - 46, y - 62, x + 46, y - 40], fill=(160, 112, 66, a))
    d.polygon([(x - 56, y - 62), (x + 56, y - 62), (x, y - 100)], fill=(190, 70, 60, a))
    d.line([(x - 34, y - 40), (x - 50, y + 62)], fill=(120, 80, 48, a), width=12)
    d.line([(x + 34, y - 40), (x + 50, y + 62)], fill=(120, 80, 48, a), width=12)
    d.line([(x - 40, y + 10), (x + 40, y - 30)], fill=(120, 80, 48, a), width=8)


def ic_gate(d, x, y, a=255):
    d.rounded_rectangle([x - 60, y - 72, x + 60, y + 66], radius=10, outline=(200, 210, 225, a), width=10)
    for xx in (x - 30, x, x + 30):
        d.line([(xx, y - 70), (xx, y + 64)], fill=(200, 210, 225, a), width=9)
    d.line([(x - 58, y), (x + 58, y)], fill=(200, 210, 225, a), width=9)


def ic_wood(d, x, y, a=255):
    for i in range(3):
        d.rounded_rectangle([x - 64, y - 50 + i * 36, x + 64, y - 22 + i * 36], radius=14, fill=(170, 116, 66, a), outline=(100, 64, 36, a), width=4)
        d.ellipse([x + 44, y - 46 + i * 36, x + 66, y - 26 + i * 36], fill=(220, 170, 110, a))


def ic_steel(d, x, y, a=255):
    for i in range(2):
        yy = y - 30 + i * 52
        d.polygon([(x - 60, yy + 36), (x - 34, yy), (x + 62, yy), (x + 40, yy + 36)], fill=(176, 186, 204, a), outline=(90, 100, 120, a))


def ic_hat(d, x, y, a=255):
    d.pieslice([x - 60, y - 66, x + 60, y + 54], 180, 360, fill=(255, 205, 40, a), outline=(150, 110, 20, a), width=4)
    d.rounded_rectangle([x - 76, y - 12, x + 76, y + 8], radius=9, fill=(255, 205, 40, a), outline=(150, 110, 20, a), width=4)
    d.rectangle([x - 8, y - 62, x + 8, y - 14], fill=(240, 170, 20, a))


def ic_follow(d, x, y, a=255):
    d.ellipse([x - 28, y - 62, x + 28, y - 6], fill=(120, 230, 160, a))
    d.pieslice([x - 56, y - 2, x + 56, y + 96], 180, 360, fill=(120, 230, 160, a))
    d.rectangle([x + 40, y - 56, x + 76, y - 48], fill=(255, 255, 255, a)); d.rectangle([x + 54, y - 70, x + 62, y - 34], fill=(255, 255, 255, a))


def ic_heart(d, x, y, a=255):
    d.ellipse([x - 50, y - 52, x, y - 2], fill=(255, 90, 150, a)); d.ellipse([x, y - 52, x + 50, y - 2], fill=(255, 90, 150, a))
    d.polygon([(x - 49, y - 22), (x + 49, y - 22), (x, y + 50)], fill=(255, 90, 150, a))


# ---------------------------------------------------------------- panels (style-aware)
class Style:
    bg = ("bg_a", (6, 14, 18), (12, 34, 40), (4, 8, 10))
    cardfill = (10, 26, 30); cardcol = (90, 255, 170); thick = 4; txt = (230, 250, 240)
    numcol = AMBER

    def base(self):
        return grad_bg(*self.bg)

    def big(self, t, a, b, sub, bcol=(70, 220, 140)):
        img = self.base()
        pop = lambda s0: 1.0 + 0.18 * max(0.0, 1 - (t - s0) * 5)
        img = glow(img, 540, 1060, 520, bcol, 0.2 * (0.85 + 0.15 * math.sin(t * 5)))
        img = ftext(img, 540, 800, a, int(170 * pop(0.0)), (245, 245, 250), stroke=self.stroke)
        if t > 0.5:
            img = ftext(img, 540, 975, "=", 120, AMBER, stroke=self.stroke)
        if t > 0.9:
            img = ftext(img, 540, 1170, b, int(250 * pop(0.9)) if len(b) < 5 else int(130 * pop(0.9)), bcol, stroke=self.stroke)
        if sub:
            img = ftext(img, 540, 1330, sub, 50, (210, 215, 230), stroke=self.stroke)
        return img

    stroke = 0

    def rules(self, t):
        img = self.base(); d = ImageDraw.Draw(img, "RGBA")
        k = lambda s0: min(1, max(0, (t - s0) / 0.25))
        if k(0.1) > 0:
            card(d, 720, 250, "1 FOLLOW", "= $1 FOR MY BASE", self.cardcol, None, True, ic_follow, self.thick, self.cardfill, self.txt)
        if k(0.9) > 0:
            card(d, 1010, 250, "10 LIKES", "= $1 TOO", (255, 110, 170), None, True, ic_heart, self.thick, self.cardfill, self.txt)
        return img

    def inv(self, t):
        img = self.base(); d = ImageDraw.Draw(img, "RGBA")
        for i, (nm, sub, ic) in enumerate([("WOOD", "PLENTY", ic_wood), ("STEEL", "PLENTY", ic_steel), ("1 WORKER", "JUST ME", ic_hat)]):
            if t > 0.15 + 0.5 * i:
                card(d, 680 + i * 235, 205, nm, sub, self.cardcol, None, True, ic, self.thick, self.cardfill, self.txt)
        return img

    def choice(self, t, hi, final=False):
        img = self.base(); d = ImageDraw.Draw(img, "RGBA")
        for i, (nm, sub, ic) in enumerate([("WATCHTOWER", "SEES THEM COMING", ic_tower), ("STEEL GATE", "STOPS THEM COLD", ic_gate)]):
            on = (hi == i + 1) or final or hi == 0
            card(d, 660 + i * 350, 320, nm, sub + "  |  $50", self.cardcol if on else (80, 90, 120), i + 1, on, ic, self.thick + 2, self.cardfill, self.txt, self.numcol)
        return img


class StyleA(Style):
    stroke = 0

    def world(self, t, p, mode="none", clock=None, k="s3"):
        img = self.base()
        if "gridA" not in TB._k:
            g = img.copy(); dd = ImageDraw.Draw(g, "RGBA")
            for x in range(0, W, 60):
                dd.line([(x, 640), (x, 1400)], fill=(80, 200, 170, 22), width=2)
            for y in range(640, 1400, 60):
                dd.line([(0, y), (W, y)], fill=(80, 200, 170, 22), width=2)
            TB._k["gridA"] = g
        img = TB._k["gridA"].copy()
        cx, cy, R = 540, 1085, 295
        n = 28

        def fn(lc):
            for r in (R, R * 0.66, R * 0.33):
                lc.circ(cx, cy, r, out=(40, 150, 110, 255), w=3)
            lc.line([(cx - R, cy), (cx + R, cy)], (30, 100, 80, 255), 2); lc.line([(cx, cy - R), (cx, cy + R)], (30, 100, 80, 255), 2)
            a = t * 2.2
            lc.line([(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a))], (90, 255, 170, 255), 5)
            # compound walls with a gap on the south side
            x0, y0, x1, y1 = cx - 110, cy - 110, cx + 110, cy + 110
            wc = (90, 255, 170, 255)
            lc.rect(x0, y0, x1, y1, fill=(20, 70, 56, 150))
            for (ax, ay, bx, by) in [(x0, y0, x1, y0), (x0, y0, x0, y1), (x1, y0, x1, y1), (x0, y1, cx - 44, y1), (cx + 44, y1, x1, y1)]:
                lc.line([(ax, ay), (bx, by)], wc, 8)
            if mode == "gate":
                lc.rect(cx - 50, y1 - 12, cx + 50, y1 + 12, fill=(196, 206, 222, 255), out=(255, 255, 255, 255), w=2, r=4)
                lc.text(cx, y1 + 44, "GATE", (F_HUD, 30), (220, 230, 245, 255), "mm")
            lc.text(cx, cy - 6, "BASE", (F_HUD, 40), (180, 255, 220, 255), "mm")
            lc.circ(cx, cy + 40, 13, fill=(255, 205, 40, 255)); lc.text(cx + 30, cy + 40, "ME", (F_HUD, 26), (255, 232, 140, 255), "lm")
            tx, ty = x0, y0
            if mode == "tower":
                lc.circ(tx, ty, 290, fill=(90, 255, 170, 26), out=(90, 255, 170, 200), w=3)
                lc.poly([(tx, ty - 34), (tx - 30, ty + 20), (tx + 30, ty + 20)], (255, 205, 60, 255))
                lc.text(tx, ty - 56, "TOWER", (F_HUD, 28), (255, 226, 150, 255), "mm")
            for i in range(n):
                ang = i * 2.399 + 0.3
                r0 = R + 60 + (i * 37) % 90
                r1 = 150 + (i % 5) * 16
                if mode == "gate" and math.sin(ang) > 0.55 and abs(math.cos(ang)) < 0.6:
                    r1 = 190 + (i % 3) * 12
                pi = max(0.0, min(1.0, p * 1.15 - (i % 7) * 0.04))
                r = lerp(r0, r1, pi)
                x, y = cx + r * math.cos(ang), cy + r * math.sin(ang)
                lc.line([(x, y), (x + 30 * math.cos(ang), y + 30 * math.sin(ang))], (255, 80, 80, 120), 5)
                lc.circ(x, y, 10, fill=(255, 70, 70, 255))
                if mode == "tower" and (x - tx) ** 2 + (y - ty) ** 2 < 290 ** 2:
                    lc.circ(x, y, 20, out=(255, 205, 60, 255), w=3)
                if mode == "gate" and r < 215 and math.sin(ang) > 0.55 and abs(math.cos(ang)) < 0.6 and int(t * 8 + i) % 3 == 0:
                    lc.circ(x, y + 10, 18, fill=(255, 190, 80, 130))
            lc.circ(cx, cy, 16, fill=(90, 255, 170, 255)) if False else None
        img = lay_a(img, (0, 640, W, 1400), fn)
        if clock:
            img = ftext(img, 540, 745, clock, 64, (255, 96, 96), stroke=0)
        return img


class StyleB(Style):
    bg = ("bg_b", (74, 44, 122), (216, 96, 128), (255, 176, 104))
    cardfill = (44, 24, 82); cardcol = (255, 214, 64); thick = 8; txt = (255, 255, 255)
    stroke = 6

    def sky(self):
        if "skyB" not in TB._k:
            c = C(backdrop(top=(74, 44, 122), mid=(226, 100, 130), bot=(255, 176, 104), vignette=0.25))
            c.circ(830, 760, 110, fill=(255, 238, 170)); c.circ(830, 760, 80, fill=(255, 246, 210))
            for (x, y, w) in [(160, 780, 210), (460, 700, 160), (940, 960, 170)]:
                c.ell(x - w, y - 36, x + w, y + 36, fill=(255, 190, 170, 120)); c.ell(x - w * 0.5, y - 62, x + w * 0.5, y, fill=(255, 190, 170, 120))
            c.poly([(0, 1190), (200, 1090), (420, 1190), (640, 1100), (900, 1200), (1080, 1120), (1080, GY), (0, GY)], (120, 58, 120))
            c.rect(0, GY, W, Y1, (92, 150, 70))
            c.rect(0, GY, W, GY + 26, (126, 196, 84))
            for xx in range(10, 1080, 70):
                c.poly([(xx, GY + 26), (xx + 12, GY - 6), (xx + 24, GY + 26)], (146, 214, 96))
            TB._k["skyB"] = c.done()
        return TB._k["skyB"].copy()

    def world(self, t, p, mode="none", clock=None, k="s3"):
        img = self.sky()
        ob = lambda lc, x, y, r, f: (lc.circ(x, y, r + 5, fill=INK + (255,)), lc.circ(x, y, r, fill=f + (255,)))
        obr = lambda lc, x0, y0, x1, y1, f, r=14: (lc.rect(x0 - 5, y0 - 5, x1 + 5, y1 + 5, fill=INK + (255,), r=r + 5), lc.rect(x0, y0, x1, y1, fill=f + (255,), r=r))

        def worker(lc, x, fy, s, hammer=False):
            obr(lc, x - 34 * s, fy - 106 * s, x + 34 * s, fy - 30 * s, (255, 140, 40), int(22 * s))
            obr(lc, x - 30 * s, fy - 34 * s, x - 6 * s, fy, (70, 80, 150), int(8 * s)); obr(lc, x + 6 * s, fy - 34 * s, x + 30 * s, fy, (70, 80, 150), int(8 * s))
            ob(lc, x, fy - 150 * s, 38 * s, (255, 214, 170))
            obr(lc, x - 46 * s, fy - 186 * s, x + 46 * s, fy - 168 * s, (255, 214, 40), int(9 * s))
            lc.circ(x, fy - 190 * s, 36 * s, fill=INK + (255,))
            lc.rect(x - 38 * s, fy - 190 * s, x + 38 * s, fy - 166 * s, fill=(255, 214, 40, 255), r=int(8 * s))
            lc.circ(x, fy - 190 * s, 31 * s, fill=(255, 214, 40, 255))
            for sg in (-1, 1):
                lc.circ(x + sg * 14 * s, fy - 150 * s, 11 * s, fill=(255, 255, 255, 255)); lc.circ(x + sg * 14 * s - 3 * s, fy - 148 * s, 5 * s, fill=INK + (255,))
            lc.line([(x - 12 * s, fy - 128 * s), (x, fy - 120 * s), (x + 12 * s, fy - 128 * s)], INK + (255,), 5 * s)
            ang = 0.9 * math.sin(t * 9) if hammer else 0.0
            ob(lc, x - 50 * s, fy - 80 * s, 14 * s, (255, 214, 170))

        def zomb(lc, x, fy, s, ph):
            bob = 6 * s * math.sin(ph)
            obr(lc, x - 38 * s, fy - 108 * s + bob, x + 38 * s, fy - 24 * s + bob, (108, 80, 150), int(24 * s))
            obr(lc, x - 30 * s, fy - 30 * s, x - 6 * s, fy, (70, 60, 100), int(8 * s)); obr(lc, x + 6 * s, fy - 30 * s, x + 30 * s, fy, (70, 60, 100), int(8 * s))
            ob(lc, x + 6 * s, fy - 150 * s + bob, 44 * s, (140, 210, 110))
            lc.circ(x - 10 * s, fy - 158 * s + bob, 15 * s, fill=(255, 255, 255, 255)); lc.circ(x - 6 * s, fy - 156 * s + bob, 6 * s, fill=INK + (255,))
            lc.circ(x + 22 * s, fy - 154 * s + bob, 11 * s, fill=(255, 255, 255, 255)); lc.circ(x + 25 * s, fy - 153 * s + bob, 5 * s, fill=INK + (255,))
            lc.rect(x - 6 * s, fy - 132 * s + bob, x + 30 * s, fy - 112 * s + bob, fill=INK + (255,), r=6)
            lc.rect(x - 2 * s, fy - 132 * s + bob, x + 8 * s, fy - 124 * s + bob, fill=(255, 255, 255, 255)); lc.rect(x + 14 * s, fy - 132 * s + bob, x + 24 * s, fy - 124 * s + bob, fill=(255, 255, 255, 255))
            for dy in (0, 22):
                obr(lc, x + 28 * s, fy - 92 * s + dy * s + bob, x + 88 * s, fy - 72 * s + dy * s + bob, (140, 210, 110), int(10 * s))

        def fn(lc):
            # zombies
            nz = 9
            for i in range(nz):
                row, col = i % 3, i // 3
                xend = 470 - col * 86 - row * 24
                xs = -120 - i * 90
                x = lerp(xs, xend, max(0.0, min(1.0, p))) + 4 * math.sin(t * 5 + i)
                zomb(lc, x, GY + 14 * row - 6, 0.82 - 0.05 * row, t * 6 + i)
                if mode == "tower" and -60 < x < 400 and row == 0:
                    lc.text(x + 10, GY - 270, "!", (F_HUD, 70), (255, 80, 60, 255), "mm")
            # fence + gap
            for xx in list(range(540, 600, 20)) + list(range(670, 730, 20)):
                obr(lc, xx, GY - 150, xx + 16, GY, (176, 120, 70), 6)
            obr(lc, 530, GY - 110, 740, GY - 92, (140, 96, 56), 6); obr(lc, 530, GY - 52, 740, GY - 34, (140, 96, 56), 6)
            if mode == "gate":
                obr(lc, 600, GY - 190, 670, GY, (170, 182, 204), 12)
                for yy in (GY - 150, GY - 100, GY - 50):
                    lc.line([(608, yy), (662, yy)], (110, 120, 140, 255), 6)
                for (xx, yy) in [(612, GY - 176), (656, GY - 176), (612, GY - 14), (656, GY - 14)]:
                    lc.circ(xx, yy, 5, fill=(90, 100, 120, 255))
                if p > 0.5 and int(t * 6) % 2 == 0:
                    lc.text(560, GY - 120, "*", (F_HUD, 90), (255, 220, 80, 255), "mm")
            if mode == "tower":
                th = 380
                for sg in (-1, 1):
                    lc.line([(840 + sg * 34, GY), (840 + sg * 26, GY - th)], INK + (255,), 22); lc.line([(840 + sg * 34, GY), (840 + sg * 26, GY - th)], (176, 120, 70, 255), 12)
                obr(lc, 770, GY - th - 18, 910, GY - th + 8, (190, 130, 76), 8)
                lc.poly([(762, GY - th - 18), (918, GY - th - 18), (840, GY - th - 90)], (200, 70, 64, 255))
                worker(lc, 840, GY - th - 18, 0.5)
            worker(lc, 975, GY + 6, 0.9, hammer=(mode != "none"))
        img = lay_a(img, (0, Y0, W, 1500), fn)
        if clock:
            img = ftext(img, 540, 745, clock, 64, (255, 255, 255), stroke=6)
        return img


class StyleC(Style):
    bg = ("bg_c", (3, 5, 14), (14, 22, 48), (2, 3, 8))
    cardfill = (10, 14, 28); cardcol = (230, 190, 100); thick = 3; txt = (240, 232, 214)
    numcol = (230, 190, 100)
    stroke = 0

    def sky(self):
        if "skyC" not in TB._k:
            c = C(backdrop(top=(3, 5, 14), mid=(20, 30, 62), bot=(2, 3, 8), vignette=0.7))
            c.circ(740, 790, 190, fill=(60, 74, 110, 90)); c.circ(740, 790, 130, fill=(210, 220, 240, 255)); c.circ(700, 760, 30, fill=(184, 194, 216, 255)); c.circ(780, 830, 22, fill=(184, 194, 216, 255))
            c.poly([(0, 1170), (180, 1090), (380, 1170), (600, 1080), (860, 1180), (1080, 1100), (1080, GY), (0, GY)], (8, 10, 20, 255))
            c.rect(0, GY, W, Y1, (4, 5, 10))
            for (y, a) in [(1150, 46), (1230, 60), (1300, 70)]:
                for xx in range(-100, 1200, 320):
                    c.ell(xx, y - 38, xx + 520, y + 38, fill=(120, 140, 190, a))
            TB._k["skyC"] = c.done()
        return TB._k["skyC"].copy()

    def world(self, t, p, mode="none", clock=None, k="s3"):
        img = self.sky()
        SIL = (4, 5, 9, 255)
        sweep = math.sin(t * 1.1) * 0.22
        lamp = (850, GY - 400)
        # light beam first (behind silhouettes)
        if mode == "tower":
            def beam(lc):
                a0 = math.pi + 0.18 + sweep
                lc.poly([lamp, (lamp[0] + 1000 * math.cos(a0 - 0.2), lamp[1] + 1000 * math.sin(a0 - 0.2)), (lamp[0] + 1000 * math.cos(a0 + 0.2), lamp[1] + 1000 * math.sin(a0 + 0.2))], (255, 240, 170, 70))
            img = lay_a(img, (0, Y0, W, 1500), beam)

        def zomb(lc, x, fy, s, ph, lit):
            bc = (30, 28, 24, 255) if lit else SIL
            bob = 5 * s * math.sin(ph)
            lc.poly([(x - 36 * s, fy), (x - 30 * s, fy - 140 * s + bob), (x - 6 * s, fy - 210 * s + bob), (x + 34 * s, fy - 190 * s + bob), (x + 44 * s, fy - 120 * s + bob), (x + 36 * s, fy)], bc)
            lc.circ(x + 8 * s, fy - 236 * s + bob, 38 * s, fill=bc)
            for dy in (0, 26):
                lc.poly([(x + 20 * s, fy - 170 * s + dy * s + bob), (x + 110 * s, fy - 150 * s + dy * s + bob), (x + 110 * s, fy - 128 * s + dy * s + bob), (x + 20 * s, fy - 144 * s + dy * s + bob)], bc)
            for ex in (-4, 24):
                lc.circ(x + ex * s, fy - 240 * s + bob, 14 * s, fill=(210, 255, 90, 60)); lc.circ(x + ex * s, fy - 240 * s + bob, 6 * s, fill=(230, 255, 120, 255))

        def fn(lc):
            nz = 9
            for i in range(nz):
                row, col = i % 3, i // 3
                xend = 470 - col * 86 - row * 24
                x = lerp(-140 - i * 90, xend, max(0.0, min(1.0, p))) + 4 * math.sin(t * 5 + i)
                lit = False
                if mode == "tower":
                    a0 = math.pi + 0.18 + sweep
                    ang = math.atan2(GY - 120 - lamp[1], x - lamp[0])
                    lit = abs(((ang - a0 + math.pi) % (2 * math.pi)) - math.pi) < 0.22
                zomb(lc, x, GY + 14 * row - 6, 0.78 - 0.05 * row, t * 6 + i, lit)
            # fence silhouette
            for xx in list(range(540, 610, 26)) + list(range(660, 730, 26)):
                lc.poly([(xx, GY), (xx, GY - 150), (xx + 10, GY - 170), (xx + 20, GY - 150), (xx + 20, GY)], SIL)
            lc.rect(530, GY - 112, 740, GY - 94, fill=SIL); lc.rect(530, GY - 54, 740, GY - 36, fill=SIL)
            if mode == "gate":
                for xx in range(606, 666, 14):
                    lc.rect(xx, GY - 200, xx + 8, GY, fill=(14, 16, 24, 255), out=(120, 130, 150, 255), w=2)
                lc.rect(598, GY - 200, 674, GY - 186, fill=(14, 16, 24, 255), out=(120, 130, 150, 255), w=2)
                if p > 0.5:
                    for j in range(5):
                        sx, sy = 600 - 14 * j, GY - 120 + 30 * math.sin(t * 9 + j * 2)
                        lc.circ(sx, sy, 5 - j * 0.6 if 5 - j * 0.6 > 1 else 1, fill=(255, 170, 60, int(255 * (1 - j / 5))))
            if mode == "tower":
                th = 400
                for sg in (-1, 1):
                    lc.line([(850 + sg * 36, GY), (850 + sg * 24, GY - th)], SIL, 18)
                lc.line([(826, GY - 120), (874, GY - 220)], SIL, 8); lc.line([(874, GY - 120), (826, GY - 220)], SIL, 8)
                lc.rect(780, GY - th - 90, 920, GY - th - 6, fill=SIL)
                lc.poly([(770, GY - th - 90), (930, GY - th - 90), (850, GY - th - 150)], SIL)
                lc.circ(lamp[0], lamp[1] + 6, 22, fill=(255, 244, 190, 255))
            # the worker: solid dark shape with a yellow hat
            wx = 985
            lc.rect(wx - 30, GY - 130, wx + 30, GY, fill=SIL, r=16); lc.circ(wx, GY - 160, 32, fill=SIL)
            lc.circ(wx, GY - 176, 30, fill=(255, 205, 40, 255)); lc.rect(wx - 34, GY - 176, wx + 34, GY - 160, fill=SIL)
        img = lay_a(img, (0, Y0, W, 1500), fn)
        # fog over the ground
        def fog(lc):
            for xx in range(-200, 1200, 340):
                lc.ell(xx + 40 * math.sin(t * 0.4 + xx), GY - 40, xx + 520, GY + 60, fill=(110, 130, 180, 46))
        img = lay_a(img, (0, Y0, W, 1500), fog)
        if clock:
            img = ftext(img, 540, 745, clock, 64, (230, 190, 100), stroke=0)
        return img


STY = {"A": StyleA(), "B": StyleB(), "C": StyleC()}


def build(variant):
    s = STY[variant]

    def T(k):
        D = TB.SD_DUR.get(k, 4.0)
        w = lambda x, n=0: tw(k, x, n)

        def with_hud(img):
            return hud3(img)
        if k == "s1":
            return lambda t: chips_for(with_hud(s.big(t, "$50", "BASE", "", AMBER)), t, k, [(None, "$50 DECIDES", AMBER, 76), ("lives", "IF MY BASE LIVES", GREEN, 60)])
        if k == "s2":
            return lambda t: chips_for(with_hud(s.rules(t)), t, k, [(None, "EVERY FOLLOWER", AMBER, 70), ("dollar.", "IS ONE DOLLAR", GREEN, 70)])
        if k == "s3":
            return lambda t: chips_for(with_hud(s.world(t, ease(t / D) * 0.5, "none", "11:50 PM", k)), t, k, [(None, "ATTACK AT MIDNIGHT", RED, 56), ("close.", "THEY ARE CLOSE", RED, 70)])
        if k == "s4":
            return lambda t: chips_for(with_hud(s.inv(t)), t, k, [(None, "WOOD", AMBER, 80), ("steel,", "STEEL", AMBER, 80), ("worker.", "ONE WORKER: ME", AMBER, 62)])
        if k == "s5":
            return lambda t: chips_for(with_hud(s.world(t, 0.35 + 0.1 * ease(t / D), "tower", None, k)), t, k, [(None, "OPTION 1", AMBER, 80), ("tall", "A WATCHTOWER", GREEN, 66)])
        if k == "s6":
            return lambda t: chips_for(with_hud(s.world(t, 0.55 + 0.2 * ease(t / D), "gate", None, k)), t, k, [(None, "OPTION 2", AMBER, 80), ("heavy", "A STEEL GATE", GREEN, 66)])
        if k == "s7":
            return lambda t: chips_for(with_hud(s.choice(t, 0)), t, k, [(None, "$50 BUYS ONLY ONE", RED, 64)])
        if k == "s8":
            return lambda t: chips_for(with_hud(s.world(t, 0.45 + 0.35 * ease(t / D), "none", None, k)), t, k, [(None, "LISTEN", AMBER, 84), ("groans", "THE GROANS", RED, 80)])
        if k == "s9":
            return lambda t: chips_for(with_hud(s.world(t, 0.85 + 0.15 * ease(t / D), "none", None, k)), t, k, [(None, "THEIR HANDS", RED, 76), ("fence.", "ON MY FENCE", RED, 76)])
        if k == "s10":
            return lambda t: chips_for(with_hud(s.big(t, "1 FOLLOW", "$1", "COULD SAVE MY LIFE", (70, 220, 140))), t, k, [(None, "THE NEXT DOLLAR", AMBER, 70), ("life", "COULD SAVE MY LIFE", RED, 56)])
        if k == "s11":
            return lambda t: chips_for(with_hud(s.choice(t, 0, True)), t, k, [(None, "COMMENT 1 OR 2", AMBER, 70), ("gate.", "TOWER OR GATE?", GREEN, 64)])
        raise KeyError(k)
    return T


FRV = {v: build(v) for v in "ABC"}


def frame_fn(variant, k):
    return FRV[variant](k)
