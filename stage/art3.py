"""Vector art for trial 3, round 3: three illustrated looks (G glossy game cartoon, C comic book, P paper-cut diorama).
SVG is drawn here and rendered once to PNG with rsvg-convert; frames are composited from the PNGs."""
import os, subprocess, math, random
import numpy as np, cv2

ART = "/home/claude/work/art"
os.makedirs(ART, exist_ok=True)

MODES = {
    "G": dict(glossy=True, oc="#2a1430", ow=7, hs=1.0),
    "C": dict(glossy=False, oc="#000000", ow=11, hs=0.9),
    "P": dict(glossy=False, oc="", ow=0, hs=1.12),
}


def render(svg, w, h, name):
    path = f"{ART}/{name}.png"
    tag = os.getpid()
    sp = f"{ART}/{name}.{tag}.svg"
    tmp = f"{ART}/{name}.{tag}.tmp.png"
    open(sp, "w").write(svg)
    subprocess.run(["rsvg-convert", "-w", str(w), "-h", str(h), "-o", tmp, sp], check=True)
    os.replace(tmp, path)
    os.remove(sp)
    return path


def load(name):
    return cv2.imread(f"{ART}/{name}.png", cv2.IMREAD_UNCHANGED)


def _stroke(m, extra="", sw=None):
    if not m["ow"]:
        return extra
    w = sw if sw else m["ow"]
    return f'stroke="{m["oc"]}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}'


def _grad(m, gid, c1, c2, horizontal=False):
    """returns (defs, fill) for a part colour: gradient when glossy, flat colour otherwise"""
    if m["glossy"]:
        x2, y2 = ("1", "0") if horizontal else ("0", "1")
        return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>', f"url(#{gid})")
    return ("", c1)


