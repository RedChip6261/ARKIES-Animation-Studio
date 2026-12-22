#!/bin/sh
# Technical model check from the live renderer. Same pose from four positions.
set -eu
mkdir -p .cache qa
python3 - <<'PY'
import sys;sys.path.insert(0,'tools')
from shoot import run
views=[('a',f,a,'full',484,1010,1.018) for f,a in [(38,0),(38,43),(38,88),(38,180)]]
views+=[('b',f,a,'close',644,570,1.26) for f,a in [(27,-27),(44,17),(361,40)]]
run('.cache/model',[(str(i),f,dict(mode=m,az=a,el=3,width=w,height=h,effects=False,zoom=z)) for i,(_,f,a,m,w,h,z) in enumerate(views)])
PY
ffmpeg -v error -y -i .cache/model/%d.jpg -filter_complex '[0:v]tile=4x1:padding=4:color=0x1d1723[u]' -map '[u]' -frames:v 1 -q:v 2 .cache/full.jpg
ffmpeg -v error -y -start_number 4 -i .cache/model/%d.jpg -vf 'tile=3x1:padding=4:color=0x1d1723' -frames:v 1 -q:v 2 .cache/close.jpg
ffmpeg -v error -y -i .cache/full.jpg -i .cache/close.jpg -filter_complex '[0:v]pad=1952:1014:2:0:color=0x1d1723[a];[1:v]pad=1952:570:6:0:color=0x1d1723[b];[a][b]vstack' -frames:v 1 -q:v 2 qa/Krishna_Model_Check.jpg
