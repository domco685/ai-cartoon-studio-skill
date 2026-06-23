#!/usr/bin/env python3
"""Render subtitle cue PNGs (bottom-centered) + timing manifest for the whole
episode. Each shot's line is split into readable cues, timed across the shot's
speech duration by character proportion. Output: subs/cue_NNN.png + subs/cues.json
"""
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
SUB_CY = 0.85          # bottom-area vertical center
os.makedirs("subs", exist_ok=True)


def dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip())


# clip order in the final concat, with the VO mp3 that sets speech length
SHOTS = [
    ("video-clips/norm/n01.mp4",      "audio/proof-hook-v5.mp3", [
        "<SIGNATURE_GREETING>",
        "My forest went quiet.",
        "No birds. No bees. Just... quiet.",
        "What do you do when something doesn't feel right?"]),
    ("video-clips/norm/n02_sfx.mp4",  "audio/shot02.mp3", [
        "One morning, big yellow machines came to my forest.",
        "They went CRUNCH. And MUNCH.",
        "And the tallest tree I ever knew... fell down."]),
    ("video-clips/norm/n03.mp4",      "audio/shot03.mp3", [
        "That tree was my friend's whole house.",
        "I felt small. Smaller than small.",
        "What could one little owl even do?"]),
    ("video-clips/norm/n04.mp4",      "audio/shot04.mp3", [
        "So I flew to the wisest owl I know. <MENTOR_NAME>.",
        "I told her I was scared."]),
    ("video-clips/norm/n05.mp4",      "audio/shot05.mp3", [
        "She looked at me with her big, kind eyes, and said:",
        "Little <CHARACTER_NAME>. If something doesn't feel right...",
        "you stand up for what you believe in."]),
    ("video-clips/norm/n06.mp4",      "audio/shot06.mp3", [
        "Stand up? Me? I'm only THIS big!",
        "But you know what? Brave isn't about big.",
        "Brave is about heart."]),
    ("video-clips/norm/n07.mp4",      "audio/shot07.mp3", [
        "So I had an idea. A BIG idea.",
        "A plant-a-tree, save-my-forest, do-it-myself idea!"]),
    ("video-clips/norm/n08a_txt.mp4", "audio/shot08a.mp3", [
        "I made a book about my forest,",
        "and every single book plants a REAL tree,",
        "more homes for birdies, more clean air,",
        "<EXAMPLE_SUBTITLE_LINE>"]),
    ("video-clips/norm/n08b.mp4",     "audio/shot08b.mp3", [
        "Oh, hoot... I ran out of breath again.",
        "Mama always tells me to talk slower when I'm excited."]),
    ("video-clips/norm/n09a.mp4",     "audio/shot09a.mp3", [
        "Then I did the bravest thing yet.",
        "I flew aaaall the way to..."]),
    ("video-clips/norm/n09b.mp4",     "audio/shot09b.mp3", [
        "Washington, D.C.!"]),
    ("video-clips/norm/n09c.mp4",     None, []),
    ("video-clips/norm/n09d.mp4",     "audio/shot09d.mp3", [
        "to tell the rule-makers:",
        "please, protect our forests."]),
    ("video-clips/norm/n10_txt.mp4",  "audio/shot10.mp3", [
        "So if something ever doesn't feel right to YOU...",
        "stand up, little hero.",
        "Every <BRAND_NAME> book plants a real tree.",
        "Let's plant a MILLION together! Hoo-hoo!"]),
]


def font(sz): return ImageFont.truetype(BOLD, sz)


def wrap(d, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def render_cue(idx, text):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fnt = font(54)
    lines = wrap(d, text, fnt, W - 200)
    hs = [fnt.getbbox(l)[3] - fnt.getbbox(l)[1] for l in lines]
    gap = 12
    block_h = sum(hs) + gap * (len(lines) - 1)
    # translucent band for readability over any background
    pad_x, pad_y = 40, 26
    bw = max(d.textlength(l, font=fnt) for l in lines) + pad_x * 2
    cy = SUB_CY * H
    y0 = cy - block_h / 2 - pad_y
    d.rounded_rectangle([(W - bw) / 2, y0, (W + bw) / 2, y0 + block_h + pad_y * 2],
                        radius=28, fill=(25, 20, 12, 175))
    y = cy - block_h / 2
    for l, h in zip(lines, hs):
        asc = fnt.getbbox(l)[1]
        w = d.textlength(l, font=fnt)
        tx = W / 2 - w / 2
        for ox, oy in [(-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (2, -2), (-2, 2)]:
            d.text((tx + ox, y - asc + oy), l, font=fnt, fill=(15, 10, 5, 255))
        d.text((tx, y - asc), l, font=fnt, fill=(255, 255, 255, 255))
        y += h + gap
    path = f"subs/cue_{idx:03d}.png"
    img.save(path)
    return path


cues, idx, gstart = [], 0, 0.0
for clip, mp3, lines in SHOTS:
    cdur = dur(clip)
    if not lines or mp3 is None:   # silent clip (e.g. fly-into-building)
        gstart += cdur
        continue
    sdur = min(dur(mp3), cdur - 0.25)
    span0, span1 = 0.15, sdur
    weights = [max(8, len(l)) for l in lines]
    tot = sum(weights)
    t = span0
    for l, w in zip(lines, weights):
        seg = (span1 - span0) * (w / tot)
        start = gstart + t
        end = gstart + min(span1, t + seg)
        path = render_cue(idx, l)
        cues.append({"file": path, "text": l,
                     "start": round(start, 2), "end": round(end, 2)})
        idx += 1
        t += seg
    gstart += cdur

json.dump({"cues": cues}, open("subs/cues.json", "w"), indent=2)
print(f"rendered {len(cues)} cues across {gstart:.1f}s")