# ---------------------------------------------------------------- hero worker (faces left), canvas 540 x 580
def worker_svg(mode, pose):
    m = MODES[mode]
    S = lambda e="", sw=None: _stroke(m, e, sw)
    hr = 80 * m["hs"]
    defs = ""; F = {}
    for k, (a, b) in dict(skin=("#ffd2a0", "#e9a56e"), vest=("#ffa43a", "#e86a10"), pants=("#5a72d6", "#34469c"), hat=("#ffe14d", "#f2b000"), sleeve=("#7a8be0", "#4c5db8")).items():
        d, f = _grad(m, k, a, b); defs += d; F[k] = f
    ang = 128 if pose else 62
    hand_hammer = f'''<g transform="rotate({ang} 135 322)">
      <rect x="127" y="432" width="16" height="118" rx="7" fill="#8a5a2b" {S()}/>
      <rect x="92" y="528" width="92" height="52" rx="12" fill="#aeb6c8" {S()}/>
      <rect x="100" y="534" width="14" height="40" rx="6" fill="#ffffff" opacity=".55"/>
      <rect x="116" y="318" width="40" height="124" rx="20" fill="{F['sleeve']}" {S()}/>
      <circle cx="136" cy="440" r="24" fill="{F['skin']}" {S()}/>
    </g>'''
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="540" height="580" viewBox="0 0 540 580"><defs>{defs}</defs>
    <g transform="translate(120 0)">
      <ellipse cx="170" cy="558" rx="38" ry="18" fill="#4a2c1a" {S()}/><ellipse cx="250" cy="558" rx="38" ry="18" fill="#4a2c1a" {S()}/>
      <rect x="146" y="440" width="46" height="116" rx="14" fill="{F['pants']}" {S()}/><rect x="228" y="440" width="46" height="116" rx="14" fill="{F['pants']}" {S()}/>
      <rect x="296" y="318" width="40" height="124" rx="20" fill="{F['sleeve']}" {S()}/><circle cx="316" cy="446" r="24" fill="{F['skin']}" {S()}/>
      <rect x="118" y="292" width="184" height="180" rx="44" fill="{F['vest']}" {S()}/>
      <rect x="158" y="302" width="18" height="160" rx="6" fill="#fff3b0" opacity=".92"/><rect x="244" y="302" width="18" height="160" rx="6" fill="#fff3b0" opacity=".92"/>
      <rect x="118" y="440" width="184" height="32" rx="14" fill="#5b3a1e" {S()}/><rect x="195" y="444" width="30" height="24" rx="6" fill="#ffd21f"/>
      {hand_hammer}
      <circle cx="{210-hr}" cy="222" r="17" fill="{F['skin']}" {S()}/><circle cx="{210+hr}" cy="222" r="17" fill="{F['skin']}" {S()}/>
      <circle cx="210" cy="218" r="{hr}" fill="{F['skin']}" {S()}/>
      <ellipse cx="176" cy="212" rx="17" ry="20" fill="#fff" {S(sw=4)}/><ellipse cx="244" cy="212" rx="17" ry="20" fill="#fff" {S(sw=4)}/>
      <circle cx="171" cy="214" r="9" fill="#1a1020"/><circle cx="239" cy="214" r="9" fill="#1a1020"/><circle cx="168" cy="210" r="3" fill="#fff"/><circle cx="236" cy="210" r="3" fill="#fff"/>
      <path d="M152 186 L196 196" stroke="#4a2c1a" stroke-width="9" stroke-linecap="round"/><path d="M268 186 L224 196" stroke="#4a2c1a" stroke-width="9" stroke-linecap="round"/>
      <ellipse cx="210" cy="242" rx="15" ry="12" fill="#f0a878" {S(sw=3)}/>
      <path d="M166 258 Q188 246 210 258 Q232 246 254 258 Q232 284 210 272 Q188 284 166 258 Z" fill="#5a3418" {S(sw=4)}/>
      <path d="M124 196 Q124 98 210 98 Q296 98 296 196 Z" fill="{F['hat']}" {S()}/>
      <rect x="108" y="184" width="204" height="26" rx="13" fill="{'#d99a00' if m['glossy'] else '#f2b000'}" {S()}/>
      <rect x="196" y="98" width="28" height="88" rx="8" fill="{'#f2b000' if m['glossy'] else '#e6a400'}"/>
      <ellipse cx="164" cy="128" rx="26" ry="12" fill="#fff" opacity=".45" transform="rotate(-24 164 128)"/>
    </g></svg>'''
    return svg


# ---------------------------------------------------------------- zombie (faces right), canvas 560 x 580
def zombie_svg(mode, pose, tone=0):
    m = MODES[mode]
    S = lambda e="", sw=None: _stroke(m, e, sw)
    hr = 86 * m["hs"]
    greens = [("#a3dc6a", "#5ea03a"), ("#8fd0a0", "#4a9a7a"), ("#b6d46a", "#76982f")][tone % 3]
    defs = ""; F = {}
    for k, (a, b) in dict(skin=greens, shirt=("#3fc0b6", "#1f8280"), pants=("#6a52a8", "#3c2c72")).items():
        d, f = _grad(m, k, a, b); defs += d; F[k] = f
    la, lb = (16, -14) if pose == 0 else (-14, 16)
    arm_lift = 0 if pose == 0 else 5
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="560" height="580" viewBox="0 0 560 580"><defs>{defs}</defs>
      <g transform="rotate({la} 170 452)"><rect x="146" y="440" width="46" height="116" rx="14" fill="{F['pants']}" {S()}/><ellipse cx="176" cy="558" rx="42" ry="16" fill="#2e5a3a" {S()}/></g>
      <g transform="rotate({lb} 250 452)"><rect x="228" y="440" width="46" height="116" rx="14" fill="{F['pants']}" {S()}/><ellipse cx="256" cy="558" rx="42" ry="16" fill="#2e5a3a" {S()}/></g>
      <g transform="translate(0 {-arm_lift})"><rect x="250" y="378" width="230" height="34" rx="17" fill="{F['skin']}" {S()}/><circle cx="486" cy="396" r="24" fill="{F['skin']}" {S()}/>
        <path d="M500 380 l22 -6 M504 394 l24 0 M500 408 l22 6" stroke="{F['skin']}" stroke-width="12" stroke-linecap="round"/></g>
      <path d="M118 296 Q210 276 302 296 L306 462 L286 452 L270 478 L246 450 L222 480 L196 448 L170 478 L150 450 L124 470 Z" fill="{F['shirt']}" {S()}/>
      <path d="M170 300 L196 346 L224 300 Z" fill="{greens[1]}" opacity=".9"/><path d="M146 380 l30 14 l-18 22 Z" fill="#14625f" opacity=".85"/><path d="M236 396 l34 8 l-22 24 Z" fill="#14625f" opacity=".85"/>
      <g transform="translate(0 {-arm_lift})"><rect x="262" y="330" width="230" height="36" rx="18" fill="{F['skin']}" {S()}/><rect x="262" y="330" width="62" height="36" rx="14" fill="{F['shirt']}" {S()}/>
        <circle cx="498" cy="348" r="25" fill="{F['skin']}" {S()}/><path d="M512 332 l22 -6 M516 346 l24 0 M512 360 l22 6" stroke="{F['skin']}" stroke-width="12" stroke-linecap="round"/></g>
      <g transform="rotate(7 225 215)">
        <path d="M150 150 L170 100 L196 142 L220 86 L242 140 L268 96 L282 150 Z" fill="#3a5a2a" {S()}/>
        <circle cx="225" cy="218" r="{hr}" fill="{F['skin']}" {S()}/>
        <ellipse cx="178" cy="182" rx="24" ry="16" fill="{greens[1]}" opacity=".55"/><ellipse cx="270" cy="250" rx="22" ry="14" fill="{greens[1]}" opacity=".5"/>
        <ellipse cx="252" cy="206" rx="27" ry="31" fill="#fff" {S(sw=4)}/><circle cx="260" cy="210" r="14" fill="#d41a1a"/><circle cx="262" cy="210" r="7" fill="#150808"/><circle cx="256" cy="203" r="4" fill="#fff"/>
        <ellipse cx="192" cy="214" rx="18" ry="21" fill="#fff" {S(sw=4)}/><circle cx="198" cy="218" r="8" fill="#150808"/>
        <path d="M170 186 L214 196" stroke="#1f3a14" stroke-width="9" stroke-linecap="round"/><path d="M228 180 L280 190" stroke="#1f3a14" stroke-width="9" stroke-linecap="round"/>
        <path d="M168 262 Q226 296 288 258 Q262 300 226 300 Q190 300 168 262 Z" fill="#3a0a14" {S(sw=4)}/>
        <path d="M188 272 l8 14 l8 -14 M214 280 l8 14 l8 -14 M240 276 l8 14 l8 -14" fill="#fff" stroke="#fff" stroke-width="3"/>
        <path d="M296 120 l-30 30 M284 126 l-8 -10 M274 138 l-10 -8" stroke="#1f3a14" stroke-width="5" fill="none"/>
      </g></svg>'''
    return svg


