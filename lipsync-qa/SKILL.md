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
