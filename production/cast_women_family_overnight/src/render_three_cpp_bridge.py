"""Verified actual GLB → Three.js Scene transforms and Camera projection →
deterministic C++ z-buffer and cel lighting. No WebGL screenshot claim."""
from organic_cast import *
import subprocess,ctypes,hashlib,pathlib
from PIL import ImageDraw,ImageFont
for role in sys.argv[1:]:
 o=OUT/role;rec=json.load(open(o/'native.json'));g=np.load(o/'geometry.npz');m=NativeMesh();m.p=g['p'];m.c=g['c'];m.t=g['tri'];m.obj=rec['sections'];m.poly=rec['polygons']
 lo,hi=m.p.min(0),m.p.max(0);cen=(lo+hi)/2;h=float(max(hi-lo))*1.22;dist=h*3.0;W,H=480,690;cfg={'w':W,'height':H,'cameras':[]}
 for angle in [0,42,90,180]:
  a=np.deg2rad(angle);eye=cen+dist*np.array([np.sin(a),-np.cos(a),.035]);cfg['cameras'].append({'angle':angle,'eye':eye.tolist(),'target':cen.tolist(),'h':h})
 w=o/'three_cpu_bridge';w.mkdir(exist_ok=True);(w/'camera_packet.json').write_text(json.dumps(cfg,indent=2));subprocess.run(['node','src/three_cpu_scene.mjs',role,str(w/'camera_packet.json'),str(w)],check=True)
 wp=np.fromfile(w/'world.bin',dtype='f').reshape(-1,3);c=np.fromfile(w/'color.bin',dtype='f').reshape(-1,3);ix=np.fromfile(w/'indices.bin',dtype='u4').reshape(-1,3)
 geometry_error=float(np.max(np.linalg.norm(wp-m.p,axis=1)));color_error=float(np.max(abs(c-m.c)));assert geometry_error<1e-6 and color_error<2e-6 and np.array_equal(ix,m.t[:,:3])
 lib=ctypes.CDLL(str(Path('work/raster_three_bridge.so').resolve())).draw_frame_three;lib.restype=None;lib.argtypes=[ctypes.c_int]*4+[ctypes.c_void_p]*6
 base=__import__('form').lib();font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22);sheet=Image.new('RGB',(W*4,H+76),'#18232a');d=ImageDraw.Draw(sheet);d.text((12,12),role.upper()+' | ACTUAL GLB → THREE.JS SCENE/CAMERA → C++ CEL RASTER',font=font,fill='#ffdbb1');diff=[]
 for i,k in enumerate(cfg['cameras']):
  a=np.deg2rad(k['angle']);cam=np.array([*k['eye'],*k['target'],h,a,0,0],'f');Q=np.fromfile(w/f'projected_{i}.bin',dtype='f').reshape(-1,3);out=np.empty((H,W,3),'u1');ref=np.empty_like(out)
  inp=[wp,c,m.t,cam,Q,out];lib(W,H,len(wp),len(m.t),*[z.ctypes.data for z in inp]);base(W,H,len(m.p),len(m.t),*[z.ctypes.data for z in [m.p,m.c,m.t,cam,ref]])
  delta=np.abs(out.astype('i')-ref.astype('i'));diff.append({'angle':k['angle'],'mean_absolute_rgb8_error_vs_native_camera':float(np.mean(delta)),'pixels_diff_gt_8':int(np.count_nonzero(np.max(delta,axis=2)>8))});sheet.paste(Image.fromarray(out),(i*W,76))
 sheet.save(o/'three_cpp_bridge_four_view.jpg',quality=92,subsampling=0);qa=json.load(open(w/'three_scene_QA.json'));qa.update({'source_geometry_sha':rec['geometrySHA'],'actual_glb_world_error_m':geometry_error,'actual_color_roundtrip_error':color_error,'exact_indices':True,'rendered_actual_Cpp':True,'camera_cross_check':diff,'scope':'Actual Three.js WebGL-independent CPU scene and camera projection bridge to native C++ raster, not WebGL.'});json.dump(qa,open(o/'three_cpp_bridge_QA.json','w'),indent=2);print(role,geometry_error,color_error,diff,flush=True)
