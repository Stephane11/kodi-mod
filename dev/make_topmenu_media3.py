import os as _os
SKIN = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))).replace("\\", "/")  # skin folder (this file lives in dev/)
import os
from PIL import Image, ImageDraw, ImageFont
SKIN = SKIN + r""
OUT = SKIN + "/media/topmenu"
BOLD = SKIN + "/fonts/Netflix-sans-Bold.ttf"
SS = 4
def rrect(w, h, r, fill=None, outline=None, width=0):
    im = Image.new("RGBA", (w*SS, h*SS), (0,0,0,0))
    ImageDraw.Draw(im).rounded_rectangle((0,0,w*SS-1,h*SS-1), r*SS, fill=fill, outline=outline, width=width*SS)
    return im.resize((w,h), Image.LANCZOS)
# card mask (white rounded) used as diffuse, and the focus outline (white, used with colordiffuse)
rrect(274,154,8,fill=(255,255,255,255)).save(OUT+"/card_mask.png")
rrect(137,194,8,fill=(255,255,255,255)).save(OUT+"/poster_mask.png")
rrect(284,164,12,outline=(255,255,255,255),width=3).save(OUT+"/card_focus.png")
rrect(147,204,12,outline=(255,255,255,255),width=3).save(OUT+"/poster_focus.png")
# badge background: rounded top corners only, sits on the card's bottom edge
im = Image.new("RGBA",(40*SS,22*SS),(0,0,0,0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((0,0,40*SS-1,22*SS+3*SS), 3*SS, fill=(229,9,20,255))
im.resize((40,22),Image.LANCZOS).save(OUT+"/card_badge.png")
# TOP 10 corner tag
W,H = 20,28
im = Image.new("RGBA",(W*SS,H*SS),(0,0,0,0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((0,0,W*SS-1,H*SS-1), 2*SS, fill=(229,9,20,255))
f1 = ImageFont.truetype(BOLD, 7*SS); f2 = ImageFont.truetype(BOLD, 14*SS)
def ctext(y, t, f):
    b = d.textbbox((0,0), t, font=f); d.text(((W*SS-(b[2]-b[0]))/2-b[0], y-b[1]), t, font=f, fill="white")
ctext(3*SS, "TOP", f1); ctext(11*SS, "10", f2)
im.resize((W,H),Image.LANCZOS).save(OUT+"/top10_tag.png")
# outlined rank digits for the numbered Top 10 rows: 170x194, glyph right-aligned (the poster covers its right edge)
os.makedirs(OUT+"/rank", exist_ok=True)
W,H = 170,194
for n in range(1,11):
    t = str(n)
    big = ImageFont.truetype(BOLD, 300*SS//2)
    tmp = Image.new("L",(1,1)); b = ImageDraw.Draw(tmp).textbbox((0,0), t, font=big, stroke_width=10)
    gw, gh = b[2]-b[0], b[3]-b[1]
    im = Image.new("RGBA",(gw+8,gh+8),(0,0,0,0)); d = ImageDraw.Draw(im)
    d.text((4-b[0],4-b[1]), t, font=big, fill=(20,20,20,255), stroke_width=10, stroke_fill=(95,95,95,255))
    s = (H-6)/im.height
    nw = int(im.width*s)
    if nw > W-4:  # "10": squeeze horizontally
        nw = W-4
    im = im.resize((nw, H-6), Image.LANCZOS)
    canvas = Image.new("RGBA",(W,H),(0,0,0,0)); canvas.paste(im,(W-nw,3),im)
    canvas.save(OUT+"/rank/%d.png"%n)
print("ok")
