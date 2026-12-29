#!/usr/bin/env bash
set -euo pipefail
master="${1:?native silent MP4}"
reference="${2:?user-provided original MP4}"
out="${3:?out folder}"
mkdir -p "$out"
# Preserve original uploaded soundtrack exactly in the source duration; no added music.
ffmpeg -y -hide_banner -loglevel error -i "$master" -i "$reference" -map 0:v:0 -map '1:a:0?' -c:v copy -c:a copy -t 12 -movflags +faststart "$out/ARKIES_Cinematic_Walk_to_Run_12s.mp4"
ffmpeg -y -hide_banner -loglevel error -i "$reference" -i "$out/ARKIES_Cinematic_Walk_to_Run_12s.mp4" -filter_complex "[0:v]fps=24,scale=540:960,setsar=1[left];[1:v]fps=24,scale=540:960,setsar=1[right];[left][right]hstack=inputs=2[v]" -map '[v]' -map '0:a:0?' -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a copy -t 12 -movflags +faststart "$out/ARKIES_Original_vs_Improved_12s.mp4"
for f in "$out"/*.mp4; do ffprobe -v error -count_frames -show_entries stream=codec_type,codec_name,width,height,avg_frame_rate,nb_read_frames,duration -show_entries format=duration -of json "$f" > "$f.probe.json"; ffmpeg -v error -i "$f" -f null -; done
sha256sum "$out"/*.mp4 > "$out/SHA256SUMS.txt"
