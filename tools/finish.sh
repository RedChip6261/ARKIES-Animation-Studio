#!/bin/sh
set -eu
# Step one, render silent H.264. Step two: copy AAC and video into a fast-start MP4.
fps=${1:-48}
frames=${2:-film}
out=${3:-Krishna_Sunforge_3D.mp4}
test "$fps" = 48 && total=604 || total=302
for i in $(seq 0 $((total-1))); do test -s "$frames/$(printf "%04d" "$i").jpg" || { echo "Missing frame $i" >&2;exit 1; }; done
ffmpeg -loglevel error -y -framerate "$fps" -i "$frames/%04d.jpg" -frames:v "$total" -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p' -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -preset fast -crf 15 -threads 6 -an "$frames/silent.mp4"
ffmpeg -loglevel error -y -i "$frames/silent.mp4" -i data/play.m4a -map 0:v -map 1:a -c copy -movflags +faststart "$out"
ffmpeg -xerror -loglevel error -i "$out" -f null -
mkdir -p qa
ffprobe -v error -show_entries 'stream=codec_name,nb_frames,width,height,pix_fmt,avg_frame_rate,duration,channels,sample_rate:format=duration,size' -of json "$out" |tee qa/encoding.json
