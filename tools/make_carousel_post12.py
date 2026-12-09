# Karusel 1080x1350: "Do uebfaqe? Përgatit këto 4 gjëra" (Webpikë)
import os, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "fonts", "SpaceGrotesk%5Bwght%5D.ttf")
FB = os.path.join(HERE, "fonts", "PlusJakartaSans%5Bwght%5D.ttf")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "images", "post-12")

SURF = (250, 248, 244); INK = (20, 22, 26); MUTED = (91, 96, 104); GREY = (163, 167, 174)
PIKA = (255, 90, 31); DETI = (14, 124, 107); LINE = (228, 224, 216); LIGHT = (243, 241, 236); WHITE = (255, 255, 255)

def font(path, size, wght):
    f = ImageFont.truetype(path, size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f

F_HUGE = font(FD, 112, 700); F_BIG = font(FD, 88, 700); F_TITLE = font(FD, 84, 700); F_MED = font(FD, 54, 700)
F_NUM = font(FD, 220, 700); F_BODY = font(FB, 46, 500); F_SMALL = font(FB, 34, 700); F_TAG = font(FD, 36, 700)
F_CHIP = font(FB, 36, 700)

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def base(dark):
    img = Image.new("RGB", (W, H), INK if dark else SURF)
    d = ImageDraw.Draw(img)
    col = (44, 47, 53) if dark else LINE
    for y in range(54, H, 72):
        for x in range(54, W, 72):
            d.ellipse([x-3, y-3, x+3, y+3], fill=col)
    return img, d

def logo(d, cx, y, f, color):
    word = "Webpik"; wlen = d.textlength(word + "e", font=f); x = cx - wlen/2
    d.text((x, y), word + "e", font=f, fill=color)
    ex = x + d.textlength(word, font=f); ew = d.textlength("e", font=f)
    r = f.size*0.07; top = y + f.size*0.18
    for k in (-1, 1):
        dx = ex + ew/2 + k*ew*0.22
        d.ellipse([dx-r, top-r, dx+r, top+r], fill=PIKA)

def footer(d, i, n, dark):
    logo(d, 150, H-110, F_TAG, LIGHT if dark else INK)
    s = f"{i}/{n}"
    d.text((W-90-d.textlength(s, font=F_SMALL), H-104), s, font=F_SMALL, fill=GREY if dark else MUTED)

def lines_draw(d, lines, f, x, y, color, accent=None, lh=1.1):
    for ln in lines:
        if accent and accent in ln:
            pre, post = ln.split(accent, 1)
            d.text((x, y), pre, font=f, fill=color); px = x + d.textlength(pre, font=f)
            d.text((px, y), accent, font=f, fill=PIKA)
            d.text((px + d.textlength(accent, font=f), y), post, font=f, fill=color)
        else:
            d.text((x, y), ln, font=f, fill=color)
        y += f.size*lh
    return y


def x_mark(d, cx, cy, r, col):
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=col)
    k = r*0.42
    d.line([(cx-k, cy-k), (cx+k, cy+k)], fill=WHITE, width=max(5, int(r/5)))
    d.line([(cx-k, cy+k), (cx+k, cy-k)], fill=WHITE, width=max(5, int(r/5)))

def v_mark(d, cx, cy, r, col):
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=col)
    w = max(6, int(r/4.5))
    d.line([(cx-r*0.45, cy+r*0.02), (cx-r*0.1, cy+r*0.38)], fill=WHITE, width=w)
    d.line([(cx-r*0.1, cy+r*0.38), (cx+r*0.48, cy-r*0.35)], fill=WHITE, width=w)


