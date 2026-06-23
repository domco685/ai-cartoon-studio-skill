# Captions, Music & Distribution

Every episode ships across THREE platforms (TikTok, Instagram, YouTube) in TWO formats
(video + slides). Use platform-specific captions and the correct proportions. Write captions in
your brand's human voice (run the `sound-human` skill): lowercase starts ok, fragments, no
em-dashes, no AI tells.

## Proportions (produced by make_slides.py)
- **TikTok** slideshow + video: **9:16 → 1080x1920** (`slideshow/`)
- **Instagram** carousel: **4:5 → 1080x1350** (`slideshow/instagram/`)
- **Video master:** 9:16 1080x1920 — works for TikTok video, IG Reels, and YouTube Shorts.

## Music for slideshows / carousels
- **Primary:** add a **trending native sound in-app** (TikTok photo mode / IG) — best reach and
  the only legal way to use licensed/popular songs.
- **Fallback (royalty-free, yours):** the episode's `audio/music-bed.m4a` — copied into both
  slideshow folders as `slideshow-music.m4a` so it can be baked in if needed.
- The VIDEO already has your generated music bed mixed in (with the emotional dip).

## Caption files (write per episode — one per destination)
Each post gets its OWN caption. Slides/carousel use a "swipe" voice; video/reel use a "watch"
voice; the carousel caption must differ from the video caption.
- `slideshow/caption-tiktok.txt` — TikTok SLIDES. **Always end with the TikTok hashtag block.**
- `slideshow/instagram/caption-instagram.txt` — Instagram CAROUSEL (IG-style tags, "link in bio").
- `final/caption-video.txt` — the VIDEO post (TikTok video / general), with a
  "▶ TikTok / ▶ Instagram" hashtag-variant footer block (parsed by `make_deliverables.py`).
- `final/caption-reel.txt` — the Instagram REEL, in its own voice (not a clone of the TikTok
  video). Optional; if absent, the reel falls back to the video body + IG hashtags.
- YouTube `title.txt` / `description.txt` are derived by `make_deliverables.py`.
- Include your `<FUNDING_DISCLOSURE>` + `<TAGLINE_FOOTER_LINE>` on IG / long captions.

## TikTok hashtag block (ALWAYS include on every TikTok post — slides AND video)
```
<TIKTOK_HASHTAGS>
```

## Instagram hashtags (brand-leaning, swap freely)
```
<INSTAGRAM_HASHTAGS>
```

## YouTube hashtags (short set for the description)
```
<YOUTUBE_HASHTAGS>
```

## Standard link CTA (use this EXACT line for the link, every caption)
```
<CTA_LINE> (<WEBSITE>)
```

## Per-platform packaging → `deliverables/`
Run `make_deliverables.py <episode_dir> --title "<YOUTUBE_TITLE>"` after the build. It produces a
**self-contained per-platform** handoff tree (video copied into each folder, a format-correct
`cover.jpg` in every folder, and the right caption per destination):
```
deliverables/
  tiktok/    video/   episode.mp4 · caption.txt (+ hashtags) · cover.jpg (9:16)
             slides/  slide_1..6.jpg (9:16) · caption.txt · music.m4a · cover.jpg
  instagram/ reel/    episode.mp4 · caption.txt · cover.jpg (9:16)
             carousel/slide_1..6.jpg (4:5) · caption.txt · music.m4a · cover.jpg (4:5)
  youtube/   short/   episode.mp4 · title.txt · description.txt · thumbnail.jpg (16:9) · cover-9x16.jpg
  README.txt          one-page "what to post where" for the VA
```
YouTube Shorts is video-only (no carousel). Fill the `<…_HASHTAGS>` / `<WEBSITE>` placeholders in
`make_deliverables.py` before the first run.
