#!/bin/sh
set -eu
mkdir -p qa
ffmpeg -hide_banner -v error -xerror -i "$1" -f null -
ffmpeg -hide_banner -v error -y -i "$1" -vf "select='eq(n,2)+eq(n,40)+eq(n,85)+eq(n,115)+eq(n,135)+eq(n,182)+eq(n,241)+eq(n,268)+eq(n,290)+eq(n,331)+eq(n,379)+eq(n,417)+eq(n,430)+eq(n,479)+eq(n,533)+eq(n,584)',scale=315:560,tile=4x4:padding=3:color=0x201b2e" -frames:v 1 -q:v 2 qa/MotionReview.jpg
