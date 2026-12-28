import bpy as b,ctypes as c, numpy as np,os,sys,math,subprocess
k=sys.argv[-1];s=b.context.scene
r=c.CDLL(os.path.abspath('raster.so'));ptr=c.c_void_p
r.draw.argtypes=[c.c_int,c.c_int,ptr,ptr,ptr,ptr,c.c_float,c.c_float]
r.finish.argtypes=[ptr];out=np.empty((768,432,3),np.uint8)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','432x768','-r','24','-i','-','-vf','scale=216:384:flags=lanczos','-c:v','libx264','-threads','2','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart','final/r3/'+k+'.mp4'],stdin=subprocess.PIPE)
def read(x,n,w,t=np.float32):
 a=np.empty(len(x)*w,t);x.foreach_get(n,a);return a
cache={}
for f in range(1,121):
 s.frame_set(f);dg=b.context.evaluated_depsgraph_get();r.clearbuf()
 for src in s.objects:
  if src.type!='MESH' or src.hide_render:continue
  o=src.evaluated_get(dg);me=o.data
  if src.name not in cache:
   col=me.color_attributes[0];assert col.domain=='POINT'
   cache[src.name]=read(me.loop_triangles,'vertices',3,np.int32),read(col.data,'color',4)
  tr,cl=cache[src.name];v=read(me.vertices,'co',3);n=read(me.vertices,'normal',3)
  mat=np.array(o.matrix_world,np.float32)
  if not np.allclose(mat,np.eye(4)):
   v=(v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]).copy();n=(n.reshape(-1,3)@mat[:3,:3].T).copy()
  r.draw(len(me.vertices),tr.size//3,v.ctypes.data,n.ctypes.data,cl.ctypes.data,tr.ctypes.data,s.camera.data.ortho_scale,.31+.15*math.sin(math.pi*(f-1)/119))
 r.finish(out.ctypes.data);p.stdin.write(out.tobytes())
 if f%24==0:print(k,f,flush=True)
p.stdin.close();assert p.wait()==0
