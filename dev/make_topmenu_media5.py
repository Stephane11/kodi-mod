import os as _os
SKIN = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))).replace("\\", "/")  # skin folder (this file lives in dev/)
import os
from PIL import Image, ImageDraw
OUT = SKIN + r"/media/topmenu"
os.makedirs(OUT+"/avatars", exist_ok=True)
COLS = [((38,120,232),(20,70,170)), ((229,9,20),(150,10,20)), ((245,180,20),(200,120,10)), ((30,170,110),(15,110,70)),
        ((140,70,220),(85,35,160)), ((235,90,40),(170,50,20)), ((20,170,190),(10,110,130)), ((220,60,140),(150,30,95))]
N = 256; SS = 4
for i,(a,b) in enumerate(COLS, 1):
    big = N*SS
    grad = Image.new("RGBA",(big,big))
    gd = ImageDraw.Draw(grad)
    for y in range(big):
        t = y/(big-1); gd.line([(0,y),(big,y)], fill=tuple(int(a[k]*(1-t)+b[k]*t) for k in range(3))+(255,))
    d = ImageDraw.Draw(grad)
    # simple person silhouette (head + shoulders), white at 85%
    cx = big/2; w = (255,255,255,215)
    d.ellipse((cx-0.17*big, 0.20*big, cx+0.17*big, 0.54*big), fill=w)
    d.pieslice((cx-0.34*big, 0.60*big, cx+0.34*big, 1.28*big), 180, 360, fill=w)
    mask = Image.new("L",(big,big),0); ImageDraw.Draw(mask).rounded_rectangle((0,0,big-1,big-1), int(0.08*big), fill=255)
    out = Image.new("RGBA",(big,big),(0,0,0,0)); out.paste(grad,(0,0),mask)
    out.resize((N,N),Image.LANCZOS).save(OUT+"/avatars/%d.png"%i)
# rounded-square mask for profile thumbnails and the focus ring
m = Image.new("RGBA",(N*SS,N*SS),(0,0,0,0)); ImageDraw.Draw(m).rounded_rectangle((0,0,N*SS-1,N*SS-1),int(0.08*N*SS),fill="white")
m.resize((N,N),Image.LANCZOS).save(OUT+"/avatar_mask.png")
r = Image.new("RGBA",(140*SS,140*SS),(0,0,0,0)); ImageDraw.Draw(r).rounded_rectangle((0,0,140*SS-1,140*SS-1),14*SS,outline="white",width=5*SS)
r.resize((140,140),Image.LANCZOS).save(OUT+"/avatar_ring.png")
prev = Image.new("RGBA",(8*70,70),(20,20,20,255))
for i in range(1,9): prev.alpha_composite(Image.open(OUT+"/avatars/%d.png"%i).resize((64,64)),((i-1)*70+3,3))
prev.save(SKIN + r"/dev/out/avatars_prev.png"); print("ok")
