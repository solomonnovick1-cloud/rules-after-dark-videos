"""Blocky game-avatar look (own design: round-top block heads, plastic bevels, studded baseplate). No brand logos or copied avatars."""
import math, random
import cv2
import art3

OUT = "#1a1a2e"
SW = 6


def bevel(x, y, w, h, col, light, dark, rx=8, extra=""):
    """a plastic block: body, bright top/left edge, dark bottom edge, thin outline"""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{col}" stroke="{OUT}" stroke-width="{SW}" stroke-linejoin="round" {extra}/>'
            f'<rect x="{x+5}" y="{y+5}" width="{w-10}" height="{max(6,h*0.14):.0f}" rx="{max(2,rx-3)}" fill="{light}" opacity=".55"/>'
            f'<rect x="{x+5}" y="{y+h-max(8,h*0.12)-4:.0f}" width="{w-10}" height="{max(8,h*0.12):.0f}" rx="{max(2,rx-3)}" fill="{dark}" opacity=".35"/>'
            f'<rect x="{x+6}" y="{y+8}" width="{max(6,w*0.12):.0f}" height="{h-16}" rx="3" fill="#fff" opacity=".22"/>')


def worker_svg(pose):
    ang = 128 if pose else 62
    arm = bevel(84, 272, 46, 140, "#ffd24a", "#fff3a0", "#b07a00", 10)
    hammer = (f'<rect x="99" y="404" width="16" height="92" rx="6" fill="#8a5a2b" stroke="{OUT}" stroke-width="{SW}"/>'
              + bevel(56, 484, 92, 52, "#b8c2d6", "#ffffff", "#5b6784", 10))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="540" height="580" viewBox="0 0 540 580">
    <g transform="translate(120 0)">
      {bevel(152, 430, 54, 126, "#35b358", "#9ff0b0", "#12602a", 10)}{bevel(214, 430, 54, 126, "#35b358", "#9ff0b0", "#12602a", 10)}
      {bevel(290, 272, 46, 140, "#ffd24a", "#fff3a0", "#b07a00", 10)}
      {bevel(130, 268, 160, 170, "#ff8a1f", "#ffd0a0", "#a84a00", 12)}
      <rect x="160" y="276" width="20" height="154" rx="6" fill="#fff3b0" opacity=".9"/><rect x="240" y="276" width="20" height="154" rx="6" fill="#fff3b0" opacity=".9"/>
      <rect x="130" y="410" width="160" height="28" rx="8" fill="#3a2a1a" stroke="{OUT}" stroke-width="{SW}"/>
      <g transform="rotate({ang} 107 284)">{arm}{hammer}</g>
      <rect x="140" y="112" width="140" height="150" rx="40" fill="#ffd24a" stroke="{OUT}" stroke-width="{SW}"/>
      <rect x="152" y="124" width="22" height="120" rx="8" fill="#fff" opacity=".3"/>
      <ellipse cx="180" cy="186" rx="11" ry="17" fill="#15151f"/><ellipse cx="240" cy="186" rx="11" ry="17" fill="#15151f"/><circle cx="176" cy="180" r="4" fill="#fff"/><circle cx="236" cy="180" r="4" fill="#fff"/>
      <path d="M166 222 Q210 258 254 222" stroke="#15151f" stroke-width="8" fill="none" stroke-linecap="round"/>
      <path d="M132 136 Q132 58 210 58 Q288 58 288 136 Z" fill="#ff4a3a" stroke="{OUT}" stroke-width="{SW}" stroke-linejoin="round"/>
      <rect x="120" y="128" width="180" height="26" rx="12" fill="#d92f20" stroke="{OUT}" stroke-width="{SW}"/>
      <rect x="196" y="58" width="28" height="74" rx="8" fill="#ff7a68"/><ellipse cx="166" cy="92" rx="26" ry="12" fill="#fff" opacity=".5" transform="rotate(-26 166 92)"/>
    </g></svg>'''


def zombie_svg(pose, tone=0):
    skin, shirt = [("#7bd36a", "#3b9a8e"), ("#8fd8a8", "#7a4aa0"), ("#b4d65a", "#a0452c")][tone % 3]
    la, lb = (16, -14) if pose == 0 else (-14, 16)
    lift = 0 if pose == 0 else 6
    legcol = "#2b4a82"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="560" height="580" viewBox="0 0 560 580">
      <g transform="rotate({la} 178 440)">{bevel(152, 430, 54, 126, legcol, "#8fb0f0", "#0f2048", 10)}</g>
      <g transform="rotate({lb} 242 440)">{bevel(214, 430, 54, 126, legcol, "#8fb0f0", "#0f2048", 10)}</g>
      <g transform="translate(0 {-lift})">{bevel(280, 372, 210, 44, skin, "#d8ffd0", "#2f7a2a", 10)}</g>
      <path d="M126 276 L294 276 L294 440 L270 424 L252 446 L228 420 L204 448 L182 422 L158 446 L134 424 L126 440 Z" fill="{shirt}" stroke="{OUT}" stroke-width="{SW}" stroke-linejoin="round"/>
      <rect x="136" y="284" width="20" height="134" rx="6" fill="#fff" opacity=".2"/>
      <path d="M170 300 L200 360 L232 300 Z" fill="{skin}" opacity=".85"/><path d="M236 380 l36 8 l-24 26 Z" fill="#0f2d2a" opacity=".5"/>
      <g transform="translate(0 {-lift})">{bevel(280, 320, 210, 44, skin, "#d8ffd0", "#2f7a2a", 10)}{bevel(280, 320, 70, 44, shirt, "#ffffff", "#000000", 10)}</g>
      <g transform="rotate(7 210 190)">
        <rect x="134" y="108" width="152" height="154" rx="40" fill="{skin}" stroke="{OUT}" stroke-width="{SW}"/>
        <rect x="146" y="120" width="22" height="120" rx="8" fill="#fff" opacity=".28"/>
        <path d="M132 124 L156 78 L186 112 L214 66 L244 110 L272 74 L290 126 Z" fill="#1d3a22" stroke="{OUT}" stroke-width="{SW}" stroke-linejoin="round"/>
        <rect x="170" y="168" width="30" height="40" rx="8" fill="#fff" stroke="{OUT}" stroke-width="4"/><circle cx="188" cy="190" r="12" fill="#e01818"/><circle cx="190" cy="190" r="6" fill="#200"/>
        <rect x="226" y="172" width="26" height="34" rx="8" fill="#fff" stroke="{OUT}" stroke-width="4"/><circle cx="242" cy="190" r="10" fill="#e01818"/><circle cx="244" cy="190" r="5" fill="#200"/>
        <path d="M160 226 Q210 244 262 224 L256 258 Q210 270 166 258 Z" fill="#2a0810" stroke="{OUT}" stroke-width="4" stroke-linejoin="round"/>
        <path d="M172 232 l10 18 l10 -18 M198 238 l10 18 l10 -18 M226 236 l10 18 l10 -18" fill="#fff" stroke="#fff" stroke-width="3"/>
      </g></svg>'''


