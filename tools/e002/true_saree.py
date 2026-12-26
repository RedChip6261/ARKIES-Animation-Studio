"""Lakshmi continuous visible traditional saree, rest metres/Z-up.
The lower open wrap and gold-bordered shoulder drape share a broad side-waist
tuck. The visible upper fabric wraps around the hip and overlaps naturally.
The occluded inner textile length is not a full rectangular cloth pattern;
this is static artist-review geometry, not a certified dynamic simulation.
"""
import math,bpy
from mathutils import Vector
def clamp(x):return max(0.,min(1.,x))
def smooth(a,b,x):
 t=clamp((x-a)/(b-a));return t*t*(3.-2.*t)
def mix(a,b,t):return a+(b-a)*t
def mat(name,c):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1.);m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF')
 b.inputs['Base Color'].default_value=(*c,1.);b.inputs['Roughness'].default_value=.89;b.inputs['Specular IOR Level'].default_value=.18
 if 'Sheen Weight' in b.inputs:b.inputs['Sheen Weight'].default_value=.12
 f=n.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=210.;f.inputs['Detail'].default_value=1.
 g=n.new('ShaderNodeBump');g.inputs['Strength'].default_value=.09;g.inputs['Distance'].default_value=.00065
 l.new(f.outputs['Fac'],g.inputs['Height']);l.new(g.outputs['Normal'],b.inputs['Normal'])
 return m
def profile(rows,z):
 for a,b in zip(rows,rows[1:]):
  if a[0]<=z<=b[0]:return [mix(x,y,(z-a[0])/(b[0]-a[0])) for x,y in zip(a[1:],b[1:])]
 return rows[0 if z<rows[0][0] else -1][1:]
def spine(z):
 q=[(.78,'pelvis'),(.88,'spine-4'),(.98,'spine-3'),(1.095,'spine-2'),(1.23,'spine-1')]
 if z<=q[0][0]:return {'pelvis':1.}
 if z>=q[-1][0]:return {'spine-1':1.}
 for (a,na),(b,nb) in zip(q,q[1:]):
  if a<=z<=b:
   t=smooth(a,b,z);return {na:1-t,nb:t}
 raise ValueError(z)
def lower_weights(x,z):
 leg=.70*(1-smooth(.22,.89,z));left=.5+.40*(2*smooth(-.11,.11,x)-1.);shin=.64*(1-smooth(.21,.58,z))
 w={'l-thigh':leg*left*(1-shin),'r-thigh':leg*(1-left)*(1-shin),'l-shin':leg*left*shin,'r-shin':leg*(1-left)*shin}
 for n,v in spine(z).items():w[n]=w.get(n,0)+(1-leg)*v
 return w
def bound_clearance(o,max_move=.020):
 """Prevent nearest-skin correction snapping one cloth point to a distant
 hand/limb surface. The actual signed clearance remains active; excessive
 raw correction is capped and any residual collision remains a QA failure.
 Neutral approved pose requires less than 9 mm, so its geometry is unchanged."""
 m=next((m for m in o.modifiers if m.type=='NODES' and m.name.startswith('Minimum signed body clearance')),None)
 if m is None:raise RuntimeError('Saree clearance modifier missing')
 g=m.node_group
 if g.get('saree_max_clearance_m'):return
 n=g.nodes;l=g.links
 st=next(x for x in n if x.bl_idname=='GeometryNodeSetPosition')
 pos=next(x for x in n if x.bl_idname=='GeometryNodeInputPosition')
 desired=st.inputs['Position'].links[0].from_socket
 d=n.new('ShaderNodeVectorMath');d.operation='SUBTRACT';l.new(desired,d.inputs[0]);l.new(pos.outputs[0],d.inputs[1])
 length=n.new('ShaderNodeVectorMath');length.operation='LENGTH';l.new(d.outputs[0],length.inputs[0])
 safe=n.new('ShaderNodeMath');safe.operation='MAXIMUM';safe.inputs[1].default_value=1e-8;l.new(length.outputs['Value'],safe.inputs[0])
 ratio=n.new('ShaderNodeMath');ratio.operation='DIVIDE';ratio.inputs[0].default_value=max_move;l.new(safe.outputs[0],ratio.inputs[1])
 cut=n.new('ShaderNodeMath');cut.operation='MINIMUM';cut.inputs[1].default_value=1.;l.new(ratio.outputs[0],cut.inputs[0])
 scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';l.new(d.outputs[0],scale.inputs[0]);l.new(cut.outputs[0],scale.inputs['Scale'])
 add=n.new('ShaderNodeVectorMath');add.operation='ADD';l.new(pos.outputs[0],add.inputs[0]);l.new(scale.outputs[0],add.inputs[1]);l.new(add.outputs[0],st.inputs['Position'])
 g['saree_max_clearance_m']=max_move