# ---------------------------------------------------------------- props
def fence_svg(mode):
    m = MODES[mode]
    S = lambda e="", sw=None: _stroke(m, e, sw)
    wood = ("#c68642", "#8a5a2b")
    defs, f = _grad(m, "wood", *wood, horizontal=True)
    posts = ""
    for i, x in enumerate((6, 76, 146)):
        h = 250 - (i % 2) * 24
        posts += f'<path d="M{x} 300 L{x} {300-h+34} L{x+30} {300-h} L{x+60} {300-h+34} L{x+60} 300 Z" fill="{f}" {S()}/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="220" height="310" viewBox="0 0 220 310"><defs>{defs}</defs>{posts}
      <rect x="0" y="130" width="214" height="26" rx="8" fill="{f}" {S()}/><rect x="0" y="212" width="214" height="26" rx="8" fill="{f}" {S()}/>
      <circle cx="30" cy="143" r="5" fill="#2a1a0a"/><circle cx="106" cy="143" r="5" fill="#2a1a0a"/><circle cx="182" cy="143" r="5" fill="#2a1a0a"/></svg>'''


def gate_svg(mode):
    m = MODES[mode]
    S = lambda e="", sw=None: _stroke(m, e, sw)
    defs, f = _grad(m, "st", "#cfd8ea", "#7d8aa6", horizontal=True)
    bars = "".join(f'<rect x="{40+i*38}" y="46" width="18" height="236" rx="6" fill="#59647f" {S()}/>' for i in range(4))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="220" height="310" viewBox="0 0 220 310"><defs>{defs}</defs>
      <rect x="16" y="30" width="188" height="272" rx="20" fill="{f}" {S()}/>{bars}
      <rect x="16" y="110" width="188" height="24" rx="8" fill="#59647f" {S()}/><rect x="16" y="200" width="188" height="24" rx="8" fill="#59647f" {S()}/>
      {''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="#e9eefb"/>' for x in (34, 186) for y in (50, 122, 212, 284))}
      <path d="M16 30 L40 -2 L64 30 M156 30 L180 -2 L204 30" fill="{f}" {S()}/>
      <rect x="22" y="40" width="14" height="250" rx="6" fill="#fff" opacity=".35"/></svg>'''


