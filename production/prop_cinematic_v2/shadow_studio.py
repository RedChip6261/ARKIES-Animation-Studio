
from pathlib import Path
import bpy,sys,struct,subprocess,hashlib
import numpy as np
from mathutils import Vector
P=Path('/workspace/scratch/06e52428a14f/prop_review/cinematic_v2')
def attach_shadow(sc,co,id,out,center,extent,lo):
    out=Path(out);(out/'shadow_maps').mkdir(exist_ok=True)
    bpy.context.window.scene=sc;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();v=[];t=[]
    for o in co.objects:
        if o.type not in ('MESH','CURVE'):continue
        ev=o.evaluated_get(dg);m=ev.to_mesh()
        if not m:continue
        m.calc_loop_triangles();off=len(v)
        v.extend(list((ev.matrix_world@p.co-center)/extent) for p in m.vertices)
        t.extend([off+i for i in tri.vertices] for tri in m.loop_triangles);ev.to_mesh_clear()
    binary=out/'shadow_maps'/(id+'_source.bin');mask=out/'shadow_maps'/(id+'_cast_shadow.pgm')
    with binary.open('wb') as f:
        f.write(struct.pack('<IIf',len(v),len(t),(lo.z-center.z)/extent-.004))
        f.write(np.array(v,dtype='<f4').tobytes());f.write(np.array(t,dtype='<u4').tobytes())
    subprocess.run([str(P/'shadow_project'),str(binary),str(mask)],check=True)
    magic,size,maxv,data=mask.read_bytes().split(b'\n',3)
    assert magic==b'P5' and maxv==b'255';x,y=map(int,size.split());a=np.frombuffer(data,dtype=np.uint8).reshape((y,x))[::-1].astype(np.float32)/255
    rgba=np.ones((y,x,4),dtype=np.float32);rgba[:,:,:3]=a[:,:,None]
    im=bpy.data.images.new(id+' actual mesh-projected cast shadow',width=x,height=y,alpha=True,float_buffer=False);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(rgba.ravel())
    dest=out/'shadow_maps'/(id+'_cast_shadow.png');im.filepath_raw=str(dest);im.file_format='PNG';im.save();im.pack()
    floor=next(o for o in sc.objects if o.name.startswith('LOOKDEV ground'))
    uv=floor.data.uv_layers.get('World shadow projection') or floor.data.uv_layers.new(name='World shadow projection')
    floor.data.uv_layers.active=uv
    for loop in floor.data.loops:
        coor=floor.matrix_world@floor.data.vertices[loop.vertex_index].co
        uv.data[loop.index].uv=((coor.x-center.x)/(3.3*extent)+.5,(coor.y-center.y)/(3.3*extent)+.5)
    ma=floor.data.materials[0];nt=ma.node_tree;ns=nt.nodes;links=nt.links
    existing=next((n for n in ns if n.type=='TEX_IMAGE' and n.image and 'actual mesh-projected cast shadow' in n.image.name),None)
    if existing:
        existing.image=im
        binary.unlink()
        print('CPP SHADOW REBAKE',id,len(v),len(t),float(a.mean()),hashlib.sha256(mask.read_bytes()).hexdigest(),flush=True)
        return
    em=next(n for n in ns if n.type=='EMISSION')
    original=em.inputs['Color'].links[0].from_socket
    tc=ns.new('ShaderNodeTexCoord');tc.location=(-680,-200)
    tex=ns.new('ShaderNodeTexImage');tex.image=im;tex.extension='CLIP';tex.interpolation='Linear';tex.location=(-450,-200);links.new(tc.outputs['UV'],tex.inputs['Vector'])
    ramp=ns.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=0;ramp.color_ramp.elements[0].color=(1,1,1,1);ramp.color_ramp.elements[1].position=1;ramp.color_ramp.elements[1].color=(.57,.48,.52,1)
    links.new(tex.outputs['Color'],ramp.inputs['Fac']);mix=ns.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;links.new(original,mix.inputs[1]);links.new(ramp.outputs['Color'],mix.inputs[2]);links.new(mix.outputs[0],em.inputs['Color'])
    binary.unlink()
    print('CPP SHADOW',id,len(v),len(t),float(a.mean()),hashlib.sha256(mask.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':
    sys.path.insert(0,str(P));import prop_lookdev as L
    L.OUT=P/'shadow_probe';L.OUT.mkdir(exist_ok=True);(L.OUT/'renders').mkdir(exist_ok=True)
    for id in ['P001','P002','P013']:
        sc,co,c,d,e,row=L.setup_prop(id);lo=Vector(row['after_bounds_m'][0]);attach_shadow(sc,co,id,L.OUT,c,e,lo)
        L.cam_view(sc,co,id,c,d,e,False)
        sc.render.filepath=str(L.OUT/'renders'/(id+'_shadow_front.png'));bpy.ops.render.render(write_still=True)
    bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('P001 ·'));bpy.ops.wm.save_as_mainfile(filepath=str(L.OUT/'ARKIES_Cpp_Shadow_Test.blend'),compress=True)

