#!/bin/sh
set -eu
mkdir -p .cache
g++ -std=c++17 -O2 tools/sound.cpp -o .cache/score
(cd .cache && ./score)
ffmpeg -y -loglevel error -i .cache/score.wav -af volume=-2.5dB -ac 2 -ar 48000 -c:a aac -b:a 168k -movflags +faststart data/play.m4a
ffmpeg -y -loglevel error -i .cache/score.wav -af volume=-2.5dB -ac 2 -ar 48000 -c:a libmp3lame -b:a 160k data/preview.mp3
