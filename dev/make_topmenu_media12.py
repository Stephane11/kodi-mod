# Netflix-style title page (2.4.0): round buttons, Play pill, episode tile mask/outline, cast circle,
# season pill and the shades over the background picture.
import os
from PIL import Image, ImageDraw

SKIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(SKIN, "media", "topmenu")
SS = 4
WHITE, DARK = (255, 255, 255, 255), (20, 20, 20, 255)


def save(im, name):
    im.save(os.path.join(OUT, name)); print(name, im.size)


def canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def done(im, w, h):
    return im.resize((w, h), Image.LANCZOS)


def rounded(w, h, r, fill=WHITE):
    im = canvas(w, h); ImageDraw.Draw(im).rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), r * SS, fill=fill); return done(im, w, h)


def outline(w, h, r, width):
    im = canvas(w, h); o = width * SS // 2
    ImageDraw.Draw(im).rounded_rectangle((o, o, w * SS - 1 - o, h * SS - 1 - o), r * SS, outline=WHITE, width=width * SS)
    return done(im, w, h)


def glyph(d, kind, c, s):
    """draw an icon centred in an s*s box (already supersampled)"""
    cx = cy = s / 2; k = s / 64.0; lw = int(5 * k)
    if kind == "tick":
        d.line([(cx - 13 * k, cy + 1 * k), (cx - 4 * k, cy + 10 * k), (cx + 14 * k, cy - 11 * k)], fill=c, width=lw, joint="curve")
    elif kind == "menu":
        for dy in (-10, 0, 10):
            d.line((cx - 14 * k, cy + dy * k, cx + 14 * k, cy + dy * k), fill=c, width=int(4 * k))
    elif kind == "trailer":
        d.rounded_rectangle((cx - 16 * k, cy - 12 * k, cx + 16 * k, cy + 12 * k), 4 * k, outline=c, width=int(3.5 * k))
        d.polygon([(cx - 5 * k, cy - 6.5 * k), (cx + 8 * k, cy), (cx - 5 * k, cy + 6.5 * k)], fill=c)
    elif kind == "play":
        d.polygon([(cx - 9 * k, cy - 13 * k), (cx + 14 * k, cy), (cx - 9 * k, cy + 13 * k)], fill=c)


def round_button(kind, focused, color=WHITE):
    s = 64; im = canvas(s, s); d = ImageDraw.Draw(im); S = s * SS
    if focused:
        d.ellipse((0, 0, S - 1, S - 1), fill=WHITE); glyph(d, kind, DARK, S)
    else:
        d.ellipse((0, 0, S - 1, S - 1), fill=(0, 0, 0, 90))
        d.ellipse((SS, SS, S - 1 - SS, S - 1 - SS), outline=(255, 255, 255, 215), width=3 * SS)
        glyph(d, kind, color, S)
    return done(im, s, s)


GREEN = (70, 211, 105, 255)
for kind in ("menu", "trailer"):
    save(round_button(kind, False), "nf_tp_%s.png" % kind)
    save(round_button(kind, True), "nf_tp_%s_fo.png" % kind)
save(round_button("tick", False), "nf_tp_watch.png")
save(round_button("tick", True), "nf_tp_watch_fo.png")
save(round_button("tick", False, GREEN), "nf_tp_watched.png")   # already watched: green tick
save(round_button("tick", True), "nf_tp_watched_fo.png")

# Play pill 220x70: icon on the left, the word comes from the button label
def play_pill(focused):
    w, h = 220, 70; im = canvas(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), h * SS // 2, fill=WHITE if focused else (255, 255, 255, 60))
    box = canvas(h, h); glyph(ImageDraw.Draw(box), "play", DARK if focused else WHITE, h * SS)
    im.alpha_composite(box, (int(14 * SS), 0))
    return done(im, w, h)
save(play_pill(False), "nf_tp_play.png")
save(play_pill(True), "nf_tp_play_fo.png")

# episode / preview tiles 420x236
save(rounded(420, 236, 10), "nf_ep_mask.png")
save(outline(430, 246, 14, 5), "nf_ep_focus.png")
# cast photos: circle 150, white ring 162
c = canvas(150, 150); ImageDraw.Draw(c).ellipse((0, 0, 150 * SS - 1, 150 * SS - 1), fill=WHITE); save(done(c, 150, 150), "nf_cast_mask.png")
c = canvas(162, 162); ImageDraw.Draw(c).ellipse((2 * SS, 2 * SS, 160 * SS, 160 * SS), outline=WHITE, width=5 * SS); save(done(c, 162, 162), "nf_cast_focus.png")
# season pill (border 12, tinted blue in the skin)
save(rounded(48, 48, 12), "nf_tp_season.png")

# shades over the background picture (colour #141414)
BG = (20, 20, 20)
w, h = 1200, 8
left = Image.new("RGBA", (w, h)); px = left.load()
for x in range(w):
    p = x / (w - 1)
    a = 245 if p < 0.15 else max(0, 245 * (1 - (p - 0.15) / 0.85) ** 1.6)
    for y in range(h): px[x, y] = (*BG, int(a))
save(left, "nf_tp_left.png")
w, h = 8, 600
bot = Image.new("RGBA", (w, h)); px = bot.load()
for y in range(h):
    a = 255 * (y / (h - 1)) ** 1.5
    for x in range(w): px[x, y] = (*BG, int(a))
save(bot, "nf_tp_bottom.png")

# plain white (lines, dark overlays), tab underline (stretched with border 22), chevrons up/down
save(Image.new("RGBA", (8, 8), WHITE), "nf_white.png")
tl = Image.new("RGBA", (88, 44), (0, 0, 0, 0)); ImageDraw.Draw(tl).rectangle((18, 40, 69, 43), fill=WHITE); save(tl, "nf_tp_tabline.png")
for name, up in (("nf_tp_up.png", True), ("nf_tp_down.png", False)):
    c = canvas(32, 20); d = ImageDraw.Draw(c); a, b = (4 * SS, 16 * SS), (16 * SS, 4 * SS)
    pts = [(4 * SS, 16 * SS), (16 * SS, 4 * SS), (28 * SS, 16 * SS)] if up else [(4 * SS, 4 * SS), (16 * SS, 16 * SS), (28 * SS, 4 * SS)]
    d.line(pts, fill=WHITE, width=4 * SS, joint="curve"); save(done(c, 32, 20), name)
