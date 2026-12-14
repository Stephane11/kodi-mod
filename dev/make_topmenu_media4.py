import os as _os
SKIN = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))).replace("\\", "/")  # skin folder (this file lives in dev/)
from PIL import Image, ImageDraw, ImageFont
OUT = SKIN + r"/media/topmenu"
SS = 8; S = 48  # icons 48x48 (shown at 36)
def canvas(): 
    im = Image.new("RGBA",(S*SS,S*SS),(0,0,0,0)); return im, ImageDraw.Draw(im)
def save(im, name): im.resize((S,S),Image.LANCZOS).save(OUT+"/"+name)
c = S*SS/2
# play: white disc, dark triangle
im,d = canvas(); d.ellipse((0,0,S*SS-1,S*SS-1), fill="white")
d.polygon([(c-0.16*S*SS, c-0.22*S*SS),(c-0.16*S*SS, c+0.22*S*SS),(c+0.24*S*SS, c)], fill=(20,20,20,255)); save(im,"hc_play.png")
def ring():
    im,d = canvas(); w = int(2.2*SS*S/36)
    d.ellipse((w//2,w//2,S*SS-1-w//2,S*SS-1-w//2), outline=(255,255,255,170), width=w, fill=(42,42,42,153)); return im,d
lw = int(2.6*SS*S/36)
im,d = ring(); a=0.2*S*SS; d.line((c-a,c,c+a,c),fill="white",width=lw); d.line((c,c-a,c,c+a),fill="white",width=lw); save(im,"hc_add.png")
im,d = ring(); d.line([(c-0.18*S*SS,c+0.0*S*SS),(c-0.05*S*SS,c+0.13*S*SS),(c+0.2*S*SS,c-0.13*S*SS)],fill="white",width=lw,joint="curve"); save(im,"hc_check.png")
im,d = ring(); d.line([(c-0.17*S*SS,c-0.07*S*SS),(c,c+0.1*S*SS),(c+0.17*S*SS,c-0.07*S*SS)],fill="white",width=lw,joint="curve"); save(im,"hc_more.png")
im,d = ring(); f = ImageFont.truetype(r"C:/Windows/Fonts/segmdl2.ttf", int(0.5*S*SS))
g = "\ue8e1"  # Segoe MDL2 "Like"
b = d.textbbox((0,0),g,font=f); d.text((c-(b[2]+b[0])/2, c-(b[3]+b[1])/2), g, font=f, fill="white"); save(im,"hc_like.png")
# media (rounded top) and panel (rounded bottom) shapes for a 411 x (231 + 170) card
W,H1,H2,R = 411,231,170,8
def shape(w,h,top):
    im = Image.new("RGBA",(w*4,h*4),(0,0,0,0)); d = ImageDraw.Draw(im)
    if top: d.rounded_rectangle((0,0,w*4-1,h*4+R*8),R*4,fill="white")
    else: d.rounded_rectangle((0,-R*8,w*4-1,h*4-1),R*4,fill="white")
    return im.resize((w,h),Image.LANCZOS)
shape(W,H1,True).save(OUT+"/hc_media_mask.png"); shape(W,H2,False).save(OUT+"/hc_panel.png")
# soft shadow
sh = Image.new("RGBA",(W+60,H1+H2+60),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((30,30,W+30,H1+H2+30),14,fill=(0,0,0,200))
from PIL import ImageFilter; sh.filter(ImageFilter.GaussianBlur(14)).save(OUT+"/hc_shadow.png")
# small outlined box for "HD"
im = Image.new("RGBA",(36*4,22*4),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle((2,2,36*4-3,22*4-3),8,outline=(255,255,255,180),width=5); im.resize((36,22),Image.LANCZOS).save(OUT+"/hc_box.png")
prev = Image.new("RGBA",(5*60,60),(24,24,24,255))
for i,n in enumerate(["hc_play","hc_add","hc_check","hc_like","hc_more"]): prev.alpha_composite(Image.open(OUT+"/%s.png"%n),(i*60+6,6))
prev.resize((600,120)).save(SKIN + r"/dev/out/hc_icons.png"); print("ok")
