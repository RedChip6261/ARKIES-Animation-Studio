"""Run the approved source GLSL directly in Mesa EGL, no web/API/render substitutions."""
import os,sys,math,re,pathlib,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import moderngl
D=pathlib.Path(os.environ.get('ARKIES_FORMULA_WORKDIR',str(pathlib.Path.cwd())));R=D/'results'; source=(D/'src/look.js').read_text();vs=re.search(r'export const vertexShader = `(.+?)`;',source,re.S).group(1);fs=re.search(r'export const fragmentShader = `(.+?)`;',source,re.S).group(1)
vs=vs.replace('attribute ','in ').replace('varying ','out ');fs=fs.replace('precision highp float;','').replace('varying ','in ').replace('gl_FragColor','fragColor')
vs='#version 330\nuniform mat4 modelMatrix,projectionMatrix,viewMatrix;\nin vec3 position,normal;\n'+vs
fs='#version 330\nout vec4 fragColor; uniform vec3 cameraPosition;\n'+fs
ctx=moderngl.create_standalone_context(backend='egl',require=330); print(ctx.info['GL_RENDERER'],flush=True)
programs=[ctx.program(vertex_shader=vs,fragment_shader=fs),ctx.program(vertex_shader=vs.replace('#version 330','#version 330\n#define INK 1'),fragment_shader=fs.replace('#version 330','#version 330\n#define INK 1'))]
ctx.enable(moderngl.DEPTH_TEST|moderngl.CULL_FACE);ctx.depth_func='<='

def unit(v):return np.array(v)/max(np.linalg.norm(v),1e-10)
def rotate(a,v):
 c,s=math.cos(a),math.sin(a);return [v[0]*c+v[2]*s,v[1],v[2]*c-v[0]*s]
def view(eye,target):
 f=unit(target-eye);r=unit(np.cross(f,[0,1,0]));u=np.cross(r,f);M=np.eye(4,dtype='f');M[:3,:3]=[r,u,-f];M[:3,3]=-M[:3,:3]@eye;return M
def proj(fov,aspect,n=1.,f=10000.):
 d=1/math.tan(math.radians(fov)/2);M=np.zeros((4,4),'f');M[0,0]=d/aspect;M[1,1]=d;M[2,2]=(f+n)/(n-f);M[2,3]=2*f*n/(n-f);M[3,2]=-1;return M