import math
def icon_logo(d, cx, cy):
    d.rounded_rectangle([cx-140, cy-140, cx+140, cy+140], radius=40, fill=WHITE, outline=INK, width=8)
    d.ellipse([cx-80, cy-95, cx+80, cy+65], fill=INK)
    d.ellipse([cx-28, cy-43, cx+28, cy+13], fill=PIKA)
    for k, c in enumerate([PIKA, DETI, INK, LINE]):
        x = cx-96 + k*64
        d.ellipse([x-20, cy+88-20, x+20, cy+88+20], fill=c, outline=INK if c == LINE else None, width=3)

def icon_photo(d, cx, cy):
    d.rounded_rectangle([cx-150, cy-100, cx+150, cy+120], radius=30, fill=INK)
    d.rounded_rectangle([cx-80, cy-135, cx+10, cy-95], radius=12, fill=INK)
    d.ellipse([cx-75, cy-65, cx+75, cy+85], fill=WHITE)
    d.ellipse([cx-48, cy-38, cx+48, cy+58], fill=DETI)
    d.ellipse([cx-18, cy-8, cx+8, cy+18], fill=WHITE)
    d.ellipse([cx+95, cy-75, cx+125, cy-45], fill=PIKA)

def icon_menu(d, cx, cy):
    d.rounded_rectangle([cx-120, cy-155, cx+120, cy+155], radius=24, fill=WHITE, outline=INK, width=8)
    d.text((cx - d.textlength("MENU", font=font(FD, 44, 700))/2, cy-130), "MENU", font=font(FD, 44, 700), fill=INK)
    for k in range(4):
        y = cy-45 + k*52
        d.line([(cx-85, y), (cx+15 - (k%2)*30, y)], fill=LINE, width=10)
        d.text((cx+40, y-20), "€", font=font(FD, 40, 700), fill=PIKA)

def icon_pin(d, cx, cy):
    d.ellipse([cx-150, cy+90, cx+150, cy+150], fill=LINE)
    d.ellipse([cx-100, cy-160, cx+100, cy+40], fill=PIKA)
    d.polygon([(cx-88, cy-20), (cx+88, cy-20), (cx, cy+120)], fill=PIKA)
    d.ellipse([cx-40, cy-100, cx+40, cy-20], fill=WHITE)
    d.ellipse([cx+60, cy+20, cx+160, cy+120], fill=WHITE, outline=INK, width=7)
    d.line([(cx+110, cy+70), (cx+110, cy+38)], fill=INK, width=7)
    d.line([(cx+110, cy+70), (cx+135, cy+80)], fill=INK, width=7)

ITEMS = [
    ("Logo & ngjyrat", "Edhe nëse logo është e thjeshtë, ajo e bën uebfaqen të duket si biznesi yt.", "S'ke logo? E rregullojmë bashkë.", icon_logo),
    ("Foto të vërteta", "Lokali, ushqimi, ekipi. Klienti beson më shumë fotot reale se fotot nga interneti.", "Mjafton telefoni dhe drita e ditës.", icon_photo),
    ("Menyja & çmimet", "Lista e plotë e produkteve ose shërbimeve, me çmime të sakta.", "Edhe një foto e menysë së letrës mjafton.", icon_menu),
    ("Adresa & orari", "Ku ndodheni dhe kur jeni hapur. Kjo është ajo që klientët kërkojnë më së shumti.", "Shto edhe ditët e festave.", icon_pin),
]
N = len(ITEMS) + 2

def check_box(d, x, y, s, done):
    d.rounded_rectangle([x, y, x+s, y+s], radius=14, fill=DETI if done else None, outline=DETI if done else GREY, width=6)
    if done:
        w = 9
        d.line([(x+s*0.22, y+s*0.52), (x+s*0.42, y+s*0.72)], fill=WHITE, width=w)
        d.line([(x+s*0.42, y+s*0.72), (x+s*0.8, y+s*0.3)], fill=WHITE, width=w)

