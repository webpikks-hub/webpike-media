import subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/webpike-media/videos/webpike-reel-09-telefon.mp4"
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




SCENES = [(0, 3.2), (3.2, 7.6), (7.6, 11.6), (11.6, 14.8)]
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


def bad_site(d, box, tl):
    x0, y0, x1, y1 = box
    # loading bar that crawls
    prog = min(1, tl / 6.0)
    d.rectangle([x0 + 20, y0 + 10, x1 - 20, y0 + 22], fill=LINE)
    d.rectangle([x0 + 20, y0 + 10, x0 + 20 + (x1 - x0 - 40) * prog, y0 + 22], fill=MUTED)
    # tiny desktop layout squeezed + cut off to the right
    fs = ImageFont.truetype(FB, 15)
    yy = y0 + 50
    d.rectangle([x0 + 20, yy, x1 - 6, yy + 40], fill=(200, 200, 205))
    yy += 60
    for k in range(9):
        d.text((x0 + 20, yy + k * 24), "Mirë se vini në faqen tonë zyrtare, ku mund të gjeni informacione rreth", font=fs, fill=MUTED)
    yy += 9 * 24 + 20
    for c in range(3):
        d.rectangle([x0 + 20 + c * 150, yy, x0 + 150 + c * 150, yy + 110], fill=(215, 215, 220))
    yy += 140
    for k in range(6):
        d.text((x0 + 20, yy + k * 24), "Menyja (PDF, 12 MB) · Kontakti · Rreth nesh · Galeria · Lajme", font=fs, fill=MUTED)


def good_site(d, box, tl):
    x0, y0, x1, y1 = box
    M = x0 + 34
    fh = font(FD, 52, 700); fb = font(FB, 30, 500); fbt = font(FD, 38, 700)
    p = ease(tl / 0.4)
    d.text((M, y0 + 20), "Restoranti", font=fb, fill=MUTED)
    d.text((M, y0 + 58), "Ura", font=fh, fill=INK)
    btns = [("Menyja", PIKA, INK), ("Rezervo", DETI, WHITE), ("Lokacioni", INK, WHITE)]
    for i, (s, bg, fg) in enumerate(btns):
        q = ease((tl - 0.3 - i * 0.25) / 0.4)
        if q <= 0:
            continue
        by = y0 + 170 + i * 130 + (1 - q) * 30
        d.rounded_rectangle([M, by, x1 - 34, by + 105], radius=24, fill=mix(WHITE, bg, q))
        d.text((M + 36, by + 30), s, font=fbt, fill=mix(WHITE, fg, q))
        d.text((x1 - 34 - 60, by + 26), "→", font=fbt, fill=mix(WHITE, fg, q))
    q = ease((tl - 1.2) / 0.4)
    if q > 0:
        d.text((M, y0 + 580), "Hapur sot 10:00 – 23:00", font=fb, fill=mix(WHITE, DETI, q))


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
        text_block(img, ["Uebfaqja jote", "hapet mirë në", "telefon?"], F_HUGE, M, 620, fg, tl - 0.3, accent="telefon?")
        p = ease((tl - 1.3) / 0.5)
        if p > 0:
            d = ImageDraw.Draw(img)
            d.text((M, 1100 + (1 - p) * 30), "Shumica e klientëve të kërkojnë", font=F_BODY, fill=mix(INK, (163, 167, 174), p))
            d.text((M, 1162 + (1 - p) * 30), "nga telefoni.", font=F_BODY, fill=mix(INK, (163, 167, 174), p))

    elif si == 1:
        text_block(img, ["Kështu e sheh", "klienti:"], F_BIG, M, 170, INK, tl, accent="klienti:")
        box = phone(d, 250, 440, 580, 1060)
        bad_site(d, box, tl)
        tags = ["Shkronja të vogla", "Duhet zoom", "Ngarkohet ngadalë"]
        for i, s in enumerate(tags):
            q = ease((tl - 0.9 - i * 0.6) / 0.4)
            if q <= 0:
                continue
            tw = d.textlength(s, font=F_SMALL) + 60
            tx = (90 if i % 2 == 0 else W - 90 - tw) + (1 - q) * (-60 if i % 2 == 0 else 60)
            ty = 620 + i * 260
            d.rounded_rectangle([tx, ty, tx + tw, ty + 80], radius=40, fill=PIKA)
            d.text((tx + 30, ty + 16), s, font=F_SMALL, fill=WHITE)
        q = ease((tl - 2.9) / 0.5)
        if q > 0:
            s = "…dhe ai largohet."
            d.text((W / 2 - d.textlength(s, font=F_MED) / 2, 1580 + (1 - q) * 30), s, font=F_MED, fill=mix(SURF, PIKA, q))

    elif si == 2:
        text_block(img, ["Uebfaqe nga", "Webpikë:"], F_BIG, M, 170, INK, tl, accent="Webpikë:")
        box = phone(d, 250, 440, 580, 1060)
        good_site(d, box, tl)
        tags = ["E qartë", "Me një klik", "E shpejtë"]
        for i, s in enumerate(tags):
            q = ease((tl - 1.0 - i * 0.5) / 0.4)
            if q <= 0:
                continue
            tw = d.textlength(s, font=F_SMALL) + 100
            tx = (90 if i % 2 == 0 else W - 90 - tw) + (1 - q) * (-60 if i % 2 == 0 else 60)
            ty = 620 + i * 260
            d.rounded_rectangle([tx, ty, tx + tw, ty + 80], radius=40, fill=DETI)
            cx, cy = tx + 40, ty + 40
            d.line([cx - 12, cy, cx - 3, cy + 10, cx + 13, cy - 10], fill=WHITE, width=7, joint="curve")
            d.text((tx + 70, ty + 16), s, font=F_SMALL, fill=WHITE)
        q = ease((tl - 2.6) / 0.5)
        if q > 0:
            s = "Klienti rezervon, nuk largohet."
            d.text((W / 2 - d.textlength(s, font=F_MED) / 2, 1580 + (1 - q) * 30), s, font=F_MED, fill=mix(SURF, DETI, q))

    else:
        p = ease(tl / 0.6)
        logo(d, W / 2, 620 - (1 - p) * 40, F_HUGE, TXT_LIGHT, p)
        p2 = ease((tl - 0.5) / 0.5)
        if p2 > 0:
            for j, s in enumerate(["Uebfaqe që punon", "mirë në çdo telefon."]):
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
            d.text((W / 2 - d.textlength(s, font=F_SMALL) / 2, 1280), s, font=F_SMALL, fill=mix(INK, (163, 167, 174), p4))

    d.rectangle([0, H - 10, int(W * t / DUR), H], fill=PIKA)
    return img


def main():
    n = int(DUR * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        pr.stdin.write(frame(i / FPS).tobytes())
    pr.stdin.close(); pr.wait()
    if len(sys.argv) > 2:
        for ts in (2.9, 7.3, 11.3, 14.6):
            frame(ts).resize((540, 960)).save(f"{sys.argv[2]}/frame_{ts}.png")


main()