def finish(o,proxy,thickness,margin):
 from master_clothing import _clearance_nodes
 s=o.modifiers.new('Folded cotton surface interpolation','SUBSURF');s.levels=1;s.render_levels=1
 # Only vertices crossing a narrow signed clearance are corrected; all loose
 # folds elsewhere stay as authored. Real thickness follows collision pass.
 _clearance_nodes(o,proxy,margin)
 bound_clearance(o,.020)
 s=o.modifiers.new('Real fabric thickness and open hem','SOLIDIFY');s.thickness=thickness;s.offset=0.;s.use_even_offset=False
 # Constant textile thickness avoids miter extrusion spikes at acute
 # fold junctions; mitered even offset can create extremely long slivers.
def cat(values,t):
 n=len(values);k=min(n-2,int(t*(n-1)));f=t*(n-1)-k
 a=values[max(0,k-1)];b=values[k];c=values[k+1];d=values[min(n-1,k+2)]
 return .5*(2*b+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f*f*f)
def continuous_saree(body,objects,rig,proxy,materials):
 """One connected visible cloth shell; the 40-edge curved tuck is welded
 into the lower wrap and shoulder drape. No separate visible skirt or
 pallu objects, no buried connector triangles."""
 from master_clothing import _mesh,_seat_shape
 rows=[(.096,.260,-.110,.180),(.20,.253,-.105,.177),(.38,.237,-.108,.177),(.52,.222,-.108,.181),(.65,.206,-.104,.188),(.76,.190,-.103,.190),(.84,.195,-.115,.209),(.91,.173,-.115,.182),(.962,.159,-.105,.165)]
 nu=41;verts=[];weights=[];region=[];face=[];mi=[]
 # The lower length wraps the hips, with real gathered hem folds.
 def lower_point(theta,u,extra=0):
  z=mix(.096,.962,u);rx,yf,yb=profile(rows,z);cy=(yf+yb)/2;ry=(yb-yf)/2
  a=math.atan2(math.sin(theta+math.pi/2),math.cos(theta+math.pi/2));front=1-smooth(.45,.98,abs(a))
  amp=(.010+.018*(1-u)**.65)*front;phase=4.5*math.tau*(a+.075*(1-u)**1.6+.02*math.sin(5*u))/(1.28+.32*(1-u))+.45*math.sin(math.pi*u)
  ridge=amp*(.52*math.cos(phase)+.19*math.cos(2*phase+.45))
  ridge+=(.006+.010*(1-u))*(1-front)*(.64*math.cos(5*theta+.32*u)+.28*math.cos(8*theta-.46*u))
  hem=.008*(1-smooth(0,.14,u))*(.65*math.cos(4*theta+.4)+.35*math.cos(7*theta-.2))
  return Vector(((rx+ridge+extra)*math.cos(theta),cy+(ry+ridge+extra)*math.sin(theta),z+hem))
 def addrow(points,mode,frac=0):
  for u,p in zip([i/(nu-1) for i in range(nu)],points):
   verts.append(tuple(p))
   a=lower_weights(p.x,p.z);b=spine(p.z)
   k=0 if mode=='lower' else smooth(0,1,frac) if mode=='transition' else 1
   weights.append({n:(1-k)*a.get(n,0)+k*b.get(n,0) for n in set(a)|set(b)})
   region.append(1-k)
 # The lower open wrap and pallu share forty actual edges at the rear/right
 # side-waist. The visible upper layer turns around that side before
 # crossing the chest; no front-facing pasted connector or gold stripe
 # all the way down to the hem.
 start=.95
 wrap_rows=157
 for j in range(wrap_rows):
  t=j/(wrap_rows-1);theta=start+(math.tau+.40)*t
  points=[]
  for i in range(nu):
   u=i/(nu-1)
   # A shallow curved side-waist tuck anchors the upper wrapped layer.
   seamfrac=clamp((j-12)/40)
   dip=.015*math.sin(math.pi*seamfrac)**1.35
   top=.962-dip
   v=(mix(.096,top,u)-.096)/(.962-.096)
   q=lower_point(theta,v,.008*smooth(.90,1,t))
   # The exposed waist under the pallu is a rounded wrapped contour
   # rather than a perfectly flat square dress opening.
   az=math.atan2(math.sin(theta),math.cos(theta))
   arc=smooth(-1.10,-.62,az)*(1-smooth(.12,.70,az))
   q.z+=.026*arc*smooth(.76,1,u)
   points.append(q)
  addrow(points,'lower')
 # Corrective transition fades to zero at the top tuck seam.
 for k,p in enumerate(verts):
  region[k]*=1-smooth(.86,1,(k%nu)/(nu-1))
 for j in range(wrap_rows-1):
  for i in range(nu-1):
   k=j*nu+i;face.append((k,k+nu,k+nu+1,k+1))
   u=(i+.5)/(nu-1);mi.append(2 if u<.015 else 1 if u<.082 else 2 if u<.095 else 0)
 js0=12
 seam=[(js0+nu-1-i)*nu+nu-1 for i in range(nu)]
 end=[Vector(verts[k]) for k in seam]
 aa=[tuple(end[-1]),(-.117,.106,.992),(-.168,.024,1.020),(-.169,-.085,1.067),(-.137,-.116,1.145),(-.070,-.108,1.225),(.026,-.066,1.283),(.066,-.031,1.305),(.065,.029,1.305),(.061,.091,1.275),(.012,.152,1.177),(-.017,.172,.994),(-.043,.184,.775),(-.04,.188,.607)]
 bb=[tuple(end[0]),(-.189,.020,.923),(-.190,-.087,.855),(-.099,-.145,.860),(.018,-.142,.947),(.139,-.122,1.111),(.154,-.074,1.208),(.151,-.028,1.257),(.151,.035,1.262),(.161,.095,1.214),(.189,.151,1.111),(.186,.181,.947),(.174,.205,.731),(.167,.191,.577)]
 a=list(map(Vector,aa));b=list(map(Vector,bb))
 prev=seam
 def arc_cross(ap,bp,u):
  # The hip end wraps a real rounded cross-section rather than cutting
  # a straight chord through the body. Maintain the natural fold.
  ax,ay=ap.x/.19,(ap.y-.025)/.16
  bx,by=bp.x/.19,(bp.y-.025)/.16
  a0,b0=math.atan2(ay,ax),math.atan2(by,bx)
  delta=math.atan2(math.sin(a0-b0),math.cos(a0-b0));theta=b0+delta*u
  radius=mix(math.hypot(bx,by),math.hypot(ax,ay),u)
  return Vector((.19*radius*math.cos(theta),.025+.16*radius*math.sin(theta),mix(bp.z,ap.z,u)))
 def pallu_target(t,i):
  u=i/(nu-1);ap=cat(a,t);bp=cat(b,t)
  curve=arc_cross(ap,bp,u)
  curve+= (end[i]-arc_cross(a[0],b[0],u))*(1-smooth(0,.17,t))
  q=curve.lerp(bp.lerp(ap,u),smooth(.22,.37,t))
  shoulder=math.exp(-((t-.57)/.14)**2);front=1-smooth(.49,.65,t);rear=smooth(.65,.79,t)
  ridge=(.009+.004*shoulder+.008*rear)*(.65*math.cos(math.tau*3.5*u+.2*t)+.25*math.cos(math.tau*7*u+.6))
  bow=.006*math.sin(math.pi*u)*(front+rear)
  ease=smooth(0,.22,t)
  q.y+=(rear-front)*(ridge+bow)*ease;q.y+=.021*math.exp(-((t-.38)/.13)**2)*front*(.45+.55*(1-u)**2);q.z+=shoulder*ridge*.23
  q.z-=.013*rear**3*math.sin(math.pi*u);q.y+=.009*rear**2*math.sin(math.pi*u)*math.sin(7*t)
  lift=math.exp(-((t-.57)/.17)**4)
  q.z+=lift*(.019+.045*(1-u));q.y+=lift*.014*(rear-front)
  return q
 for j in range(1,85):
  t=j/84;points=[]
  for i in range(nu):
   q=pallu_target(t,i)
   if t<.055:
    # Match the actual lower surface tangent at the shared edge, then
    # blend into the pallu curve. Avoid a sudden fabric normal break.
    w=t/.055;startpt=end[i];target=pallu_target(.055,i)
    tangent0=(startpt-Vector(verts[seam[i]-1]))*1.35
    tangent1=(pallu_target(.065,i)-pallu_target(.045,i))*(.055/.02)
    q=(2*w**3-3*w*w+1)*startpt+(w**3-2*w*w+w)*tangent0+(-2*w**3+3*w*w)*target+(w**3-w*w)*tangent1
   points.append(q)
  cur=list(range(len(verts),len(verts)+nu));addrow(points,'pallu')
  for i in range(nu-1):
   face.append((prev[i],cur[i],cur[i+1],prev[i+1]))
   # Retain the user's preferred woven gold selvedge along the pallu
   # edge, beginning at the curved side tuck and ending at the tail.
   u=(i+.5)/(nu-1)
   mi.append(2 if u<.015 or t>.986 else 1 if u<.077 or t>.936 else 2 if u<.095 or t>.924 else 0)
  prev=cur
 n=len(verts)//nu
 o=_mesh(body,objects,'Lakshmi continuous woven saree ribbon',verts,face,materials,weights,rig,mi)
 o['garment_construction']='Connected visible Nivi-style wrap with 40 shared side-waist tuck edges, independent folded upper drape overlapping the lower wrap and traditional gold selvedge. Inner occluded cloth is not fully patterned.'
 o['cloth_cross_width_samples']=nu;o['cloth_length_samples']=n
 o['visible_tuck_shared_edges']=nu-1;o['visible_tuck_vertex_indices']=seam
 o['cloth_topology']='continuous_visible_tuck_shell'
 o['wrap_rows']=wrap_rows
 _seat_shape(o,rig,region=region,limits=(.096,.962));finish(o,proxy,.0023,.010)
 return o
