import subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/webpike-media/videos/webpike-reel-11-qr-menu.mp4"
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




SCENES = [(0, 3.2), (3.2, 7.4), (7.4, 11.6), (11.6, 14.8)]
DUR = 14.8
CUTS = [a for a, _ in SCENES[1:]]
WHITE = (255, 255, 255)
TXT_LIGHT = (243, 241, 236)
PAPER = (246, 236, 214)


def mix(a, b, p):
    return tuple(int(a[i] + (b[i] - a[i]) * p) for i in range(3))


def phone(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=60, fill=INK)
    d.rounded_rectangle([x + 18, y + 18, x + w - 18, y + h - 18], radius=44, fill=WHITE)
    d.rounded_rectangle([x + w / 2 - 70, y + 34, x + w / 2 + 70, y + 62], radius=14, fill=INK)
    return x + 18, y + 80, x + w - 18, y + h - 18


# decorative (non-scannable) QR-style pattern, fixed
import random as _r
_rq = _r.Random(11)
QR_N = 21
QR = [[_rq.random() < 0.5 for _ in range(QR_N)] for _ in range(QR_N)]


def qr(d, x, y, size, col=INK, bg=WHITE):
    m = size / QR_N
    d.rectangle([x, y, x + size, y + size], fill=bg)
    for r in range(QR_N):
        for c in range(QR_N):
            in_f = any(r0 <= r < r0 + 7 and c0 <= c < c0 + 7 for r0, c0 in ((0, 0), (0, 14), (14, 0)))
            if in_f:
                continue
            if QR[r][c]:
                d.rectangle([x + c * m, y + r * m, x + (c + 1) * m - 1, y + (r + 1) * m - 1], fill=col)
    for r0, c0 in ((0, 0), (0, 14), (14, 0)):
        fx, fy = x + c0 * m, y + r0 * m
        d.rectangle([fx, fy, fx + 7 * m, fy + 7 * m], fill=col)
        d.rectangle([fx + m, fy + m, fx + 6 * m, fy + 6 * m], fill=bg)
        d.rectangle([fx + 2 * m, fy + 2 * m, fx + 5 * m, fy + 5 * m], fill=col)


def paper_menu(d, tl):
    x0, y0, x1, y1 = 270, 420, 810, 1170
    d.rounded_rectangle([x0 + 14, y0 + 18, x1 + 14, y1 + 18], radius=12, fill=(222, 216, 204))
    d.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=PAPER)
    fh = font(FD, 54, 700); fi = font(FB, 34, 600); fp = font(FD, 36, 700); fn = font(FD, 34, 700)
    s = "MENYJA"
    d.text(((x0 + x1) / 2 - d.textlength(s, font=fh) / 2, y0 + 50), s, font=fh, fill=INK)
    d.line([x0 + 60, y0 + 135, x1 - 60, y0 + 135], fill=(200, 190, 170), width=3)
    items = [("Pica Margarita", "4.50", "5.00"), ("Pasta Carbonara", "5.00", "5.80"),
             ("Sallatë Cezar", "3.80", "4.50"), ("Tiramisu", "2.00", "2.50")]
    for i, (n, old, new) in enumerate(items):
        yy = y0 + 180 + i * 135
        d.text((x0 + 60, yy), n, font=fi, fill=INK)
        pw = d.textlength(old + "€", font=fp)
        px = x1 - 60 - pw
        d.text((px, yy), old + "€", font=fp, fill=INK)
        q = ease((tl - 0.4 - i * 0.18) / 0.3)
        if q > 0:
            d.line([px - 6, yy + 22, px - 6 + (pw + 12) * q, yy + 22], fill=PIKA, width=6)
            if q >= 1:
                d.text((px + 6, yy + 48), new, font=fn, fill=PIKA)


