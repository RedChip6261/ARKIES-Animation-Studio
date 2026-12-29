"""CPU-only native frame renderer with explicit quality settings."""
import bpy,sys,pathlib,time,json
args=sys.argv[sys.argv.index('--')+1:]
folder=pathlib.Path(args[0]);folder.mkdir(parents=True,exist_ok=True)
frames=sorted(set(int(v) for v in args[1].split(',')))
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.render.resolution_percentage=int(args[2]);s.cycles.samples=int(args[3]);s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.04
s.cycles.use_denoising=(args[4]=='oidn')
s.render.image_settings.file_format='PNG';s.render.use_file_extension=True
s.render.use_persistent_data=True
for f in frames:
 s.frame_set(f);s.render.filepath=str(folder / f'f{f:04d}.png');t=time.monotonic();bpy.ops.render.render(write_still=True);print('Rendered',f,'seconds',round(time.monotonic()-t,3),flush=True)
