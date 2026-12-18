"""FINALE (40 s): the harbor lab. Reuses scenes18 drawing (cage_pic, tube_view, machine, scanner_view, match_screen, lab_bg, tags, cages) and adds:
cure_machine (slot 2 fills, counter 2/2), key_scene (I take the doctor's key), cage_scene (Nora out, the doctor in), cages_people (nine cages with people, doors open),
walkout_pic (the nine walk out of the door), free_pic (Nora holds up the cure at the open door), end_card (THE END / a new story starts tomorrow)."""
import math
from scenes18 import *
import scenes18 as S18
from scenes18 import cage_pic, tube_view, machine, scanner_view, match_screen, samples_chip, lab_bg, relabel, result_panel18, tag_img, put_tag, bars_fg, vial

CLK = {k: "12:23 AM" for k in ("s1", "s2", "s3", "s4")}
CLK.update({k: "12:24 AM" for k in ("s5", "s6", "s7")})
CLK.update({k: "12:25 AM" for k in ("s8", "s9", "s10", "s11")})
START = {}
EA = 2.47
SD_DUR = {}
SD_LINES = {}
LAST = "s11"
_k = {}


def W_(k, i):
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
    return {"s1": [tm("s1", 0, 2)], "s4": [tm("s4", 0, 3)], "s5": [tm("s5", 0, 9)], "s6": [tm("s6", 0, 6)], "s7": [tm("s7", 0, 6)],
            "s8": [tm("s8", 0, 4)], "s9": [tm("s9", 0, 6)], "s10": [tm("s10", 0, 4)]}


def cure_machine(img, x, y, w, h, t, fill2, green2, count2, pulse=0.0):
    img = machine(img, x, y, w, h, t, vial1=True, pulse=pulse, labels=True, big=True)
    if count2:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([x + 0.06 * w, y + 0.05 * h, x + 0.94 * w, y + 0.31 * h], radius=14, fill=(8, 16, 22), outline=(70, 200, 170), width=4)
        img = ftext(img, x + w / 2, y + 0.115 * h, "CURE SAMPLES", int(w * 0.058), (200, 235, 230), stroke=0)
        img = ftext(img, x + w / 2, y + 0.225 * h, "2 / 2", int(w * 0.115), LAB_GREEN, stroke=0)
    if fill2 > 0.02:
        col = (60, 200, 130) if green2 > 0.5 else (206, 26, 50)

        def fn(lc):
            vial(lc, x + 0.73 * w - 0.07 * w, y + 0.44 * h, 0.14 * w, 0.34 * h, fill2, col)
        img = lay_a(img, (int(x), int(y), int(x + w), int(y + h)), fn)
        if green2 > 0.5:
            img = glow(img, x + 0.73 * w, y + 0.60 * h, 0.35 * w, (50, 220, 140), 0.28 * (0.85 + 0.15 * math.sin(t * 7)))
    return img


def key_icon(lc, x, y, s=1.0, col=(240, 208, 100)):
    lc.circ(x, y, 34 * s, out=col + (255,), w=max(2, int(13 * s)))
    lc.line([(x + 34 * s, y), (x + 160 * s, y)], col, 13 * s)
    lc.line([(x + 126 * s, y), (x + 126 * s, y + 36 * s)], col, 11 * s)
    lc.line([(x + 156 * s, y), (x + 156 * s, y + 28 * s)], col, 11 * s)


def key_scene(clk, t, p):
    img = lab_bg(clk).copy()
    img = cure_machine(img, 40, 740, 470, 560, t, 1.0, 1.0, True)

    def fn(lc):
        person(lc, 700, 1334, 1.45, "doctor", -1, hands=[(560, 1010), None], mouth=0.0)
        person(lc, 960, 1334, 1.45, "mia", -1, hands=[(790 if p > 0.05 else 880, 1060 if p > 0.05 else 1000), None], mouth=0.0)
    img = lay_a(img, (0, Y0, W, 1400), fn)
    if p > 0.02:
        kx, ky = lerp(690, 800, p), lerp(1090, 1050, p)
        img = glow(img, kx + 60, ky, 200, (255, 214, 110), 0.45 * p)

        def kf(lc):
            key_icon(lc, kx, ky, 1.1)
        img = lay_a(img, (0, Y0, W, 1400), kf)
    return img