def tower_svg(mode):
    m = MODES[mode]
    S = lambda e="", sw=None: _stroke(m, e, sw)
    defs, f = _grad(m, "tw", "#c68642", "#8a5a2b", horizontal=True)
    defr, fr = _grad(m, "rf", "#ec5a4a", "#a82424", horizontal=True)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="700" viewBox="0 0 360 700"><defs>{defs}{defr}</defs>
      <path d="M70 640 L110 250 M290 640 L250 250" stroke="#2a1a0a" stroke-width="44" stroke-linecap="round" fill="none"/>
      <path d="M70 640 L110 250 M290 640 L250 250" stroke="{f}" stroke-width="30" stroke-linecap="round" fill="none"/>
      <path d="M92 470 L268 380 M92 380 L268 470 M84 560 L276 470 M84 470 L276 560" stroke="#2a1a0a" stroke-width="22" stroke-linecap="round"/>
      <path d="M92 470 L268 380 M92 380 L268 470 M84 560 L276 470 M84 470 L276 560" stroke="{f}" stroke-width="12" stroke-linecap="round"/>
      <rect x="34" y="236" width="292" height="40" rx="10" fill="{f}" {S()}/>
      <rect x="40" y="130" width="14" height="110" fill="{f}" {S()}/><rect x="306" y="130" width="14" height="110" fill="{f}" {S()}/>
      <rect x="40" y="170" width="280" height="16" rx="6" fill="{f}" {S()}/>
      <path d="M14 130 L180 20 L346 130 Z" fill="{fr}" {S()}/><rect x="14" y="120" width="332" height="22" rx="8" fill="#7a1818" {S()}/>
      <circle cx="180" cy="196" r="9" fill="#ffe36a"/><rect x="170" y="190" width="20" height="40" rx="8" fill="#ffd21f" opacity=".0"/></svg>'''


def coin_svg(mode):
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 120 120"><circle cx="60" cy="60" r="52" fill="#ffd21f" stroke="#b07a00" stroke-width="8"/><circle cx="60" cy="60" r="38" fill="none" stroke="#e0a800" stroke-width="5"/><text x="60" y="80" font-family="DejaVu Sans" font-weight="bold" font-size="56" text-anchor="middle" fill="#b07a00">$</text><ellipse cx="42" cy="36" rx="18" ry="8" fill="#fff" opacity=".55" transform="rotate(-30 42 36)"/></svg>'''


# ---------------------------------------------------------------- post-process for the flat looks
def halftone(arr, strength=0.42, cell=11):
    """comic shading: black dots, bigger toward the lower right of the sprite"""
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ramp = np.clip((xx / w * 0.5 + yy / h * 0.9 - 0.45) * 1.8, 0, 1)
    u = (xx + yy) / 1.4142; v = (xx - yy) / 1.4142
    du = (u % cell) - cell / 2; dv = (v % cell) - cell / 2
    r = ramp * cell * 0.62
    dot = (np.sqrt(du * du + dv * dv) < r) & (arr[..., 3] > 200)
    out = arr.copy()
    for c in range(3):
        out[..., c] = np.where(dot, (out[..., c] * (1 - strength)).astype(np.uint8), out[..., c])
    return out


def paperize(arr, border=10):
    """paper cut-out: white paper edge around the shape and a faint grain"""
    a = arr[..., 3]
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (border * 2 + 1, border * 2 + 1))
    big = cv2.dilate(a, k)
    out = np.zeros_like(arr)
    out[..., :3] = (244, 238, 224)
    out[..., 3] = big
    # shape on top
    al = (a.astype(np.float32) / 255)[..., None]
    out[..., :3] = (out[..., :3] * (1 - al) + arr[..., :3] * al).astype(np.uint8)
    rng = np.random.default_rng(5)
    g = cv2.GaussianBlur(rng.normal(0, 1, a.shape).astype(np.float32), (0, 0), 1.3) * 9
    for c in range(3):
        out[..., c] = np.clip(out[..., c].astype(np.float32) + g, 0, 255).astype(np.uint8)
    return out


def build_sprites(mode):
    """render every sprite of one look; returns dict name -> BGRA array"""
    if mode == "K":
        import art3k
        return art3k.build_sprites()
    sp = {}
    for pose in (0, 1):
        sp[f"worker{pose}"] = (worker_svg(mode, pose), 540, 580)
        for tone in (0, 1, 2):
            sp[f"zombie{pose}_{tone}"] = (zombie_svg(mode, pose, tone), 560, 580)
    sp["fence"] = (fence_svg(mode), 220, 310)
    sp["gate"] = (gate_svg(mode), 220, 310)
    sp["tower"] = (tower_svg(mode), 360, 700)
    out = {}
    for k, (svg, w, h) in sp.items():
        render(svg, w * 2, h * 2, f"{mode}_{k}")
        a = load(f"{mode}_{k}")
        a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
        if mode == "C" and k.startswith(("worker", "zombie")):
            a = halftone(a)
        if mode == "P":
            a = paperize(a, 9 if k.startswith(("worker", "zombie")) else 7)
        out[k] = a
    render(coin_svg(mode), 240, 240, f"{mode}_coin"); out["coin"] = cv2.resize(load(f"{mode}_coin"), (120, 120), interpolation=cv2.INTER_AREA)
    return out