def load(role):
 if role=='krishna':return [(np.fromfile(R/f'krishna_v{i}.bin',dtype='f').reshape(-1,11),np.fromfile(R/f'krishna_i{i}.bin',dtype='u4')) for i in range(4)]
 a=np.load(R/f'{role}.npz');return [(a[f'v{i}'],a[f'i{i}']) for i in range(len(a.files)//2)]
def background(w,h):
 t=np.linspace(0,1,h)[:,None,None];a=np.array([241,221,184]);b=np.array([181,148,111]);im=np.repeat((a*(1-t)+b*t).astype('uint8'),w,axis=1);return Image.fromarray(im,'RGB').convert('RGBA')
def render(role,data,angle,head=False,W=480,H=700):
 allp=np.concatenate([a[:,:3] for a,b in data]);lo=allp.min(0);hi=allp.max(0);height=hi[1]-lo[1];
 if head:target=(lo+hi)/2;target[1]=hi[1]-height*(.24 if role=='chinni' else .114);frame_height=height*(.56 if role=='chinni' else .26)
 else:target=(lo+hi)/2;target[2]=target[2] if role=='chinni' else 0;frame_height=height*1.15
 if head and role=='tata':
  # Head framing uses actual source eye section centers, not global body center (important for stooped elders).
  meta0=json.load(open(R/f'{role}_meta.json'));eyepts=[v[:,:3] for (v,inds),m in zip(data,meta0) if any(x in m['name'].lower() for x in ['source fitted eye paint','eye, lids','actual convex ocular globe','gaze','huge glossy eye'])]
  if eyepts:
   eye_center=np.concatenate(eyepts).mean(0);target[0]=eye_center[0];target[2]=eye_center[2]-height*.07;target[1]=eye_center[1]-height*.012
 a=math.radians(angle);e=math.radians(3 if head else 5);distance=frame_height/2/math.tan(math.radians(33)/2);eye=target+distance*np.array([math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)]);V=view(eye,target);P=proj(33,W/H)
 if not head:
  # Full-character framing from actual evaluated geodesic bounds, including broad limbs/tails.
  vec=np.column_stack([allp,np.ones(len(allp))]);radial=(eye-target)/distance
  for _ in range(4):
   clip=vec@(P@V).T;extent=np.max(np.abs(clip[:,:2]/clip[:,3,None]));
   if extent<=.91:break
   distance*=max(1.05,extent/.86);eye=target+distance*radial;V=view(eye,target)
 color=ctx.texture((W,H),4);depth=ctx.depth_renderbuffer((W,H));fb=ctx.framebuffer([color],depth);fb.use();fb.clear(0,0,0,0,depth=1);ctx.viewport=(0,0,W,H)
 meta=json.load(open(R/f'{role}_meta.json')) if role!='krishna' else []
 # Draw the actual original back-side ink hull and front-side fill. Native role masks are explicit adapters.
 for isink,p in [(1,programs[1]),(0,programs[0])]:
  ctx.enable(moderngl.CULL_FACE) if (isink or role=='krishna') else ctx.disable(moderngl.CULL_FACE);ctx.cull_face='front' if isink else 'back'
  for key,mat in [('modelMatrix',np.eye(4,dtype='f')),('projectionMatrix',P),('viewMatrix',V)]:p[key].write(mat.T.tobytes())
  for key,val in [('cameraPosition',eye),('light',rotate(a,unit([-.54,.72,.63]))),('rim',rotate(a,unit([.87,.44,-.53]))),('torch',[0,0,0]),('strength',0)]:
   if key in p:p[key].value=tuple(val) if hasattr(val,'__len__') else val
  for idx,(verts,inds) in enumerate(data):
   if isink and role=='krishna' and idx==1:continue
   if isink and role!='krishna':
    name=meta[idx]['name'];
    # Native mesh sections are not exact original Weave style masks. Avoid inverted hull on open face/scalp/drape sheets.
    if not name.startswith('Anatomy'):continue
    verts=verts.copy();verts[:,9]=.36
   vb=ctx.buffer(verts.tobytes());ib=ctx.buffer(inds.tobytes());fmt=[];attrs=[]
   for k,n in [('position',3),('normal',3),('tint',3),('style',2)]:
    if k in p:fmt.append(str(n)+'f');attrs.append(k)
    else:fmt.append(str(n*4)+'x')
   vao=ctx.vertex_array(p,[(vb,' '.join(fmt),*attrs)],ib,index_element_size=4);vao.render();vao.release();ib.release();vb.release()
 im=Image.frombytes('RGBA',(W,H),fb.read(components=4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM);fb.release();color.release();depth.release()
 bg=background(W,H)
 if not head:
  # Reproduce the approved source's contact-shadow concept from this actual pose.
  # Ground is a neutral studio background, not the original Sunforge terrace.
  foot=allp[allp[:,1]<lo[1]+height*.025];
  if len(foot):
   sh=Image.new('RGBA',(W,H));dd=ImageDraw.Draw(sh)
   for s in (-1,1):
    x=foot[np.sign(foot[:,0])==s];pt=np.mean(x,axis=0) if len(x) else np.mean(foot,axis=0);v=P@V@np.r_[pt,1];xy=v[:2]/v[3];u=(xy[0]+1)*W/2;z=(1-xy[1])*H/2;dd.ellipse((u-W*.095,z-H*.018,u+W*.095,z+H*.025),fill=(32,16,42,125))
   bg=Image.alpha_composite(bg,sh.filter(ImageFilter.GaussianBlur(W*.015)))
 bg=Image.alpha_composite(bg,im);return bg.convert('RGB')

def main():
 roles=sys.argv[1:] or ['krishna','family_a','family_b','family_c','family_d'];
 for role in roles:
  data=load(role);imgs=[]
  for angle,head in [(0,False),(38,False),(90,False),(180,False),(0,True),(38,True)]:
   im=render(role,data,angle,head);name=f'{role}_{angle}_{"head" if head else "body"}.jpg';im.save(R/name,quality=92);imgs.append(im)
  sheet=Image.new('RGB',(480*3,700*2+90),(28,23,34));draw=ImageDraw.Draw(sheet);draw.text((22,20),f'{role.upper()} | Sunforge GLSL / exact native geometry candidate',fill=(246,229,194),font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',28));draw.text((22,56),'Source formula proof only; unapproved visual review | front / 3-quarter / profile / back / face / face 3-quarter',fill=(246,229,194),font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17));
  for i,img in enumerate(imgs):sheet.paste(img,((i%3)*480,90+(i//3)*700))
  sheet.save(R/f'{role}_formula_sheet.jpg',quality=92); print('rendered',role,flush=True)
if __name__=='__main__':main()
