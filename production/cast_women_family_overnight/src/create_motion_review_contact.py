"""Actual rendered contact sheets from stored native evaluation clips; no
invented visuals, retain source pose panels and role labels."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'output';P=R/'proof_final';roles=['ila','tata','elder','mother','sister','vishakha','healer','family_a','family_b','family_c','family_d','chinni'];font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
# Actual frame 3 and frame 5 front-view pairs from six-panel native blink sheet.
canvas=Image.new('RGB',(1200,4*310),'#19242f');d=ImageDraw.Draw(canvas)
for i,r in enumerate(roles):
 im=Image.open(O/r/'native_blink_motion_contact.jpg').convert('RGB');half=im.crop((720,40,1080,462));closed=im.crop((0,462+40,360,924));col=i%3;row=i//3;d.text((col*400+8,row*310+4),r.upper()+' • actual blink',font=font,fill='#ffdbb1')
 for j,p in enumerate([half,closed]):
  p.thumbnail((190,266));canvas.paste(p,(col*400+j*200+(200-p.width)//2,row*310+28))
canvas.save(P/'all_12_actual_blink_detail.jpg',quality=89)
# Actual peak 24 / 48 from selected reach sheet. Paired diagnostic has old
# source at left and corrected native scope at right; select corrected panel.
canvas=Image.new('RGB',(1440,4*350),'#19242f');d=ImageDraw.Draw(canvas)
for i,r in enumerate(roles[:-1]):
 im=Image.open(O/r/'reach_diagnostic_contact.jpg').convert('RGB');pw=im.width//5;x=2*pw+(360 if pw==720 else 0);p=im.crop((x,0,x+360,640));p.thumbnail((460,320));col=i%3;row=i//3;d.text((col*480+10,row*350+5),r.upper()+' • actual frame 24/48',font=font,fill='#ffdbb1');canvas.paste(p,(col*480+(480-p.width)//2,row*350+25))
canvas.save(P/'all_11_actual_reach_detail.jpg',quality=89)
