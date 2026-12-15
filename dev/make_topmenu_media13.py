# Netflix-style profile drop-down (2.4.0): panel pieces (top / middle / bottom row), focused row pill,
# rounded avatar mask and the small down arrow next to the avatar.
import os
from PIL import Image, ImageDraw

SKIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(SKIN, "media", "topmenu")
SS = 4
WHITE = (255, 255, 255, 255)


def save(im, name):
    im.save(os.path.join(OUT, name)); print(name, im.size)


def piece(w, h, r, top, bottom):
    """white rectangle, rounded only at the top and/or bottom corners"""
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), r * SS, fill=WHITE)
    if not top:
        d.rectangle((0, 0, w * SS - 1, r * SS), fill=WHITE)
    if not bottom:
        d.rectangle((0, h * SS - 1 - r * SS, w * SS - 1, h * SS - 1), fill=WHITE)
    return im.resize((w, h), Image.LANCZOS)


save(piece(520, 92, 22, True, False), "nf_pd_top.png")
save(piece(520, 92, 22, False, True), "nf_pd_bottom.png")
save(piece(520, 92, 22, True, True), "nf_pd_single.png")
save(piece(64, 64, 14, True, True), "nf_pd_row.png")      # used with border="16"
save(piece(128, 128, 22, True, True), "nf_pd_avmask.png")  # avatar: rounded square, as Netflix

# small down arrow (caret) next to the avatar
im = Image.new("RGBA", (18 * SS, 10 * SS), (0, 0, 0, 0))
ImageDraw.Draw(im).polygon([(0, 0), (18 * SS, 0), (9 * SS, 10 * SS)], fill=WHITE)
save(im.resize((18, 10), Image.LANCZOS), "nf_pd_caret.png")

# search as one plain button in the centred nav row (a nested group can't be reached with Left/Right there)
src = Image.open(os.path.join(OUT, "search.png")).convert("RGBA")
icon = src.resize((30 * SS, 30 * SS), Image.LANCZOS)
nofo = Image.new("RGBA", (50 * SS, 50 * SS), (0, 0, 0, 0)); nofo.alpha_composite(icon, (10 * SS, 10 * SS))
save(nofo.resize((50, 50), Image.LANCZOS), "nf_search.png")
fo = Image.new("RGBA", (50 * SS, 50 * SS), (0, 0, 0, 0)); ImageDraw.Draw(fo).ellipse((0, 0, 50 * SS - 1, 50 * SS - 1), fill=WHITE)
dark = Image.new("RGBA", icon.size, (20, 20, 20, 255)); dark.putalpha(icon.getchannel("A"))
fo.alpha_composite(dark, (10 * SS, 10 * SS))
save(fo.resize((50, 50), Image.LANCZOS), "nf_search_fo.png")

# search screen keys: space bar and delete (backspace) icons, 40x40 white
def key_icon(draw_fn, name):
    im = Image.new("RGBA", (40 * SS, 40 * SS), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(im))
    save(im.resize((40, 40), Image.LANCZOS), name)

key_icon(lambda d: d.line([(4 * SS, 18 * SS), (4 * SS, 28 * SS), (36 * SS, 28 * SS), (36 * SS, 18 * SS)], fill=WHITE, width=3 * SS, joint="curve"), "nf_key_space.png")

def _del(d):
    d.line([(14 * SS, 9 * SS), (36 * SS, 9 * SS), (36 * SS, 31 * SS), (14 * SS, 31 * SS), (3 * SS, 20 * SS), (14 * SS, 9 * SS)], fill=WHITE, width=3 * SS, joint="curve")
    d.line([(19 * SS, 14 * SS), (30 * SS, 26 * SS)], fill=WHITE, width=3 * SS)
    d.line([(30 * SS, 14 * SS), (19 * SS, 26 * SS)], fill=WHITE, width=3 * SS)
key_icon(_del, "nf_key_del.png")
