import subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/webpike-media/videos/webpike-reel-15-diaspora.mp4"
FD = "/home/claude/webpike-media/tools/fonts/SpaceGrotesk%5Bwght%5D.ttf"
FB = "/home/claude/webpike-media/tools/fonts/PlusJakartaSans%5Bwght%5D.ttf"

SURF = (250, 248, 244); INK = (20, 22, 26); MUTED = (91, 96, 104)
PIKA = (255, 90, 31); PIKA_SOFT = (255, 227, 214); DETI = (14, 124, 107); LINE = (228, 224, 216)


def font(path, size, wght):
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f

F_HUGE = font(FD, 128, 700)
F_BIG = font(FD, 96, 700)
F_MED = font(FD, 64, 600)
F_BODY = font(FB, 46, 500)
F_SMALL = font(FB, 38, 600)


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=f) <= maxw:
            cur = test
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def dot_grid(d, bg_dark):
    col = (44, 47, 53) if bg_dark else LINE
    for y in range(60, H, 72):
        for x in range(60, W, 72):
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=col)


def text_block(img, lines, f, x, y, color, t_local, stagger=0.12, lh=1.12, accent=None):
    d = ImageDraw.Draw(img)
    size = f.size
    for i, ln in enumerate(lines):
        p = ease((t_local - i * stagger) / 0.5)
        if p <= 0:
            continue
        dy = int((1 - p) * 60)
        c = tuple(int(bg + (fg - bg) * p) for fg, bg in zip(color, img.getpixel((5, 5))[:3]))
        if accent and accent in ln:
            pre, post = ln.split(accent, 1)
            d.text((x, y + i * size * lh + dy), pre, font=f, fill=c)
            px = x + d.textlength(pre, font=f)
            ac = tuple(int(bg + (fg - bg) * p) for fg, bg in zip(PIKA, img.getpixel((5, 5))[:3]))
            d.text((px, y + i * size * lh + dy), accent, font=f, fill=ac)
            d.text((px + d.textlength(accent, font=f), y + i * size * lh + dy), post, font=f, fill=c)
        else:
            d.text((x, y + i * size * lh + dy), ln, font=f, fill=c)
    return y + len(lines) * size * lh


def logo(d, cx, cy, f, color, scale_p=1.0):
    word = "Webpik"
    wlen = d.textlength(word + "e", font=f)
    x = cx - wlen / 2
    d.text((x, cy), word + "e", font=f, fill=color)
    # orange ë dots
    ex = x + d.textlength(word, font=f)
    ew = d.textlength("e", font=f)
    r = f.size * 0.07 * scale_p
    top = cy + f.size * 0.18
    for k in (-1, 1):
        dx = ex + ew / 2 + k * ew * 0.22
        d.ellipse([dx - r, top - r, dx + r, top + r], fill=PIKA)




SCENES = [(0, 3.2), (3.2, 7.6), (7.6, 11.8), (11.8, 14.8)]
DUR = 14.8
CUTS = [a for a, _ in SCENES[1:]]
WHITE = (255, 255, 255)
TXT_LIGHT = (243, 241, 236)


def mix(a, b, p):
    return tuple(int(a[i] + (b[i] - a[i]) * p) for i in range(3))


def phone(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=60, fill=INK)
    d.rounded_rectangle([x + 18, y + 18, x + w - 18, y + h - 18], radius=44, fill=WHITE)
    d.rounded_rectangle([x + w / 2 - 70, y + 34, x + w / 2 + 70, y + 62], radius=14, fill=INK)
    return x + 18, y + 80, x + w - 18, y + h - 18



SEARCHES = ["restaurant near me", "Restaurant in der Nähe", "ku të ha darkë në Prishtinë"]
RESULTS = [("Restoranti A", "★ 4.6 · Uebfaqe · Menyja"), ("Lokali B", "★ 4.4 · Uebfaqe · Rezervo"), ("Kafe-Bar C", "★ 4.5 · Uebfaqe · Orari")]
GREY = (163, 167, 174)
RED = (214, 48, 49)


