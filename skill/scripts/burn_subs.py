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
