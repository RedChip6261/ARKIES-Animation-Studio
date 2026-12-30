import bpy,sys,pathlib,subprocess,hashlib,os
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);out.mkdir(exist_ok=True,parents=True);renderer=a[1];source=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(source.read_bytes()).hexdigest()
p=pathlib.Path(__file__).with_name('fast_export.py');code=compile(p.read_text(),str(p),'exec')
for f in map(int,a[2:]):
 bpy.context.scene.frame_set(f);bpy.context.view_layer.update()
 buf=out/f'fast_{f:03}.bin';sys.argv=['fast_export.py','--',str(buf)]
 exec(code,{'__name__':'__main__','__file__':str(p)})
 for angle,tag in [(0,'front'),(30,'three_quarter'),(90,'side'),(180,'back')]:
  subprocess.run([renderer,str(buf),str(angle),str(out/f'{tag}_{f:03}.ppm'),'full'],check=True)
 buf.unlink()
 print('FAST COMPLETE',f,flush=True)
assert hashlib.sha256(source.read_bytes()).hexdigest()==sha
