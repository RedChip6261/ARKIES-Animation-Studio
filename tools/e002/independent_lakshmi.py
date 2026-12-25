"""Retarget the existing independent elderly-female mesh to E002 joints.
This is an experimental replacement, not an approved production character."""
import bpy,math,numpy as np, pathlib, os,json,subprocess
from mathutils import Vector,Matrix
def _smoothstep(a,b,x):
    t=max(0.,min(1.,(x-a)/(b-a)))
    return t*t*(3.-2.*t)

def _blend(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))

def refine_lakshmi_rest(body,objects):
    """Refine this same CC0 body in rest coordinates, without remeshing or
    changing joints. All paint is baked onto the actual animated surface."""
    skin=body.data.materials[0]
    skin.diffuse_color=(.39,.18,.079,1)
    nt=skin.node_tree;bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.73
    # Preserve the original orbital topology. Slightly enlarge the opening
    # and soften the jaw/cheek transition, not a replacement face.
    for v in body.data.vertices:
        x,y,z=v.co; ax=abs(x)
        front=_smoothstep(.046,.107,-y)
        if z>1.335:
            jaw=math.exp(-((z-1.362)/.039)**2)*front
            v.co.x *= 1.-.095*jaw
            v.co.y+=.0025*math.exp(-((x/.015)**2+((z-1.391)/.019)**2))*front
            side=1 if x>=0 else -1
            dx=ax-.02747; dz=z-1.42179
            orb=math.exp(-((dx/.023)**2+(dz/.020)**2))*front
            v.co.x+=side*dx*.095*orb
            v.co.z+=dz*.145*orb
    body.data.update()
    # The sari blouse conforms directly to the deforming body underneath the
    # actual draped outer fabric. This eliminates the previous intersecting,
    # jagged helper-shell edges around shoulder and neckline.
    body.data.color_attributes.new(name='Lakshmi painted skin and blouse',type='FLOAT_COLOR',domain='POINT')
    body.data.attributes.new(name='Lakshmi cloth coverage',type='FLOAT',domain='POINT')
    # RNA storage may move on new attribute creation; reacquire both handles.
    color=body.data.color_attributes['Lakshmi painted skin and blouse']
    clothMask=body.data.attributes['Lakshmi cloth coverage']
    for v in body.data.vertices:
        x,y,z=v.co;ax=abs(x)
        base=(.39,.18,.079,1)
        # Weathered cheeks, lip pigmentation, soft eyelid and nasal contour.
        front=_smoothstep(.055,.112,-y)
        cheek=math.exp(-(((ax-.043)/.025)**2+((z-1.388)/.025)**2))*front
        base=_blend(base,(.48,.207,.102,1),.30*cheek)
        lip=math.exp(-((x/.021)**4+((z-1.360)/.0060)**4))*front
        base=_blend(base,(.205,.055,.038,1),.73*lip)
        lower=math.exp(-(((ax-.027)/.016)**2+((z-1.411)/.0045)**2))*front
        base=_blend(base,(.22,.087,.045,1),.36*lower)
        upper=math.exp(-(((ax-.027)/.019)**2+((z-1.429)/.0045)**2))*front
        base=_blend(base,(.18,.071,.038,1),.36*upper)
        shade=math.exp(-((ax/.0085)**2+((z-1.377)/.0043)**2))*front
        base=_blend(base,(.156,.057,.030,1),.42*shade)
        # Low curved front neckline, higher back, sleeves end above elbow.
        neckline=1.265+.048*_smoothstep(.03,.12,ax)
        if y>-.055: neckline+=.040*_smoothstep(-.055,.025,y)
        sleevecut=1.275-.29*max(0,ax-.18)
        if ax>.175: neckline=sleevecut+.11
        torso=_smoothstep(.786,.816,z)*(1-_smoothstep(neckline-.004,neckline+.006,z))
        if ax>.175:
            # Sleeve coverage is limited by distance down the arm, avoiding
            # skin-colored triangles or accidental painted fingers.
            torso*=1-_smoothstep(.205,.249,ax)
        fabric=(.040,.132,.067,1)
        # Small seam at the neckline and sleeves with a restrained weave tone.
        hem=math.exp(-((z-neckline+.006)/.0047)**2)*torso
        fabric=_blend(fabric,(.084,.194,.092,1),.45*hem)
        color.data[v.index].color=_blend(base,fabric,torso)
        clothMask.data[v.index].value=torso
    vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='Lakshmi painted skin and blouse'
    nt.links.new(vc.outputs['Color'],bs.inputs['Base Color'])
    attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name='Lakshmi cloth coverage'
    rough=nt.nodes.new('ShaderNodeMapRange');rough.inputs['To Min'].default_value=.69;rough.inputs['To Max'].default_value=.92
    nt.links.new(attr.outputs['Fac'],rough.inputs[0]);nt.links.new(rough.outputs[0],bs.inputs['Roughness'])
    skinNoise=nt.nodes.new('ShaderNodeTexNoise');skinNoise.inputs['Scale'].default_value=285;skinNoise.inputs['Detail'].default_value=2.0
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.09;bump.inputs['Distance'].default_value=.001
    nt.links.new(skinNoise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    # Fine grey fibres, variable silver tones and a broken swept hairline
    # on the existing scalp mesh. Remove the old disconnected ribbon strands.
    scalp=next(o for o in objects if 'scalp' in o.name)
    hm=scalp.data.materials[0];hm.diffuse_color=(.36,.34,.30,1)
    hnt=hm.node_tree;hbs=hnt.nodes.get('Principled BSDF')
    uv=scalp.data.uv_layers.new(name='Swept strand coordinates')
    for poly in scalp.data.polygons:
        inds=[scalp.data.loops[j].vertex_index for j in poly.loop_indices]
        seam=max(k%64 for k in inds)-min(k%64 for k in inds)>48
        for j,k in zip(poly.loop_indices,inds):
            u=(k%64)/64
            if seam and u<.25:u+=1
            uv.data[j].uv=(u,(k//64)/17)
    for v in scalp.data.vertices:
        t=(v.index//64)/17; ang=math.tau*(v.index%64)/64
        frontal=max(0.,-math.sin(ang))
        hairline=max(0.,1-t*4)
        v.co.z+=(.019*frontal**5+.0017*math.cos(5*ang)+.0008*math.sin(17*ang))*hairline
        # Re-conform the raised central hairline to the actual sculpted skull;
        # temples remain low, with a soft swept outline rather than a blunt cap.
        if hairline>0:
            center=Vector((0,-.021,v.co.z));ray=Vector((math.cos(ang),math.sin(ang),0))
            hit,pt,_,_=body.ray_cast(center+ray*.24,-ray)
            if hit:
                pos=pt+ray*(.0038+.0015*math.sin(math.pi*t))
                v.co.x=pos.x;v.co.y=pos.y
        # fine raised locks follow the scalp, never float as separate ribbons.
        swell=.0011*math.sin(11*ang+.8*t)*math.sin(math.pi*t)
        v.co.x+=math.cos(ang)*swell;v.co.y+=math.sin(ang)*swell
    scalp.data.update()
    tc=hnt.nodes.new('ShaderNodeTexCoord');mapping=hnt.nodes.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(190,1.8,1)
    hnt.links.new(tc.outputs['UV'],mapping.inputs[0])
    tex=hnt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=1.6;tex.inputs['Detail'].default_value=2.5;hnt.links.new(mapping.outputs[0],tex.inputs['Vector'])
    ramp=hnt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.12;ramp.color_ramp.elements[0].color=(.13,.117,.101,1)
    ramp.color_ramp.elements[1].position=.87;ramp.color_ramp.elements[1].color=(.69,.67,.63,1)
    mid=ramp.color_ramp.elements.new(.49);mid.color=(.36,.34,.30,1)
    hnt.links.new(tex.outputs['Fac'],ramp.inputs['Fac']);hnt.links.new(ramp.outputs['Color'],hbs.inputs['Base Color'])
    hb=hnt.nodes.new('ShaderNodeBump');hb.inputs['Strength'].default_value=.22;hb.inputs['Distance'].default_value=.0017
    hnt.links.new(tex.outputs['Fac'],hb.inputs['Height']);hnt.links.new(hb.outputs[0],hbs.inputs['Normal'])
    for o in objects:
        if o.name.startswith('swept silver strand'):
            o.hide_render=True;o.hide_viewport=True
        if o.name.startswith('soft grey eyebrow'):
            o.data.bevel_depth=.00060
            ma=o.data.materials[0];ma.diffuse_color=(.20,.17,.14,1);ma.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=ma.diffuse_color
        if 'age crease' in o.name or 'age fold' in o.name:
            o.data.bevel_depth*=.65
            ma=o.data.materials[0];ma.diffuse_color=(.27,.112,.048,1);ma.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=ma.diffuse_color
        if 'original eyeball' in o.name:
            ma=o.data.materials[0];ma.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.64,.55,.43,1)
            pts=o.data.vertices;cx=sum(v.co.x for v in pts)/len(pts);cz=sum(v.co.z for v in pts)/len(pts)
            for v in pts:
                v.co.x=cx+(v.co.x-cx)*1.10;v.co.z=cz+(v.co.z-cz)*1.07
                v.co.y-=.00015
        if 'warm iris' in o.name:
            o.location.y-=.00015;o.scale.x*=1.08;o.scale.z*=1.08
        if ' pupil' in o.name:
            o.location.y-=.00020;o.scale.x*=1.04;o.scale.z*=1.04
        if o.name=='blouse':
            # Actual body paint represents the close-fitting blouse; retain
            # the original helper in the editable scene, not in the render.
            o.hide_render=True
        if o.name in ('sari pleated diagonal pallu','pallu trailing behind left shoulder','sari lower wrap - conformed cloth'):
            # True body-surface drape: raycast the actual torso mesh, then
            # transfer the nearest original body polygon's skin weights.
            # This retains cloth attachment through animation, without
            # unphysical nearest-point jumps after the armature deforms.
            if 'pallu' in o.name:
                rear='trailing' in o.name
                sign=1 if rear else -1
                cols=9 if rear else 11
                for v in o.data.vertices:
                    x,y,z=v.co
                    if rear:z-=.018*_smoothstep(1.23,1.29,z)
                    for trial in range(16):
                        hit,pt,n,idx=body.ray_cast(Vector((x,sign*1.,z)),Vector((0,-sign,0)))
                        if hit:break
                        x*=.965
                    if not hit:continue
                    # A thin conforming fabric shell with restrained pleats.
                    u=(v.index%cols)/(cols-1)
                    wave=.0013*(.5+.5*math.cos(5*math.pi*u))
                    v.co=pt+n.normalized()*(.0075+wave)
                    poly=body.data.polygons[idx]
                    weighted={}
                    total=0.
                    for k in poly.vertices:
                        bv=body.data.vertices[k]
                        w=1/max(.002,(pt-bv.co).length)**2
                        total+=w
                        for g in bv.groups:
                            name=body.vertex_groups[g.group].name
                            if o.vertex_groups.get(name):weighted[name]=weighted.get(name,0.)+w*g.weight
                    for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
                    mass=sum(weighted.values())
                    if mass:
                        for name,weight in weighted.items():
                            o.vertex_groups[name].add([v.index],weight/mass,'REPLACE')
            else:
                upper=max(v.co.z for v in o.data.vertices)
                for v in o.data.vertices:
                    # Only taper the high waist in the original rest shape;
                    # no raycast snaps or skin-weight discontinuities.
                    t=_smoothstep(upper-.11,upper-.012,v.co.z)
                    v.co.x*=1.035-.16*t
                    v.co.y=-.035+(v.co.y+.035)*(1.035-.13*t)
            for ma in o.data.materials:
                if not ma.use_nodes or ma.get('woven_refinement'):continue
                ma['woven_refinement']=True
                n=ma.node_tree;b=n.nodes.get('Principled BSDF')
                b.inputs['Roughness'].default_value=.84
                tex=n.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=155;tex.inputs['Detail'].default_value=2
                bq=n.nodes.new('ShaderNodeBump');bq.inputs['Strength'].default_value=.18;bq.inputs['Distance'].default_value=.0015
                n.links.new(tex.outputs['Fac'],bq.inputs['Height']);n.links.new(bq.outputs[0],b.inputs['Normal'])
            sub=o.modifiers.new('Smooth woven drape','SUBSURF');sub.levels=1;sub.render_levels=1
            solid=o.modifiers.new('Woven cloth thickness','SOLIDIFY');solid.thickness=.003;solid.offset=0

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
    refine_lakshmi_rest(body,objects)
    for o in objects:
        if o.type!='MESH' or not any(m.type=='ARMATURE' for m in o.modifiers):continue
        if o==body:
            head=o.vertex_groups.get('head')
            for v in o.data.vertices:
                if v.co.z>1.335:
                    for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
                    head.add([v.index],1,'REPLACE')
        elif 'scalp' in o.name or 'bun' in o.name:
            head=o.vertex_groups.get('head')
            for v in o.data.vertices:
                for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
                head.add([v.index],1,'REPLACE')
    # Keep the visible outer sari; unlike the old nearest-surface projection,
    # these conformed drapes retain their rest pleats and stable skin weights.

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
    body.shape_key_add(name='Basis');talk=body.shape_key_add(name='Measured jaw opening');blink=body.shape_key_add(name='Natural eyelid blink')
    for v in body.data.vertices:
        x,y,z=v.co
        influence=math.exp(-((z-1.355)/.012)**2-(x/.027)**2)*max(0,min(1,(-y-.038)/.065))
        talk.data[v.index].co.z-=.0048*influence
        talk.data[v.index].co.y-=.0015*influence
        # Pull original upper/lower eyelid loops toward the iris centre;
        # exclude the eyebrow, cheek and whole skull.
        eyeZ=1.42179;dx=abs(x)-.02747;dz=z-eyeZ
        orbital=math.exp(-((dx/.016)**4+(dz/.0115)**4))*_smoothstep(.088,.112,-y)
        blink.data[v.index].co.z-=dz*.93*orbital
        blink.data[v.index].co.y-=.0021*orbital

    for f in range(meta['count']):
        start=(meta['frame48'][0]+round(f*48/meta['fps']))*1000;end=min(len(PCM),start+1000)
        active=any(c['speaker_te']=='అమ్మమ్మ' and c['start_sample']<=start<c['end_sample'] for c in timing['cues'])
        rms=np.sqrt(np.mean(PCM[start:end].astype(float)**2)) if active and end>start else 0
        talk.value=min(1,rms/4200);talk.keyframe_insert('value',frame=f+1)
        # Absolute episode clock keeps blinks continuous across shot cuts.
        sec=start/48000;phase=(sec+1.13)%4.87
        blink.value=max(0.,1.-abs(phase-.11)/.105)**1.6
        blink.keyframe_insert('value',frame=f+1)
    bpy.context.scene.frame_set(1)
    return rig
