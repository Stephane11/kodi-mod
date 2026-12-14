# pass 10: menu (burger) button, 28px age pill, tooltip box + arrow, open-card outline
import os as _os
SKIN = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))).replace("\\", "/")  # skin folder (this file lives in dev/)
from PIL import Image, ImageDraw
OUT = SKIN + r"/media/topmenu"
SS, S = 8, 48
c = S*SS/2
lw = int(2.6*SS*S/36)


def burger(d):
    a = 0.19*S*SS
    for dy in (-0.13, 0, 0.13):
        y = c + dy*S*SS
        d.line((c-a, y, c+a, y), fill="white", width=lw)
        r = lw/2  # round line ends
        d.ellipse((c-a-r, y-r, c-a+r, y+r), fill="white"); d.ellipse((c+a-r, y-r, c+a+r, y+r), fill="white")


# same ring / fill as hc_add (normal) and hc_add_fo (focused)
for name, ring, fill, wr in (("hc_menu", (255, 255, 255, 170), (42, 42, 42, 153), 2.2), ("hc_menu_fo", (255, 255, 255, 255), (90, 90, 90, 230), 3.0)):
    im = Image.new("RGBA", (S*SS, S*SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = int(wr*SS*S/(36 if wr == 2.2 else 44))
    d.ellipse((w//2, w//2, S*SS-1-w//2, S*SS-1-w//2), outline=ring, width=w, fill=fill)
    burger(d)
    im.resize((S, S), Image.LANCZOS).save(OUT + "/%s.png" % name)

# age pill drawn at its real height (28): border="14" keeps the ends round
im = Image.new("RGBA", (56*SS, 28*SS), (0, 0, 0, 0))
ImageDraw.Draw(im).rounded_rectangle((0, 0, 56*SS-1, 28*SS-1), 14*SS, fill="white")
im.resize((56, 28), Image.LANCZOS).save(OUT + "/pill28.png")

# tooltip: white box (border="8") and the small arrow under it
im = Image.new("RGBA", (32*SS, 32*SS), (0, 0, 0, 0))
ImageDraw.Draw(im).rounded_rectangle((0, 0, 32*SS-1, 32*SS-1), 6*SS, fill=(255, 255, 255, 248))
im.resize((32, 32), Image.LANCZOS).save(OUT + "/hc_tip.png")
im = Image.new("RGBA", (16*SS, 9*SS), (0, 0, 0, 0))
ImageDraw.Draw(im).polygon([(0, 0), (16*SS-1, 0), (8*SS, 9*SS-1)], fill=(255, 255, 255, 248))
im.resize((16, 9), Image.LANCZOS).save(OUT + "/hc_tip_arrow.png")

# outline round the card while it has focus (border="14"), 3px white, radius 11
im = Image.new("RGBA", (40*SS, 40*SS), (0, 0, 0, 0))
ImageDraw.Draw(im).rounded_rectangle((1*SS, 1*SS, 39*SS-1, 39*SS-1), 11*SS, outline=(255, 255, 255, 240), width=3*SS)
im.resize((40, 40), Image.LANCZOS).save(OUT + "/hc_outline.png")

prev = Image.new("RGBA", (6*64, 64), (24, 24, 24, 255))
for i, n in enumerate(["hc_add", "hc_menu", "hc_menu_fo", "pill28", "hc_tip", "hc_outline"]):
    prev.alpha_composite(Image.open(OUT + "/%s.png" % n), (i*64 + 4, 8))
_os.makedirs(SKIN + "/dev/out", exist_ok=True)
prev.resize((6*64*3, 64*3)).save(SKIN + r"/dev/out/hc_icons10.png"); print("ok")