def menu_site(d, box, tl):
    x0, y0, x1, y1 = box
    M = x0 + 34
    fh = font(FD, 46, 700); fb = font(FB, 28, 500); fi = font(FB, 32, 600); fp = font(FD, 34, 700)
    d.text((M, y0 + 16), "Restoranti Ura", font=fb, fill=MUTED)
    d.text((M, y0 + 52), "Menyja", font=fh, fill=INK)
    # language toggle
    lx = x1 - 34 - 150
    d.rounded_rectangle([lx, y0 + 58, lx + 150, y0 + 108], radius=25, fill=LINE)
    d.rounded_rectangle([lx + 4, y0 + 62, lx + 74, y0 + 104], radius=21, fill=INK)
    d.text((lx + 20, y0 + 66), "SQ", font=fb, fill=WHITE)
    d.text((lx + 92, y0 + 66), "EN", font=fb, fill=MUTED)
    items = [("Pica Margarita", "5.00€", PIKA_SOFT), ("Pasta Carbonara", "5.80€", (214, 236, 231)),
             ("Sallatë Cezar", "4.50€", (232, 228, 220))]
    for i, (n, pr, thumb) in enumerate(items):
        q = ease((tl - 0.2 - i * 0.2) / 0.4)
        if q <= 0:
            continue
        yy = y0 + 160 + i * 175 + (1 - q) * 30
        d.rounded_rectangle([M, yy, x1 - 34, yy + 150], radius=22, fill=mix(WHITE, (247, 246, 243), q), outline=mix(WHITE, LINE, q), width=2)
        d.rounded_rectangle([M + 16, yy + 16, M + 134, yy + 134], radius=16, fill=mix(WHITE, thumb, q))
        d.ellipse([M + 45, yy + 45, M + 105, yy + 105], fill=mix(WHITE, WHITE, q), outline=mix(WHITE, (210, 205, 195), q), width=4)
        d.text((M + 156, yy + 34), n, font=fi, fill=mix(WHITE, INK, q))
        d.text((M + 156, yy + 82), pr, font=fp, fill=mix(WHITE, DETI, q))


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
        text_block(img, ["Menyja jote", "ende vetëm në", "letër?"], F_HUGE, M, 620, fg, tl - 0.3, accent="letër?")
        p = ease((tl - 1.3) / 0.5)
        if p > 0:
            d = ImageDraw.Draw(img)
            d.text((M, 1100 + (1 - p) * 30), "Çmimet ndryshojnë.", font=F_BODY, fill=mix(INK, (163, 167, 174), p))
            d.text((M, 1162 + (1 - p) * 30), "Menyja e shtypur jo.", font=F_BODY, fill=mix(INK, (163, 167, 174), p))

    elif si == 1:
        text_block(img, ["Menyja e", "letrës:"], F_BIG, M, 170, INK, tl, accent="letrës:")
        paper_menu(d, tl)
        tags = ["Çmime të vjetra", "Shtyp sërish", "Pa foto"]
        for i, s in enumerate(tags):
            q = ease((tl - 1.3 - i * 0.55) / 0.4)
            if q <= 0:
                continue
            tw = d.textlength(s, font=F_SMALL) + 60
            tx = W / 2 - tw / 2 + (1 - q) * (-60 if i % 2 == 0 else 60)
            ty = 1250 + i * 100
            d.rounded_rectangle([tx, ty, tx + tw, ty + 80], radius=40, fill=PIKA)
            d.text((tx + 30, ty + 16), s, font=F_SMALL, fill=WHITE)
        q = ease((tl - 3.1) / 0.5)
        if q > 0:
            s = "…dhe kushton çdo herë."
            d.text((W / 2 - d.textlength(s, font=F_MED) / 2, 1570 + (1 - q) * 30), s, font=F_MED, fill=mix(SURF, PIKA, q))

    elif si == 2:
        text_block(img, ["Menyja online", "me QR kod:"], F_BIG, M, 170, INK, tl, accent="QR kod:")
        sw = ease((tl - 1.2) / 0.5)  # 0 = QR card, 1 = phone
        if sw < 0.6:
            # table tent card with QR + scan line
            cx, cy = W / 2, 800 - sw * 200
            cw, ch = 520, 640
            col_card = mix(WHITE, SURF, sw)
            d.rounded_rectangle([cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2], radius=30, fill=col_card,
                                outline=mix(LINE, SURF, sw), width=4)
            if sw < 0.6:
                s = "Skano menynë"
                d.text((cx - d.textlength(s, font=F_SMALL) / 2, cy - ch / 2 + 40), s, font=F_SMALL, fill=INK)
                qs = 380
                qr(d, cx - qs / 2, cy - ch / 2 + 120, qs)
                ly = cy - ch / 2 + 120 + qs * ((tl * 1.6) % 1)
                d.line([cx - qs / 2 - 20, ly, cx + qs / 2 + 20, ly], fill=PIKA, width=8)
        if sw > 0:
            off = (1 - sw) * 900
            box = phone(d, 280, 420 + off, 520, 780)
            menu_site(d, box, tl - 1.5)
        tags = ["Skano & shiko", "Ndrysho çmimin në 1 min", "Shqip & English"]
        for i, s in enumerate(tags):
            q = ease((tl - 2.0 - i * 0.45) / 0.4)
            if q <= 0:
                continue
            tw = d.textlength(s, font=F_SMALL) + 100
            tx = W / 2 - tw / 2 + (1 - q) * (-60 if i % 2 == 0 else 60)
            ty = 1250 + i * 100
            d.rounded_rectangle([tx, ty, tx + tw, ty + 80], radius=40, fill=DETI)
            cx, cy = tx + 40, ty + 40
            d.line([cx - 12, cy, cx - 3, cy + 10, cx + 13, cy - 10], fill=WHITE, width=7, joint="curve")
            d.text((tx + 70, ty + 16), s, font=F_SMALL, fill=WHITE)
        q = ease((tl - 3.3) / 0.5)
        if q > 0:
            s = "Gjithmonë e saktë."
            d.text((W / 2 - d.textlength(s, font=F_MED) / 2, 1570 + (1 - q) * 30), s, font=F_MED, fill=mix(SURF, DETI, q))

    else:
        p = ease(tl / 0.6)
        logo(d, W / 2, 620 - (1 - p) * 40, F_HUGE, TXT_LIGHT, p)
        p2 = ease((tl - 0.5) / 0.5)
        if p2 > 0:
            for j, s in enumerate(["Menyja online me QR", "për restorantin tënd."]):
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
    if len(sys.argv) > 2 and sys.argv[1] == "--frames":
        for ts in (2.9, 4.0, 7.1, 8.3, 9.0, 11.3, 14.6):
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
