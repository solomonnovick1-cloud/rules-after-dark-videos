"""Pictures for Night 8 (the doctor locks Nora in a cage; the cage next to her opens with the tag MIA). The owner posts them himself (Story, or Reel
cover on Instagram). Nothing here is posted from this session.
Writes (1080x1920, text between y=280 and y=1620):
  out/night-08-tomorrow-story.jpg  "NIGHT 8 / COMES OUT TONIGHT", Nora in the cage, "THE DOCTOR LOCKED", "NORA IN A CAGE.", "7 PM EASTERN"
  out/night-08-cover.jpg           "NIGHT 8 / GIVE MY BLOOD", "OR RUN AWAY?", "THE TAG SAYS MIA.", "VOTE IN THE COMMENTS"
Usage: [TIME="7 PM EASTERN"] python3 poster18.py"""
import os
os.environ["NIGHT"] = "8"
os.environ.setdefault("NEXT_NIGHT", "9")
os.environ.setdefault("NEXT_CLOCK", "12:26 AM")
from lib import *
from anim import *
from scenes5 import bubble
from scenes8 import ftext
import scenes15 as S15
import scenes18 as S18
S18.chip = lambda img, *a, **k: img      # the poster draws its own lines, so no scene chips in the picture

OUT = "/home/claude/work/out"
TIME = os.environ.get("TIME", "7 PM EASTERN")
Y0 = S15.Y0


def box_arm():
    fr = S18.cage_pic("12:23 AM", 2.0, 0.0)
    return fr.crop((0, Y0, W, 1500)).resize((900, 858), Image.LANCZOS)


def box_cabin():
    fr = S18.two_cages("12:25 AM", 3.0, 1.0, 1.0)
    return fr.crop((0, Y0, W, 1500)).resize((900, 858), Image.LANCZOS)


def picture(box, line2, top, bottom, foot, size2=70, top_size=44, bottom_size=44):
    img = C(backdrop(top=(14, 12, 26), mid=(30, 22, 44), bot=(8, 7, 16), vignette=0.6)).done()
    img.paste(box, (90, 640))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([82, 632, 998, 1506], radius=18, outline=RED + (255,), width=9)
    img = ftext(img, 540, 386, "NIGHT 8", 230, RED, stroke=7, f=F_CAP)
    img = ftext(img, 540, 560, line2, size2, (248, 248, 252), stroke=4)
    if top:
        img = bubble(img, 540, 700, top, col=RED, size=top_size, a=1.0, fill=(80, 24, 30, 238))
    img = bubble(img, 540, 1452, bottom, col=AMBER, size=bottom_size, a=1.0, fill=(70, 56, 20, 240))
    img = ftext(img, 540, 1572, foot, 48, (232, 232, 240), stroke=3)
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    picture(box_arm(), "COMES OUT TONIGHT", "THE DOCTOR LOCKED", "NORA IN A CAGE.", TIME, size2=72, top_size=44, bottom_size=52).save(
        f"{OUT}/night-08-tomorrow-story.jpg", quality=93, subsampling=0)
    picture(box_cabin(), "GIVE MY BLOOD", "OR RUN AWAY?", "THE TAG SAYS MIA.", "VOTE IN THE COMMENTS", size2=84, top_size=46, bottom_size=46).save(
        f"{OUT}/night-08-cover.jpg", quality=93, subsampling=0)
    print("ok")