def fence_svg():
    posts = "".join(bevel(x, 80, 52, 220, "#c8883a", "#ffd9a0", "#6a3d10", 6) for x in (6, 84, 162))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="220" height="310" viewBox="0 0 220 310">{posts}
      {bevel(0, 126, 220, 30, "#a8692a", "#f0c080", "#5a3010", 6)}{bevel(0, 210, 220, 30, "#a8692a", "#f0c080", "#5a3010", 6)}
      {''.join(f'<ellipse cx="{x+26}" cy="62" rx="22" ry="9" fill="#e0a05a" stroke="{OUT}" stroke-width="4"/>' for x in (6, 84, 162))}</svg>'''


def gate_svg():
    stripes = "".join(f'<path d="M{x} 40 l22 0 l-22 36 l-22 0 Z" fill="#ffd21f"/>' for x in range(26, 210, 44))
    bars = "".join(bevel(40 + i * 40, 90, 20, 200, "#7a869e", "#d0d8ea", "#2a3248", 4) for i in range(4))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="220" height="310" viewBox="0 0 220 310">
      {bevel(14, 28, 192, 276, "#b4bed4", "#ffffff", "#4a5470", 14)}<g opacity=".95">{stripes}</g>{bars}
      {bevel(14, 150, 192, 26, "#5b667f", "#aab4cc", "#1a2236", 6)}{bevel(14, 236, 192, 26, "#5b667f", "#aab4cc", "#1a2236", 6)}
      {''.join(f'<circle cx="{x}" cy="{y}" r="7" fill="#e9eefb" stroke="{OUT}" stroke-width="3"/>' for x in (34, 186) for y in (62, 163, 249, 290))}</svg>'''


