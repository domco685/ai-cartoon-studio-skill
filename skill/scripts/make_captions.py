#!/usr/bin/env python3
"""Branded caption cards (1080x1920 transparent). Placed in the UPPER area so the
bottom stays free for subtitles. shot10 sits below the bluebird (upper-left)."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
OUT = "captions"
os.makedirs(OUT, exist_ok=True)

GREEN = (95, 130, 55)
CREAM = (255, 250, 235)
ORANGE = (225, 140, 40)
SHADOW = (40, 30, 15)


def font(sz): return ImageFont.truetype(BOLD, sz)


def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def pill_size(d, lines, fnt, pad, gap):
    hs = [fnt.getbbox(l)[3] - fnt.getbbox(l)[1] for l in lines]
    ws = [d.textlength(l, font=fnt) for l in lines]
    return max(ws) + pad * 2, sum(hs) + gap * (len(lines) - 1) + pad * 2


def draw_pill(d, cx, top, lines, fnt, fill, fg, pad=26, gap=8, radius=34):
    bw, bh = pill_size(d, lines, fnt, pad, gap)
    x0, y0 = cx - bw / 2, top
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=radius, fill=fill + (238,))
    y = y0 + pad
    for l in lines:
        h = fnt.getbbox(l)[3] - fnt.getbbox(l)[1]
        asc = fnt.getbbox(l)[1]
        w = d.textlength(l, font=fnt)
        tx = cx - w / 2
        d.text((tx + 2, y - asc + 2), l, font=fnt, fill=SHADOW + (170,))
        d.text((tx, y - asc), l, font=fnt, fill=fg + (255,))
        y += h + gap
    return y0 + bh


DISCLOSURE = "<FUNDING_DISCLOSURE>"
DISCLOSURE2 = "<TAGLINE_FOOTER_LINE>"


def draw_footer(d, text):
    fnt = font(28)
    fnt2 = font(26)
    lines = [(text, fnt), (DISCLOSURE2, fnt2)]
    hs = [f.getbbox(t)[3] - f.getbbox(t)[1] for t, f in lines]
    ws = [d.textlength(t, font=f) for t, f in lines]
    gap = 8
    block_h = sum(hs) + gap
    bw = max(ws)
    pad_x, pad_y = 26, 14
    bottom = H - 60
    top = bottom - block_h - 2 * pad_y
    d.rounded_rectangle([(W - bw) / 2 - pad_x, top, (W + bw) / 2 + pad_x, bottom],
                        radius=18, fill=(20, 15, 10, 170))
    y = top + pad_y
    for (t, f), h in zip(lines, hs):
        asc = f.getbbox(t)[1]
        w = d.textlength(t, font=f)
        d.text((W / 2 - w / 2, y - asc), t, font=f, fill=(255, 250, 235, 255))
        y += h + gap


def card(name, cy_frac, with_cta, ebook=False, footer=False):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    maxw = W - 170
    hl = wrap(d, "<END_CARD_HEADLINE>", font(56), maxw)
    sl = wrap(d, "<END_CARD_SUBLINE>", font(48), maxw)
    blocks = [("hl", hl, font(56), GREEN, CREAM),
              ("sl", sl, font(48), CREAM, (70, 95, 40))]
    gaps = [22]  # hl -> sl
    if ebook or with_cta:
        # one readable GREEN pill combining the e-book CTA + URL (orange was hard to read)
        blocks.append(("cta", ["<CTA_LINE>", "<WEBSITE>"],
                       font(48), GREEN, (255, 255, 255)))
        gaps.append(22)
    sizes = [pill_size(d, b[1], b[2], 26, 8)[1] for b in blocks]
    total = sum(sizes) + sum(gaps[:len(blocks) - 1])
    top = cy_frac * H - total / 2
    for i, b in enumerate(blocks):
        bottom = draw_pill(d, W // 2, top, b[1], b[2], b[3], b[4])
        if i < len(gaps):
            top = bottom + gaps[i]
    if footer:
        draw_footer(d, DISCLOSURE)
    img.save(f"{OUT}/{name}.png")
    print(f"{name}.png  (cy={cy_frac})")


# shot 8a — top center (top is clear sky/trees)
card("cap_book", 0.135, with_cta=False)
# shot 10 — raised up to the bluebird's legs; URL + e-book + nonprofit disclosure footer
card("cap_end", 0.235, with_cta=True, ebook=True, footer=True)
