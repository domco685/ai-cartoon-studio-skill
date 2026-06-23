#!/usr/bin/env python3
"""Assemble the VA-ready, per-platform deliverables/ folder for one episode.

Run AFTER the build is done (final video, slideshow 9:16 + instagram 4:5, captions,
cover). It does NOT regenerate anything heavy — it copies the finished build outputs
into a clean, self-contained handoff tree and derives each platform's caption text:

    deliverables/
      tiktok/    video/   episode.mp4 · caption.txt (+ mandatory hashtags) · cover.jpg
                 slides/  slide_1..6.jpg (9:16) · caption.txt · music.m4a
      instagram/ reel/    episode.mp4 · caption.txt · cover.jpg
                 carousel/slide_1..6.jpg (4:5) · caption.txt · music.m4a
      youtube/   short/   episode.mp4 · title.txt · description.txt · thumbnail.jpg (16:9)
                          · cover-9x16.jpg
      README.txt          one-page "what to post where" guide for the VA

Self-contained = the video file is COPIED into each platform folder, so the VA opens
one folder and posts everything from it. Every folder gets its own format-correct cover.

Fill the <PLACEHOLDER> hashtag/site values below with your own before first run.

Sources (relative to <episode_dir>, all optional — missing ones are warned, not fatal):
    final/<master>.mp4              video master (auto-detected: the .mp4 in final/
                                    NOT containing 'body' or 'no-music'; or --video)
    final/cover-feed.jpg            upload cover / thumbnail base (9:16)
    final/caption-video.txt         video caption body (+ tiktok/ig hashtag footer)
    final/caption-reel.txt          OPTIONAL: own caption for the IG reel
    slideshow/slide_1..6.jpg        TikTok slides (9:16)
    slideshow/caption-tiktok.txt    TikTok slideshow caption (already has hashtags)
    slideshow/slideshow-music.m4a   slideshow music
    slideshow/instagram/slide_1..6.jpg        Instagram carousel slides (4:5)
    slideshow/instagram/caption-instagram.txt Instagram carousel caption
    slideshow/instagram/slideshow-music.m4a   carousel music

Usage:
    /opt/homebrew/bin/python3 make_deliverables.py <episode_dir> --title "<YouTube title>"

(Use a python that has Pillow — the 16:9 thumbnail + 4:5 cover need it.)
"""
import argparse
import os
import re
import shutil
import sys

# --- CONFIG: fill these in for your brand -----------------------------------
# Mandatory hashtag block that must end EVERY TikTok post (slides AND video).
TIKTOK_TAGS = "<TIKTOK_HASHTAGS>"
# Instagram hashtags (used for the reel fallback caption).
IG_TAGS_FALLBACK = "<INSTAGRAM_HASHTAGS>"
# A short hashtag set for the YouTube description.
YT_TAGS = "<YOUTUBE_HASHTAGS>"
# Your site, used to clean up "link in bio" phrasing for YouTube (no bio links there).
WEBSITE = "<WEBSITE>"
BRAND_NAME = "<BRAND_NAME>"
# ----------------------------------------------------------------------------

WARN = []


def warn(msg):
    WARN.append(msg)
    print(f"  ! {msg}")


def copy(src, dst):
    """Copy src -> dst (dst is a full file path). Warn + skip if src missing."""
    if not os.path.isfile(src):
        warn(f"missing source, skipped: {src}")
        return False
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    print(f"  + {os.path.relpath(dst)}")
    return True


def write(dst, text):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w") as f:
        f.write(text.rstrip() + "\n")
    print(f"  + {os.path.relpath(dst)}")


def detect_video(final_dir, override):
    if override:
        return override
    if not os.path.isdir(final_dir):
        return None
    cands = [
        f for f in os.listdir(final_dir)
        if f.endswith(".mp4")
        and "body" not in f and "no-music" not in f and "no_music" not in f
    ]
    if not cands:
        return None
    cands.sort(key=lambda f: (len(f), f), reverse=True)
    return os.path.join(final_dir, cands[0])


