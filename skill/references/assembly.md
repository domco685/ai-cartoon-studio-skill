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