def slide_hook():
    img, d = base(True)
    for k in range(2):
        cx = M + 22 + k*64; d.ellipse([cx-22, 230-22, cx+22, 230+22], fill=PIKA)
    y = lines_draw(d, ["Do uebfaqe?", "Përgatit këto", "4 gjëra"], F_HUGE, M, 300, LIGHT, accent="4 gjëra")
    y += 40
    for i, (t, *_ ) in enumerate(ITEMS):
        check_box(d, M, y, 56, False)
        d.text((M+86, y+2), t, font=F_MED, fill=LIGHT if i else LIGHT); y += 86
    d.text((M, y+40), "Rrëshqit  →", font=F_MED, fill=PIKA)
    footer(d, 1, N, True); return img

def slide_item(i, title, why, tip, icon):
    img, d = base(False)
    d.text((M-8, 190), f"0{i}", font=F_NUM, fill=PIKA)
    d.text((M, 460), f"HAPI {i} NGA 4", font=F_TAG, fill=DETI)
    cx, cy = W - M - 190, 360
    d.ellipse([cx-190, cy-190, cx+190, cy+190], fill=LIGHT, outline=LINE, width=4)
    icon(d, cx, cy)
    y = 640
    check_box(d, M, y+14, 66, True)
    y = lines_draw(d, wrap(d, title, F_TITLE, W-2*M-100), F_TITLE, M+100, y, INK, lh=1.08)
    y += 40
    for ln in wrap(d, why, F_BODY, W-2*M):
        d.text((M, y), ln, font=F_BODY, fill=MUTED); y += int(F_BODY.size*1.42)
    y += 50
    fb = font(FB, 44, 700)
    fl = wrap(d, tip, fb, W-2*M-190)
    lh = int(F_BODY.size*1.42); ch = len(fl)*lh + 100
    d.rounded_rectangle([M, y, W-M, y+ch], radius=28, fill=(255, 236, 226))
    d.ellipse([M+40, y+ch/2-38, M+116, y+ch/2+38], fill=PIKA)
    d.text((M+78 - d.textlength("!", font=F_MED)/2, y+ch/2-34), "!", font=F_MED, fill=WHITE)
    d.text((M+150, y+28), "KËSHILLË", font=font(FB, 26, 800), fill=PIKA)
    ty = y + 66
    for ln in fl:
        d.text((M+150, ty), ln, font=fb, fill=INK); ty += lh
    footer(d, i+1, N, False); return img

def slide_cta():
    img, d = base(True)
    logo(d, W/2, 240, font(FD, 150, 700), LIGHT)
    y = 500
    for ln in ["I ke gati?", "Pjesën tjetër", "e bëjmë ne."]:
        tw = d.textlength(ln, font=F_BIG); d.text(((W-tw)/2, y), ln, font=F_BIG, fill=PIKA if ln == "I ke gati?" else LIGHT); y += 100
    sub = "Dizajni, ndërtimi dhe vendosja online për restorante & biznese lokale në Kosovë."
    y += 30
    for ln in wrap(d, sub, F_BODY, W-2*M-40):
        tw = d.textlength(ln, font=F_BODY); d.text(((W-tw)/2, y), ln, font=F_BODY, fill=GREY); y += 64
    bt = "Na shkruaj në DM"; bw = d.textlength(bt, font=F_MED)
    bx = (W-bw)/2 - 60; by = y + 80
    d.rounded_rectangle([bx, by, bx+bw+120, by+120], radius=60, fill=PIKA)
    d.text((bx+60, by+28), bt, font=F_MED, fill=WHITE)
    d.text(((W-d.textlength("@webpike", font=F_SMALL))/2, by+170), "@webpike", font=F_SMALL, fill=GREY)
    return img

M = 90
os.makedirs(OUT, exist_ok=True)
slides = [slide_hook()] + [slide_item(i+1, *it) for i, it in enumerate(ITEMS)] + [slide_cta()]
for i, s in enumerate(slides, 1):
    p = os.path.join(OUT, f"webpike-post-12-slide-{i}.jpg"); s.save(p, "JPEG", quality=92); print(p)
