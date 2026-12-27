"""Decode all frames, compare timestamps, label cuts and audit sample-accurate dialogue."""
import subprocess as sp,hashlib,json,pathlib,wave,sys
from pathlib import Path
from fractions import Fraction
import numpy as np
from PIL import Image
from engine import filehash,png
def qa(movie):
 info=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,r_frame_rate,time_base,nb_frames,duration:frame=pts','-of','json',movie]))
 v=info['streams'][0];pts=[Fraction(f['pts'])*Fraction(v['time_base']) for f in info['frames']]
 assert pts==[Fraction(i,24) for i in range(480)]
 native=[];edit=json.loads(Path('cfg/edit.json').read_text())
 for key,a,b in edit:
  for i in range(a,b+1):
   p=Path('frames',key,f'{i:04d}.png')
   h=filehash(p)
   assert h==json.loads(p.with_suffix('.ok').read_text())['sha256'] and png(p,[180,320])
   native.append([len(native)+1,key,i,h])
 assert len(native)==480
 stream=sp.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-i',movie,'-an','-vf','scale=180:320:flags=area','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=sp.PIPE)
 rows=[];last=None
 for idx,(n,key,i,h) in enumerate(native):
  raw=stream.stdout.read(180*320*3);assert len(raw)==180*320*3
  data=np.frombuffer(raw,np.uint8).reshape(320,180,3)
  delta=float(np.abs(data.astype(np.int16)-last).mean()) if last is not None else 0
  rows.append([n,key,i,h,hashlib.sha256(raw).hexdigest(),round(float(data.mean()),2),round(delta,3)]);last=data
 assert not stream.stdout.read(1) and stream.wait()==0
 assert min(r[5] for r in rows)>10
 audio=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-xerror','-i',movie,'-vn','-ac','1','-ar','48000','-f','s16le','-']),'<i2')
 def read(p):
  with wave.open(p) as f:return np.frombuffer(f.readframes(f.getnframes()),'<i2')
 mix=read('build/dialogue.wav');assert len(mix)==960000
 clips=[];c=json.loads(Path('cfg/timing.json').read_text())
 for j,offset in enumerate(c['onsets'],1):
  u=read('source/E002_D0%d.wav'%j);end=offset+len(u);assert np.array_equal(mix[offset:end],u)
  corr=float(np.corrcoef(audio[offset:end],u)[0,1]);assert corr>.99
  clips.append(dict(cue='D0%d'%j,start_sample=offset,end_sample_exclusive=end,exact_mix=True,aac_zero_lag_correlation=corr))
 assert not np.any(mix[432000:]) and not np.any(audio[432000:960000])
 Path('evidence/frames.csv').write_text('frame,task,source_frame,png_sha256,decoded_rgb_180x320_sha256,mean_rgb,mean_abs_step\n'+''.join(','.join(map(str,row))+'\n' for row in rows))
 result=dict(movie=Path(movie).name,sha256=filehash(movie),bytes=Path(movie).stat().st_size,video=v,uniform_pts=True,frames=len(rows),unique_decoded_proxy=len({r[4] for r in rows}),native_png_unique=len({r[3] for r in rows}),smallest_step=min(r[-1] for r in rows[1:]),cuts_by_difference=sorted([(r[0],r[-1]) for r in rows],key=lambda v:-v[1])[:14],cuts=edit,pcm_samples=len(mix),decoded_aac_samples=len(audio),clips=clips,d03='excluded',silent_tail_s=11)
 Path('evidence/verification.json').write_text(json.dumps(result,indent=2))
 print(json.dumps(result))
if __name__=='__main__':qa(sys.argv[1])