def parse_video_caption(path):
    """Return (body, tiktok_tags, ig_tags) parsed from final/caption-video.txt."""
    if not os.path.isfile(path):
        warn(f"missing {path} — platform video/reel captions will be sparse")
        return "", "", ""
    text = open(path).read()
    parts = re.split(r"\n[─\-]{6,}\n", text, maxsplit=1)
    body = parts[0].strip()
    footer = parts[1] if len(parts) > 1 else ""
    tt = ig = ""
    m = re.search(r"TIKTOK.*?\n(#.+)", footer)
    if m:
        tt = m.group(1).strip()
    m = re.search(r"INSTAGRAM.*?\n(#.+)", footer)
    if m:
        ig = m.group(1).strip()
    return body, tt, ig


def make_cover_4x5(cover_path, out_path):
    """1080x1350 (4:5) cover for the IG carousel, center-cropped from the 9:16 cover.
    Keep your cover's title in the center-safe band so a center crop preserves it."""
    try:
        from PIL import Image
    except ImportError:
        warn("Pillow not available — skipped 4:5 carousel cover")
        return False
    if not os.path.isfile(cover_path):
        warn(f"missing cover {cover_path} — skipped 4:5 carousel cover")
        return False
    im = Image.open(cover_path).convert("RGB")
    TW, TH = 1080, 1350
    s = max(TW / im.width, TH / im.height)
    im = im.resize((int(round(im.width * s)), int(round(im.height * s))), Image.LANCZOS)
    x, y = (im.width - TW) // 2, (im.height - TH) // 2
    im = im.crop((x, y, x + TW, y + TH))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    im.save(out_path, quality=92)
    print(f"  + {os.path.relpath(out_path)}")
    return True


