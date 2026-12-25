"""E002 production-recovery semantic prop contacts and native liquid geometry.

The canonical absolute-clock trajectories remain authoritative. Optional
evaluated contact telemetry supplies bounded world-space owner correction;
absence of telemetry is explicitly UNVERIFIED, never a contact pass. Shared
handover uses both active anchors, not an ownership teleport. All coordinates
stay in authored metres and existing table/seat planes remain unchanged.
"""
import bpy, math, json
from pathlib import Path
from mathutils import Vector, Euler
from math import sin,cos,pi

def smooth(a,b,t):
    x=max(0.,min(1.,(t-a)/(b-a)));return x*x*(3-2*x)

def clock(meta,f):
    return (meta['frame48'][0]+round(f*48/meta['fps']))/48

def world(v):
    return Vector((float(v[0])*.003,-float(v[2])*.003,float(v[1])*.003))

def _finite(vec):
    return all(math.isfinite(x) for x in vec)

def _owner_correction(prop,p,time,active):
    """Return measured translation correction and a full residual record.
    Do not move a table-supported prop, even if a stray contact target is active.
    Correct at most 18 mm; any larger mismatch remains a visible failed diagnostic.
    """
    entries=[]
    for c in p.get('propContacts',[]) or []:
        if c.get('prop')!=prop:continue
        weight=max(0.,min(1.,float(c.get('weight',0))))
        if weight<1e-4:continue
        try:
            ideal,actual=world(c['ideal']),world(c['actual'])
            if not _finite(ideal) or not _finite(actual):continue
        except (KeyError,TypeError,ValueError):continue
        entries.append((weight,actual-ideal,c))
    if not entries:
        return Vector((0,0,0)),{'status':'unverified_no_evaluated_anchor','contact_count':0,'correction_m':0.0,'residuals_m':[]}
    total=sum(w for w,_,_ in entries)
    raw=sum((v*w for w,v,_ in entries),Vector((0,0,0)))/total
    correction=raw*max(0.,min(1.,active))*min(1.,total)
    if correction.length>.018:correction=correction.normalized()*.018
    residual=[{'actor':c.get('actor'),'side':c.get('side'),'profile':c.get('profile'),'weight':w,
               'before_m':v.length,'after_m':(v-correction).length} for w,v,c in entries]
    # Contact tolerances are evidence for QA, not proof of mesh clearance.
    fail=any(x['weight']>.8 and x['after_m']>.012 for x in residual)
    return correction,{'status':'residual_exceeds_12mm' if fail else 'evaluated_anchor_residual_only',
                       'contact_count':len(entries),'correction_m':correction.length,'residuals_m':residual}

