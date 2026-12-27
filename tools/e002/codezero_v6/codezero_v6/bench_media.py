"""Two-frame regression mux. Take PCM and caption text from their source frames."""
import sys,json,wave,subprocess,tempfile
from pathlib import Path
cuts=[('ask',94),('reply',150)]
if sys.argv[1]=='audio':
 with wave.open('source/Conversation_D01_D02_Original_PCM.wav') as w,wave.open(sys.argv[2],'wb') as out:
  out.setparams(w.getparams())
  for name,f in cuts:w.setpos(-16+(f-1)*2000);out.writeframes(w.readframes(2000))
elif sys.argv[1]=='caption':
 lines=json.loads(Path('caption.json').read_text())
 Path(sys.argv[2]).write_text('1\n00:00:00,000 --> 00:00:00,041\n'+lines[0]+'\n\n2\n00:00:00,042 --> 00:00:00,083\n'+lines[1]+'\n')
else:
 with tempfile.TemporaryDirectory(dir='.') as tmp:
  for i,(name,f) in enumerate(cuts):(Path(tmp)/f'{i}.png').symlink_to(Path('frames',name,f'{f:04d}.png').resolve())
  subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-framerate','24','-i',tmp+'/%d.png','-i','audio.wav','-vf',"subtitles=caption.srt:force_style='Fontname=Noto Sans Telugu,Fontsize=12,MarginV=24'",'-c:v','libx264','-threads','1','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k',sys.argv[2]],check=True)
