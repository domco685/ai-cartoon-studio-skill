# AI Cartoon Studio — Generic Skill Template

A complete, copyable Claude Code **skill** that turns one cartoon idea into a finished
vertical (9:16) episode + social carousel, using:
- **Higgsfield** (MCP) for keyframe stills (`nano_banana_pro`) + talking animation (`wan2_7`)
- **ElevenLabs** for a consistent cloned character voice
- **ffmpeg + Python Pillow** (local, free) for all editing/text/assembly

It's brand-agnostic: build your OWN character and world by filling in the CONFIG placeholders
below. (It was generalized from a working kids'-cartoon project, so the structure is battle-tested.)

## What you need
- Claude Code, a Higgsfield account (Plus tier used here) with the MCP connected, an ElevenLabs
  account + API key, and local `ffmpeg` + `python3` with `Pillow`.
- A character: 1+ reference image(s) of your character. Upload each to Higgsfield once and note
  its media id (used as `<CHARACTER_REF_MEDIA_ID>` etc.). Clone your character's voice in
  ElevenLabs and note the `<ELEVENLABS_VOICE_ID>`.

## Install
Create `.claude/skills/cartoon-studio/` in your project and recreate the files from the
sections below (`SKILL.md`, `references/*.md`, `scripts/*`). Then in Claude Code say:
*"Use cartoon-studio to make an episode about [your idea]."*

## ⚙️ CONFIG — replace every `<PLACEHOLDER>` with your own
| Placeholder | What it is |
|---|---|
| `<BRAND_NAME>` / `<CHARACTER_NAME>` | Your show + hero name |
| `<CHARACTER_PHYSICAL_DESCRIPTION>` | One-line look of your hero (species, colors, outfit) |
| `<MENTOR_NAME>` / `<SUPPORTING1_NAME>` / `<SUPPORTING2_NAME>` | Mentor + supporting cast names |
| `<SIGNATURE_GREETING>` | Your hero's catchphrase opener |
| `<ELEVENLABS_VOICE_ID>` | Your cloned character voice id |
| `<CHARACTER_REF_MEDIA_ID>` … | Higgsfield media ids for each character reference image |
| `<CHARACTER_TALKING_KEYFRAME_ID>` | An open-mouth "talking" keyframe of your hero |
| `<COVER_WORD>` / `<COVER_BANNER>` | Two-part cover title (e.g. "Raise" / "Little Heroes") |
| `<COVER_BLURB>` / `<COVER_DESCRIPTION>` | Cover sub-text + one-line show description |
| `<END_CARD_HEADLINE>` / `<END_CARD_SUBLINE>` | Your product/CTA end-card lines |
| `<CTA_LINE>` / `<WEBSITE>` / `<SOCIAL_HANDLE>` | Your call-to-action, site, handle |
| `<FUNDING_DISCLOSURE>` / `<TAGLINE_FOOTER_LINE>` | Any required legal/footer lines |
| `<TIKTOK_HASHTAGS>` / `<INSTAGRAM_HASHTAGS>` / `<YOUTUBE_HASHTAGS>` | Per-platform hashtag blocks (set in `make_deliverables.py`) |
| `<YOUTUBE_TITLE>` | Title passed to `make_deliverables.py --title` per episode |
| Style block + character description | Swap the look/species to your own (see models-and-style) |

Also set `ELEVENLABS_API_KEY` (and `FAL_KEY` if you use the optional fal client) in a gitignored
`.env`. The scripts assume a 9:16 vertical format; change `W,H` to retarget.

---

## 📄 SKILL.md

````markdown
---
name: cartoon-studio
description: >
  End-to-end producer for <BRAND_NAME> / <CHARACTER_NAME> cartoon episodes. Use whenever someone
  wants to make a new <CHARACTER_NAME> video, <BRAND_NAME> episode, kids' cartoon short, or social
  slideshow for this brand — e.g. "make a <BRAND_NAME> episode about saving bees", "new
  <CHARACTER_NAME> video on honesty", "turn this idea into a cartoon". Takes a one-line video IDEA
  and drives the whole proven pipeline: script → keyframe stills (samples to approve) → voice →
  animation → assembled 9:16 movie (captions, subtitles, comic SFX, music, cover) → 6-slide
  carousel → per-platform packaged folders. Built for a VA: enter an idea, follow the steps,
  hand back files.
---

# <BRAND_NAME> Studio

Produce a complete <CHARACTER_NAME> episode + social kit from one idea. Read the project
`CLAUDE.md` and `3d/style-bible-3d.md` first — they hold the brand facts, model IDs, voice id,
costs, and lip-sync tips this skill depends on. Use the **3D Pixar** track by default.

This is a multi-step production with **human approval gates**. Do NOT skip ahead to the
expensive animation step before stills are approved. Announce each step and show results.

## Inputs you need before starting
- The **video idea** (one line). If vague, ask 1–2 quick questions (which content pillar?
  any specific lesson/brand to feature?).
- Confirm **resolution** (default 720p to conserve credits) and **track** (default 3D).
- Keys present: `ELEVENLABS_API_KEY` and Higgsfield MCP connected. (`.env` gets reset by a
  linter — if a key is missing, re-add and `set -a; . ./.env; set +a`.)

## The 7 steps

### 1. Script  → `episodes/.../script.md`
Write a ~90s script in the <CHARACTER_NAME> beat structure (see `references/script-framework.md`).
Open with "<SIGNATURE_GREETING>", land the lesson through story (never
preachy), include the breathless gag once, end with the CTA + wink + "businesses can give more
than they take. Hoo-hoo-hooray!". Split into 8–14 shots, each line ≤ ~13s of speech. Map which
shots become the 6 carousel beats. **Get the script approved.**

### 2. Voice  → `audio/shotNN.mp3`
Generate each shot's line with ElevenLabs (`references/voice.md` has the exact API call, voice
id `<ELEVENLABS_VOICE_ID>`, model `eleven_v3`, v3 delivery tags). Verify each is ≤15s
(`afinfo`). Re-split any line that runs long.

