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
