"""Render actual 49 cached native poses with the audited cel CPU worker.
Output two angle sequences, not a simulated animation or copied frame."""
import bpy,sys,pathlib,subprocess
args=sys.argv[sys.argv.index('--')+1:]
renderer=pathlib.Path(args[0]).resolve();out=pathlib.Path(args[1]);out.mkdir(parents=True,exist_ok=True)
exporter=pathlib.Path(__file__).with_name('export_mesh.py');code=compile(exporter.read_text(),str(exporter),'exec')
s=bpy.context.scene
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update()
 p=out/f'tmp_{f:03}.bin';sys.argv=['export_mesh.py','--',str(p)]
 exec(code,{'__name__':'__main__','__file__':str(exporter)})
 for angle,tag in [(0,'front'),(90,'side')]:
  subprocess.run([str(renderer),str(p),str(angle),str(out/f'{tag}_{f:03}.ppm'),'full'],check=True)
 p.unlink();p.with_suffix('.json').unlink()
 print('RENDERED NATIVE',f,flush=True)
