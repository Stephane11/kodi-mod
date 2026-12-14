"""Generate textures for the Bingie Mod top-menu / hero-card layout.
Usage: python make_topmenu_media.py <output_dir>
All shapes are drawn at 4x and downsampled for anti-aliasing.
White shapes are meant to be tinted with <colordiffuse>.
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
S = 4  # supersample
WHITE = (255, 255, 255, 255)


def canvas(w, h):
    return Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))


def save(img, name, w, h):
    img.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, name))


# ---------- pills / rounded rects (stretch with border = radius) ----------
def pill(name, w, h, r, outline=0):
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    if outline:
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], r * S, outline=WHITE, width=outline * S)
    else:
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], r * S, fill=WHITE)
    save(im, name, w, h)


pill("pill60.png", 120, 60, 30)
pill("pill60_outline.png", 120, 60, 30, outline=3)
pill("pill52.png", 104, 52, 26)
pill("round12.png", 48, 48, 12)
pill("round8.png", 32, 32, 8)

# ---------- circles ----------
def circle(name, size, outline=0):
    im = canvas(size, size)
    d = ImageDraw.Draw(im)
    if outline:
        d.ellipse([outline * S, outline * S, size * S - 1 - outline * S, size * S - 1 - outline * S], outline=WHITE, width=outline * S)
    else:
        d.ellipse([0, 0, size * S - 1, size * S - 1], fill=WHITE)
    save(im, name, size, size)


circle("circle.png", 64)
circle("circle_outline.png", 64, outline=3)

# ---------- hero card corner frame: opaque outside rounded rect ----------
CW, CH, CR = 1840, 800, 22
im = Image.new("L", (CW * S // 2, CH * S // 2), 255)  # 2x is plenty for a 22px radius
d = ImageDraw.Draw(im)
d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], CR * 2, fill=0)
mask = im.resize((CW, CH), Image.LANCZOS)
frame = Image.new("RGBA", (CW, CH), (255, 255, 255, 0))
frame.putalpha(mask)
frame.save(os.path.join(OUT, "hero_frame.png"))

# ---------- hero shade: left + bottom darkening (black, alpha) ----------
SW, SH = 460, 200
shade = Image.new("L", (SW, SH), 0)
px = shade.load()
for y in range(SH):
    for x in range(SW):
        fx = max(0.0, 1.0 - x / (SW * 0.62))          # left fade
        fy = max(0.0, (y - SH * 0.45) / (SH * 0.55))   # bottom fade
        a = max(fx ** 1.6 * 0.85, fy ** 1.4 * 0.80)
        px[x, y] = int(255 * min(1.0, a))
shade = shade.filter(ImageFilter.GaussianBlur(2))
sh = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
sh.putalpha(shade)
sh.save(os.path.join(OUT, "hero_shade.png"))

# ---------- top bar shade: vertical gradient ----------
g = Image.new("L", (8, 128), 0)
for y in range(128):
    g.putpixel((0, y), 0)
    for x in range(8):
        g.putpixel((x, y), int(255 * (1 - y / 127) ** 1.3))
gb = Image.new("RGBA", (8, 128), (0, 0, 0, 0))
gb.putalpha(g)
gb.save(os.path.join(OUT, "topbar_shade.png"))

# ---------- icons (64x64, white) ----------
def icon_search():
    im = canvas(64, 64); d = ImageDraw.Draw(im); s = S
    d.ellipse([10 * s, 8 * s, 42 * s, 40 * s], outline=WHITE, width=5 * s)
    d.line([37 * s, 36 * s, 54 * s, 54 * s], fill=WHITE, width=6 * s)
    d.ellipse([51 * s, 51 * s, 57 * s, 57 * s], fill=WHITE)
    save(im, "search.png", 64, 64)


def icon_bell():
    im = canvas(64, 64); d = ImageDraw.Draw(im); s = S
    # body
    d.pieslice([14 * s, 8 * s, 50 * s, 44 * s], 180, 360, fill=WHITE)
    d.rectangle([14 * s, 26 * s, 50 * s, 44 * s], fill=WHITE)
    d.polygon([(14 * s, 42 * s), (50 * s, 42 * s), (56 * s, 49 * s), (8 * s, 49 * s)], fill=WHITE)
    # hollow inside
    d.pieslice([19 * s, 13 * s, 45 * s, 39 * s], 180, 360, fill=(0, 0, 0, 0))
    d.rectangle([19 * s, 26 * s, 45 * s, 43 * s], fill=(0, 0, 0, 0))
    # top knob + clapper
    d.ellipse([29 * s, 3 * s, 35 * s, 9 * s], fill=WHITE)
    d.pieslice([24 * s, 47 * s, 40 * s, 61 * s], 0, 180, fill=WHITE)
    save(im, "bell.png", 64, 64)


def speaker(d, s):
    d.polygon([(8 * s, 24 * s), (18 * s, 24 * s), (32 * s, 12 * s), (32 * s, 52 * s), (18 * s, 40 * s), (8 * s, 40 * s)], fill=WHITE)


def icon_mute():
    im = canvas(64, 64); d = ImageDraw.Draw(im); s = S
    speaker(d, s)
    d.line([40 * s, 24 * s, 56 * s, 40 * s], fill=WHITE, width=5 * s)
    d.line([56 * s, 24 * s, 40 * s, 40 * s], fill=WHITE, width=5 * s)
    save(im, "mute.png", 64, 64)


def icon_volume():
    im = canvas(64, 64); d = ImageDraw.Draw(im); s = S
    speaker(d, s)
    d.arc([28 * s, 20 * s, 46 * s, 44 * s], -55, 55, fill=WHITE, width=4 * s)
    d.arc([30 * s, 10 * s, 58 * s, 54 * s], -55, 55, fill=WHITE, width=4 * s)
    save(im, "volume.png", 64, 64)


def icon_play():
    im = canvas(64, 64); d = ImageDraw.Draw(im); s = S
    d.polygon([(14 * s, 6 * s), (56 * s, 32 * s), (14 * s, 58 * s)], fill=WHITE)
    save(im, "play.png", 64, 64)


def icon_info():
    im = canvas(64, 64); d = ImageDraw.Draw(im); s = S
    d.ellipse([4 * s, 4 * s, 60 * s, 60 * s], outline=WHITE, width=5 * s)
    d.rectangle([29 * s, 27 * s, 35 * s, 47 * s], fill=WHITE)
    d.ellipse([28 * s, 15 * s, 36 * s, 23 * s], fill=WHITE)
    save(im, "info.png", 64, 64)


def icon_recent():
    """Megaphone, coloured (pink -> red)."""
    im = canvas(64, 64); d = ImageDraw.Draw(im); s = S
    red = (229, 9, 20, 255); pink = (255, 64, 129, 255)
    d.polygon([(8 * s, 24 * s), (20 * s, 24 * s), (52 * s, 8 * s), (52 * s, 56 * s), (20 * s, 40 * s), (8 * s, 40 * s)], fill=pink)
    d.polygon([(20 * s, 24 * s), (52 * s, 8 * s), (52 * s, 56 * s), (20 * s, 40 * s)], fill=red)
    d.polygon([(14 * s, 40 * s), (24 * s, 40 * s), (28 * s, 56 * s), (18 * s, 56 * s)], fill=pink)
    save(im, "recent.png", 64, 64)


def icon_top10():
    im = canvas(64, 64); d = ImageDraw.Draw(im); s = S
    d.rounded_rectangle([2 * s, 2 * s, 62 * s, 62 * s], 8 * s, fill=(229, 9, 20, 255))
    try:
        f1 = ImageFont.truetype("arialbd.ttf", 15 * s)
        f2 = ImageFont.truetype("arialbd.ttf", 30 * s)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    d.text((32 * s, 15 * s), "TOP", font=f1, fill=WHITE, anchor="mm")
    d.text((32 * s, 42 * s), "10", font=f2, fill=WHITE, anchor="mm")
    save(im, "top10.png", 64, 64)


for fn in (icon_search, icon_bell, icon_mute, icon_volume, icon_play, icon_info, icon_recent, icon_top10):
    fn()

print("done:", sorted(os.listdir(OUT)))
