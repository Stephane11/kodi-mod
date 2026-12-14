# Netflix-style rows (2.3.0): masks for the big tile / posters / small tiles, shade for the big tile,
# focus outlines at the real sizes, and outlined Top 10 numbers.
import os
from PIL import Image, ImageDraw, ImageFont

SKIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(SKIN, "media", "topmenu")
SS = 4  # supersampling


def rounded(w, h, r, fill=(255, 255, 255, 255)):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), r * SS, fill=fill)
    return im.resize((w, h), Image.LANCZOS)


def outline(w, h, r, width):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((width * SS // 2, width * SS // 2, w * SS - 1 - width * SS // 2, h * SS - 1 - width * SS // 2),
                                         r * SS, outline=(255, 255, 255, 255), width=width * SS)
    return im.resize((w, h), Image.LANCZOS)


def save(im, name):
    im.save(os.path.join(OUT, name)); print(name, im.size)


# masks (used as diffuse, so they are drawn at the real size: corners stay round)
save(rounded(920, 518, 14), "nf_big_mask.png")
save(rounded(290, 482, 12), "nf_poster_mask.png")
save(rounded(292, 164, 10), "nf_small_mask.png")
# focus outline for the big tile: 5 px white, drawn 5 px outside the tile
save(outline(930, 528, 19, 5), "nf_big_focus.png")

# shade over the big tile: dark at the bottom (logo, badges) and on the left
w, h = 920, 518
sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); px = sh.load()
for y in range(h):
    vy = max(0.0, (y / h - 0.45) / 0.55) ** 1.4 * 200
    for x in range(w):
        vx = max(0.0, 1 - x / (w * 0.55)) ** 1.6 * 150
        a = min(235, int(vy + vx * (0.35 + 0.65 * y / h)))
        px[x, y] = (10, 11, 15, a)
mask = rounded(w, h, 14).getchannel("A")
sh.putalpha(Image.composite(sh.getchannel("A"), Image.new("L", (w, h), 0), mask))
save(sh, "nf_big_shade.png")

# outlined Top 10 numbers (light stroke, hollow), 1..10
os.makedirs(os.path.join(OUT, "rank_nf"), exist_ok=True)
font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 470 * SS)
for n in range(1, 11):
    t = str(n)
    b = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), t, font=font, stroke_width=6 * SS)
    W, H = (b[2] - b[0]) // SS + 16, 360          # as wide as the number (the skin keeps the aspect, right-aligned)
    im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = (im.width - (b[2] - b[0])) // 2 - b[0]
    y = im.height - (b[3] - b[1]) - b[1] - 4 * SS
    d.text((x, y), t, font=font, fill=(0, 0, 0, 0), stroke_width=6 * SS, stroke_fill=(200, 215, 235, 255))
    x0, _, x1, _ = im.getbbox()                   # trim to the ink (digits are all the same width in the font)
    im = im.crop((max(0, x0 - 8 * SS), 0, min(im.width, x1 + 8 * SS), im.height))
    im = im.resize((im.width // SS, H), Image.LANCZOS)
    im.save(os.path.join(OUT, "rank_nf", "%d.png" % n))
print("rank_nf 1-10")