def _mesh(scene,name,coords,faces,material):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata([tuple(v) for v in coords],[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);scene.collection.objects.link(o);o.data.materials.append(material)
    for p in mesh.polygons:p.use_smooth=True
    return o

def _animated_mesh(scene,name,frames,faces,material,parent=None):
    """Deterministic constant topology; integer frame shape keys only where
    actual vertex positions change. No handler state or fake frame interpolation.
    """
    o=_mesh(scene,name,frames[0],faces,material)
    if parent:o.parent=parent
    if len(frames)>1 and any(any((a-b).length>1e-6 for a,b in zip(frames[0],row)) for row in frames[1:]):
        o.shape_key_add(name='Basis')
        for i,row in enumerate(frames[1:],2):
            key=o.shape_key_add(name=f'Native liquid sample {i:03}',from_mix=False)
            for j,v in enumerate(row):key.data[j].co=v
            key.value=0.;key.keyframe_insert('value',frame=i-1)
            key.value=1.;key.keyframe_insert('value',frame=i)
            key.value=0.;key.keyframe_insert('value',frame=i+1)
    return o

def _inner_radius(z):
    rows=[(.010,.025),(.022,.030),(.070,.044),(.089,.045),(.094,.046)]
    for (a,r),(b,s) in zip(rows,rows[1:]):
        if z<=b:return r+(s-r)*max(0.,min(1.,(z-a)/(b-a)))
    return rows[-1][1]

def _fill(time):
    # Empty-ish before the visible pour, gradual fill, then a modest sip.
    return .025+.86*smooth(17.58,18.82,time)-.15*smooth(142.15,143.05,time)

def _liquid_surface(tilt,fill,pour,sec,N=48):
    """Solve the liquid/free-surface intersection against tapered cup wall.
    Surface stays horizontal in world space (except local impact ripple),
    rather than being a solid disc rotating with the vessel.
    """
    theta=math.radians(tilt);height=.012+.071*fill
    c=max(.8,cos(theta));s=sin(theta)
    verts=[Vector((0,0,height/c))]
    for ring in (0.45,1.0):
        for i in range(N):
            ang=2*pi*i/N;z=height/c
            for _ in range(5):
                r=(_inner_radius(z)-.0013)*ring
                z=(height-s*r*sin(ang))/c
            z=min(.0875,max(.014,z))
            r=(_inner_radius(z)-.0013)*ring
            # Tiny fading physical surface ripples during actual pour.
            if ring<1:z+=.0011*pour*sin(ang*3+sec*17)
            verts.append(Vector((r*cos(ang),r*sin(ang),z)))
    faces=[]
    for i in range(N):
        j=(i+1)%N;faces.append((0,1+i,1+j));faces.append((1+i,1+N+i,1+N+j,1+j))
    return verts,faces

def _tube_surface(start,end,flow,sec,N=12,R=15):
    # Gravity gives a modest parabolic sag while the endpoint stays tethered
    # to the actual cup interior. Never invent a disconnected stream.
    delta=end-start;vertical=Vector((0,0,-1));sag=min(.028,max(.003,delta.length*.13))
    verts=[]
    for j in range(R+1):
        u=j/R
        pos=start+delta*u+vertical*(4*u*(1-u)*sag)
        tangent=delta+vertical*(4*(1-2*u)*sag)
        if tangent.length<1e-8:tangent=vertical
        tangent.normalize();right=tangent.cross(Vector((0,1,0)))
        if right.length<1e-5:right=tangent.cross(Vector((1,0,0)))
        right.normalize();up=right.cross(tangent).normalized()
        rad=.0050*(.76+.22*flow)*(1-.29*u)*(1+.035*sin(sec*22+j*.7))
        for i in range(N):
            a=2*pi*i/N;verts.append(pos+rad*(right*cos(a)+up*sin(a)))
    faces=[]
    for j in range(R):
        for i in range(N):
            k=(i+1)%N;faces.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
    return verts,faces

def _hollow_spout(scene,clay,pitcher):
    """Open tapered outlet shell rather than an opaque solid clay wire."""
    points=[Vector((-.036,0,.154)),Vector((-.066,0,.169)),Vector((-.092,0,.181))]
    N=20;verts=[]
    for layer in (0,1):
        for j,p in enumerate(points):
            tangent=(points[min(j+1,2)]-points[max(0,j-1)]).normalized()
            right=tangent.cross(Vector((0,1,0))).normalized();up=right.cross(tangent).normalized()
            r=(.0165-.0035*j)-(.003 if layer else 0)
            for i in range(N):
                a=2*pi*i/N;verts.append(p+r*(right*cos(a)+up*sin(a)))
    faces=[]
    for layer in (0,1):
        off=layer*3*N
        for j in range(2):
            for i in range(N):
                k=(i+1)%N;quad=(off+j*N+i,off+j*N+k,off+(j+1)*N+k,off+(j+1)*N+i)
                faces.append(quad if layer==0 else tuple(reversed(quad)))
    for j in (0,2):
        for i in range(N):
            k=(i+1)%N;faces.append((j*N+i,j*N+k,3*N+j*N+k,3*N+j*N+i))
    o=_mesh(scene,'Pitcher lip',verts,faces,clay);o.parent=pitcher
    return o

def build_props(scene,meta,props,helpers,materials,output_dir):
    mat,box,cyl,sphere,lathe,pipe,assign=helpers
    clay,rim,milk,wood=materials
    sceneid=props[0]['scene'];records=[];cup_frames=[];stream_frames=[]
    # Actual hollow cup topology and wall thickness, exactly unchanged exterior
    # rim/height to preserve the authored hand targets.
    cup=lathe('Buttermilk cup',[(0,0),(.002,.028),(.009,.031),(.018,.037),(.069,.049),(.092,.052),(.096,.051),(.096,.046),(.088,.045),(.018,.027),(.009,0)],clay,48)
    pitcher=lathe('Pouring pitcher',[(0,0),(.004,.053),(.015,.061),(.069,.082),(.122,.077),(.153,.044),(.19,.051),(.192,.045),(.15,.039),(.08,.028),(.015,0)],clay,48)
    handle=pipe('Pitcher handle',[(.06,0,.055),(.105,0,.066),(.12,0,.108),(.105,0,.148),(.052,0,.158)],.0105,clay);handle.parent=pitcher
    spout=_hollow_spout(scene,clay,pitcher)
    any_pour=sceneid==1 and any(p.get('pour',0)>.03 for p in props)
    if sceneid==1:
        sb=world(props[0].get('churn',[184,205,193]))-Vector((0,0,.125))
        # Turned hardwood pedestal: broad stable foot and pot-sized top,
        # narrow column keeps lower sari clear during work and pour.
        stand=lathe('Churning low stone support',[(0,0),(0,.092),(.025,.092),(.045,.065),(.065,.035),(.42,.035),(.45,.065),(.47,.09),(.49,.09),(.49,0)],wood,40)
        stand.location=(sb.x,sb.y,sb.z-.49)
        ch=lathe('Traditional buttermilk churn',[(0,0),(.006,.06),(.015,.080),(.075,.114),(.16,.112),(.19,.099),(.21,.11),(.21,.091),(.18,.088),(.035,.055),(.012,0)],clay,44);ch.location=sb
        cyl('Churn milk surface',(sb.x,sb.y,sb.z+.163),.083,.004,milk,44)
        rod=cyl('Churn wooden spindle',(0,0,0),.010,.30,wood,16)
        grip=cyl('Churn grip crossbar',(0,0,0),.012,.09,wood,16)
    previous=None
    for i,p in enumerate(props):
        f=i+1;t=clock(meta,i);pour=max(0.,min(1.,float(p.get('pour',0))))
        tilt=float(p.get('cupTilt',0));cup_nom=world(p['cup'])-Vector((0,0,.048))
        # The cup remains fixed on the table until its actual pickup.
        cup_active=smooth(44.2,46.1,t) if sceneid==1 else 1.
        cc,cqr=_owner_correction('cup',p,t,cup_active)
        cpos=cup_nom+cc;cup.location=cpos;cup.rotation_euler.x=math.radians(tilt)
        cup.keyframe_insert('location',frame=f);cup.keyframe_insert('rotation_euler',frame=f)
        pitch=float(p.get('pitch',0));pnom=world(p['pitcher'])-Vector((0,0,.137))
        # Stay rigidly table-supported outside the lift interval.
        pitch_active=smooth(16.6,17.12,t)*(1-smooth(18.65,19.27,t)) if sceneid==1 else 0.
        pc,pqr=_owner_correction('pitcher',p,t,pitch_active)
        ppos=pnom+pc;pitcher.location=ppos;pitcher.rotation_euler.y=math.radians(pitch)
        pitcher.keyframe_insert('location',frame=f);pitcher.keyframe_insert('rotation_euler',frame=f)
        for ob in (pitcher,handle,spout):
            ob.hide_render=sceneid!=1;ob.keyframe_insert('hide_render',frame=f)
        fill=_fill(t);verts,faces=_liquid_surface(tilt,fill,pour,t);cup_frames.append(verts)
        start=Euler((0,math.radians(pitch),0)).to_matrix()@Vector((-.092,0,.181))+ppos
        # Cup liquid/free surface endpoint follows its corrected center, not
        # the original uncorrected world path. The falling milk meets liquid.
        end=cpos+Vector((0,0,.012+.071*fill))
        if any_pour:
            sv,sf=_tube_surface(start,end,pour,t);stream_frames.append(sv)
        if sceneid==1:
            h=world(p.get('churnHandle',[184,270,193]));chcorr,chqr=_owner_correction('churn',p,t,1-smooth(.75,1.65,t));h+=chcorr
            # The lower spindle remains inside the churn even while hand
            # adjusts handle; no floating rod or translation through pot.
            bottom=Vector((sb.x,sb.y,min(sb.z+.13,h.z-.265)));direction=h-bottom
            rod.location=(h+bottom)/2;rod.rotation_euler=direction.to_track_quat('Z','Y').to_euler();rod.scale.z=direction.length/.30
            grip.location=h;grip.rotation_euler=(direction.to_track_quat('Z','Y')@Euler((0,pi/2,0)).to_quaternion()).to_euler()
            for ob in (rod,grip):
                for a in ('location','rotation_euler','scale'):ob.keyframe_insert(a,frame=f)
        else:chqr={'status':'outside_scene'}
        motion={'cup_delta_m':(cpos-previous[0]).length if previous else 0.,'pitcher_delta_m':(ppos-previous[1]).length if previous else 0.}
        records.append({'frame':f,'time_s':t,'owner':p.get('owner'),'cup':cqr,'pitcher':pqr,'churn':chqr,'cup_fill_fraction':fill,'cup_tilt_deg':tilt,'cup_center_world_m':list(cpos),'pitcher_base_world_m':list(ppos),'pour_strength':pour,'stream_spout_to_surface_m':(start-end).length if pour>.03 and sceneid==1 else None,'stream_endpoint_horizontal_offset_m':0.0 if pour>.03 and sceneid==1 else None,'motion':motion})
        previous=(cpos,ppos)
    liquid=_animated_mesh(scene,'Buttermilk inside cup',cup_frames,faces,milk,cup)
    if any_pour:
        stream=_animated_mesh(scene,'Pouring buttermilk stream',stream_frames,sf,milk)
        for i,p in enumerate(props,1):
            stream.hide_render=sceneid!=1 or float(p.get('pour',0))<.035;stream.keyframe_insert('hide_render',frame=i)
    report={'scope':'actual evaluated source anchor residuals with bounded prop owner correction, fluid geometry and continuity; does not certify mesh intersections','scene':sceneid,'cut':meta['cut'],'frames':records,'telemetry_frames':sum(any(r[k].get('contact_count',0)>0 for k in ('cup','pitcher','churn')) for r in records),'failed_residual_frames':sum(any(r[k].get('status')=='residual_exceeds_12mm' for k in ('cup','pitcher','churn')) for r in records)}
    Path(output_dir,'master_prop_contact_qa.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