def rebuild(body,objects,rig,original):
 for ob in (original['skirt'],original['pallu']):ob.hide_render=True;ob.hide_viewport=True
 top=original['blouse'];proxy=original['body_proxy']
 green=mat('Lakshmi matte forest handloom saree',(.039,.135,.065))
 ochre=mat('Lakshmi muted golden ochre border',(.33,.163,.049))
 dark=mat('Lakshmi fine dark border stripe',(.079,.063,.021))
 wine=mat('Lakshmi muted maroon tailored cotton blouse',(.105,.026,.029))
 top.data.materials.clear();top.data.materials.append(wine)
 # Sewn blouse stops under the high tucked waist; remove only the redundant
 # lower blouse material that formerly protruded through the separate wrap.
 # This cuts the actual blouse geometry, never masks underlying skin.
 import bmesh
 bm=bmesh.new();bm.from_mesh(top.data)
 bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,
                      plane_co=(0,0,.931),plane_no=(0,0,1),clear_inner=True,clear_outer=False)
 bm.to_mesh(top.data);bm.free();top.data.update()

 # Underlying actor is real skin, not a painted garment.
 col=body.data.color_attributes.get('Lakshmi painted skin and blouse');mask=body.data.attributes.get('Lakshmi cloth coverage')
 if col and mask:
  for i,v in enumerate(body.data.vertices):
   if mask.data[i].value>.001:col.data[i].color=(.315,.134,.063,1.);mask.data[i].value=0.
 ease=top.modifiers.get('Paired skin normal fabric clearance')
 if ease:ease.strength=.011
 relax=top.modifiers.get('Modest bust fabric relaxation')
 if relax:relax.factor=.40;relax.iterations=4
 cloth=continuous_saree(body,objects,rig,proxy,[green,ochre,dark])
 return {'body_proxy':proxy,'blouse':top,'saree':cloth}
