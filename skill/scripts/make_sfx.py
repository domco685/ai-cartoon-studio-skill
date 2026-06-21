#!/usr/bin/env python3
"""Render comic-book SFX pop-ups (CRUNCH!/MUNCH!) as transparent frame
sequences with a bouncy pop-in, hold, and fade-out. Full 1080x1920 canvas so
they overlay at 0:0."""
import math, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FPS = 30
F_IN, F_HOLD, F_OUT = 5, 8, 5
TOTAL = F_IN + F_HOLD + F_OUT


def star_points(cx, cy, outer, inner, n=14, rot=0.0):
    pts = []
    for i in range(n * 2):
        r = outer if i % 2 == 0 else inner
        a = rot + math.pi * i / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def render_base(word, burst, burst_edge, tilt, target_w=560):
    """Draw one SFX graphic centered on a square RGBA tile, text auto-fit to burst."""
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    # auto-fit font so the word is a consistent target width
    size = 40
    while True:
        f = ImageFont.truetype(BOLD, size + 10)
        if probe.textlength(word, font=f) > target_w or size > 400:
            break
        size += 10
    fnt = ImageFont.truetype(BOLD, size)
    tw = probe.textlength(word, font=fnt)
    outer = tw * 0.78 + 90          # burst frames the text with margin
    inner = outer * 0.72
    S = int(outer * 2 + 120)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = cy = S // 2
    # spiky comic burst
    d.polygon(star_points(cx, cy, outer, inner, 15, 0.15), fill=burst_edge + (255,))
    d.polygon(star_points(cx, cy, outer * 0.92, inner * 0.96, 15, 0.15), fill=burst + (255,))
    # text with thick dark outline
    bbox = d.textbbox((0, 0), word, font=fnt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx, ty = cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]
    txt = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)
    out = (60, 35, 15)
    for ox in range(-7, 8, 2):
        for oy in range(-7, 8, 2):
            td.text((tx + ox, ty + oy), word, font=fnt, fill=out + (255,))
    td.text((tx, ty), word, font=fnt, fill=(255, 255, 255, 255))
    img.alpha_composite(txt)
    return img.rotate(tilt, resample=Image.BICUBIC, expand=False)


def ease_out_back(p):
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def render_sequence(word, base, cx, cy, outdir):
    os.makedirs(outdir, exist_ok=True)
    bw, bh = base.size
    for f in range(TOTAL):
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if f < F_IN:
            p = (f + 1) / F_IN
            s = 0.3 + 0.7 * ease_out_back(p)
            a = min(1.0, p * 1.8)
        elif f < F_IN + F_HOLD:
            s, a = 1.0, 1.0
        else:
            fp = (f - F_IN - F_HOLD + 1) / F_OUT
            s = 1.0 + 0.10 * fp
            a = max(0.0, 1.0 - fp)
        nw, nh = max(1, int(bw * s)), max(1, int(bh * s))
        sc = base.resize((nw, nh), Image.BICUBIC)
        if a < 1.0:
            alpha = sc.split()[3].point(lambda v: int(v * a))
            sc.putalpha(alpha)
        canvas.alpha_composite(sc, (int(cx - nw / 2), int(cy - nh / 2)))
        canvas.save(f"{outdir}/f_{f:03d}.png")
    print(f"{word}: {TOTAL} frames -> {outdir}")


# CRUNCH — small, tucked top-left in the open sky, clear of his (lower-center) face
crunch = render_base("CRUNCH!", (255, 205, 40), (230, 120, 30), tilt=8, target_w=220)
render_sequence("CRUNCH!", crunch, int(W * 0.29), int(H * 0.15), "sfx/crunch")

# MUNCH — small, top-right in the open sky, clear of his face
munch = render_base("MUNCH!", (255, 150, 45), (210, 70, 30), tilt=-8, target_w=220)
render_sequence("MUNCH!", munch, int(W * 0.70), int(H * 0.19), "sfx/munch")