def cage_scene(clk, t, inside, u):
    """inside = 'nora' or 'doctor'; u = how open the cage door is (1 open, 0 locked)"""
    img = lab_bg(clk).copy()
    img = glow(img, 330, 760, 520, (170, 220, 235), 0.12)
    xh = 630
    xf = xh + 130 * (1 - u) + 12 * u

    def back(lc):
        lc.rect(60, 700, 760, 1340, fill=(8, 14, 20, 140))
        person(lc, 330, 1334, 1.55, inside, 1, hands=[(255, 1000), (405, 1000)], mouth=0.1)
    img = lay_a(img, (0, Y0, W, 1400), back)

    def front(lc):
        bars_fg(lc, 60, 630, 700, 1340, 50)
        lc.line([(760, 700), (760, 1340)], BAR, 9)
        lc.rect(xh - 6, 690, xf + 6, 712, fill=RAIL, r=4)
        lc.rect(xh - 6, 1334, xf + 6, 1356, fill=RAIL, r=4)
        for i in range(3):
            lc.line([(xh + (xf - xh) * i / 2, 700), (xh + (xf - xh) * i / 2, 1340)], BAR, 9)
        if u < 0.05:
            lc.rect(xf - 22, 1018, xf + 22, 1076, fill=(214, 170, 70), out=(120, 90, 30), w=4, r=8)
            lc.ell(xf - 12, 984, xf + 12, 1030, out=(190, 196, 206), w=8)
        else:
            lc.rect(xf + 6, 1018, xf + 50, 1076, fill=(214, 170, 70), out=(120, 90, 30), w=4, r=8)
            lc.line([(xf + 14, 1018), (xf + 14, 984), (xf + 36, 968)], (190, 196, 206), 8)
        hx = xf + 26 if u < 0.05 else xf + 70
        if inside == "nora":
            person(lc, 975, 1334, 1.5, "mia", -1, hands=[(hx, 1048), None], mouth=0.0)
        else:
            person(lc, 1030, 1334, 1.25, "mia", -1, hands=None, mouth=0.0)
            person(lc, 915, 1334, 1.4, "nora", -1, hands=[(hx, 1048), None], mouth=0.0)
        lc.rect(xf + (8 if u < 0.05 else 52), 1040, xf + (46 if u < 0.05 else 90), 1054, fill=(240, 208, 100), r=3)
    img = lay_a(img, (0, Y0, W, 1400), front)
    if inside == "nora":
        img = put_tag(img, 200, 712, "NORA", ang=4 * math.sin(t * 2.2))
    else:
        img = put_tag(img, 220, 712, "DOCTOR", w=230, h=84, size=42, ang=4 * math.sin(t * 2.2))
    return img


