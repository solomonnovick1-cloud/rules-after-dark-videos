"""Trial 3 in three more FIGURE types (not stick men): D = 8-bit pixel characters, E = block-world characters, F = plastic toy army men on a table.
Reuses the shared HUD, panels and timeline of t3v; only the look of the world and the panel colours change."""
import math, random
from PIL import Image, ImageDraw
import t3v
from t3v import *   # W, H, Y0, Y1, GY, ftext, glow, lay_a, TB, lerp, ease, card, Style, ...

PX = 8
OY = 472           # top of the pixel layer (multiple of PX)
GH = 128           # pixel rows of the layer


# ======================================================================= D  8-BIT PIXEL
def pixbg():
    if "pixbgD" in TB._k:
        return TB._k["pixbgD"].copy()
    gw, gh = W // PX, H // PX
    im = Image.new("RGB", (gw, gh))
    d = ImageDraw.Draw(im)
    gy = GY // PX
    bands = [(8, 8, 36), (14, 10, 50), (22, 12, 64), (34, 14, 78), (50, 18, 90), (70, 24, 98), (96, 32, 104), (130, 44, 104)]
    for i, c in enumerate(bands):
        d.rectangle([0, i * gy // len(bands), gw, (i + 1) * gy // len(bands)], fill=c)
    rng = random.Random(7)
    for _ in range(90):
        d.point((rng.randrange(gw), rng.randrange(0, gy - 30)), fill=rng.choice([(255, 255, 255), (255, 240, 160), (160, 200, 255)]))
    mx, my, mr = 104, 100, 10
    for dy in range(-mr, mr + 1):
        for dx in range(-mr, mr + 1):
            if dx * dx + dy * dy <= mr * mr:
                d.point((mx + dx, my + dy), fill=(240, 236, 200))
    for (dx, dy) in [(-3, -3), (3, 2), (-2, 4), (4, -4)]:
        d.rectangle([mx + dx, my + dy, mx + dx + 1, my + dy + 1], fill=(198, 194, 158))
    for x in range(gw):
        h = 18 + int(8 * abs(math.sin(x * 0.11 + 1)) + 4 * abs(math.sin(x * 0.29)))
        d.line([(x, gy - h), (x, gy)], fill=(70, 24, 88))
    for x in range(gw):
        h = 10 + int(9 * abs(math.sin(x * 0.13)) + 5 * abs(math.sin(x * 0.31 + 1)))
        d.line([(x, gy - h), (x, gy)], fill=(40, 14, 66))
    d.rectangle([0, gy, gw, gh], fill=(118, 72, 40))
    d.rectangle([0, gy, gw, gy + 1], fill=(72, 200, 84))
    d.rectangle([0, gy, gw, gy], fill=(120, 232, 120))
    for y in range(gy + 2, gh):
        for x in range(gw):
            if (x * 7 + y * 13) % 9 == 0:
                d.point((x, y), fill=(92, 54, 30))
            elif (x * 5 + y * 3) % 17 == 0:
                d.point((x, y), fill=(140, 90, 52))
    TB._k["pixbgD"] = im.resize((W, H), Image.NEAREST)
    return TB._k["pixbgD"].copy()


PAL = dict(y=(255, 205, 40), s=(255, 200, 150), K=(30, 20, 40), m=(170, 60, 60), o=(255, 120, 30), b=(60, 80, 170), k=(40, 30, 30),
           g=(110, 200, 90), G=(70, 140, 60), w=(255, 255, 255), R=(220, 40, 40), p=(112, 70, 160), q=(78, 48, 120), n=(60, 40, 100))
WORKER = [
    "...yyyyyyy..",
    "..yyyyyyyyy.",
    ".yyyyyyyyyyy",
    "..sssssssss.",
    "..sKsssssKs.",
    "..sssssssss.",
    "...smmmmms..",
    "..ooooooooo.",
    ".sooooooooos",
    ".sooooooooos",
    "..ooooooooo.",
    "..bbbbbbbbb.",
    "..bbbb.bbbb.",
    "..bbbb.bbbb.",
    "..bbbb.bbbb.",
    ".kkkkk.kkkkk",
]
ZOMBIE = [
    "...gggggggg.......",
    "..gggggggggg......",
    "..gwRggwRgggg.....",
    "..gggggggggg......",
    "..ggkkkkkkgg......",
    "...gggggggg.......",
    "..pppppppppp......",
    ".ppppppppppppgggggg",
    ".ppppppppppppgggggg",
    "..pppppppppp......",
    "..pppppppppp......",
    "..pppppppppp......",
    "..qqq....qqq......",
    "..qqq....qqq......",
    ".nnnn....nnnn.....",
]
ZOMBIE_B = ZOMBIE[:12] + ["..qqq...qqq.......", "..qqq...qqq.......", ".nnnn...nnnn......"]


def spr(d, art, gx, gy_bot, pal=PAL, dy=0):
    h = len(art)
    for r, row in enumerate(art):
        for c, ch in enumerate(row):
            if ch in pal:
                d.point((gx + c, gy_bot - h + r + dy), fill=pal[ch] + (255,))


def prect(d, x0, y0, x1, y1, col, edge=None):
    d.rectangle([x0, y0, x1, y1], fill=col + (255,), outline=(edge + (255,)) if edge else None)


class StyleD(Style):
    cardfill = (24, 10, 56); cardcol = (255, 220, 60); thick = 6; txt = (255, 255, 255)
    numcol = (255, 90, 120)
    stroke = 5

    def base(self):
        return pixbg()

    def world(self, t, p, mode="none", clock=None, k="s3"):
        img = pixbg()
        gb = (GY - OY) // PX          # ground row inside the layer
        top = gb - 47

        def fn(im):
            d = ImageDraw.Draw(im)
            # zombies back row first
            order = sorted(range(9), key=lambda i: i % 3)
            for i in order:
                row, col = i % 3, i // 3
                xend = 470 - col * 86 - row * 24
                x = lerp(-120 - i * 90, xend, max(0.0, min(1.0, p))) + 4 * math.sin(t * 5 + i)
                art = ZOMBIE if int(t * 4 + i) % 2 == 0 else ZOMBIE_B
                gx = int(x // PX)
                spr(d, art, gx, gb + 2 * row, dy=0)
                if mode == "tower" and -60 < x < 400 and row == 0:
                    for r in range(3):
                        d.rectangle([gx + 5, gb - 24 + r, gx + 6, gb - 24 + r], fill=(255, 70, 60, 255))
                    d.rectangle([gx + 5, gb - 19, gx + 6, gb - 19], fill=(255, 70, 60, 255))
            # fence
            for cx in (67, 70, 73, 84, 87, 90):
                prect(d, cx, gb - 19, cx + 1, gb, (176, 120, 70), (96, 60, 30))
            for (a, b) in ((66, 74), (84, 92)):
                prect(d, a, gb - 14, b, gb - 13, (150, 100, 58), (96, 60, 30))
                prect(d, a, gb - 7, b, gb - 6, (150, 100, 58), (96, 60, 30))
            if mode == "gate":
                prect(d, 75, gb - 24, 83, gb, (176, 188, 208), (80, 90, 112))
                for cx in (77, 79, 81):
                    d.line([(cx, gb - 23), (cx, gb - 1)], fill=(90, 100, 124, 255))
                for ry in (gb - 18, gb - 12, gb - 6):
                    d.line([(76, ry), (82, ry)], fill=(90, 100, 124, 255))
                d.rectangle([75, gb - 24, 83, gb - 24], fill=(236, 240, 250, 255))
                if p > 0.5 and int(t * 6) % 2 == 0:
                    for (sx, sy) in [(73, gb - 16), (72, gb - 12), (74, gb - 9), (71, gb - 15)]:
                        d.rectangle([sx, sy, sx, sy], fill=(255, 220, 80, 255))
            if mode == "tower":
                for cx in (102, 107):
                    prect(d, cx, top, cx + 1, gb, (150, 100, 56), (90, 56, 28))
                for r in range(10):
                    d.point((103 + (r * 4) // 10 * 1 + (0 if r < 5 else 0), gb - 4 - r * 4), fill=(110, 70, 38, 255))
                prect(d, 99, top - 1, 111, top, (190, 130, 76), (96, 60, 30))
                for cx in (101, 109):
                    prect(d, cx, top - 12, cx, top - 2, (150, 100, 56))
                for r, (a, b) in enumerate([(98, 112), (100, 110), (102, 108), (104, 106)]):
                    prect(d, a, top - 16 + r, b, top - 16 + r, (210, 66, 60), (120, 30, 30) if r == 0 else None)
                # mini builder on the platform
                prect(d, 104, top - 5, 106, top - 2, (255, 120, 30))
                prect(d, 104, top - 8, 106, top - 6, (255, 200, 150))
                prect(d, 104, top - 9, 106, top - 9, (255, 205, 40))
                # vision dots toward the left
                for j in range(14):
                    d.rectangle([100 - j * 4, top - 5 + j, 100 - j * 4, top - 5 + j], fill=(255, 235, 120, 255 if j % 2 == 0 else 120))
            # builder (the worker), swings a hammer while building
            wx = 116
            spr(d, WORKER, wx, gb + 1)
            if mode != "none":
                ph = int(t * 6) % 2
                if ph == 0:
                    prect(d, wx - 5, gb - 16, wx - 1, gb - 15, (150, 100, 56)); prect(d, wx - 7, gb - 18, wx - 4, gb - 14, (150, 156, 170))
                else:
                    prect(d, wx - 6, gb - 10, wx - 1, gb - 9, (150, 100, 56)); prect(d, wx - 9, gb - 12, wx - 6, gb - 8, (150, 156, 170))

        small = Image.new("RGBA", (W // PX, GH), (0, 0, 0, 0))
        fn(small)
        big = small.resize((W, GH * PX), Image.NEAREST)
        img.paste(big, (0, OY), big)
        if clock:
            img = ftext(img, 540, 745, clock, 64, (255, 220, 60), stroke=6)
        return img


# ======================================================================= E  BLOCK WORLD
def box(lc, x0, y0, x1, y1, col, dep=12, edge=(0, 0, 0, 120)):
    r, g, b = col
    top = (min(255, r + 46), min(255, g + 46), min(255, b + 46), 255)
    side = (int(r * 0.6), int(g * 0.6), int(b * 0.6), 255)
    lc.poly([(x0, y0), (x0 + dep, y0 - dep), (x1 + dep, y0 - dep), (x1, y0)], top)
    lc.poly([(x1, y0), (x1 + dep, y0 - dep), (x1 + dep, y1 - dep), (x1, y1)], side)
    lc.rect(x0, y0, x1, y1, fill=col + (255,))
    lc.rect(x0, y0, x1, y1, out=edge, w=2)


class StyleE(Style):
    bg = ("bg_e", (70, 150, 230), (140, 205, 250), (200, 235, 255))
    cardfill = (62, 44, 30); cardcol = (110, 200, 80); thick = 8; txt = (255, 255, 255)
    numcol = (255, 190, 50)
    stroke = 6

    def sky(self):
        if "skyE" not in TB._k:
            c = C(backdrop(top=(52, 120, 215), mid=(120, 190, 245), bot=(190, 228, 252), vignette=0.15))
            c.rect(800, 700, 920, 820, fill=(255, 238, 120, 255)); c.rect(780, 680, 940, 840, fill=(255, 238, 120, 80))
            for (x, y) in [(120, 640), (420, 760), (700, 560)]:
                for j, (dx, dw, dh) in enumerate([(0, 150, 56), (40, 150, 56), (80, 110, 56), (-30, 90, 40)]):
                    c.rect(x + dx, y - j * 18 % 46, x + dx + dw, y - j * 18 % 46 + dh, fill=(255, 255, 255, 235))
            # blocky hills
            for (x, h) in [(0, 150), (150, 210), (300, 170), (450, 250), (600, 190), (750, 230), (900, 170), (1050, 210)]:
                c.rect(x, GY - h, x + 150, GY, fill=(70, 150, 74, 255)); c.rect(x, GY - h, x + 150, GY - h + 16, fill=(110, 196, 100, 255))
            # blocky tree
            c.rect(985, GY - 250, 1015, GY, fill=(110, 76, 44, 255)); c.rect(930, GY - 340, 1070, GY - 230, fill=(46, 130, 56, 255)); c.rect(930, GY - 340, 1070, GY - 326, fill=(80, 170, 80, 255))
            # grass + dirt ground made of blocks
            c.rect(0, GY, W, H, fill=(124, 82, 50, 255))
            c.rect(0, GY, W, GY + 30, fill=(96, 188, 72, 255)); c.rect(0, GY, W, GY + 8, fill=(130, 220, 100, 255))
            for xx in range(0, W + 90, 90):
                c.line([(xx, GY), (xx, H)], (60, 40, 24, 120), 3)
            for yy in range(GY + 30, H, 90):
                c.line([(0, yy), (W, yy)], (60, 40, 24, 120), 3)
            rng = random.Random(3)
            for _ in range(60):
                x = rng.randrange(0, W, 30); y = rng.randrange(GY + 40, H - 30, 30)
                c.rect(x, y, x + 22, y + 22, fill=(98, 64, 38, 255))
            TB._k["skyE"] = c.done()
        return TB._k["skyE"].copy()

    def base(self):
        if "bgE_panel" not in TB._k:
            TB._k["bgE_panel"] = self.sky()
        return TB._k["bgE_panel"].copy()

    def world(self, t, p, mode="none", clock=None, k="s3"):
        img = self.sky()
        SK = (214, 160, 112)

        def worker(lc, x, fy, s, hammer=False):
            box(lc, x - 22 * s, fy - 62 * s, x - 4 * s, fy, (60, 80, 170), int(10 * s))
            box(lc, x + 4 * s, fy - 62 * s, x + 22 * s, fy, (50, 66, 150), int(10 * s))
            box(lc, x - 28 * s, fy - 128 * s, x + 28 * s, fy - 60 * s, (255, 120, 30), int(12 * s))
            box(lc, x - 22 * s, fy - 176 * s, x + 22 * s, fy - 130 * s, SK, int(11 * s))
            box(lc, x - 26 * s, fy - 198 * s, x + 26 * s, fy - 172 * s, (255, 205, 40), int(11 * s))
            lc.rect(x - 14 * s, fy - 160 * s, x - 6 * s, fy - 150 * s, fill=(30, 20, 40, 255)); lc.rect(x + 6 * s, fy - 160 * s, x + 14 * s, fy - 150 * s, fill=(30, 20, 40, 255))
            lc.rect(x - 10 * s, fy - 142 * s, x + 10 * s, fy - 136 * s, fill=(150, 60, 60, 255))
            sw = 1 if hammer and int(t * 6) % 2 == 0 else 0
            box(lc, x - 52 * s, fy - 124 * s - 24 * sw * s, x - 28 * s, fy - 64 * s - 24 * sw * s, (255, 120, 30), int(9 * s))
            if hammer:
                lc.rect(x - 48 * s, fy - 200 * s + 40 * sw * s, x - 38 * s, fy - 130 * s + 40 * sw * s, fill=(130, 90, 50, 255))
                box(lc, x - 72 * s, fy - 224 * s + 40 * sw * s, x - 14 * s, fy - 196 * s + 40 * sw * s, (150, 156, 170), int(8 * s))

        def zomb(lc, x, fy, s, ph):
            bob = 5 * s * math.sin(ph)
            box(lc, x - 26 * s, fy - 62 * s, x - 2 * s, fy, (38, 54, 120), int(10 * s))
            box(lc, x + 2 * s, fy - 62 * s, x + 26 * s, fy, (30, 44, 100), int(10 * s))
            box(lc, x - 30 * s, fy - 136 * s + bob, x + 30 * s, fy - 60 * s + bob, (40, 150, 150), int(12 * s))
            box(lc, x - 28 * s, fy - 196 * s + bob, x + 28 * s, fy - 138 * s + bob, (96, 170, 84), int(12 * s))
            lc.rect(x - 18 * s, fy - 178 * s + bob, x - 6 * s, fy - 166 * s + bob, fill=(20, 30, 20, 255)); lc.rect(x + 6 * s, fy - 178 * s + bob, x + 18 * s, fy - 166 * s + bob, fill=(20, 30, 20, 255))
            lc.rect(x - 10 * s, fy - 156 * s + bob, x + 10 * s, fy - 146 * s + bob, fill=(40, 70, 40, 255))
            for dy in (0, 28):
                box(lc, x + 28 * s, fy - 128 * s + dy * s + bob, x + 100 * s, fy - 104 * s + dy * s + bob, (96, 170, 84), int(8 * s))

        def fn(lc):
            order = sorted(range(9), key=lambda i: i % 3)
            for i in order:
                row, col = i % 3, i // 3
                xend = 470 - col * 86 - row * 24
                x = lerp(-120 - i * 90, xend, max(0.0, min(1.0, p))) + 4 * math.sin(t * 5 + i)
                zomb(lc, x, GY + 14 * row - 6, 0.82 - 0.05 * row, t * 6 + i)
                if mode == "tower" and -60 < x < 400 and row == 0:
                    lc.text(x + 10, GY - 270, "!", (F_HUD, 70), (255, 70, 50, 255), "mm")
            for xx in list(range(536, 600, 24)) + list(range(670, 734, 24)):
                box(lc, xx, GY - 150, xx + 16, GY, (176, 120, 70), 8)
            box(lc, 530, GY - 112, 604, GY - 94, (150, 100, 58), 6); box(lc, 666, GY - 112, 740, GY - 94, (150, 100, 58), 6)
            box(lc, 530, GY - 54, 604, GY - 36, (150, 100, 58), 6); box(lc, 666, GY - 54, 740, GY - 36, (150, 100, 58), 6)
            if mode == "gate":
                box(lc, 606, GY - 196, 668, GY, (170, 180, 200), 14)
                for xx in (620, 636, 652):
                    lc.rect(xx, GY - 186, xx + 8, GY - 8, fill=(86, 96, 120, 255))
                for yy in (GY - 150, GY - 96, GY - 46):
                    lc.rect(610, yy, 664, yy + 8, fill=(86, 96, 120, 255))
                if p > 0.5 and int(t * 6) % 2 == 0:
                    lc.text(570, GY - 120, "*", (F_HUD, 90), (255, 215, 70, 255), "mm")
            if mode == "tower":
                th = 380
                for sg in (-1, 1):
                    box(lc, 840 + sg * 40 - 14, GY - th, 840 + sg * 40 + 14, GY, (176, 120, 70), 10)
                for yy in (GY - 250, GY - 130):
                    box(lc, 806, yy, 874, yy + 16, (150, 100, 58), 6)
                box(lc, 770, GY - th - 18, 910, GY - th + 12, (190, 130, 76), 12)
                box(lc, 770, GY - th - 96, 910, GY - th - 62, (210, 66, 60), 12)
                box(lc, 800, GY - th - 126, 880, GY - th - 96, (210, 66, 60), 10)
                worker(lc, 840, GY - th - 18, 0.34)
            worker(lc, 975, GY + 6, 0.8, hammer=(mode != "none"))
        img = lay_a(img, (0, Y0, W, 1500), fn)
        if clock:
            img = ftext(img, 540, 745, clock, 64, (255, 255, 255), stroke=7)
        return img


# ======================================================================= F  TOY ARMY MEN ON A TABLE
class StyleF(Style):
    cardfill = (52, 34, 22); cardcol = (150, 200, 90); thick = 6; txt = (255, 246, 230)
    numcol = (230, 180, 70)
    stroke = 5

    def sky(self):
        if "bgF" not in TB._k:
            c = C(backdrop(top=(22, 14, 12), mid=(46, 30, 22), bot=(30, 20, 14), vignette=0.5))
            rng = random.Random(11)
            for _ in range(16):   # blurred warm room lights
                x, y, r = rng.randrange(0, W), rng.randrange(80, 820), rng.randrange(30, 90)
                c.circ(x, y, r, fill=(255, rng.randrange(180, 230), rng.randrange(110, 170), rng.randrange(18, 40)))
            # table top
            c.rect(0, 900, W, Y1 + 400, fill=(142, 92, 52, 255))
            for i, yy in enumerate(range(900, Y1 + 400, 140)):
                c.rect(0, yy, W, yy + 140, fill=(150 - (i % 2) * 14, 98 - (i % 2) * 10, 56 - (i % 2) * 6, 255))
                c.rect(0, yy, W, yy + 5, fill=(80, 50, 28, 255))
                for j in range(5):
                    gx = rng.randrange(0, W - 300); gy_ = yy + rng.randrange(20, 120)
                    c.ell(gx, gy_, gx + rng.randrange(180, 520), gy_ + 6, fill=(110, 70, 38, 90))
            c.rect(0, 900, W, 930, fill=(180, 124, 74, 255))
            TB._k["bgF"] = c.done()
        return TB._k["bgF"].copy()

    def base(self):
        return self.sky()

    def world(self, t, p, mode="none", clock=None, k="s3"):
        img = self.sky()
        OUT = (20, 14, 8, 255)

        def figure(lc, x, fy, s, col, base_col, kind, ph=0.0, hammer=False, sw=0):
            hl = tuple(min(255, v + 56) for v in col) + (255,)
            dk = tuple(int(v * 0.68) for v in col) + (255,)
            c4 = col + (255,)
            lc.ell(x - 46 * s, fy - 10 * s, x + 46 * s, fy + 16 * s, fill=(20, 12, 6, 90))              # soft shadow
            lc.ell(x - 40 * s, fy - 12 * s, x + 40 * s, fy + 8 * s, fill=base_col + (255,), out=OUT, w=3)  # base plate
            lc.ell(x - 32 * s, fy - 12 * s, x + 20 * s, fy - 2 * s, fill=tuple(min(255, v + 40) for v in base_col) + (150,))
            bob = 4 * s * math.sin(ph) if kind == "z" else 0
            lc.poly([(x - 26 * s, fy - 8 * s), (x - 14 * s, fy - 78 * s + bob), (x + 14 * s, fy - 78 * s + bob), (x + 26 * s, fy - 8 * s)], dk)      # legs
            lc.line([(x, fy - 78 * s + bob), (x, fy - 12 * s)], OUT, 3)
            lc.rect(x - 30 * s, fy - 150 * s + bob, x + 30 * s, fy - 70 * s + bob, fill=c4, out=OUT, w=3, r=int(16 * s))                        # torso
            lc.rect(x - 24 * s, fy - 144 * s + bob, x - 12 * s, fy - 86 * s + bob, fill=(255, 255, 255, 70), r=int(6 * s))                     # gloss
            lc.circ(x + (6 * s if kind == "z" else 0), fy - 182 * s + bob, 32 * s, fill=c4, out=OUT, w=3)                                        # head
            lc.circ(x - 6 * s + (6 * s if kind == "z" else 0), fy - 192 * s + bob, 11 * s, fill=(255, 255, 255, 80))
            if kind == "z":
                for ex in (-6, 20):
                    lc.circ(x + ex * s + 6 * s, fy - 184 * s + bob, 5.5 * s, fill=(20, 20, 20, 255))
                lc.rect(x - 4 * s, fy - 166 * s + bob, x + 22 * s, fy - 158 * s + bob, fill=(70, 20, 20, 255), r=3)
                for dy in (0, 26):
                    lc.rect(x + 26 * s, fy - 138 * s + dy * s + bob, x + 100 * s, fy - 116 * s + dy * s + bob, fill=c4, out=OUT, w=3, r=int(10 * s))
            else:
                lc.rect(x - 38 * s, fy - 222 * s, x + 38 * s, fy - 196 * s, fill=(255, 205, 40, 255), out=OUT, w=3, r=int(12 * s))              # hard hat
                lc.circ(x, fy - 214 * s, 28 * s, fill=(255, 205, 40, 255), out=OUT, w=3)
                lc.rect(x - 38 * s, fy - 206 * s, x + 38 * s, fy - 194 * s, fill=(255, 205, 40, 255), out=OUT, w=3, r=int(6 * s))
                lc.rect(x - 52 * s, fy - 140 * s - 26 * sw * s, x - 30 * s, fy - 84 * s - 26 * sw * s, fill=c4, out=OUT, w=3, r=int(10 * s))
                if hammer:
                    lc.rect(x - 46 * s, fy - 210 * s + 40 * sw * s, x - 36 * s, fy - 140 * s + 40 * sw * s, fill=(150, 100, 56, 255), out=OUT, w=2)
                    lc.rect(x - 72 * s, fy - 232 * s + 40 * sw * s, x - 14 * s, fy - 206 * s + 40 * sw * s, fill=(150, 156, 170, 255), out=OUT, w=3, r=int(6 * s))

        def stick(lc, x0, x1, y0, y1):
            lc.rect(x0, y0, x1, y1, fill=(232, 196, 136, 255), out=OUT, w=3, r=6)
            lc.rect(x0 + 3, y0 + 6, x0 + 8, y1 - 6, fill=(255, 255, 255, 70), r=3)

        def fn(lc):
            order = sorted(range(9), key=lambda i: i % 3)
            for i in order:
                row, col = i % 3, i // 3
                xend = 470 - col * 86 - row * 24
                x = lerp(-120 - i * 90, xend, max(0.0, min(1.0, p))) + 4 * math.sin(t * 5 + i)
                figure(lc, x, GY + 14 * row - 6, 0.78 - 0.04 * row, (128, 160, 96), (84, 110, 64), "z", t * 6 + i)
                if mode == "tower" and -60 < x < 400 and row == 0:
                    lc.text(x + 10, GY - 270, "!", (F_HUD, 70), (255, 70, 50, 255), "mm")
            for xx in list(range(540, 600, 22)) + list(range(670, 730, 22)):
                stick(lc, xx, xx + 14, GY - 150, GY)
            for (a, b) in ((530, 604), (666, 740)):
                lc.rect(a, GY - 112, b, GY - 96, fill=(232, 196, 136, 255), out=OUT, w=3, r=6)
                lc.rect(a, GY - 54, b, GY - 38, fill=(232, 196, 136, 255), out=OUT, w=3, r=6)
            if mode == "gate":
                lc.rect(606, GY - 196, 668, GY, fill=(176, 186, 206, 255), out=OUT, w=4, r=10)
                lc.rect(612, GY - 190, 622, GY - 8, fill=(255, 255, 255, 80), r=4)
                for xx in (624, 638, 652):
                    lc.rect(xx, GY - 184, xx + 7, GY - 10, fill=(92, 102, 124, 255), r=3)
                for yy in (GY - 150, GY - 96, GY - 46):
                    lc.rect(610, yy, 664, yy + 8, fill=(92, 102, 124, 255), r=3)
                if p > 0.5 and int(t * 6) % 2 == 0:
                    lc.text(570, GY - 120, "*", (F_HUD, 90), (255, 215, 70, 255), "mm")
            if mode == "tower":
                cols = [(220, 70, 60), (70, 130, 220), (240, 200, 60), (80, 180, 100), (220, 70, 60), (70, 130, 220)]
                for j, cc in enumerate(cols):
                    yy = GY - (j + 1) * 66
                    off = 8 * (1 if j % 2 else -1)
                    lc.ell(780 + off, yy + 56, 900 + off, yy + 76, fill=(20, 12, 6, 70)) if j == 0 else None
                    lc.rect(780 + off, yy, 900 + off, yy + 64, fill=cc + (255,), out=OUT, w=3, r=8)
                    lc.rect(788 + off, yy + 6, 800 + off, yy + 56, fill=(255, 255, 255, 70), r=4)
                topy = GY - len(cols) * 66
                figure(lc, 840, topy - 2, 0.34, (214, 178, 110), (170, 140, 80), "w")
            figure(lc, 975, GY + 6, 0.8, (214, 178, 110), (170, 140, 80), "w", hammer=(mode != "none"), sw=(1 if int(t * 6) % 2 == 0 else 0))
        img = lay_a(img, (0, Y0, W, 1500), fn)
        if clock:
            img = ftext(img, 540, 745, clock, 64, (255, 226, 160), stroke=6)
        return img


t3v.STY.update({"D": StyleD(), "E": StyleE(), "F": StyleF()})
for _v in "DEF":
    t3v.FRV[_v] = t3v.build(_v)
frame_fn = t3v.frame_fn