### 3. Keyframe stills (SAMPLES)  → `stills/shotNN.png`
For each shot, generate a 2k 9:16 still with Higgsfield `nano_banana_pro` (image-to-image from
the character refs in the style bible). Prefix every prompt with the 3D style block; for
dialogue shots use an **open-mouth talking** pose. New scenes/characters: keep refs consistent.
**Show all stills and get them approved** — this is the cheap iteration gate.

### 4. Animation  → `video-clips/shotNN.mp4`  (EXPENSIVE — only after stills approved)
Animate each still with Higgsfield `wan2_7` (start_image = the still, audio = that shot's mp3),
720p, duration = audio length (≤15). Use the pause rule + exaggerated-but-controlled mouth
prompt. For a guaranteed end pose (wink etc.) use start+end frames (max 2 medias → add voice in
assembly). QA with the `lipsync-qa` skill.

### 5. Assemble the movie  → `final/<slug>.mp4`
Using the bundled `scripts/` (adapt per-episode content) + ffmpeg/PIL:
- comic SFX pops via `make_sfx.py` overlaid on the right shots,
- captions (`make_captions.py`) on book/CTA shots (top), subtitles (`gen_subs.py` +
  `burn_subs.py`) along the bottom,
- normalize + concat (`build_3d.sh` pattern), then burn subs, then the **music dip** mix
  (generate a ~2min bed via Higgsfield `sonilo_music`; fade out on the key emotional-silence
  line, return after), then prepend the **~0.7s silent cover** (`make_intro.py` → first frame =
  thumbnail). See `references/assembly.md` for the exact ffmpeg recipe.

### 6. Slideshow + captions  → `slideshow/` (9:16) + `slideshow/instagram/` (4:5)
`python3 scripts/make_slides.py 1080 1920 slideshow` and `... 1080 1350 slideshow/instagram`.
Point its SLIDES at the 6 beat stills; captions go in open space, never over the face/character.
Then write **four** platform captions (run each through the `sound-human` skill) — one per
destination, each genuinely its own (slides/carousel = swipe voice; video/reel = watch voice):
`slideshow/caption-tiktok.txt` (TikTok slides), `slideshow/instagram/caption-instagram.txt`
(IG carousel), `final/caption-video.txt` (TikTok video / general), `final/caption-reel.txt`
(IG reel — not a clone of the TikTok video). YouTube's title/description are derived in step 7.
**Every TikTok caption (slides AND video) must end with the `<TIKTOK_HASHTAGS>` block** — see
`references/captions-and-distribution.md`.

### 7. Package per platform  → `deliverables/`
`/opt/homebrew/bin/python3 scripts/make_deliverables.py <episode_dir> --title "<YOUTUBE_TITLE>"`
(use a python with Pillow — it makes the 16:9 thumbnail + 4:5 cover). This assembles the
VA-ready, **self-contained per-platform** tree from the step 5–6 outputs:
- `deliverables/tiktok/{video,slides}` (9:16) · `instagram/{reel,carousel}` (4:5)
- `youtube/short` (video-only — no carousel; gets a 16:9 `thumbnail.jpg` + `title.txt` /
  `description.txt` + a 9:16 `cover-9x16.jpg`)
- `deliverables/README.txt` — a one-page "what to post where" for the VA.
The video master is COPIED into each platform folder; **every folder gets its own format-correct
`cover.jpg`** and its own caption. Fill the `<…_HASHTAGS>` / `<WEBSITE>` placeholders in
`make_deliverables.py` first. Hand back the `deliverables/` path. Keep a LOCKED copy + git tag of
the approved master.

## Guardrails
- **Likeness:** never depict a real living person's recognizable face on this monetized kids'
  content. Use "inspired-by" characters; name real people in voiceover only.
- **Cost:** stills are cheap, animation is not. Confirm before big animation batches; prefer
  720p. Avoid Seedance.
- **Tone:** wonder not shame; hope + action; simple but not dumb; parents enjoy it too.
- Commit after each step.

See `references/` for the script framework, voice API, assembly recipe, and model/style specs.
````

---

## 📁 references/script-framework.md

````markdown
# Script Framework

~90s, 8–14 shots, 9:16. <CHARACTER_NAME> speaks to camera; one voice carries the episode
(quote others in storytelling mode). Each shot's spoken line ≤ ~13s (video cap 15s).

## Beats
1. **Hook (0:00–0:12)** — signature opener + a curious question/feeling that sets the topic.
   "<SIGNATURE_GREETING> [curious] ..."
2. **Story / Discovery (0:12–0:50)** — show the problem or wonder through a little story;
   character reaction based on personality. Use symbolic visuals + comic SFX where it pops.
3. **Lesson (0:50–1:05)** — name the idea in kid words (e.g. "social entrepreneurship — using
   business to give more than it takes"). Wonder, never preachy.
4. **Your Turn / Encouragement (1:05–1:20)** — empower: kids can start now; concrete tiny
   example. Optional **breathless gag** here.
5. **Plug + CTA + wink (1:20–1:32)** — "Every <BRAND_NAME> book plants a real tree. Let's plant
   a MILLION together!" → one-eye **wink + chime** → "businesses can give more than they take.
   Hoo-hoo-hooray!"

## Recurring devices
- Breathless gag (≈1×): excited run-on (one long unpunctuated line) → `[gasps]` → "Oh, hoot...
  I ran out of breath again. Mama always tells me to talk slower when I'm excited."
- End card: ACTIVITY BOOK headline + "<END_CARD_SUBLINE>" + "download free e-book
  @ <WEBSITE>" + nonprofit footer ("<FUNDING_DISCLOSURE>" / "<TAGLINE_FOOTER_LINE>"
 ").

## Series: "<CHARACTER_NAME>' Little Changemakers" (social entrepreneurship)
Profile one real "give-more-than-you-take" company per episode; teach the lesson through its
story; always end on "you can build something that helps the world, starting now." Roster:
TOMS (one-for-one shoes), Bombas (socks), Patagonia (protect nature), Warby Parker (glasses),
Ben & Jerry's (justice/climate). **Show founders as "inspired-by" characters, not real
likenesses** — name them in voiceover only. Example episode: `3d/episodes/ep02-toms/script.md`.

## Worked references in repo
- `episodes/ep01-origin/script.md` — the origin story (12 shots), the gold-standard structure.
- Content pillars + character bible + tone rules: `context/<BRAND_NAME> Content Strtategy 2026 (1).md`.
````

---

## 📁 references/voice.md

````markdown
# Voice (ElevenLabs)

- <CHARACTER_NAME> voice id: **`<ELEVENLABS_VOICE_ID>`**, model **`eleven_v3`**, format `mp3_44100_128`.
- Delivery tags (v3): `[cheerful] [hushed] [curious] [sad] [excited] [warm] [confident]
  [sheepish] [pause] [gasps]`. Elongate sounds in spelling ("Hiyaaa", "aaaall").
- Pacing ≈ 11 words / 10s with tags+pauses. Keep each shot ≤ ~13s. Long `...` ellipses read
  as real pauses (and are the main lip-sync risk later).

## Generate all shot lines (run from project root)
```bash
set -a; . ./.env; set +a   # ELEVENLABS_API_KEY (re-add if a linter cleared it)
python3 - <<'PY'
import os, json, urllib.request
KEY=os.environ["ELEVENLABS_API_KEY"]; VOICE="<ELEVENLABS_VOICE_ID>"; OUT="<EPDIR>/audio"
shots = { "shot01": "[cheerful] <SIGNATURE_GREETING> ...", }  # fill per script
import os; os.makedirs(OUT, exist_ok=True)
for n,t in shots.items():
    body=json.dumps({"text":t,"model_id":"eleven_v3"}).encode()
    req=urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128",
        data=body, method="POST",
        headers={"xi-api-key":KEY,"Content-Type":"application/json"})
    open(f"{OUT}/{n}.mp3","wb").write(urllib.request.urlopen(req).read()); print(n,"ok")
PY
for f in <EPDIR>/audio/shot*.mp3; do printf "%s " "$f"; afinfo "$f"|grep "estimated duration"; done
```

## Sound effects (e.g., wink chime)
```bash
curl -s -X POST "https://api.elevenlabs.io/v1/sound-generation" \
  -H "xi-api-key: $ELEVENLABS_API_KEY" -H "Content-Type: application/json" \
  -d '{"text":"short cute magical sparkle wink chime","duration_seconds":1.2}' -o audio/wink-chime.mp3
```
Reuse the same voice id forever so <CHARACTER_NAME> sounds identical across episodes.
````

---

## 📁 references/models-and-style.md

````markdown
# Models, Style Block, Character Refs (Higgsfield)

## Models
- **Stills:** `nano_banana_pro` — resolution `2k`, aspect `9:16`, image-to-image. Pass the
  character ref(s) with role `image`. ≈2 cr each.
- **Animation:** `wan2_7` — start_image (the still, or a prior generation job_id works directly)
  + audio (uploaded ElevenLabs mp3). 720p default. **Max 2 medias** (so start+end OR
  start+audio, not all three). Cap 15s. Directable expression via prompt — this is why we keep
  talking shots on Wan (omnihuman on fal can't act).
- **Music:** `sonilo_music` (duration in seconds) — gentle storybook bed, ~2 min.
- Submit via Higgsfield MCP `generate_image` / `generate_video`; poll `job_status(sync:true)`;
  download the `rawUrl`. If a `preset_recommendation` notice returns, resubmit with
  `declined_preset_id` set. Plan cap: ~6 concurrent video jobs.
- **Avoid `seedance_2_0`** (expensive; audio-reference lip-sync fails).

## 3D Pixar style block (prefix every still prompt)
"High-end Pixar / DreamWorks 3D animated render, soft glossy plush subsurface feathers/fur,
soft global-illumination + gentle rim light, shallow depth of field, big sparkling expressive
eyes, feature-film quality; keep the character's identity, colors and markings exactly as the
reference." For dialogue shots add: open / talking mouth. Describe <CHARACTER_NAME> explicitly:
"<CHARACTER_PHYSICAL_DESCRIPTION>" (+ any signature accessory in finale shots).

## Character reference media IDs (Higgsfield) — reuse for consistency
| Character | Media ID |
|---|---|
| <CHARACTER_NAME> (standing 2D ref) | `<CHARACTER_REF_MEDIA_ID>` |
| <CHARACTER_NAME> (flying 2D ref)   | `<CHARACTER_REF2_MEDIA_ID>` |
| <MENTOR_NAME>                   | `<MENTOR_REF_MEDIA_ID>` |
| <SUPPORTING1_NAME>              | `<SUPPORTING1_REF_MEDIA_ID>` |
| <SUPPORTING2_NAME>              | `<SUPPORTING2_REF_MEDIA_ID>` |
| 3D <CHARACTER_NAME> talking keyframe (open mouth) | `<CHARACTER_TALKING_KEYFRAME_ID>` |

3D character look sheet + more IDs: `3d/style-bible-3d.md`. Source art: `<your-character-art-folder>/`.
Multi-character stills: pass both refs (role `image`) and call them "reference 1 / reference 2".

## Lip-sync recipe (Wan 2.7)
Open-mouth keyframe + "big, exaggerated, CONTROLLED beak movements synced to the voice; beak
moves ONLY while words are spoken, closed during pauses, emoting with eyes/brows" + an
expression arc matching the line. Verify with the `lipsync-qa` skill.
````

---

## 📁 references/assembly.md

````markdown
# Assembly Recipe (ffmpeg + PIL)

This ffmpeg has **no libass/drawtext** — all text is rendered with PIL (the bundled
`make_*.py` scripts) and overlaid as PNGs/MOVs. Work in the episode dir. Each `make_*.py`
contains per-episode content (caption text, subtitle SHOTS, SFX words/positions, slide srcs) —
**edit those values per episode**, then run.

## Order of operations
1. **SFX pops** (`make_sfx.py` → transparent .mov): overlay on the shots where a sound word
   lands (e.g. CRUNCH/MUNCH on shot 2). Pop animation is fast (≈0.6s); position in open space
   off the character's face. Overlay with `setpts=PTS+T/TB` + `overlay=enable='between(t,a,b)'`.
2. **Top captions** (`make_captions.py` → cap_book.png / cap_end.png): overlay full-frame on
   the book + finale shots. End card = headline (green) + sub (cream) + "<CTA_LINE>
   <WEBSITE>" (green pill) + nonprofit footer (2 lines). Keep clear of face/bird.
3. **Normalize + concat** all clips to 1080x1920/30fps/48k stereo and concat in shot order
   (see `build_3d.sh` for the norm_clip helper; it adds silent audio to silent clips, and can
   trim trailing dead air, e.g. `-t` to cut ~0.5s before a beat). Output `final/<slug>-no-music.mp4`.
4. **Subtitles** (`gen_subs.py` renders cue PNGs from per-shot lines timed across each shot's
   speech; `burn_subs.py <in> <out>` overlays them) → `final/...-subs.mp4`.
5. **Music dip mix:** generate a bed (`sonilo_music`), then mix with a volume envelope that
   fades the music OUT on the key emotional-silence line and brings it back after, ducked under
   the VO:
   ```
   VOL='0.28*(clip((A2-t)/D1\,0\,1)+clip((t-B)/D2\,0\,1))'   # out by A2, back in by B
   ffmpeg -i subs.mp4 -i music-bed.m4a -filter_complex \
     "[1:a]volume=volume=${VOL}:eval=frame[m];[m][0:a]sidechaincompress=threshold=0.02:ratio=8:attack=5:release=300[md];[0:a][md]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]" \
     -map 0:v -map "[a]" -c:v copy -c:a aac final/<slug>-body.mp4
   ```
6. **Cover intro** (`make_intro.py` → intro_card.jpg, the "<COVER_WORD> / <COVER_BANNER>" cover):
   make a **~0.7s SILENT** clip of it and prepend (concat) so the FIRST FRAME = the upload
   thumbnail and there's no audio seam:
   ```
   ffmpeg -loop 1 -t 0.7 -i intro/intro_card.jpg -f lavfi -t 0.7 -i anullsrc=r=48000:cl=stereo \
     -map 0:v -map 1:a -vf "scale=1080:1920,fps=30,format=yuv420p,setsar=1" -c:v libx264 -c:a aac intro/intro.mp4
   printf "file 'intro/intro.mp4'\nfile 'final/<slug>-body.mp4'\n" > ci.txt
   ffmpeg -f concat -safe 0 -i ci.txt -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac final/<slug>.mp4
   ```
7. **Verify** by extracting frames at key moments (cover, SFX, wink, end card) and viewing.

## Wink with chime (when a shot uses start+end frames, so it's silent)
Add the voice + chime to that clip in assembly:
```
ffmpeg -i n09b_base.mp4 -i audio/shotNN.mp3 -i audio/wink-chime.mp3 \
  -filter_complex "[2:a]adelay=2200|2200,volume=0.7[ch];[1:a][ch]amix=inputs=2:duration=longest:normalize=0[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -shortest video-clips/norm/n09b.mp4
```

## Slides
`python3 make_slides.py 1080 1920 slideshow` then `... 1080 1350 slideshow/instagram`. Set the
6 SLIDES srcs to the beat stills; `pos: top/bottom` per slide so text never covers the face.
````

---

## 🐍 scripts/

### scripts/burn_subs.py

```python
#!/usr/bin/env python3
"""Overlay all subtitle cue PNGs onto a video in a single ffmpeg pass.
Usage: burn_subs.py <in.mp4> <out.mp4>
Each cue is a full-frame PNG shown only during its [start,end] window."""
import json, subprocess, sys

inp, out = sys.argv[1], sys.argv[2]
cues = json.load(open("subs/cues.json"))["cues"]

cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", inp]
for c in cues:
    cmd += ["-i", c["file"]]

parts, last = [], "[0:v]"
for i, c in enumerate(cues, start=1):
    out_lbl = f"[v{i}]"
    parts.append(f"{last}[{i}:v]overlay=enable='between(t,{c['start']},{c['end']})'{out_lbl}")
    last = out_lbl
filt = ";".join(parts)

cmd += ["-filter_complex", filt, "-map", last, "-map", "0:a",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        "-c:a", "copy", out]
print(f"burning {len(cues)} subtitle cues...")
r = subprocess.run(cmd)
sys.exit(r.returncode)
```

### scripts/falgen.py

```python
#!/usr/bin/env python3
"""Thin fal.ai client (no SDK) — submit a model job, poll the queue, download result.

Auth: set FAL_KEY in the environment (we load it from the project .env).
Local images are inlined as base64 data URIs so no separate upload step is needed.

Python use:
    from falgen import run, data_uri
    res = run("fal-ai/nano-banana-pro/edit",
              {"prompt": "...", "image_urls": [data_uri("ref.png")]})
    # res is the final JSON; pull media URLs from it

CLI:
    python3 falgen.py <model> <payload.json> [--out out.png]
"""
import base64, json, mimetypes, os, sys, time, urllib.request, urllib.error

QUEUE = "https://queue.fal.run"


def _key():
    k = os.environ.get("FAL_KEY") or os.environ.get("FAL_API_KEY")
    if not k:
        sys.exit("FAL_KEY not set (add it to .env and `set -a; source .env`).")
    return k


def data_uri(path):
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    b = base64.b64encode(open(path, "rb").read()).decode()
    return f"data:{mime};base64,{b}"


def _req(url, method="GET", body=None):
    headers = {"Authorization": f"Key {_key()}"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=data, method=method, headers=headers)
    with urllib.request.urlopen(r) as resp:
        return json.loads(resp.read().decode())


def run(model, payload, poll=3, timeout=900, verbose=True):
    """Submit to the queue, wait for completion, return the final result JSON."""
    sub = _req(f"{QUEUE}/{model}", "POST", payload)
    status_url = sub.get("status_url") or f"{QUEUE}/{model}/requests/{sub['request_id']}/status"
    resp_url = sub.get("response_url") or f"{QUEUE}/{model}/requests/{sub['request_id']}"
    t0 = time.time()
    while True:
        st = _req(status_url)
        s = st.get("status")
        if s == "COMPLETED":
            return _req(resp_url)
        if s in ("FAILED", "ERROR"):
            raise RuntimeError(f"fal job {s}: {json.dumps(st)[:400]}")
        if time.time() - t0 > timeout:
            raise TimeoutError(f"fal job timed out after {timeout}s (last status {s})")
        if verbose:
            print(f"  ...{s}", flush=True)
        time.sleep(poll)


def media_urls(result):
    """Best-effort extraction of output media URLs from a fal result JSON."""
    urls = []
    def walk(o):
        if isinstance(o, dict):
            if "url" in o and isinstance(o["url"], str):
                urls.append(o["url"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(result)
    return urls


def download(url, out):
    urllib.request.urlretrieve(url, out)
    return out


if __name__ == "__main__":
    model = sys.argv[1]
    payload = sys.argv[2]
    payload = json.load(open(payload)) if os.path.exists(payload) else json.loads(payload)
    out = None
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
    res = run(model, payload)
    urls = media_urls(res)
    print(json.dumps({"media": urls}, indent=2))
    if out and urls:
        download(urls[0], out)
        print(f"saved -> {out}")
```

### scripts/gen_subs.py

```python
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
        "more acorns and pinecones, more EVERYTHING!"]),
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
```

### scripts/make_captions.py

```python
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
```

### scripts/make_intro.py

```python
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
```

### scripts/make_sfx.py

```python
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
```

### scripts/make_slides.py

```python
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
```

### scripts/build_3d.sh

```bash
#!/bin/bash
# Assemble the 3D Episode 1 from the 14 rendered shot clips, reusing the 2D pipeline.
set -e
cd "$(dirname "$0")"
mkdir -p video-clips/norm

norm_clip() {  # $1=src mp4  $2=dest mp4
  local ha
  ha=$(ffprobe -v error -select_streams a -show_entries stream=codec_type -of csv=p=0 "$1" || true)
  if [ -n "$ha" ]; then
    ffmpeg -hide_banner -loglevel error -y -i "$1" \
      -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30" \
      -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -ar 48000 -ac 2 "$2"
  else
    ffmpeg -hide_banner -loglevel error -y -i "$1" -f lavfi -i anullsrc=r=48000:cl=stereo \
      -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30" \
      -map 0:v -map 1:a -shortest -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -ar 48000 -ac 2 "$2"
  fi
}

for n in 01 03 04 05 06 07 08b 09b 09c 09d; do
  norm_clip "video-clips/shot${n}.mp4" "video-clips/norm/n${n}.mp4"
done
# shot 9a: trim 0.7s off the trailing end so "Washington D.C." comes sooner
ffmpeg -hide_banner -loglevel error -y -t 7.3 -i "video-clips/shot09a.mp4" \
  -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30" \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -ar 48000 -ac 2 video-clips/norm/n09a.mp4
# shot 9b: wink clip is frame-driven (silent) — add the voice line + wink chime on the wink
norm_clip "video-clips/shot09b.mp4" "video-clips/norm/n09b_base.mp4"
ffmpeg -hide_banner -loglevel error -y -i video-clips/norm/n09b_base.mp4 -i audio/shot09b.mp3 -i audio/wink-chime.mp3 \
  -filter_complex "[2:a]adelay=2200|2200,volume=0.7[ch];[1:a][ch]amix=inputs=2:duration=longest:normalize=0[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -ar 48000 -ac 2 -shortest video-clips/norm/n09b.mp4
# shot 2 + faster CRUNCH/MUNCH SFX (now top-left/top-right, clear of his face)
norm_clip "video-clips/shot02.mp4" "video-clips/norm/n02.mp4"
ffmpeg -hide_banner -loglevel error -y -i video-clips/norm/n02.mp4 -i sfx/crunch.mov -i sfx/munch.mov \
  -filter_complex "[1:v]setpts=PTS+5.0/TB[c];[2:v]setpts=PTS+7.0/TB[m];[0:v][c]overlay=eof_action=pass:enable='between(t,5.0,5.9)'[t1];[t1][m]overlay=eof_action=pass:enable='between(t,7.0,7.9)'[v]" \
  -map "[v]" -map 0:a -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a copy video-clips/norm/n02_sfx.mp4
# shot 8a + book caption
norm_clip "video-clips/shot08a.mp4" "video-clips/norm/n08a.mp4"
ffmpeg -hide_banner -loglevel error -y -i video-clips/norm/n08a.mp4 -i captions/cap_book.png \
  -filter_complex "[0:v][1:v]overlay=0:0" -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a copy video-clips/norm/n08a_txt.mp4
# shot 10 + end caption (URL + ebook + disclosure)
norm_clip "video-clips/shot10.mp4" "video-clips/norm/n10.mp4"
ffmpeg -hide_banner -loglevel error -y -i video-clips/norm/n10.mp4 -i captions/cap_end.png \
  -filter_complex "[0:v][1:v]overlay=0:0" -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a copy video-clips/norm/n10_txt.mp4

# concat
cd video-clips
printf "file 'norm/n01.mp4'\nfile 'norm/n02_sfx.mp4'\nfile 'norm/n03.mp4'\nfile 'norm/n04.mp4'\nfile 'norm/n05.mp4'\nfile 'norm/n06.mp4'\nfile 'norm/n07.mp4'\nfile 'norm/n08a_txt.mp4'\nfile 'norm/n08b.mp4'\nfile 'norm/n09a.mp4'\nfile 'norm/n09b.mp4'\nfile 'norm/n09c.mp4'\nfile 'norm/n09d.mp4'\nfile 'norm/n10_txt.mp4'\n" > concat.txt
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i concat.txt -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -ar 48000 -ac 2 ../final/ep01-3d-no-music.mp4
echo "spine built"
```


### scripts/make_deliverables.py
```python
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
```


## 📁 references/captions-and-distribution.md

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


---

## 🎬 Second skill: lipsync-qa

Install the `lipsync-qa/` folder as `.claude/skills/lipsync-qa/`.


### lipsync-qa/SKILL.md

---
name: lipsync-qa
description: >
  Quality-check lip-sync on AI-generated character animation clips (Higgsfield/Wan, or any
  talking-character video). Use this BEFORE stitching clips into a final cut, whenever a user
  says a clip's "lips/mouth aren't synced", asks to "check lip-sync", "QA the animation", or
  wants to find which shots need re-rendering. Detects the most common failure — the mouth
  moving during silence — by scanning the voice track for silent gaps and pulling the exact
  video frames at those moments to inspect. Always run this on a batch of fresh clips rather
  than waiting for the user to spot problems by eye.
---

# Lip-Sync QA

AI video models (Wan 2.7, etc.) drive a character's mouth from an audio track, but they
routinely keep the mouth flapping through pauses and silences — the single most common and most
noticeable lip-sync defect. A human watching has to catch it by eye, shot by shot. This skill
automates the catch: it finds where the voice is silent and shows you the frame the model drew
there. During silence the mouth must be **closed**. If it's open, that shot is broken and should
be re-rendered.

It can't certify perfect sync of every syllable (subtle mid-word drift is genuinely hard to
measure on a stylized face), but it reliably catches the obvious, shareable-embarrassment-level
errors — which is what matters before publishing.

## When to run it

- Right after a batch of talking-character clips finishes rendering, before assembly.
- When the user reports any clip where the mouth doesn't match the voice.
- Before re-stitching a final master, to avoid baking a bad shot into the cut.

## Workflow

1. **Run the checker on each clip.** Prefer passing the original clean voice track (the
   ElevenLabs VO mp3) via `--audio` — it's pure speech, so silent gaps are detected cleanly. The
   voice and the rendered clip are aligned at t=0, so the timestamps map straight onto the video.
   If you don't have the separate VO, omit `--audio` and it uses the clip's own track.

   ```bash
   python3 lipsync-qa/scripts/check_lipsync.py \
     --video episodes/<ep>/video-clips/shot08a.mp4 \
     --audio episodes/<ep>/audio/shot08a.mp3 \
     --outdir episodes/<ep>/video-clips/qa/shot08a
   ```
   (Use `python3`; create the parent `qa/` dir first so shell redirects don't fail.)

   It prints a JSON manifest and writes frames named `silence_<t>s.png` (mouth should be CLOSED)
   and `speech_<t>s.png` (control: mouth should be OPEN/moving).

2. **View the frames and judge.** Read the `silence_*` frames with the Read tool. For each one,
   ask the simple question: *is the mouth closed?* If a silence frame shows an open or
   mid-syllable mouth, that shot has a lip-sync error. The `speech_*` frames are a sanity control
   — the mouth should be active there; if the mouth is closed during speech too, the whole clip's
   sync is off.

3. **Report a verdict per shot.** For each clip: PASS (closed during all silences) or FLAG with
   the specific timestamp(s) and what you saw. Keep it concrete — e.g. "shot08a: FLAG — mouth
   open at 11.4s during a 0.6s pause."

4. **Fix flagged shots by re-rendering**, not by editing frames. Re-run the Wan generation for
   that shot with the pause rule stated emphatically in the prompt ("the mouth moves ONLY while
   words are spoken; during every pause it is fully closed"). A fresh render rolls new motion and
   usually resolves it. If a shot fails twice, try shortening or removing the long pause in the
   voice line (long ellipsis pauses are the highest-risk trigger), then re-render.

## Tuning

- `--noise` (default `-35dB`): the loudness below which audio counts as silence. Raise toward
  `-30dB` if real speech is being treated as silence; lower toward `-40dB` if short breaths are
  being missed.
- `--min-silence` (default `0.35` seconds): shortest gap to flag. Lower it to catch quick beats
  between words; raise it to only inspect deliberate pauses.

## Batch tip

For a whole episode, loop the checker over every clip, collect the manifests, then read all the
`silence_*` frames in as few Read batches as possible and give one consolidated PASS/FLAG table.
That keeps the human in the loop with a single glance instead of clip-by-clip back-and-forth.


### lipsync-qa/scripts/check_lipsync.py
```python
#!/usr/bin/env python3
"""
Lip-sync QA: find silent gaps in a voice track and extract the video frames at
those moments so they can be visually checked. During silence the character's
mouth should be CLOSED. If it's open, the clip has a lip-sync error and
should be re-rendered.

Also samples a few mid-speech frames (mouth SHOULD be moving/open) as a control.

Usage:
  check_lipsync.py --video shot08a.mp4 [--audio shot08a.mp3] [--outdir qa/shot08a]
                   [--noise -35dB] [--min-silence 0.35]

If --audio is omitted, the video's own audio track is used. Prefer passing the
original ElevenLabs VO mp3 when available — it's pure speech, so silence
detection is cleaner than on a muxed track that may carry ambient SFX/music.
Voice and video are aligned at t=0, so timestamps map directly.

Prints a JSON manifest to stdout and writes annotated frames to --outdir.
"""
import argparse, json, os, re, subprocess, sys


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def get_duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", path])
    return float(r.stdout.strip())


def detect_silences(audio, noise, min_silence):
    # ffmpeg silencedetect writes to stderr
    r = run(["ffmpeg", "-hide_banner", "-i", audio, "-af",
             f"silencedetect=noise={noise}:d={min_silence}", "-f", "null", "-"])
    text = r.stderr
    starts = [float(m) for m in re.findall(r"silence_start: ([\-0-9.]+)", text)]
    ends = [float(m) for m in re.findall(r"silence_end: ([\-0-9.]+)", text)]
    silences = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else None
        silences.append((max(0.0, s), e))
    return silences


def extract_frame(video, t, out):
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.3f}",
         "-i", video, "-frames:v", "1", "-q:v", "2", out])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--audio")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--noise", default="-35dB")
    ap.add_argument("--min-silence", type=float, default=0.35)
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    audio = args.audio or args.video
    vdur = get_duration(args.video)
    silences = detect_silences(audio, args.noise, args.min_silence)

    # Build silence intervals (clamp open-ended trailing silence to clip end).
    intervals = []
    for s, e in silences:
        e = e if e is not None else vdur
        if e > s:
            intervals.append((s, e))

    checks = []  # frames during silence — mouth SHOULD be closed
    for s, e in intervals:
        mid = (s + e) / 2.0
        if mid >= vdur:
            continue
        fname = f"silence_{mid:.2f}s.png"
        extract_frame(args.video, mid, os.path.join(args.outdir, fname))
        checks.append({"type": "silence", "t": round(mid, 2),
                       "window": [round(s, 2), round(e, 2)],
                       "expect": "mouth CLOSED", "frame": fname})

    # Sample speech control frames in the gaps between silences (mouth SHOULD move).
    speech_pts, prev_end = [], 0.0
    for s, e in intervals + [(vdur, vdur)]:
        if s - prev_end > 0.8:
            speech_pts.append((prev_end + s) / 2.0)
        prev_end = e
    for t in speech_pts:
        if t >= vdur:
            continue
        fname = f"speech_{t:.2f}s.png"
        extract_frame(args.video, t, os.path.join(args.outdir, fname))
        checks.append({"type": "speech", "t": round(t, 2),
                       "expect": "mouth OPEN/moving", "frame": fname})

    manifest = {
        "video": args.video,
        "audio": audio,
        "duration": round(vdur, 2),
        "silence_intervals": [[round(s, 2), round(e, 2)] for s, e in intervals],
        "frames_dir": args.outdir,
        "checks": sorted(checks, key=lambda c: c["t"]),
        "note": "View each 'silence' frame: mouth must be CLOSED. Any open mouth "
                "during silence = lip-sync error -> re-render this shot.",
    }
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
```
