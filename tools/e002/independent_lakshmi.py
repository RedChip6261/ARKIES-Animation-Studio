"""Retarget the existing independent elderly-female mesh to E002 joints.
This is an experimental replacement, not an approved production character."""
import bpy,math,numpy as np, pathlib, os,json,subprocess
from mathutils import Vector,Matrix
def replace_lakshmi(hero,meta,props,P,asset):
    asset=pathlib.Path(asset)
    if not asset.is_file():raise FileNotFoundError(asset)
    with bpy.data.libraries.load(str(asset),link=False) as (source,dest):
        dest.objects=[n for n in source.objects if n not in ['key','fill','rim','review']]
    objects=[o for o in dest.objects if o and o.type not in ('LIGHT','CAMERA')]
    col=bpy.data.collections.new('Independent Lakshmi • elderly female');bpy.context.scene.collection.children.link(col)
    for o in objects:col.objects.link(o)
    rig=next(o for o in objects if o.type=='ARMATURE')
    body=next(o for o in objects if o.name.startswith('Lakshmi unique'))
    # Refine the existing draft palette and post-skinning garment clearance.
    skin=body.data.materials[0];skin.diffuse_color=(.47,.235,.112,1)
    skin.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=skin.diffuse_color
    blouse=next(o for o in objects if o.name=='blouse')
    for o in objects:
        if o.type!='MESH' or not any(m.type=='ARMATURE' for m in o.modifiers):continue
        if o==body:
            head=o.vertex_groups.get('head')
            for v in o.data.vertices:
                if v.co.z>1.335:
                    for g in list(v.groups):
                        o.vertex_groups[g.group].remove([v.index])
                    head.add([v.index],1,'REPLACE')
        elif 'scalp' in o.name or 'bun' in o.name:
            head=o.vertex_groups.get('head')
            for v in o.data.vertices:
                for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
                head.add([v.index],1,'REPLACE')

    for o in objects:
        if o.name in ('blouse','sari pleated diagonal pallu'):
            s=o.modifiers.new('Cloth rests outside deformed body','SHRINKWRAP');s.target=body;s.wrap_method='NEAREST_SURFACEPOINT';s.wrap_mode='OUTSIDE_SURFACE';s.offset=.008 if o==blouse else .015
        if 'original eyeball' in o.name:
            ma=o.data.materials[0];ma.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.40,.36,.30,1)
            # Recess the actual eyeball and keep matching iris/pupil on its front.
            for v in o.data.vertices:v.co.y+=.0045
        if 'warm iris' in o.name:
            o.location.y+=.0043;o.scale.x*=1.12;o.scale.z*=1.12
        if ' pupil' in o.name:o.location.y+=.0043

    # Hide only the old Lakshmi slice after the existing cache modifier;
    # never alter Krishna's approved geometry, ordering or cache.
    g=hero.vertex_groups.new(name='Krishna only')
    for part in meta['slices']:
        if part['slot']==0:g.add(list(range(part['start'],part['start']+part['count'])),1,'REPLACE')
    mask=hero.modifiers.new('Keep unchanged Krishna cache only','MASK');mask.vertex_group=g.name;mask.threshold=.5
    for o in objects:
        if o==rig or any(m.type=='ARMATURE' for m in o.modifiers):continue
        matrix=o.matrix_world.copy()
        o.parent=rig;o.parent_type='BONE';o.parent_bone=('l-hand' if o.name.startswith('l aged brass') else 'r-hand' if o.name.startswith('r aged brass') else 'head')
        bpy.context.view_layer.update();o.matrix_world=matrix
    # Finger and limb retarget from actual world paths. Rest head offsets
    # are maintained for torso; arms and legs follow contact markers.
    joints=np.fromfile(P/'joints.f32',dtype='<f4').reshape(meta['count'],len(meta['bones']),3)
    ids={n.split(' / ')[1]:i for i,n in enumerate(meta['bones']) if n.startswith('02 lakshmi')}
    B=rig.data.bones
    def aim(b,start,end,R):
        rest=R@b.matrix_local.to_3x3()
        direction=(end-start);length=direction.length
        if length<1e-5:return Matrix.Translation(start)@rest.to_4x4()
        q=(rest@Vector((0,1,0))).normalized().rotation_difference(direction.normalized())
        M=(q.to_matrix()@rest).to_4x4();M.translation=start
        # Keep width/depth unchanged, scale only the bone's longitudinal axis.
        for i in range(3):M[i][1]*=min(1.25,max(.76,length/max(b.length,.001)))
        return M
    def target_pose(frame):
        p=lambda n:Vector(joints[frame,ids[n]])
        x=(p('NearUpperArm')-p('FarUpperArm')).normalized();x.z=0;x.normalize();up=Vector((0,0,1));y=up.cross(x).normalized()
        R=Matrix((x,y,up)).transposed();base=Matrix.Translation(p('Pelvis')-R@B['pelvis'].head_local)@R.to_4x4()
        matrices={b.name:base@b.matrix_local for b in B}
        for side,prefix in [('l','Near'),('r','Far')]:
            mp=[('upper_arm','UpperArm','Forearm'),('forearm','Forearm','Hand'),('hand','Hand','Digit1_0'),('thigh','Thigh','Shin'),('shin','Shin','Foot')]
            for n,a,b in mp:
                name=side+'-'+n;matrices[name]=aim(B[name],p(prefix+a),p(prefix+b),R)
            n=side+'-foot';M=base@B[n].matrix_local;M.translation=p(prefix+'Foot');matrices[n]=M
            hand=side+'-hand'
            def basis(w,mid,index,pinky):
                Y=(mid-w).normalized();X=(index-pinky);X=(X-Y*X.dot(Y)).normalized();Z=X.cross(Y).normalized()
                return Matrix((X,Y,Z)).transposed()
            W=B[hand].head_local;mid=B[side+'-finger-3-1'].head_local
            # MakeHuman digit 1 = thumb, 2 = index, 3 = middle, 5 = little.
            restBasis=basis(W,mid,B[side+'-finger-2-1'].head_local,B[side+'-finger-5-1'].head_local)
            sourceBasis=basis(p(prefix+'Hand'),p(prefix+'Digit1_0'),p(prefix+'Digit0_0'),p(prefix+'Digit3_0'))
            handR=sourceBasis@restBasis.inverted()
            HM=(handR@B[hand].matrix_local.to_3x3()).to_4x4();HM.translation=p(prefix+'Hand');matrices[hand]=HM
            for finger,native in [(1,4),(2,0),(3,1),(4,2),(5,3)]:
                for seg in range(1,4):
                    key=f'{side}-finger-{finger}-{seg}'
                    if key not in B:continue
                    bone=B[key];parent=bone.parent
                    # Use the child's real rest attachment transformed by its
                    # parent, never overwrite the finger root with another model's marker.
                    A=matrices[parent.name]@parent.matrix_local.inverted()@bone.head_local
                    fromSrc=p(prefix+f'Digit{native}_{max(0,seg-1)}')
                    toSrc=p(prefix+f'Digit{native}_{min(2,seg)}')
                    direction=toSrc-fromSrc
                    if direction.length<.0001:direction=handR@(bone.tail_local-bone.head_local)
                    E=A+direction.normalized()*bone.length
                    matrices[key]=aim(bone,A,E,handR)
        # Match head position and chin direction, maintaining facial geometry.
        M=base@B['head'].matrix_local
        M.translation=p('Head')+R@Vector((0,0,.064));matrices['head']=M
        for bone in rig.pose.bones:
            b=bone.bone;M=matrices[b.name];parent=b.parent
            kwargs={} if parent is None else {'parent_matrix':matrices[parent.name],'parent_matrix_local':parent.matrix_local}
            bone.rotation_mode='QUATERNION'
            bone.matrix_basis=b.convert_local_to_pose(M,b.matrix_local,invert=True,**kwargs)
            bone.keyframe_insert('location',frame=frame+1);bone.keyframe_insert('rotation_quaternion',frame=frame+1);bone.keyframe_insert('scale',frame=frame+1)
    for f in range(meta['count']):target_pose(f)
    # Measured envelope for grandmother's mouth only; no generated audio.
    source=pathlib.Path(__file__).resolve().parents[2]/'audio/voices/E002'
    timing=json.loads((source/'verified_timing.json').read_text())
    PCM=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(source/timing['master_flac']),'-f','s16le','-']),'<i2')
    body.shape_key_add(name='Basis');talk=body.shape_key_add(name='Measured jaw opening')
    for v in body.data.vertices:
        x,y,z=v.co
        influence=math.exp(-((z-1.349)/.021)**2-(x/.028)**2)*max(0,min(1,(-y-.038)/.065))
        talk.data[v.index].co.z-=.008*influence
        talk.data[v.index].co.y-=.0015*influence
    for f in range(meta['count']):
        start=(meta['frame48'][0]+round(f*48/meta['fps']))*1000;end=min(len(PCM),start+1000)
        active=any(c['speaker_te']=='అమ్మమ్మ' and c['start_sample']<=start<c['end_sample'] for c in timing['cues'])
        rms=np.sqrt(np.mean(PCM[start:end].astype(float)**2)) if active and end>start else 0
        talk.value=min(1,rms/4200);talk.keyframe_insert('value',frame=f+1)
    bpy.context.scene.frame_set(1)
    return rig
