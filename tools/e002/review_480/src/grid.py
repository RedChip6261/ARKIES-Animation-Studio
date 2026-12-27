from scene import *
import importlib
name=sys.argv[1];module=importlib.import_module(name)
frames=[int(f) for f in sys.argv[2:]]
for f in frames:
 s,p,c=module.make(f);start=time.monotonic();img=s.image(p,c,270,480)
 Image.fromarray(img).save(f'diagnostics/{name}_{f:04}.png',compress_level=1)
 print(name,f,round(time.monotonic()-start,3),flush=True)
