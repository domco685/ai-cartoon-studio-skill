#!/usr/bin/env python3
"""Build the 6-slide story carousel (1080x1920) from the episode's beat stills,
with on-image narration captions and a buy/share CTA on the final slide."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

# Optional: python3 make_slides.py <width> <height> <outdir>   (default 9:16 TikTok)
if len(sys.argv) >= 4:
    W, H, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
else:
    W, H, OUT = 1080, 1920, "slideshow"
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
REG = "/System/Library/Fonts/Supplemental/Arial.ttf"
ST = "stills"
os.makedirs(OUT, exist_ok=True)

GREEN = (95, 130, 55)
CREAM = (255, 250, 235)
ORANGE = (225, 140, 40)
HANDLE = "<SOCIAL_HANDLE>"

SLIDES = [
    {"src": f"{ST}/shot01.png",
     "lines": ["One morning, <CHARACTER_NAME>'", "forest went quiet."], "hint": True,
     "pos": "bottom"},
    {"src": f"{ST}/shot02.png",
     "lines": ["The machines came, and the", "tallest tree he knew fell down."],
     "pos": "bottom"},
    {"src": f"{ST}/shot05.png",
     "lines": ["“If something doesn't feel right,", "stand up for what you believe in.”"],
     "attrib": "<MENTOR_NAME>", "pos": "top"},
    {"src": f"{ST}/shot08a.png",
     "lines": ["So he wrote a book, and every", "single book plants a REAL tree."],
     "pos": "bottom"},
    {"src": f"{ST}/shot09b-winkend.png",
     "lines": ["Then the brave little owl flew", "all the way to Washington, D.C."],
     "pos": "bottom"},
    {"src": f"{ST}/shot10.png", "cta": True,
     "lines": ["Be a brave little hero."]},
]


def font(p, sz): return ImageFont.truetype(p, sz)


def fit(img):
    """Cover-fit a still to 1080x1920."""
    iw, ih = img.size
    scale = max(W / iw, H / ih)
    img = img.resize((int(iw * scale), int(ih * scale)), Image.LANCZOS)
    x = (img.width - W) // 2
    y = (img.height - H) // 2
    return img.crop((x, y, x + W, y + H)).convert("RGBA")


def scrim(d, top, strength=200):
    """Soft dark gradient from transparent (top) to dark (bottom)."""
    for i, yy in enumerate(range(top, H)):
        a = int(strength * (i / (H - top)) ** 1.3)
        d.line([(0, yy), (W, yy)], fill=(15, 12, 8, a))


def scrim_top(d, bottom, strength=200):
    """Soft dark gradient from dark (top) fading to transparent (bottom)."""
    for i, yy in enumerate(range(0, bottom)):
        a = int(strength * (1 - i / bottom) ** 1.3)
        d.line([(0, yy), (W, yy)], fill=(15, 12, 8, a))


def centered(d, text, fnt, y, fill, outline=(15, 10, 5)):
    w = d.textlength(text, font=fnt)
    x = (W - w) / 2
    asc = fnt.getbbox(text)[1]
    for ox, oy in [(-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (2, -2), (-2, 2)]:
        d.text((x + ox, y - asc + oy), text, font=fnt, fill=outline + (255,))
    d.text((x, y - asc), text, font=fnt, fill=fill + (255,))
    return y + (fnt.getbbox(text)[3] - asc) + 14


def pill(d, cx, cy, text, fnt, fill, fg, pad=24, radius=30):
    w = d.textlength(text, font=fnt)
    h = fnt.getbbox(text)[3] - fnt.getbbox(text)[1]
    x0, y0 = cx - w / 2 - pad, cy - h / 2 - pad
    d.rounded_rectangle([x0, y0, cx + w / 2 + pad, cy + h / 2 + pad], radius=radius,
                        fill=fill + (245,))
    asc = fnt.getbbox(text)[1]
    d.text((cx - w / 2, cy - h / 2 - asc), text, font=fnt, fill=fg + (255,))


for i, s in enumerate(SLIDES, start=1):
    base = fit(Image.open(s["src"]))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    if s.get("cta"):
        # CTA stack in the open space ABOVE the character's face (it sits lower-center)
        scrim_top(d, int(H * 0.52), strength=205)
        y = int(H * 0.10)
        y = centered(d, s["lines"][0], font(BOLD, 66), y, CREAM)
        y += 20
        pill(d, W // 2, y + 34, "Get the <BRAND_NAME> activity book", font(BOLD, 40),
             CREAM, (70, 95, 40)); y += 104
        pill(d, W // 2, y + 36, "↓  LINK IN BIO  ↓", font(BOLD, 46),
             ORANGE, (255, 255, 255)); y += 118
        y = centered(d, "Every book plants a real tree.", font(BOLD, 42), y, CREAM)
        y += 4
        centered(d, "Share to help us plant 1 million.", font(BOLD, 42), y, CREAM)
    else:
        fnt = font(BOLD, 56)
        lh = fnt.getbbox("Ay")[3] - fnt.getbbox("Ay")[1] + 16
        block = lh * len(s["lines"]) + (40 if s.get("attrib") else 0)
        if s.get("pos") == "top":
            scrim_top(d, int(H * 0.40))
            y = int(H * 0.085)
        else:
            scrim(d, int(H * 0.60))
            y = H - 240 - block
        for ln in s["lines"]:
            y = centered(d, ln, fnt, y, CREAM)
        if s.get("attrib"):
            centered(d, "— " + s["attrib"], font(BOLD, 40), y + 4, (255, 220, 150))
        if s.get("hint"):
            pill(d, W - 150, 110, "swipe →", font(BOLD, 40), ORANGE, (255, 255, 255))

    # nonprofit disclosure (CTA slide only), small, above the handle
    if s.get("cta"):
        df = font(REG, 26)
        dt = "<FUNDING_DISCLOSURE>"
        dw = d.textlength(dt, font=df)
        d.rounded_rectangle([(W - dw) / 2 - 18, H - 138, (W + dw) / 2 + 18, H - 96],
                            radius=14, fill=(20, 15, 10, 150))
        d.text(((W - dw) / 2, H - 132), dt, font=df, fill=(255, 250, 235, 255))

    # brand handle bottom-center
    hf = font(BOLD, 34)
    hw = d.textlength(HANDLE, font=hf)
    d.text(((W - hw) / 2, H - 70), HANDLE, font=hf, fill=(255, 255, 255, 230))

    out = base.copy()
    out.alpha_composite(ov)
    out.convert("RGB").save(f"{OUT}/slide_{i}.jpg", quality=92)
    print(f"slide_{i}.jpg")
