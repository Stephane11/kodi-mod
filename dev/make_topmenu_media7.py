# pass 7: watched (eye) button for the enlarged card, watched tick on row cards, IMDb badge
import os as _os
SKIN = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))).replace("\\", "/")  # skin folder (this file lives in dev/)
from PIL import Image, ImageDraw, ImageFont
OUT = SKIN + r"/media/topmenu"
SS = 8; S = 48; c = S*SS/2
f = ImageFont.truetype(r"C:/Windows/Fonts/segmdl2.ttf", int(0.46*S*SS)); EYE = "\ue890"
import math
def glyph(d, fill):
    # almond eye outline + solid pupil
    a, h, lw = 0.25*S*SS, 0.15*S*SS, int(2.4*SS*S/36)
    top = [(c+a*math.cos(t), c-h*math.sin(t)) for t in [i*math.pi/40 for i in range(41)]]
    bot = [(c+a*math.cos(t), c+h*math.sin(t)) for t in [i*math.pi/40 for i in range(41)]]
    d.line(top, fill=fill, width=lw, joint="curve"); d.line(bot, fill=fill, width=lw, joint="curve")
    r = 0.075*S*SS; d.ellipse((c-r, c-r, c+r, c+r), fill=fill)
def canvas(): im = Image.new("RGBA", (S*SS, S*SS), (0,0,0,0)); return im, ImageDraw.Draw(im)
def save(im, n): im.resize((S, S), Image.LANCZOS).save(OUT+"/"+n+("" if n.endswith(".png") else ".png"))
w = int(2.2*SS*S/36)
# not watched: grey ring + eye (same as + / more); focused: white ring, lighter fill
for n, ring, fill in (("hc_watch", (255,255,255,170), (42,42,42,153)), ("hc_watch_fo", (255,255,255,255), (90,90,90,230))):
    im, d = canvas(); d.ellipse((w//2, w//2, S*SS-1-w//2, S*SS-1-w//2), outline=ring, width=w, fill=fill); glyph(d, "white"); save(im, n)
# watched: white disc + dark eye; focused: plus a soft halo
im, d = canvas(); d.ellipse((0, 0, S*SS-1, S*SS-1), fill="white"); glyph(d, (20,20,20,255)); save(im, "hc_watched.png")
on = Image.open(OUT+"/hc_watched.png").convert("RGBA"); halo, hd = canvas(); hd.ellipse((0, 0, S*SS-1, S*SS-1), fill=(255,255,255,90))
halo = halo.resize((S, S), Image.LANCZOS); inner = on.resize((int(S*.86), int(S*.86)), Image.LANCZOS); o = (S-inner.size[0])//2
halo.alpha_composite(inner, (o, o)); halo.save(OUT+"/hc_watched_fo.png")
# row-card tick (32x32): dark disc, white tick
T = 32; im = Image.new("RGBA", (T*SS, T*SS), (0,0,0,0)); d = ImageDraw.Draw(im); t = T*SS
d.ellipse((0, 0, t-1, t-1), fill=(0,0,0,190), outline=(255,255,255,220), width=int(1.6*SS))
d.line([(t*.28, t*.52), (t*.43, t*.67), (t*.72, t*.36)], fill="white", width=int(3*SS), joint="curve")
im.resize((T, T), Image.LANCZOS).save(OUT+"/card_watched.png")
# IMDb badge 54x26
BW, BH = 54, 26; im = Image.new("RGBA", (BW*SS, BH*SS), (0,0,0,0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((0, 0, BW*SS-1, BH*SS-1), 4*SS, fill=(245,197,24,255))
ft = ImageFont.truetype(r"C:/Windows/Fonts/arialbd.ttf", int(17*SS)); b = d.textbbox((0, 0), "IMDb", font=ft)
d.text(((BW*SS-(b[2]+b[0]))/2, (BH*SS-(b[3]+b[1]))/2), "IMDb", font=ft, fill=(0,0,0,255))
im.resize((BW, BH), Image.LANCZOS).save(OUT+"/hc_imdb.png")
prev = Image.new("RGBA", (6*60, 60), (24,24,24,255))
for i, n in enumerate(["hc_watch", "hc_watch_fo", "hc_watched", "hc_watched_fo", "card_watched", "hc_imdb"]):
    prev.alpha_composite(Image.open(OUT+"/%s.png" % n), (i*60+3, 8))
prev.resize((1080, 180)).save(SKIN + r"/dev/out/hc_icons7.png"); print("ok")
