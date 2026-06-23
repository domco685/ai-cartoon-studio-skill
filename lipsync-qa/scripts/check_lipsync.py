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
