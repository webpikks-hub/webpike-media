# Karusel 1080x1350: "4 gabime që ua largojnë klientët nga uebfaqja" (Webpikë)
import os, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "fonts", "SpaceGrotesk%5Bwght%5D.ttf")
FB = os.path.join(HERE, "fonts", "PlusJakartaSans%5Bwght%5D.ttf")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "images", "post-10")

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

# ikona për secilin gabim
def icon_clock(d, cx, cy):
    d.ellipse([cx-140, cy-140, cx+140, cy+140], fill=WHITE, outline=INK, width=10)
    for a in range(12):
        import math
        t = a*math.pi/6; r1, r2 = 112, 126
        d.line([(cx+r1*math.sin(t), cy-r1*math.cos(t)), (cx+r2*math.sin(t), cy-r2*math.cos(t))], fill=GREY, width=6)
    d.line([(cx, cy), (cx, cy-90)], fill=INK, width=12)
    d.line([(cx, cy), (cx+65, cy+30)], fill=INK, width=12)
    d.ellipse([cx-14, cy-14, cx+14, cy+14], fill=PIKA)
    x_mark(d, cx+115, cy+115, 46, (210, 80, 60))

def icon_pdf(d, cx, cy):
    d.polygon([(cx-110, cy-150), (cx+60, cy-150), (cx+110, cy-100), (cx+110, cy+150), (cx-110, cy+150)], fill=WHITE, outline=INK)
    d.line([(cx-110, cy-150), (cx+60, cy-150), (cx+110, cy-100), (cx+110, cy+150), (cx-110, cy+150), (cx-110, cy-150)], fill=INK, width=8)
    d.rounded_rectangle([cx-80, cy-110, cx+20, cy-60], radius=10, fill=(210, 80, 60))
    d.text((cx-70, cy-108), "PDF", font=font(FD, 38, 700), fill=WHITE)
    for k in range(5):
        y = cy-20 + k*30
        d.line([(cx-80, y), (cx+80 - (k%2)*40, y)], fill=LINE, width=8)
    # lupa
    d.ellipse([cx+20, cy+20, cx+120, cy+120], outline=INK, width=10)
    d.line([(cx+108, cy+108), (cx+150, cy+150)], fill=INK, width=14)

def icon_button(d, cx, cy):
    d.rounded_rectangle([cx-95, cy-165, cx+95, cy+165], radius=36, fill=INK)
    d.rounded_rectangle([cx-78, cy-135, cx+78, cy+135], radius=20, fill=WHITE)
    for k in range(6):
        y = cy-110 + k*34
        d.line([(cx-58, y), (cx+58 - (k%3)*30, y)], fill=LINE, width=10)
    # kursor me pikëpyetje
    d.ellipse([cx+40, cy+60, cx+150, cy+170], fill=PIKA)
    q = font(FD, 80, 700); d.text((cx+95 - d.textlength("?", font=q)/2, cy+68), "?", font=q, fill=WHITE)

def icon_lang(d, cx, cy):
    d.rounded_rectangle([cx-150, cy-130, cx+30, cy+10], radius=30, fill=DETI)
    d.polygon([(cx-110, cy+10), (cx-70, cy+10), (cx-120, cy+55)], fill=DETI)
    f = font(FD, 64, 700)
    d.text((cx-60 - d.textlength("SQ", font=f)/2, cy-98), "SQ", font=f, fill=WHITE)
    d.rounded_rectangle([cx-30, cy-10, cx+150, cy+130], radius=30, fill=WHITE, outline=INK, width=8)
    d.polygon([(cx+70, cy+130), (cx+110, cy+130), (cx+120, cy+175)], fill=INK)
    d.text((cx+60 - d.textlength("EN", font=f)/2, cy+22), "EN", font=f, fill=INK)

