# pass 8: the watched button shows a tick in a circle instead of the eye (outline = not watched, solid = watched)
import os as _os
SKIN = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))).replace("\\", "/")
from PIL import Image, ImageDraw
OUT = SKIN + "/media/topmenu"
SS = 8; S = 48; c = S*SS/2
def canvas(): im = Image.new("RGBA", (S*SS, S*SS), (0,0,0,0)); return im, ImageDraw.Draw(im)
def save(im, n): im.resize((S, S), Image.LANCZOS).save(OUT + "/" + n + ".png")
def tick(d, fill):
    t = S*SS
    d.line([(t*.30, t*.51), (t*.44, t*.65), (t*.71, t*.37)], fill=fill, width=int(2.6*SS*S/36), joint="curve")
w = int(2.2*SS*S/36)
for n, ring, fill in (("hc_watch", (255,255,255,170), (42,42,42,153)), ("hc_watch_fo", (255,255,255,255), (90,90,90,230))):
    im, d = canvas(); d.ellipse((w//2, w//2, S*SS-1-w//2, S*SS-1-w//2), outline=ring, width=w, fill=fill); tick(d, "white"); save(im, n)
im, d = canvas(); d.ellipse((0, 0, S*SS-1, S*SS-1), fill="white"); tick(d, (20,20,20,255)); save(im, "hc_watched")
on = Image.open(OUT + "/hc_watched.png").convert("RGBA"); halo, hd = canvas(); hd.ellipse((0, 0, S*SS-1, S*SS-1), fill=(255,255,255,90))
halo = halo.resize((S, S), Image.LANCZOS); inner = on.resize((int(S*.86), int(S*.86)), Image.LANCZOS); o = (S-inner.size[0])//2
halo.alpha_composite(inner, (o, o)); halo.save(OUT + "/hc_watched_fo.png")
_os.makedirs(SKIN + "/dev/out", exist_ok=True)
prev = Image.new("RGBA", (6*60, 60), (24,24,24,255))
for i, n in enumerate(["hc_add", "hc_add_fo", "hc_watch", "hc_watch_fo", "hc_watched", "hc_watched_fo"]):
    prev.alpha_composite(Image.open(OUT + "/%s.png" % n).convert("RGBA"), (i*60+6, 6))
prev.resize((1080, 180)).save(SKIN + "/dev/out/hc_icons8.png"); print("ok")
# top bar power icon (64x64, white line art like bell/settings): opens Kodi's power menu (Exit / Reboot / Power off)
P = 64; im = Image.new("RGBA", (P*SS, P*SS), (0,0,0,0)); d = ImageDraw.Draw(im); t = P*SS; lw = int(4.8*SS)
r = t*0.36; cx = cy = t/2 + t*0.03
d.arc((cx-r, cy-r, cx+r, cy+r), start=-60, end=240, fill="white", width=lw)
d.line([(t/2, t*0.08), (t/2, t*0.50)], fill="white", width=lw)
for y in (t*0.08, t*0.50):
    d.ellipse((t/2-lw/2, y-lw/2, t/2+lw/2, y+lw/2), fill="white")
im.resize((P, P), Image.LANCZOS).save(OUT + "/power.png")
prev = Image.new("RGBA", (4*80, 80), (24,24,24,255))
for i, n in enumerate(["search", "bell", "settings", "power"]):
    prev.alpha_composite(Image.open(OUT + "/%s.png" % n).convert("RGBA"), (i*80+8, 8))
prev.resize((640, 160)).save(SKIN + "/dev/out/topbar_icons8.png"); print("power ok")
