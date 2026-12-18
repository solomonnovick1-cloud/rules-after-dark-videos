import glob, re, sys
from PIL import Image, ImageDraw
fs = sorted(glob.glob("/home/claude/work/prev18_*.png"), key=lambda f: (int(re.search(r"_s(\d+)_", f).group(1)), float(re.search(r"_([\d.]+)\.png", f).group(1))))
by = {}
for f in fs:
    k = int(re.search(r"_s(\d+)_", f).group(1)); by.setdefault(k, []).append(f)
cols = 4; w, h = 270, 480
keys = sorted(by)
per = int(sys.argv[1]) if len(sys.argv) > 1 else 5   # scenes per sheet
for si in range(0, len(keys), per):
    ks = keys[si:si + per]
    sheet = Image.new("RGB", (cols * w, len(ks) * h), (0, 0, 0))
    for r, k in enumerate(ks):
        for c, f in enumerate(by[k][:cols]):
            im = Image.open(f).convert("RGB").resize((w, h))
            ImageDraw.Draw(im).text((6, h - 18), f"s{k} " + re.search(r"_([\d.]+)\.png", f).group(1), fill=(255, 255, 0))
            sheet.paste(im, (c * w, r * h))
    sheet.save(f"/home/claude/work/sheet18_{si // per + 1}.png")
    print("sheet18_%d.png" % (si // per + 1), ks)