def search_scene(d, tl):
    fq = font(FB, 40, 600)
    # search bar
    bx0, by0, bx1, by1 = 90, 380, W - 90, 490
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=55, fill=WHITE, outline=LINE, width=3)
    d.ellipse([bx0 + 40, by0 + 34, bx0 + 78, by0 + 72], outline=MUTED, width=6)
    d.line([bx0 + 72, by0 + 68, bx0 + 88, by0 + 84], fill=MUTED, width=6)
    # cycle through searches, typing effect
    idx = min(2, int(max(0, tl - 0.3) / 0.9))
    s = SEARCHES[idx]
    local = max(0, tl - 0.3 - idx * 0.9)
    nch = len(s) if idx == 2 and local > 0.7 else int(min(1, local / 0.6) * len(s))
    txt = s[:nch]
    d.text((bx0 + 110, by0 + 30), txt, font=fq, fill=INK)
    if int(tl * 3) % 2 == 0:
        cx = bx0 + 112 + d.textlength(txt, font=fq)
        d.rectangle([cx, by0 + 32, cx + 4, by0 + 80], fill=PIKA)
    # results
    for i, (n, meta) in enumerate(RESULTS):
        p = ease((tl - 2.2 - i * 0.2) / 0.4)
        if p <= 0:
            continue
        y = 560 + i * 170 + (1 - p) * 30
        d.rounded_rectangle([90, y, W - 90, y + 140], radius=28, fill=mix(SURF, WHITE, p), outline=mix(SURF, LINE, p), width=2)
        d.ellipse([130, y + 45, 180, y + 95], fill=mix(SURF, DETI, p))
        d.text((210, y + 22), n, font=font(FD, 44, 700), fill=mix(SURF, INK, p))
        d.text((210, y + 80), meta, font=font(FB, 32, 500), fill=mix(SURF, MUTED, p))
    # your business missing
    p = ease((tl - 3.0) / 0.4)
    if p > 0:
        y = 1100 + (1 - p) * 30
        x0, x1 = 90, W - 90
        # dashed outline
        for xx in range(x0, x1, 40):
            d.line([xx, y, min(xx + 22, x1), y], fill=mix(SURF, RED, p), width=4)
            d.line([xx, y + 160, min(xx + 22, x1), y + 160], fill=mix(SURF, RED, p), width=4)
        for yy in range(int(y), int(y + 160), 40):
            d.line([x0, yy, x0, min(yy + 22, y + 160)], fill=mix(SURF, RED, p), width=4)
            d.line([x1, yy, x1, min(yy + 22, y + 160)], fill=mix(SURF, RED, p), width=4)
        s = "Biznesi yt?  Nuk shfaqet."
        d.text((W / 2 - d.textlength(s, font=F_MED) / 2, y + 44), s, font=F_MED, fill=mix(SURF, RED, p))
    q = ease((tl - 3.5) / 0.5)
    if q > 0:
        for j, s in enumerate(["Ata shkojnë", "te tjetri."]):
            d.text((W / 2 - d.textlength(s, font=F_MED) / 2, 1360 + j * 84 + (1 - q) * 30), s, font=F_MED, fill=mix(SURF, INK, q))


def site(d, box, tl):
    x0, y0, x1, y1 = box
    M = x0 + 34
    fh = font(FD, 46, 700); fb = font(FB, 28, 500); fl = font(FB, 26, 600); fv = font(FD, 32, 700)
    d.text((M, y0 + 16), "restorantiura.com", font=fb, fill=MUTED)
    d.text((M, y0 + 52), "Restoranti Ura", font=fh, fill=INK)
    # language chips
    langs = ["SQ", "EN", "DE"]
    active = min(2, int(max(0, tl - 0.4) / 0.7))
    for i, l in enumerate(langs):
        cx = M + i * 100
        on = i == active
        d.rounded_rectangle([cx, y0 + 122, cx + 84, y0 + 172], radius=25, fill=PIKA if on else (247, 246, 243), outline=PIKA if on else LINE, width=2)
        d.text((cx + 42 - d.textlength(l, font=fl) / 2, y0 + 132), l, font=fl, fill=WHITE if on else MUTED)
    rows_by_lang = [
        [("Menyja", "Me çmime & foto", INK), ("Lokacioni", "Hap në Google Maps", INK), ("Rezervo", "Zgjidh datën & orën", PIKA)],
        [("Menu", "Prices & photos", INK), ("Location", "Open in Google Maps", INK), ("Book", "Pick date & time", PIKA)],
        [("Speisekarte", "Preise & Fotos", INK), ("Standort", "In Google Maps öffnen", INK), ("Reservieren", "Datum & Uhrzeit", PIKA)],
    ]
    rows = rows_by_lang[active]
    for i, (lab, val, c) in enumerate(rows):
        q = ease((tl - 0.2 - i * 0.22) / 0.4)
        if q <= 0:
            continue
        yy = y0 + 200 + i * 140 + (1 - q) * 30
        d.rounded_rectangle([M, yy, x1 - 34, yy + 120], radius=22, fill=mix(WHITE, (247, 246, 243), q), outline=mix(WHITE, LINE, q), width=2)
        d.ellipse([M + 22, yy + 40, M + 62, yy + 80], fill=mix(WHITE, c, q))
        d.text((M + 84, yy + 18), lab, font=fl, fill=mix(WHITE, MUTED, q))
        d.text((M + 84, yy + 56), val, font=fv, fill=mix(WHITE, INK, q))