def tower_svg():
    def blk(x, y, col, l, d):
        return bevel(x, y, 64, 64, col, l, d, 8) + f'<rect x="{x+10}" y="{y-8}" width="44" height="12" rx="6" fill="{col}" stroke="{OUT}" stroke-width="4"/>'
    cols = [("#e8b24a", "#fff0b0", "#8a5a10"), ("#d6483c", "#ffb0a8", "#701810")]
    pil = ""
    for j in range(6):
        c = cols[j % 2]
        pil += blk(60, 630 - j * 64, *c) + blk(236, 630 - j * 64, *c)
    top = 630 - 5 * 64
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="700" viewBox="0 0 360 700">{pil}
      {bevel(30, top - 52, 300, 46, "#8a5a2b", "#e0b078", "#3a2008", 8)}
      {bevel(36, top - 130, 22, 84, "#8a5a2b", "#e0b078", "#3a2008", 6)}{bevel(302, top - 130, 22, 84, "#8a5a2b", "#e0b078", "#3a2008", 6)}
      <path d="M20 {top-128} L180 {top-236} L340 {top-128} Z" fill="#3d6be0" stroke="{OUT}" stroke-width="{SW}" stroke-linejoin="round"/>
      {bevel(14, top - 140, 332, 24, "#2a4cb0", "#8aa8ff", "#0c1c5a", 8)}</svg>'''


def build_sprites():
    import numpy as np
    sp = {}
    for pose in (0, 1):
        sp[f"worker{pose}"] = (worker_svg(pose), 540, 580)
        for tone in (0, 1, 2):
            sp[f"zombie{pose}_{tone}"] = (zombie_svg(pose, tone), 560, 580)
    sp["fence"] = (fence_svg(), 220, 310)
    sp["gate"] = (gate_svg(), 220, 310)
    sp["tower"] = (tower_svg(), 360, 700)
    out = {}
    for k, (svg, w, h) in sp.items():
        art3.render(svg, w * 2, h * 2, f"K_{k}")
        out[k] = cv2.resize(art3.load(f"K_{k}"), (w, h), interpolation=cv2.INTER_AREA)
    return out


def bg_svg(GY):
    W, H = 1080, 1920
    rng = random.Random(9)
    stars = "".join(f'<rect x="{rng.randrange(W)}" y="{rng.randrange(40, 700)}" width="{s}" height="{s}" fill="#fff" opacity="{o}"/>' for s, o in ((rng.choice([4, 6, 8]), rng.choice([.6, .9])) for _ in range(70)))
    clouds = ""
    for (x, y) in [(90, 640), (560, 540), (840, 760)]:
        clouds += f'<rect x="{x}" y="{y}" width="190" height="46" rx="22" fill="#cfe0ff" opacity=".35"/><rect x="{x+34}" y="{y-34}" width="110" height="46" rx="22" fill="#cfe0ff" opacity=".35"/>'
    steps = ""
    for i, (x, h) in enumerate([(0, 120), (110, 190), (230, 150), (340, 240), (470, 170), (590, 220), (710, 150), (820, 260), (950, 180)]):
        steps += f'<rect x="{x}" y="{GY-h}" width="116" height="{h}" fill="{"#2a5a9a" if i%2 else "#2f66ac"}"/><rect x="{x}" y="{GY-h}" width="116" height="14" fill="#4f8ad0"/>'
    trees = ""
    for x in (60, 330, 700):
        trees += f'<rect x="{x+22}" y="{GY-120}" width="26" height="120" fill="#7a4a22" stroke="{OUT}" stroke-width="4"/><rect x="{x-10}" y="{GY-230}" width="90" height="80" rx="10" fill="#35b358" stroke="{OUT}" stroke-width="4"/><rect x="{x+4}" y="{GY-290}" width="62" height="70" rx="10" fill="#4cd06c" stroke="{OUT}" stroke-width="4"/>'
    studs = ""
    row = 0
    y = GY + 34
    while y < H + 40:
        off = 0 if row % 2 == 0 else 42
        for x in range(-42 + off, W + 42, 84):
            studs += f'<ellipse cx="{x+42}" cy="{y+6}" rx="30" ry="12" fill="#1f8f3e"/><ellipse cx="{x+42}" cy="{y}" rx="30" ry="12" fill="#5fe083" stroke="#188032" stroke-width="3"/>'
        y += 38; row += 1
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>
      <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101c5e"/><stop offset=".45" stop-color="#2f62d0"/><stop offset=".7" stop-color="#ff9e5a"/></linearGradient>
      <linearGradient id="gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#46d06a"/><stop offset="1" stop-color="#1a7a38"/></linearGradient></defs>
      <rect width="{W}" height="{H}" fill="url(#sky)"/>{stars}
      <rect x="720" y="760" width="190" height="190" rx="26" fill="#fff6cf" stroke="#ffe08a" stroke-width="10"/><rect x="750" y="790" width="40" height="40" fill="#f0e2b0"/><rect x="830" y="870" width="30" height="30" fill="#f0e2b0"/>
      {clouds}{steps}{trees}
      <rect x="0" y="{GY}" width="{W}" height="{H-GY}" fill="url(#gr)"/><rect x="0" y="{GY}" width="{W}" height="14" fill="#8cf0a4"/>{studs}</svg>'''


def build_bg(GY):
    art3.render(bg_svg(GY), 1080, 1920, "K_bg")
    return art3.load("K_bg")[..., :3].copy()
