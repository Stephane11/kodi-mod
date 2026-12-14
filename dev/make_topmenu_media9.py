# pass 9: TMDb badge for the enlarged card (fallback when no IMDb rating is available)
import os as _os
SKIN = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))).replace("\\", "/")  # skin folder (this file lives in dev/)
from PIL import Image, ImageDraw, ImageFont
OUT = SKIN + r"/media/topmenu"
SS = 8
BW, BH = 60, 26
W, H = BW*SS, BH*SS
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((0, 0, W-1, H-1), 4*SS, fill=(13, 37, 63, 255))  # TMDb navy
ft = ImageFont.truetype(r"C:/Windows/Fonts/arialbd.ttf", int(16*SS)); b = d.textbbox((0, 0), "TMDB", font=ft)
# text in TMDb's green-to-blue gradient
mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).text(((W-(b[2]+b[0]))/2, (H-(b[3]+b[1]))/2), "TMDB", font=ft, fill=255)
grad = Image.new("RGBA", (W, H))
for x in range(W):
    t = x/(W-1); c = tuple(int(a+(bb-a)*t) for a, bb in zip((144, 206, 161), (1, 180, 228))) + (255,)
    ImageDraw.Draw(grad).line([(x, 0), (x, H)], fill=c)
im.paste(grad, (0, 0), mask)
im.resize((BW, BH), Image.LANCZOS).save(OUT+"/hc_tmdb.png")
prev = Image.new("RGBA", (200, 60), (24, 24, 24, 255))
prev.alpha_composite(Image.open(OUT+"/hc_imdb.png"), (10, 17)); prev.alpha_composite(Image.open(OUT+"/hc_tmdb.png"), (90, 17))
prev.resize((600, 180)).save(SKIN + r"/dev/out/hc_icons9.png"); print("ok")
