"""Read actual evaluated native Blender geometry, render each independent draft.
Uses supplied C++ raster runtime; no 2D panels substitute for 3-D image.
"""
import sys,os,json,hashlib,time
from pathlib import Path
sys.path.insert(0,'src')
from form import *
from PIL import ImageDraw,ImageFont
root=Path('../native_drafts');dest=Path('../delivery/drafts');dest.mkdir(parents=True,exist_ok=True)
rows=json.load(open(root/'manifest.json'));rows.append({'id':'chinni','design':{'cue':'Independent nonhumanoid orange spirit cub and curved tail'}})
def fittext(d,txt,pos,font,fill,width):
 words=txt.split();line='';y=pos[1]
 for word in words:
  n=line+' '+word if line else word
  if d.textlength(n,font=font)>width:
   d.text((pos[0],y),line,font=font,fill=fill);y+=23;line=word
  else:line=n
 if line:d.text((pos[0],y),line,font=font,fill=fill)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',28);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
for r in rows:
 id=r['id'];data=root/(id+'.npz');z=np.load(data);M=Mesh()
 M.section(id+' draft',None);M.add(z['p'],z['tri'],z['c'],1);M.join()
 maxs,mins=M.p.max(0),M.p.min(0);s=maxs[2]-mins[2];ctr=(maxs+mins)/2
 # exact independent geometry and three actual camera views, identical lighting method
 sheet=Image.new('RGB',(1200,685),'#202A31');d=ImageDraw.Draw(sheet)
 d.text((18,15),id.replace('_',' ').title()+' | RED / CONSTRUCTION ONLY',font=font,fill='#F9D1B4')
 d.text((18,50),'Three.js source / native Blender evaluation / C++ camera raster • NOT animation-ready',font=small,fill='#C7D0D2')
 for k,(a,label) in enumerate(zip([0,45,90],['FRONT','THREE-QUARTER','PROFILE'])):
  im=view(M,a,target=ctr,h=s*1.14,w=400,H=530,dist=s*2.45,p=M.p);sheet.paste(im,(k*400,85));d.text((k*400+15,618),label,font=small,fill='white')
 fittext(d,r.get('design',{}).get('cue','')[:200],(18,646),small,'#C7D0D2',1164)
 sheet.save(dest/(id+'.jpg'),quality=92)
 print(id,s,len(M.p),len(M.t),flush=True)
