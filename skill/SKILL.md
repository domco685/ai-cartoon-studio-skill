---
name: happy-hoots-studio
description: >
  End-to-end producer for <BRAND_NAME> / <CHARACTER_NAME> cartoon episodes. Use whenever someone
  wants to make a new <CHARACTER_NAME> video, <BRAND_NAME> episode, kids' cartoon short, or social
  slideshow for this brand — e.g. "make a <BRAND_NAME> episode about saving bees", "new Captain
  Hoots video on honesty", "turn this idea into a cartoon". Takes a one-line video IDEA and
  drives the whole proven pipeline: script → keyframe stills (samples to approve) → voice →
  animation → assembled 9:16 movie (captions, subtitles, comic SFX, music, cover) → 6-slide
  carousel → packaged download. Built for a VA: enter an idea, follow the steps, hand back files.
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

### 6. Slideshow  → `slideshow/` (9:16) + `slideshow/instagram/` (4:5)
`python3 scripts/make_slides.py 1080 1920 slideshow` and `... 1080 1350 slideshow/instagram`.
Point its SLIDES at the 6 beat stills; captions go in open space, never over the face/bird.
Write the post `caption.txt` and run it through the `sound-human` skill.

### 7. Package for upload  → `final/<slug>-PACKAGE/`
Collect the final mp4, both slideshow folders, and caption.txt into one folder and zip it:
`cd final && zip -r <slug>-package.zip <slug>.mp4 ../slideshow caption.txt`. Hand back the zip
path so the VA can download + upload. Keep a LOCKED copy + git tag of the approved master.

## Guardrails
- **Likeness:** never depict a real living person's recognizable face on this monetized kids'
  content. Use "inspired-by" characters; name real people in voiceover only.
- **Cost:** stills are cheap, animation is not. Confirm before big animation batches; prefer
  720p. Avoid Seedance.
- **Tone:** wonder not shame; hope + action; simple but not dumb; parents enjoy it too.
- Commit after each step.

See `references/` for the script framework, voice API, assembly recipe, and model/style specs.
