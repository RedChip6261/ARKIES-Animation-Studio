"""Concatenate only verified actual native evaluated motion clips, preserving
24 fps, source frame count, no interpolation, no audio/synthetic frame claims."""
from pathlib import Path
import json,subprocess,hashlib
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1];O=R/'output';D=R/'delivery';P=R/'proof_final';roles=['ila','tata','elder','mother','sister','vishakha','healer','family_a','family_b','family_c','family_d','chinni']
def read(p):return json.load(open(p))
def fp(p):
 r=subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate,avg_frame_rate,nb_read_frames,duration','-of','json',str(p)]);return json.loads(r)['streams'][0]
def reel(mode,rs,expected,name):
 clips=[];args=[];filters=[];records=[]
 for role in rs:
  o=O/role;g=read(o/'native.json')['geometrySHA']
  if mode=='hand':
   q=read(o/'hand_motion_0p22_QA.json');assert q['base_geometry_sha']==g and q['verdict']=='PASS';p=o/'hand_motion_0p22_preview.mp4'
  elif mode=='reach':
   q=read(o/'reach_diagnostic_QA.json');assert q['geometry_sha']==g and q['verdict']=='PASS';p=o/'reach_diagnostic_preview.mp4'
  else:
   q=read(o/'native_blink_motion_QA.json');assert q['geometry_sha']==g and q['max_native_target_error_m']<1e-6;p=o/'native_blink_motion_preview.mp4'
  s=fp(p);assert int(s['nb_read_frames'])==expected and s['avg_frame_rate']=='24/1';i=len(args)//2;args+=['-i',str(p)]
  # Corrected panel of actual matched before/after 48-frame reach. For native
  # blink, use actual front view panel, pad for phone without inventing pixels.
  if mode=='reach' and s['width']==720:fl='crop=360:640:360:0'
  elif mode=='blink':fl='crop=360:462:0:0,pad=360:640:0:89:color=0x19242f'
  else:fl='scale=360:640'
  filters.append(f'[{i}:v]{fl},setsar=1,setpts=PTS-STARTPTS[v{i}]');records.append({'role':role,'source_frames':expected,'source_clip_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source_geometry_sha':g})
 filters.append(''.join(f'[v{i}]'for i in range(len(rs)))+f'concat=n={len(rs)}:v=1:a=0[raw];[raw]settb=expr=1/24,setpts=N[out]')
 out=D/name;subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*args,'-filter_complex',';'.join(filters),'-map','[out]','-r','24','-fps_mode','cfr','-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-movflags','+faststart',str(out)],check=True);s=fp(out);assert int(s['nb_read_frames'])==expected*len(rs) and s['avg_frame_rate']=='24/1' and (s['width'],s['height'])==(360,640) and abs(float(s['duration'])-expected*len(rs)/24)<.00001
 return {'role_count':len(rs),'mode':mode,'actual_frames':int(s['nb_read_frames']),'fps':24,'duration_s':float(s['duration']),'output':out.name,'bytes':out.stat().st_size,'source_records':records,'no_audio':True,'scope':'Concatenated actual native evaluated source diagnostics; no interpolation and no integrated episode animation.'}
qa=[]
qa.append(reel('hand',roles,24,'ARKIES_12_Actual_Native_Hand_Movements.mp4'))
qa.append(reel('reach',roles[:-1],48,'ARKIES_11_Actual_Native_Coordinated_Reaches.mp4'))
qa.append(reel('blink',roles,12,'ARKIES_12_Actual_Native_Blinks.mp4'))
(P/'actual_motion_reels_QA.json').write_text(json.dumps(qa,indent=2));print(json.dumps([{k:v for k,v in x.items()if k!='source_records'}for x in qa],indent=2),flush=True)
# actual hand contact peak crops (frame 12 of all 24), including both views.
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18);im=Image.new('RGB',(1440,4*280),'#19242f');draw=ImageDraw.Draw(im)
for i,role in enumerate(roles):
 o=O/role;pic=Image.open(o/'hand_motion_0p22_contact.jpg').convert('RGB');p=pic.crop((720,390,1080,640));p.thumbnail((440,246));col=i%3;row=i//3;draw.text((col*480+12,row*280+6),role.upper()+' | ACTUAL PEAK HAND',font=font,fill='#ffdbad');im.paste(p,(col*480+(480-p.width)//2,row*280+28))
im.save(P/'all_12_actual_hand_detail.jpg',quality=91)