# ---------------------------------------------------------------- backgrounds (1080 x 1920)
def bg_svg(mode, GY):
    W, H = 1080, 1920
    rng = random.Random(21)
    if mode == "G":
        stars = "".join(f'<circle cx="{rng.randrange(W)}" cy="{rng.randrange(40, 900)}" r="{rng.choice([1.6,2.4,3.2])}" fill="#fff" opacity="{rng.choice([.5,.8,1])}"/>' for _ in range(110))
        hills = lambda y0, amp, col, ph: "M0 %d " % (y0) + " ".join(f"L{x} {y0 - amp*abs(math.sin(x*0.006+ph)) - amp*0.5*abs(math.sin(x*0.017+ph*2)):.0f}" for x in range(0, W + 40, 40)) + f" L{W} {H} L0 {H} Z"
        tufts = "".join(f'<path d="M{x} {GY+4} l7 -26 l7 26 M{x+14} {GY+4} l5 -20 l7 20" stroke="#5fbf5a" stroke-width="5" fill="none" stroke-linecap="round"/>' for x in range(0, W, 46))
        dots = "".join(f'<circle cx="{rng.randrange(W)}" cy="{rng.randrange(GY+40, H)}" r="{rng.choice([3,5,8])}" fill="#1b3a26" opacity=".6"/>' for _ in range(120))
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#150a35"/><stop offset=".42" stop-color="#5b2a82"/><stop offset=".62" stop-color="#e2557a"/><stop offset=".7" stop-color="#ff9a52"/></linearGradient>
        <radialGradient id="moon" cx=".5" cy=".5" r=".5"><stop offset=".55" stop-color="#fff6d6" stop-opacity="1"/><stop offset=".62" stop-color="#ffe9a8" stop-opacity=".5"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient>
        <linearGradient id="grd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3f8a45"/><stop offset=".12" stop-color="#2a5e34"/><stop offset="1" stop-color="#0e2418"/></linearGradient></defs>
        <rect width="{W}" height="{H}" fill="url(#sky)"/>{stars}
        <circle cx="800" cy="900" r="330" fill="url(#moon)"/><circle cx="800" cy="900" r="170" fill="#fff4cf"/><circle cx="745" cy="860" r="30" fill="#f0e2b0"/><circle cx="850" cy="940" r="22" fill="#f0e2b0"/><circle cx="790" cy="975" r="14" fill="#f0e2b0"/>
        <path d="{hills(GY-120, 170, '', 1.0)}" fill="#3a2060"/><path d="{hills(GY-40, 130, '', 3.0)}" fill="#25143f"/>
        <path d="M120 {GY-70} l0 -160 M96 {GY-190} l24 20 l24 -34 M120 {GY-150} l-30 -30" stroke="#120a22" stroke-width="12" fill="none" stroke-linecap="round"/>
        <rect x="0" y="{GY}" width="{W}" height="{H-GY}" fill="url(#grd)"/>{tufts}{dots}
        <rect x="0" y="{GY+4}" width="{W}" height="10" fill="#7fd36a" opacity=".5"/></svg>'''
    if mode == "C":
        rays = ""
        cx, cy = 760, GY - 260
        n = 28
        for i in range(n):
            a0 = i * 2 * math.pi / n; a1 = (i + 1) * 2 * math.pi / n
            col = "#ffd23f" if i % 2 == 0 else "#ff8a1f"
            rays += f'<path d="M{cx} {cy} L{cx+2400*math.cos(a0):.0f} {cy+2400*math.sin(a0):.0f} L{cx+2400*math.cos(a1):.0f} {cy+2400*math.sin(a1):.0f} Z" fill="{col}"/>'
        trees = f'<path d="M0 {GY} L0 {GY-90} L40 {GY-70} L60 {GY-210} L80 {GY-70} L130 {GY-120} L150 {GY} Z M900 {GY} L920 {GY-150} L960 {GY-120} L990 {GY-260} L1020 {GY-130} L1080 {GY-160} L1080 {GY} Z M330 {GY} L360 {GY-60} L420 {GY-30} L450 {GY} Z" fill="#000"/>'
        ink = "".join(f'<path d="M{x} {GY+30} l-40 70 M{x+16} {GY+30} l-30 52" stroke="#000" stroke-width="7" stroke-linecap="round"/>' for x in range(30, W, 90))
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>
        <pattern id="ht" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="11" cy="11" r="5" fill="#b3261e" opacity=".55"/></pattern>
        <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient>
        <mask id="mk"><rect width="{W}" height="{GY}" fill="url(#fade)"/></mask>
        <linearGradient id="dk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14091e" stop-opacity=".92"/><stop offset=".7" stop-color="#14091e" stop-opacity=".6"/><stop offset="1" stop-color="#14091e" stop-opacity="0"/></linearGradient></defs>
        <rect width="{W}" height="{H}" fill="#ffb02e"/>{rays}
        <rect width="{W}" height="{GY}" fill="url(#ht)" mask="url(#mk)"/>
        <circle cx="{cx}" cy="{cy}" r="170" fill="#fff3b8" stroke="#000" stroke-width="12"/>
        {trees}
        <rect x="0" y="{GY}" width="{W}" height="{H-GY}" fill="#2b1a3a"/><rect x="0" y="{GY}" width="{W}" height="16" fill="#000"/>
        <rect x="0" y="{GY+16}" width="{W}" height="26" fill="#ff5a3c"/>{ink}
        <rect width="{W}" height="760" fill="url(#dk)"/>
        <rect x="14" y="14" width="{W-28}" height="{H-28}" fill="none" stroke="#000" stroke-width="20"/></svg>'''
    # P: paper diorama
    layers = ""
    cols = ["#31457a", "#26386a", "#1c2d58", "#14224a", "#0d1836"]
    for i, c in enumerate(cols):
        y0 = GY - 560 + i * 120
        pts = " ".join(f"L{x} {y0 - 70*abs(math.sin(x*0.005+i*1.7)) - 38*abs(math.sin(x*0.013+i)):.0f}" for x in range(0, W + 30, 30))
        layers += f'<path d="M0 {y0} {pts} L{W} {H} L0 {H} Z" fill="{c}" filter="url(#sh)"/>'
        # fog band between layers
        layers += f'<rect x="0" y="{y0-50}" width="{W}" height="90" fill="#9fb4e8" opacity=".10" filter="url(#bl)"/>'
    stars = "".join(f'<path d="M{x} {y-9} l3 6 l6 3 l-6 3 l-3 6 l-3 -6 l-6 -3 l6 -3 Z" fill="#f6efd8" opacity="{rng.choice([.6,.9])}"/>' for x, y in ((rng.randrange(W), rng.randrange(40, 820)) for _ in range(60)))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>
      <filter id="sh" x="-5%" y="-30%" width="110%" height="160%"><feDropShadow dx="0" dy="-10" stdDeviation="10" flood-color="#000" flood-opacity=".55"/></filter>
      <filter id="bl"><feGaussianBlur stdDeviation="24"/></filter>
      <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 .35 0"/></filter>
      <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1230"/><stop offset=".6" stop-color="#2b3f78"/><stop offset="1" stop-color="#5b6fae"/></linearGradient></defs>
      <rect width="{W}" height="{H}" fill="url(#sky)"/>{stars}
      <circle cx="790" cy="880" r="200" fill="#f6efd8" filter="url(#sh)"/><circle cx="738" cy="836" r="34" fill="#e4dab8"/><circle cx="850" cy="930" r="26" fill="#e4dab8"/><circle cx="800" cy="990" r="16" fill="#e4dab8"/>
      {layers}
      <rect x="0" y="{GY}" width="{W}" height="{H-GY}" fill="#2a2038" filter="url(#sh)"/><rect x="0" y="{GY}" width="{W}" height="14" fill="#4a3a5a"/>
      <rect width="{W}" height="{H}" filter="url(#grain)" opacity=".5"/></svg>'''


def build_bg(mode, GY):
    if mode == "K":
        import art3k
        return art3k.build_bg(GY)
    render(bg_svg(mode, GY), 1080, 1920, f"{mode}_bg")
    a = load(f"{mode}_bg")
    return a[..., :3].copy()


if __name__ == "__main__":
    import sys
    m = sys.argv[1]
    sp = build_sprites(m)
    build_bg(m, 1360)
    print(m, {k: v.shape for k, v in sp.items()})
