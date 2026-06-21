#!/usr/bin/env python3
"""Cover card (1080x1920) in the <WEBSITE> title style:
"<COVER_WORD>" outlined white + "<COVER_BANNER>" on an orange banner, blurbs in white boxes.
First frame = upload thumbnail."""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
ROUND = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
SRC = "stills/shot01.png"
OUTDIR = "intro"
os.makedirs(OUTDIR, exist_ok=True)

ORANGE = (239, 142, 44)
NAVY = (44, 52, 76)
WHITE = (255, 255, 255)
STAR = (255, 201, 77)
CHARCOAL = (45, 38, 30)


def font(sz): return ImageFont.truetype(ROUND, sz)


def fit(img):
    iw, ih = img.size
    s = max(W / iw, H / ih)
    img = img.resize((int(iw * s), int(ih * s)), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x, y, x + W, y + H)).convert("RGBA")


probe = ImageDraw.Draw(Image.new("RGBA", (4, 4)))


def wrap(text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if probe.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def soft_shadow(canvas, draw_fn, blur=16):
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(sh))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))


def otext(canvas, text, fnt, cx, cy, fill, outline, ow=7, shadow=True):
    """Centered text with thick outline + soft drop shadow."""
    w = probe.textlength(text, font=fnt)
    bb = fnt.getbbox(text)
    h = bb[3] - bb[1]
    x, y = cx - w / 2, cy - h / 2
    if shadow:
        soft_shadow(canvas, lambda d: d.text((x, y - bb[1] + 10), text, font=fnt,
                                              fill=(0, 0, 0, 120)), blur=14)
    d = ImageDraw.Draw(canvas)
    for ox in range(-ow, ow + 1, 2):
        for oy in range(-ow, ow + 1, 2):
            d.text((x + ox, y - bb[1] + oy), text, font=fnt, fill=outline + (255,))
    d.text((x, y - bb[1]), text, font=fnt, fill=fill + (255,))


def banner(canvas, text, fnt, cx, cy):
    """White text on an orange rounded banner with navy edge."""
    w = probe.textlength(text, font=fnt)
    bb = fnt.getbbox(text)
    h = bb[3] - bb[1]
    px, py = 48, 22
    bw, bh = w + 2 * px, h + 2 * py
    x0, y0 = cx - bw / 2, cy - bh / 2
    soft_shadow(canvas, lambda d: d.rounded_rectangle(
        [x0, y0 + 12, x0 + bw, y0 + bh + 12], radius=34, fill=(0, 0, 0, 120)), blur=18)
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([x0 - 6, y0 - 6, x0 + bw + 6, y0 + bh + 6], radius=40, fill=NAVY + (255,))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=34, fill=ORANGE + (255,))
    otext(canvas, text, fnt, cx, cy, WHITE, NAVY, ow=6, shadow=False)


def star(canvas, cx, cy, r):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = -math.pi / 2 + math.pi * i / 5
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d = ImageDraw.Draw(canvas)
    d.polygon(pts, fill=STAR + (255,), outline=NAVY + (255,))


def white_box(canvas, lines, cx, cy, fnt, pad=42, gap=12, radius=40):
    hs = [fnt.getbbox(t)[3] - fnt.getbbox(t)[1] for t in lines]
    ws = [probe.textlength(t, font=fnt) for t in lines]
    bw, bh = max(ws) + 2 * pad, sum(hs) + gap * (len(lines) - 1) + 2 * pad
    x0, y0 = cx - bw / 2, cy - bh / 2
    soft_shadow(canvas, lambda d: d.rounded_rectangle(
        [x0, y0 + 12, x0 + bw, y0 + bh + 12], radius=radius, fill=(0, 0, 0, 95)), blur=20)
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=radius, fill=WHITE + (246,))
    y = y0 + pad
    for t, h in zip(lines, hs):
        asc = fnt.getbbox(t)[1]
        d.text((cx - probe.textlength(t, font=fnt) / 2, y - asc), t, font=fnt, fill=CHARCOAL + (255,))
        y += h + gap
    return bh


base = fit(Image.open(SRC))
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))

# --- title in the <WEBSITE> style (STANDARD COVER LAYOUT) ---
# tight Raise/Little Heroes, raised up so the tip of his hat shows, star hugging Raise
star(ov, int(W * 0.30), int(H * 0.045), 26)
otext(ov, "<COVER_WORD>", font(118), W // 2, int(H * 0.062), WHITE, NAVY, ow=8)
banner(ov, "<COVER_BANNER>", font(100), W // 2, int(H * 0.132))

# --- campaign blurb in a white box (raised) ---
camp = wrap("<COVER_BLURB>",
            font(46), W - 280)
white_box(ov, camp, W // 2, int(H * 0.225), font(46))

# --- description blurb in a white box by his feet ---
desc = wrap("<BRAND_NAME> is made for parents to share with their children! "
            "Lessons on self-belief, protecting nature and entrepreneurship.",
            font(36), W - 260)
hs = sum(font(36).getbbox(t)[3] - font(36).getbbox(t)[1] for t in desc) + 12 * (len(desc) - 1) + 80
white_box(ov, desc, W // 2, H - 50 - hs / 2, font(36))

out = base.copy()
out.alpha_composite(ov)
out.convert("RGB").save(f"{OUTDIR}/intro_card.jpg", quality=94)
print("intro_card.jpg")