def cages_people(clk, t, appear, open_p):
    img = lab_bg(clk).copy()
    xs, ys = (50, 390, 730), (672, 912, 1152)
    cw, ch = 300, 205
    for i in range(9):
        r_, c_ = divmod(i, 3)
        a = max(0.0, min(1.0, (appear - i * 0.06) / 0.25))
        if a <= 0.01:
            continue
        x0, y0 = xs[c_], ys[r_]
        op = max(0.0, min(1.0, (open_p - i * 0.09) / 0.2))

        def fn(lc, x0=x0, y0=y0, op=op):
            lc.rect(x0, y0, x0 + cw, y0 + ch, fill=(8, 14, 18, 255) if op < 0.5 else (14, 44, 32, 255),
                    out=(70, 82, 96, 255) if op < 0.5 else LAB_GREEN + (255,), w=3 if op < 0.5 else 5, r=6)
            person(lc, x0 + cw / 2, y0 + ch - 10, 0.40, "mia", 1, mouth=0.0)
            if op < 0.5:
                bars_fg(lc, x0 + 14, x0 + cw - 14, y0 + 8, y0 + ch - 12, 34, 6)
            else:
                lc.line([(x0 + cw - 80, y0 + 52), (x0 + cw - 62, y0 + 72), (x0 + cw - 28, y0 + 32)], LAB_GREEN, 10)
        img = lay_a(img, (x0 - 20, y0 - 20, x0 + cw + 20, y0 + ch + 30), fn, a)
    for i in range(9):
        r_, c_ = divmod(i, 3)
        a = max(0.0, min(1.0, (appear - i * 0.06 - 0.1) / 0.25))
        if a <= 0.01:
            continue
        lyr, cx = tag_img(str(i + 1), w=84, h=56, size=36, ang=5 * math.sin(t * 2.3 + i))
        img = comp(img, fade_layer(lyr, a), xs[c_] + cw / 2 - cx, ys[r_] + 14)
    return img


def door_open_base(clk):
    key = ("dooropen", clk)
    if key not in _k:
        c = C(backdrop(top=(10, 14, 24), mid=(36, 46, 58), bot=(8, 10, 16), vignette=0.55))
        c.rect(0, Y0, W, 1300, (58, 68, 82))
        for x in range(0, W, 180):
            c.line([(x, Y0), (x, 1300)], (46, 54, 66), 5)
        c.rect(0, 1300, W, Y1, (26, 30, 38))
        c.rect(0, 1294, W, 1306, (92, 102, 122))
        c.rect(400, 690, 800, 1300, (60, 100, 140), out=(60, 66, 80), w=8)           # the only door, wide open on the night
        c.rect(430, 720, 770, 1300, (84, 130, 176))
        c.rect(520, 706, 680, 762, (20, 80, 50), out=(70, 220, 140), w=4, r=8)
        c.text(600, 735, "EXIT", (F_HUD, 40), (170, 255, 205), "mm")
        im = c.done()
        hud7(im, clk)
        _k[key] = im
    return _k[key].copy()


STARTS = [(110, 0), (260, 0), (400, 0), (170, 0), (330, 0), (990, 0), (880, 0), (760, 0), (1010, 0)]


def walkout_pic(clk, t, p):
    img = door_open_base(clk)
    img = glow(img, 600, 1000, 420, (120, 180, 230), 0.25)

    def fn(lc):
        for i in range(8, -1, -1):
            x0 = STARTS[i][0]
            q = max(0.0, min(1.0, p * 1.35 - i * 0.07))
            if q >= 0.985:
                continue
            ph = t * 7 + i
            x = 600 + (x0 - 600) * (1 - q) * (1 - q) + 0
            s = 1.0 - 0.55 * q
            person(lc, x, 1300, s, "mia", 1 if x0 < 600 else -1, walk=ph, mouth=0.0)
    return lay_a(img, (0, Y0, W, 1400), fn)


def free_pic(clk, t):
    img = door_open_base(clk)
    img = glow(img, 600, 1000, 420, (120, 180, 230), 0.25)

    def fn(lc):
        person(lc, 410, 1334, 1.5, "nora", 1, hands=[(500, 1030), (560, 880)], mouth=0.25)
        person(lc, 770, 1334, 1.5, "mia", -1, hands=[(690, 1030), (620, 920)], mouth=0.0)
        vial(lc, 540, 790, 62, 130, 1.0, (60, 200, 130))
    img = lay_a(img, (0, Y0, W, 1400), fn)
    img = glow(img, 570, 860, 300, (50, 220, 140), 0.40 * (0.85 + 0.15 * math.sin(t * 5)))
    return img