ITEMS = [
    ("Orari i vjetër", "Klienti vjen, e gjen derën mbyllur — dhe herën tjetër shkon diku tjetër.", "Orari & festat gjithmonë të sakta.", icon_clock),
    ("Menyja vetëm si PDF", "Duhet zoom, hapet ngadalë dhe në telefon s'lexohet fare.", "Meny online me tekst, foto e çmime.", icon_pdf),
    ("Asnjë buton i qartë", "Klienti s'di ku të klikojë: si rezervoj? ku ndodheni?", "Butona të mëdhenj: Rezervo, Lokacioni.", icon_button),
    ("Vetëm një gjuhë", "Turistët dhe diaspora kërkojnë edhe në anglisht.", "Shqip + English, me një klik.", icon_lang),
]
N = len(ITEMS) + 2

def slide_hook():
    img, d = base(True)
    for k in range(2):
        cx = M + 22 + k*64; d.ellipse([cx-22, 290-22, cx+22, 290+22], fill=PIKA)
    y = lines_draw(d, ["4 gabime që", "ua largojnë", "klientët nga", "uebfaqja"], F_HUGE, M, 370, LIGHT, accent="4 gabime")
    d.text((M, y+40), "A e bën edhe biznesi yt ndonjërin?", font=F_BODY, fill=GREY)
    d.text((M, y+140), "Rrëshqit  →", font=F_MED, fill=PIKA)
    footer(d, 1, N, True); return img

def slide_item(i, title, prob, fix, icon):
    img, d = base(False)
    d.text((M-8, 190), f"0{i}", font=F_NUM, fill=PIKA)
    d.text((M, 460), "GABIMI", font=F_TAG, fill=(210, 80, 60))
    cx, cy = W - M - 190, 360
    d.ellipse([cx-190, cy-190, cx+190, cy+190], fill=LIGHT, outline=LINE, width=4)
    icon(d, cx, cy)
    y = 660
    y = lines_draw(d, wrap(d, title, F_TITLE, W-2*M), F_TITLE, M, y, INK, lh=1.08)
    y += 40
    for ln in wrap(d, prob, F_BODY, W-2*M):
        d.text((M, y), ln, font=F_BODY, fill=MUTED); y += int(F_BODY.size*1.42)
    y += 60
    fl = wrap(d, fix, F_BODY, W-2*M-190)
    lh = int(F_BODY.size*1.42); ch = max(len(fl)*lh, 70) + 90
    d.rounded_rectangle([M, y, W-M, y+ch], radius=28, fill=(225, 242, 238))
    v_mark(d, M+75, y+ch/2, 38, DETI)
    d.text((M+140, y+28), "ZGJIDHJA", font=font(FB, 26, 800), fill=DETI)
    ty = y + 66 - (0)
    for ln in fl:
        d.text((M+140, ty), ln, font=font(FB, 44, 700), fill=INK); ty += lh
    footer(d, i+1, N, False); return img

def slide_cta():
    img, d = base(True)
    logo(d, W/2, 260, font(FD, 150, 700), LIGHT)
    y = 520
    for ln in ["Ne i rregullojmë", "të 4-at."]:
        tw = d.textlength(ln, font=F_BIG); d.text(((W-tw)/2, y), ln, font=F_BIG, fill=LIGHT); y += 100
    sub = "Uebfaqe të qarta e të shpejta për restorante & biznese lokale në Kosovë."
    y += 30
    for ln in wrap(d, sub, F_BODY, W-2*M-40):
        tw = d.textlength(ln, font=F_BODY); d.text(((W-tw)/2, y), ln, font=F_BODY, fill=GREY); y += 64
    bt = "Na shkruaj në DM"; bw = d.textlength(bt, font=F_MED)
    bx = (W-bw)/2 - 60; by = y + 90
    d.rounded_rectangle([bx, by, bx+bw+120, by+120], radius=60, fill=PIKA)
    d.text((bx+60, by+28), bt, font=F_MED, fill=WHITE)
    d.text(((W-d.textlength("@webpike", font=F_SMALL))/2, by+170), "@webpike", font=F_SMALL, fill=GREY)
    return img

M = 90
os.makedirs(OUT, exist_ok=True)
slides = [slide_hook()] + [slide_item(i+1, *it) for i, it in enumerate(ITEMS)] + [slide_cta()]
for i, s in enumerate(slides, 1):
    p = os.path.join(OUT, f"webpike-post-10-slide-{i}.jpg"); s.save(p, "JPEG", quality=92); print(p)
