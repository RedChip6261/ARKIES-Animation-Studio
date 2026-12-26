"""Independent 3D wrapped/pleated cotton saree for Lakshmi. Metres, Y-front.
No copied skin topology for the visible saree, no shrinkwrap onto body.
The cloth is a freestanding wrapped lower panel and one chest/shoulder/back
sheet with physical borders, gathers and thickness; only collision clearance
may displace the authored garment. Preserve the actual performer/rig.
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
def finish(o,proxy,thickness,margin):
 from master_clothing import _clearance_nodes
 s=o.modifiers.new('Folded cotton surface interpolation','SUBSURF');s.levels=1;s.render_levels=1
 # Only vertices crossing a narrow signed clearance are corrected; all loose
 # folds elsewhere stay as authored. Real thickness follows collision pass.
 _clearance_nodes(o,proxy,margin)
 s=o.modifiers.new('Real fabric thickness and open hem','SOLIDIFY');s.thickness=thickness;s.offset=0.;s.use_even_offset=True
def lower(body,objects,rig,proxy,materials):
 from master_clothing import _mesh,_seat_shape
 # Tucked waist gives way to broad comfortable hip and free gathered drape.
 rows=[(.096,.260,-.110,.180),(.20,.253,-.105,.177),(.38,.237,-.108,.177),(.52,.222,-.108,.181),(.65,.206,-.104,.188),(.76,.190,-.103,.190),(.84,.195,-.115,.209),(.91,.173,-.115,.182),(.962,.159,-.105,.165)]
 nr=35;nc=145;vs=[];ws=[];fs=[];mi=[];base=-2.26;span=math.tau+.48
 for j in range(nr):
  v=j/(nr-1);z=mix(.096,.962,v);rx,yf,yb=profile(rows,z);cy=(yf+yb)/2;ry=(yb-yf)/2
  for i in range(nc):
   t=i/(nc-1);theta=base+span*t
   a=math.atan2(math.sin(theta+math.pi/2),math.cos(theta+math.pi/2));front=1-smooth(.44,.92,abs(a))
   amp=(.011+.016*(1-v)**.57)*front;phase=4.5*math.tau*(a+.07*(1-v)**1.6+.02*math.sin(5*v))/(1.28+.32*(1-v))+.45*math.sin(math.pi*v)
   ridge=amp*(.50*math.cos(phase)+.19*math.cos(2*phase+.45))
   ridge+=(.006+.011*(1-v))*(1-front)*(.64*math.cos(5*theta+.32*v)+.28*math.cos(8*theta-.46*v))
   overlap=.010*smooth(.89,1,t)-.004*(1-smooth(0,.07,t))
   hem=.008*(1-smooth(0,.14,v))*(.65*math.cos(4*theta+.4)+.35*math.cos(7*theta-.2));tuck=.004*smooth(.90,1,v)*math.sin(theta+.8)
   x=(rx+ridge+overlap)*math.cos(theta);y=cy+(ry+ridge+overlap)*math.sin(theta)
   vs.append((x,y,z+hem+tuck));ws.append(lower_weights(x,z))
 for j in range(nr-1):
  v=(j+.5)/(nr-1)
  for i in range(nc-1):
   k=j*nc+i;fs.append((k,k+1,k+1+nc,k+nc));edge=(i+.5)/(nc-1)
   mi.append(2 if v<.025 else 1 if v<.075 else 2 if v<.09 else 1 if edge>.993 else 2 if edge>.985 else 0)
 o=_mesh(body,objects,'Lakshmi true wrapped lower saree with front tuck',vs,fs,materials,ws,rig,mi)
 o['garment_construction']='Independent open wrap with .48 rad overlap, grouped front gathered pleats, finished hem and edge.'
 _seat_shape(o,rig);finish(o,proxy,.0024,.011);return o
def cat(values,t):
 n=len(values);k=min(n-2,int(t*(n-1)));f=t*(n-1)-k
 a=values[max(0,k-1)];b=values[k];c=values[k+1];d=values[min(n-1,k+2)]
 return .5*(2*b+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f*f*f)
def pallu(body,objects,rig,proxy,materials,top):
 from master_clothing import _mesh
 # Single broad fabric passes from right waist across bust, gathers over left
 # shoulder, hangs independently to mid-thigh behind. No body-ray copying.
 a=[(-.150,-.046,.899),(-.166,-.102,1.017),(-.129,-.111,1.132),(-.065,-.108,1.222),(.026,-.066,1.279),(.066,-.031,1.305),(.065,.029,1.305),(.061,.091,1.275),(.012,.152,1.177),(-.017,.172,.994),(-.043,.184,.775),(-.04,.188,.607)]
 b=[(-.090,-.095,.884),(-.051,-.111,.931),(.061,-.119,1.012),(.139,-.123,1.111),(.154,-.074,1.208),(.151,-.028,1.257),(.151,.035,1.262),(.161,.095,1.214),(.189,.151,1.111),(.186,.181,.947),(.174,.205,.731),(.167,.191,.577)]
 a=list(map(Vector,a));b=list(map(Vector,b));nu=25;nt=65;vs=[];ws=[];fs=[];mi=[]
 for j in range(nt):
  t=j/(nt-1);aa=cat(a,t);bb=cat(b,t)
  for i in range(nu):
   u=i/(nu-1);q=aa.lerp(bb,u);shoulder=math.exp(-((t-.49)/.14)**2);front=1-smooth(.4,.58,t);rear=smooth(.57,.73,t)
   ridge=(.010+.009*shoulder+.007*rear)*(.65*math.cos(math.tau*3.5*u+.2*t)+.25*math.cos(math.tau*7*u+.6))
   bow=.006*math.sin(math.pi*u)*(front+rear)
   tuck=smooth(.0,.10,t);q.y+=(rear-front)*(ridge+bow)*tuck;q.z+=shoulder*ridge*.66;q.z-=.013*rear**3*math.sin(math.pi*u);q.y+=.009*rear**2*math.sin(math.pi*u)*math.sin(7*t)
   lift=math.exp(-((t-.49)/.17)**4)
   q.z+=lift*(.019+.045*u)
   q.y+=lift*.014*(rear-front)
   vs.append(tuple(q));ws.append(spine(q.z))
 for j in range(nt-1):
  for i in range(nu-1):
   k=j*nu+i;fs.append((k,k+1,k+1+nu,k+nu));u=(i+.5)/(nu-1);t=(j+.5)/(nt-1);d=min(u,1-u)
   mi.append(2 if d<.027 or t>.978 else 1 if d<.086 or t>.95 else 2 if d<.107 or t>.928 else 0)
 o=_mesh(body,objects,'Lakshmi one continuous folded shoulder saree pallu',vs,fs,materials,ws,rig,mi)
 o['garment_construction']='Freestanding broad shoulder sheet with gathered bridge and freely hanging back tail, continuous woven borders.'
 # Keep the whole smooth fabric arc; local nearest-surface correction
 # against the open sleeve produced an actual shoulder spike and was rejected.
 finish(o,proxy,.0023,.011)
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
 skirt=lower(body,objects,rig,proxy,[green,ochre,dark])
 drape=pallu(body,objects,rig,proxy,[green,ochre,dark],top)
 return {'body_proxy':proxy,'blouse':top,'pallu':drape,'skirt':skirt}
