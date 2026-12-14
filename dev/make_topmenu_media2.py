"""Extra textures for the design-matching pass (pill sizes, bar gradient).
Usage: python make_topmenu_media2.py <output_dir>"""
import os, sys
from PIL import Image, ImageDraw
OUT = sys.argv[1]; S = 4; WHITE = (255, 255, 255, 255)

def pill(name, w, h, outline=0):
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = h * S // 2
    if outline:
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], r, outline=WHITE, width=outline * S)
    else:
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], r, fill=WHITE)
    im.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, name))

pill("pill50.png", 100, 50)
pill("pill58.png", 116, 58)
pill("pill58_outline.png", 136, 68, outline=3)

# top bar: vertical gradient sampled from the design (#0b0c11 top -> #242833 bottom)
top, bot, H = (0x0b, 0x0c, 0x11), (0x24, 0x28, 0x33), 84
g = Image.new("RGBA", (8, H))
for y in range(H):
    t = y / (H - 1)
    c = tuple(round(a + (b - a) * t) for a, b in zip(top, bot)) + (255,)
    for x in range(8): g.putpixel((x, y), c)
g.save(os.path.join(OUT, "topbar_bg.png"))
print("ok")

# ---- pass 2: card edge + lighter left shade + 50px button ring ----
from PIL import ImageFilter
pill("pill50_outline.png", 120, 60, outline=3)

# faint 2px rounded border so the card edge stays visible where the art is dark (design shows a visible card edge)
CW, CH, CR = 1840, 800, 22
im = Image.new("L", (CW * 2, CH * 2), 0); d = ImageDraw.Draw(im)
d.rounded_rectangle([0, 0, CW * 2 - 1, CH * 2 - 1], CR * 2, outline=255, width=4)
b = Image.new("RGBA", (CW, CH), (255, 255, 255, 0)); b.putalpha(im.resize((CW, CH), Image.LANCZOS))
b.save(os.path.join(OUT, "hero_border.png"))

# shade: softer at the left edge (art stays visible), darker bottom-left for the text
SW, SH = 460, 200
shade = Image.new("L", (SW, SH), 0); px = shade.load()
for y in range(SH):
    for x in range(SW):
        fx = max(0.0, 1.0 - x / (SW * 0.55))
        fy = max(0.0, (y - SH * 0.40) / (SH * 0.60))
        a = max(fx ** 1.6 * 0.55, fy ** 1.3 * 0.80, (fx * fy) ** 0.8 * 0.85)
        px[x, y] = int(255 * min(1.0, a))
shade = shade.filter(ImageFilter.GaussianBlur(2))
sh = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); sh.putalpha(shade)
sh.save(os.path.join(OUT, "hero_shade.png"))
print("pass2 ok")