def make_thumbnail_16x9(cover_path, out_path):
    """1920x1080 YouTube thumbnail: blurred cover fill + sharp 9:16 cover centered."""
    try:
        from PIL import Image, ImageOps, ImageFilter
    except ImportError:
        warn("Pillow not available — skipped 16:9 thumbnail")
        return False
    if not os.path.isfile(cover_path):
        warn(f"missing cover {cover_path} — skipped 16:9 thumbnail")
        return False
    cover = Image.open(cover_path).convert("RGB")
    TW, TH = 1920, 1080
    bg = ImageOps.fit(cover, (TW, TH), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", (TW, TH), (20, 24, 34)), 0.25)
    s = TH / cover.height
    fw = int(round(cover.width * s))
    fg = cover.resize((fw, TH), Image.LANCZOS)
    bg.paste(fg, ((TW - fw) // 2, 0))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bg.save(out_path, quality=92)
    print(f"  + {os.path.relpath(out_path)}")
    return True


README = """{brand} — {ep} — deliverables/  (VA handoff)

Each folder below is self-contained: open it, grab the files, post.

TIKTOK
  tiktok/video/     -> post episode.mp4, paste caption.txt (hashtags already included)
  tiktok/slides/    -> photo/slideshow post of slide_1..6.jpg, caption.txt, add music.m4a
                       (or pick a TRENDING in-app sound for reach)

INSTAGRAM
  instagram/reel/      -> Reel: episode.mp4 + caption.txt, cover.jpg as the cover frame
  instagram/carousel/  -> carousel of slide_1..6.jpg (4:5), caption.txt, music.m4a

YOUTUBE
  youtube/short/    -> upload episode.mp4 as a Short. title.txt = title,
                       description.txt = description. thumbnail.jpg (16:9) for the
                       watch page; cover-9x16.jpg is the in-feed Shorts cover.

Reminders: link CTA = {site}. Every TikTok post ends with the mandatory hashtag block
(already baked into the captions).
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode_dir")
    ap.add_argument("--title", default=None, help="YouTube title")
    ap.add_argument("--video", default=None, help="explicit path to the video master")
    args = ap.parse_args()

    ep = os.path.abspath(args.episode_dir)
    if not os.path.isdir(ep):
        sys.exit(f"not a directory: {ep}")
    epname = os.path.basename(ep.rstrip("/"))
    title = args.title or epname.replace("-", " ").title() + f" | {BRAND_NAME}"

    final = os.path.join(ep, "final")
    slides = os.path.join(ep, "slideshow")
    ig = os.path.join(slides, "instagram")
    out = os.path.join(ep, "deliverables")

    video = detect_video(final, args.video)
    if not video or not os.path.isfile(video):
        warn(f"no video master found in {final} — video/reel/short folders will lack episode.mp4")
        video = None
    else:
        print(f"video master: {os.path.relpath(video)}")

    cover = os.path.join(final, "cover-feed.jpg")
    body, tt_tags, ig_tags = parse_video_caption(os.path.join(final, "caption-video.txt"))
    tt_tags = tt_tags or TIKTOK_TAGS          # enforce mandatory block
    ig_tags = ig_tags or IG_TAGS_FALLBACK

    print("\nTIKTOK")
    if video:
        copy(video, os.path.join(out, "tiktok/video/episode.mp4"))
    copy(cover, os.path.join(out, "tiktok/video/cover.jpg"))
    if body:
        write(os.path.join(out, "tiktok/video/caption.txt"), body + "\n\n" + TIKTOK_TAGS)
    for i in range(1, 7):
        copy(os.path.join(slides, f"slide_{i}.jpg"),
             os.path.join(out, f"tiktok/slides/slide_{i}.jpg"))
    copy(cover, os.path.join(out, "tiktok/slides/cover.jpg"))
    copy(os.path.join(slides, "caption-tiktok.txt"),
         os.path.join(out, "tiktok/slides/caption.txt"))
    copy(os.path.join(slides, "slideshow-music.m4a"),
         os.path.join(out, "tiktok/slides/music.m4a"))

    print("\nINSTAGRAM")
    if video:
        copy(video, os.path.join(out, "instagram/reel/episode.mp4"))
    copy(cover, os.path.join(out, "instagram/reel/cover.jpg"))
    # Reel gets its OWN caption when final/caption-reel.txt exists (distinct from the
    # TikTok video); otherwise fall back to the video body + IG hashtags.
    reel_src = os.path.join(final, "caption-reel.txt")
    if os.path.isfile(reel_src):
        copy(reel_src, os.path.join(out, "instagram/reel/caption.txt"))
    elif body:
        write(os.path.join(out, "instagram/reel/caption.txt"), body + "\n\n" + ig_tags)
    for i in range(1, 7):
        copy(os.path.join(ig, f"slide_{i}.jpg"),
             os.path.join(out, f"instagram/carousel/slide_{i}.jpg"))
    make_cover_4x5(cover, os.path.join(out, "instagram/carousel/cover.jpg"))
    copy(os.path.join(ig, "caption-instagram.txt"),
         os.path.join(out, "instagram/carousel/caption.txt"))
    copy(os.path.join(ig, "slideshow-music.m4a"),
         os.path.join(out, "instagram/carousel/music.m4a"))

    print("\nYOUTUBE")
    if video:
        copy(video, os.path.join(out, "youtube/short/episode.mp4"))
    write(os.path.join(out, "youtube/short/title.txt"), title)
    if body:
        # YouTube has no "link in bio" — point at the site instead.
        yt_desc = re.sub(r"\(?link in bio\)?", f"→ {WEBSITE}", body)
        write(os.path.join(out, "youtube/short/description.txt"), yt_desc + "\n\n" + YT_TAGS)
    make_thumbnail_16x9(cover, os.path.join(out, "youtube/short/thumbnail.jpg"))
    copy(cover, os.path.join(out, "youtube/short/cover-9x16.jpg"))

    write(os.path.join(out, "README.txt"), README.format(brand=BRAND_NAME, ep=epname, site=WEBSITE))

    print(f"\nDONE -> {os.path.relpath(out)}")
    if WARN:
        print(f"\n{len(WARN)} warning(s):")
        for w in WARN:
            print(f"  - {w}")


if __name__ == "__main__":
    main()
