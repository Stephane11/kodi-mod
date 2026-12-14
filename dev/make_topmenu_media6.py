# pass 6: bigger hover card (480 x 270+200) + focus states for its buttons
import os as _os
SKIN = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))).replace("\\", "/")  # skin folder (this file lives in dev/)
from PIL import Image, ImageDraw, ImageFilter
OUT = SKIN + r"/media/topmenu"
W, H1, H2, R = 480, 270, 200, 9
def shape(w, h, top):
    im = Image.new("RGBA", (w*4, h*4), (0,0,0,0)); d = ImageDraw.Draw(im)
    if top: d.rounded_rectangle((0, 0, w*4-1, h*4+R*8), R*4, fill="white")
    else: d.rounded_rectangle((0, -R*8, w*4-1, h*4-1), R*4, fill="white")
    return im.resize((w, h), Image.LANCZOS)
shape(W, H1, True).save(OUT+"/hc_media_mask.png"); shape(W, H2, False).save(OUT+"/hc_panel.png")
sh = Image.new("RGBA", (W+60, H1+H2+60), (0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((30,30,W+30,H1+H2+30), 14, fill=(0,0,0,200))
sh.filter(ImageFilter.GaussianBlur(14)).save(OUT+"/hc_shadow.png")
# trailer pill (border 22): outline grey / focused white
for name, outline, fill in (("hc_pill", (255,255,255,140), (42,42,42,153)), ("hc_pill_fo", (255,255,255,255), (255,255,255,255))):
    im = Image.new("RGBA", (88*4, 44*4), (0,0,0,0)); w = 9
    ImageDraw.Draw(im).rounded_rectangle((w//2, w//2, 88*4-1-w//2, 44*4-1-w//2), 22*4, outline=outline, width=w, fill=fill)
    im.resize((88, 44), Image.LANCZOS).save(OUT+"/%s.png" % name)
# focused circle buttons: full white ring, lighter fill (play: plain white disc + soft ring)
def focus(src, dst):
    im = Image.open(OUT+"/"+src).convert("RGBA"); S = im.size[0]; big = S*8
    base = Image.new("RGBA", (big, big), (0,0,0,0)); d = ImageDraw.Draw(base); w = int(3*8*S/44)
    d.ellipse((w//2, w//2, big-1-w//2, big-1-w//2), fill=(90,90,90,230), outline=(255,255,255,255), width=w)
    base = base.resize((S, S), Image.LANCZOS)
    # keep the glyph: pixels of the icon that are near-white and inside the ring
    px, bp = im.load(), base.load(); c = S/2
    for y in range(S):
        for x in range(S):
            r, g, b, a = px[x, y]
            if (x-c+.5)**2 + (y-c+.5)**2 < (S*0.36)**2 and a > 0 and min(r, g, b) > 200:
                bp[x, y] = (255, 255, 255, max(bp[x, y][3], a))
    base.save(OUT+"/"+dst)
for n in ("hc_add", "hc_check", "hc_more"): focus(n+".png", n+"_fo.png")
im = Image.open(OUT+"/hc_play.png").convert("RGBA"); S = im.size[0]; big = Image.new("RGBA", (S*8, S*8), (0,0,0,0))
ImageDraw.Draw(big).ellipse((0, 0, S*8-1, S*8-1), fill=(255,255,255,90)); big = big.resize((S, S), Image.LANCZOS)
inner = im.resize((int(S*0.86), int(S*0.86)), Image.LANCZOS); o = (S-inner.size[0])//2; big.alpha_composite(inner, (o, o)); big.save(OUT+"/hc_play_fo.png")
prev = Image.new("RGBA", (9*60, 60), (24,24,24,255))
for i, n in enumerate(["hc_play", "hc_play_fo", "hc_add", "hc_add_fo", "hc_check", "hc_check_fo", "hc_more", "hc_more_fo", "hc_like"]):
    prev.alpha_composite(Image.open(OUT+"/%s.png" % n), (i*60+6, 6))
prev.alpha_composite(Image.open(OUT+"/hc_pill.png").resize((88,44)), (0,0)) if False else None
prev.resize((1080, 120)).save(SKIN + r"/dev/out/hc_icons6.png"); print("media ok")