def frame(t):
    si = next(i for i, (a, b) in enumerate(SCENES) if a <= t < b) if t < DUR else 3
    a, b = SCENES[si]
    tl = t - a
    dark = si in (0, 3)
    img = Image.new("RGB", (W, H), INK if dark else SURF)
    d = ImageDraw.Draw(img)
    dot_grid(d, dark)
    fg = TXT_LIGHT if dark else INK
    M = 90

    if si == 0:
        for k in range(2):
            p = ease((tl - k * 0.15) / 0.4)
            r = 22 * p
            d.ellipse([M + k * 64 - r + 22, 540 - r, M + k * 64 + r + 22, 540 + r], fill=PIKA)
        text_block(img, ["Diaspora po", "vjen në", "shtëpi."], F_HUGE, M, 620, fg, tl - 0.3, accent="shtëpi.")
        p = ease((tl - 1.3) / 0.5)
        if p > 0:
            d = ImageDraw.Draw(img)
            d.text((M, 1100 + (1 - p) * 30), "A do ta gjejnë", font=F_MED, fill=mix(INK, GREY, p))
            d.text((M, 1180 + (1 - p) * 30), "biznesin tënd?", font=F_MED, fill=mix(INK, GREY, p))

    elif si == 1:
        text_block(img, ["Ata kërkojnë:"], F_BIG, M, 200, INK, tl, accent="kërkojnë:")
        search_scene(d, tl)

    elif si == 2:
        text_block(img, ["Me uebfaqe:"], F_BIG, M, 200, INK, tl, accent="uebfaqe:")
        p = ease(tl / 0.6)
        box = phone(d, 250, 360 + (1 - p) * 700, 580, 800)
        site(d, box, tl - 0.4)
        tags = ["Në Google & Maps", "Shqip · English · Deutsch", "Rezervim nga larg"]
        for i, s in enumerate(tags):
            q = ease((tl - 1.8 - i * 0.45) / 0.4)
            if q <= 0:
                continue
            tw = d.textlength(s, font=F_SMALL) + 100
            tx = W / 2 - tw / 2 + (1 - q) * (-60 if i % 2 == 0 else 60)
            ty = 1230 + i * 100
            d.rounded_rectangle([tx, ty, tx + tw, ty + 80], radius=40, fill=DETI)
            cx, cy = tx + 40, ty + 40
            d.line([cx - 12, cy, cx - 3, cy + 10, cx + 13, cy - 10], fill=WHITE, width=7, joint="curve")
            d.text((tx + 70, ty + 16), s, font=F_SMALL, fill=WHITE)
        q = ease((tl - 3.3) / 0.5)
        if q > 0:
            s = "Të gjejnë. Të kuptojnë. Vijnë."
            d.text((W / 2 - d.textlength(s, font=F_MED) / 2, 1570 + (1 - q) * 30), s, font=F_MED, fill=mix(SURF, DETI, q))

    else:
        p = ease(tl / 0.6)
        logo(d, W / 2, 620 - (1 - p) * 40, F_HUGE, TXT_LIGHT, p)
        p2 = ease((tl - 0.5) / 0.5)
        if p2 > 0:
            for j, s in enumerate(["Gati për festat", "dhe për diasporën."]):
                d.text((W / 2 - d.textlength(s, font=F_MED) / 2, 840 + j * 80), s, font=F_MED, fill=mix(INK, TXT_LIGHT, p2))
        p3 = ease((tl - 1.0) / 0.5)
        if p3 > 0:
            bw, bh = 640, 130
            bx, by = W / 2 - bw / 2, 1080 + (1 - p3) * 40
            d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=24, fill=PIKA)
            s = "Na shkruaj në DM"
            d.text((W / 2 - d.textlength(s, font=F_MED) / 2, by + 28), s, font=F_MED, fill=INK)
        p4 = ease((tl - 1.4) / 0.5)
        if p4 > 0:
            s = "@webpike"
            d.text((W / 2 - d.textlength(s, font=F_SMALL) / 2, 1280), s, font=F_SMALL, fill=mix(INK, GREY, p4))

    d.rectangle([0, H - 10, int(W * t / DUR), H], fill=PIKA)
    return img


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--frames":
        for ts in (2.9, 5.0, 7.4, 8.6, 11.5, 14.6):
            frame(ts).resize((540, 960)).save(f"{sys.argv[2]}/frame_{ts}.png")
        return
    n = int(DUR * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        pr.stdin.write(frame(i / FPS).tobytes())
    pr.stdin.close(); pr.wait()


main()