def end_card(img, k, label="FOLLOW"):
    dark = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 0.86 * k)
    d = ImageDraw.Draw(dark, "RGBA")
    a = int(255 * k)
    wh = (240, 240, 248, a)
    d.text((W / 2, 720), "THE END", font=font(F_CAP, 210), fill=RED + (a,), anchor="mm")
    d.text((W / 2, 890), "A NEW STORY STARTS TOMORROW", font=font(F_HUD, 48), fill=wh, anchor="mm")
    d.rounded_rectangle([130, 1010, 950, 1120], radius=55, outline=wh, width=5)
    d.text((W / 2, 1065), label + " SO YOU DON'T MISS IT", font=font(F_HUD, 36), fill=wh, anchor="mm")
    return dark


def frame_fn(k):
    f = _frame(k)

    def g(t):
        return relabel(f(t), "HARBOR LAB")
    return g


def _frame(k):
    clk = CLK[k]
    D = SD_DUR.get(k, 4.0)
    T_ = lambda i, j=0: tm(k, i, j)

    if k == "s1":
        t_lock = T_(0, 2)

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

    if k == "s2":
        t_hand, t_so = T_(0, 2), T_(0, 6)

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

    if k == "s3":
        t_cure, t_the, t_glow = T_(0, 4), T_(0, 5), T_(0, 7)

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

    if k == "s4":
        t_one, t_hm = T_(0, 3), T_(0, 7)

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

    if k == "s5":
        t_sc, t_me, t_sw, t_turn, t_gr = T_(0, 4), T_(0, 5), T_(0, 7), T_(0, 9), T_(0, 10)

        def f(t):
            if t < t_sw:
                img = scanner_view(clk, t, min(1.0, t / max(0.5, t_sw) * 0.9))
                img = samples_chip(img, AMBER, 1.0)
                if t < t_sc:
                    img = chip(img, "THE DOCTOR", AMBER, ease((t - 0.04) / 0.1), 76, y=600)
                elif t < t_me:
                    img = chip(img, "THE SCANNER", AMBER, ease((t - t_sc) / 0.1), 76, y=600)
                else:
                    img = chip(img, "POINTED AT ME", RED, ease((t - t_me) / 0.1), 66, y=600)
            else:
                green = 1.0 if t >= t_turn else 0.0
                img = match_screen(clk, t, green, ease((t - t_gr) / 0.3) if t >= t_gr else 0.0)
                img = samples_chip(img, LAB_GREEN if t >= t_turn else AMBER, 1.0)
                if t < t_turn:
                    img = chip(img, "THE SCREEN", AMBER, ease((t - t_sw) / 0.1), 84, y=600)
                elif t < t_gr:
                    img = chip(img, "TURNS GREEN", GREEN, ease((t - t_turn) / 0.1), 84, y=600)
                else:
                    img = chip(img, "I'M A MATCH", GREEN, ease((t - t_gr) / 0.08), 90, y=600)
            return dust(img, t, 20)
        return f

    if k == "s6":
        t_bl, t_rd, t_cu, t_no = T_(0, 3), T_(0, 6), T_(0, 7), T_(0, 9)

        def f(t):
            fill = max(0.0, min(1.0, (t - 0.1) / max(0.3, t_bl - 0.1))) * 0.85
            green = 1.0 if t >= t_rd else 0.0
            img = lab_bg(clk).copy()
            img = cure_machine(img, 110, 690, 860, 650, t, fill, green, t >= t_rd, 0.5 + 0.5 * math.sin(t * 6))
            if t < t_rd:
                img = samples_chip(img, AMBER, 1.0)
                img = chip(img, "I GAVE MY BLOOD", RED, ease((t - 0.04) / 0.1), 66, y=600)
            elif t < t_no:
                img = chip(img, "THE CURE IS READY", GREEN, ease((t - t_rd) / 0.1), 60, y=600)
            else:
                img = chip(img, "NORA WOULD LIVE", GREEN, ease((t - t_no) / 0.1), 64, y=600)
            return dust(img, t, 20)
        return f

    if k == "s7":
        t_i = T_(0, 5)

        def f(t):
            p = ease((t - t_i) / 0.6)
            img = key_scene(clk, t, p)
            img = zoomed(img, 640, 1040, 1.0 + 0.10 * ease(t / D))
            if t < t_i:
                img = chip(img, "HE WATCHES THE MACHINE", AMBER, ease((t - 0.04) / 0.1), 48, y=600)
            else:
                img = chip(img, "I TAKE HIS KEY", GREEN, ease((t - t_i) / 0.1), 72, y=600)
            return dust(img, t, 20)
        return f

    if k == "s8":
        t_we, t_lk = T_(0, 3), T_(0, 4)

        def f(t):
            if t < t_we:
                img = cage_scene(clk, t, "nora", ease((t - 0.1) / 0.35))
                img = chip(img, "I FREED NORA", GREEN, ease((t - 0.04) / 0.1), 76, y=600)
            else:
                img = cage_scene(clk, t, "doctor", 1.0 - ease((t - t_lk) / 0.15))
                img = chip(img, "WE LOCKED HIM IN HER CAGE", RED, ease((t - t_we) / 0.1), 46, y=600)
            img = zoomed(img, 640, 1010, 1.0 + 0.08 * ease(t / D))
            return dust(img, t, 20)
        return f

    if k == "s9":
        t_c, t_p, t_nv = T_(0, 3), T_(0, 6), T_(0, 9)

        def f(t):
            img = cages_people(clk, t, (t - t_c) + 0.1, 0.0)
            if t < t_c:
                img = chip(img, "BEHIND THE WALL", AMBER, ease((t - 0.04) / 0.1), 72, y=600)
            elif t < t_p:
                img = chip(img, "NINE MORE CAGES", AMBER, ease((t - t_c) / 0.1), 70, y=600)
            elif t < t_nv:
                img = chip(img, "NINE PEOPLE. ALIVE.", GREEN, ease((t - t_p) / 0.1), 60, y=600)
            else:
                img = chip(img, "NEVER LET OUT", RED, ease((t - t_nv) / 0.1), 72, y=600)
            return dust(img, t, 20)
        return f

    if k == "s10":
        t_nine = T_(0, 4)

        def f(t):
            if t < t_nine:
                img = cages_people(clk, t, 5.0, (t / max(0.5, t_nine)) * 1.1)
                img = chip(img, "I OPENED EVERY DOOR", GREEN, ease((t - 0.04) / 0.1), 60, y=600)
            else:
                img = walkout_pic(clk, t, ease((t - t_nine) / max(0.5, D - t_nine - 0.1)))
                img = chip(img, "THE NINE WALKED OUT", GREEN, ease((t - t_nine) / 0.1), 60, y=600)
            return dust(img, t, 20)
        return f

    if k == "s11":
        t_cu, t_fr, t_ov = T_(0, 3), T_(0, 5), T_(0, 8)

        def f(t):
            img = free_pic(clk, t)
            img = zoomed(img, 570, 1000, 1.0 + 0.10 * ease(t / 3.0))
            if t < t_cu:
                img = chip(img, "NORA", AMBER, ease((t - 0.04) / 0.1), 84, y=600)
            elif t < t_fr:
                img = chip(img, "THE CURE", GREEN, ease((t - t_cu) / 0.1), 84, y=600)
            elif t < t_ov:
                img = chip(img, "WE WERE FREE", GREEN, ease((t - t_fr) / 0.1), 72, y=600)
            else:
                img = chip(img, "IT WAS OVER", AMBER, ease((t - t_ov) / 0.1), 76, y=600)
            return dust(img, t, 20)
        return f

    raise KeyError(k)
