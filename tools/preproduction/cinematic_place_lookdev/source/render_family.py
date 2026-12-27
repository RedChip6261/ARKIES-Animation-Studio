"""Actual native 3D cinematic lookdev for each of the 70 identified place layout families.
Exact canonical occurrence/footprints remain input, new art is draft, no physical set lock."""
import bpy, pathlib, json, sys, random, math, os, time, hashlib
from mathutils import Vector
from collections import defaultdict
BASE=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE.parent/'places_render_catalog/source'))
from render_catalog import Model, PALETTE
INPUT=pathlib.Path(os.environ.get('PLACE_METADATA',BASE.parent/'places_recovery/generated/metadata'))
OUT=BASE/'families';OUT.mkdir(exist_ok=True)
# Use original free OVM lookdev principles: disciplined contrast and material zone hierarchy, no bloom/no filter.
def lin(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def col(s):
 s=s.strip('#');return (*[lin(int(s[i:i+2],16)/255) for i in (0,2,4)],1)
COLOR={
'earth':('#766049','#a58c66','#ba9f77'),'earth_path':('#806950','#b39a75','#c2aa84'), 'stone':('#61665d','#929182','#b9b6a0'),
'stone_pale':('#a3987d','#c8bea3','#ddd0b0'),'stone_dark':('#454a46','#696b5e','#878674'),
'plaster':('#a28a65','#d1bc94','#e2d0b0'),'brick':('#874a35','#b26541','#c98459'),
'wood':('#50341f','#805c3a','#a47d50'),'wood_hi':('#805536','#ac8153','#c5a176'),
'tile':('#96492e','#bc6a43','#d0885a'),'tile_hi':('#b36a4a','#cb8256','#e2a474'),'tile_lo':('#6f3b29','#975337','#ad6d49'),
'sand':('#b08d5a','#d0ae73','#e1c792'),'tree':('#3f6540','#668b50','#8ba86e'),
'leaf1':('#415f38','#628b45','#83aa61'),'leaf2':('#334e31','#4c773c','#71945a'),'leaf3':('#637839','#91a458','#b7c97b'),'leaf4':('#304b2d','#4a6c3a','#678a53'),
'grass':('#596c3c','#829a56','#adc17a'), 'water':('#326d76','#4c8990','#70a0a3'),
'water_deep':('#1c4b5e','#2e6570','#4a8b88'),'water_hi':('#6b9e9d','#98c1b5','#c3d7c6'),
'gold':('#946824','#c29445','#e0bd72'),'bronze':('#7e5a32','#b68d51','#d1ac72'),
'dark':('#272e39','#49505a','#6b6e72'),'void':('#243e55','#465f77','#6c8392'),
'light':('#c2b578','#ddd3a1','#f3ead0'),'chalk':('#c7b794','#e1d5b5','#f0e5ce'),
'cloth':('#82412e','#bc6d48','#d98d60'),'redcloth':('#803b32','#b65f4e','#d38365'),'bluecloth':('#314e64','#5e8195','#7ba1ad'),
'flower':('#ae5468','#db879d','#edb7ba'),'flower_gold':('#b7862b','#dfb04d','#f3ca74'),
'paper':('#b3a17b','#d5c299','#e6d5b2'),'shadow':('#24252a','#46413d','#61584b'),
'mountain':('#7a9199','#99adb4','#b1c3c7'),'farleaf':('#5a7b71','#78968b','#a1b3a2'),'torch':('#e16f20','#f6a33a','#ffe1a3')
}
def mat(k):
 m=bpy.data.materials.new('Place PBR | '+k);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
 out=n.new('ShaderNodeOutputMaterial');b=n.new('ShaderNodeBsdfPrincipled');l.new(b.outputs['BSDF'],out.inputs['Surface'])
 c=COLOR.get(k,COLOR['stone']);m.diffuse_color=col(c[1]);b.inputs['Base Color'].default_value=col(c[1])
 rough=.82;metal=0;scale=4;detail_scale=68;strength=.11;distance=.008
 if k in ('wood','wood_hi','reeds'):rough=.73;scale=3;detail_scale=55;strength=.09
 if k in ('gold','bronze'):rough=.43;metal=.73;strength=.06;distance=.003
 if k.startswith('leaf') or k in ('tree','grass','farleaf'):rough=.81;strength=.06;distance=.002;b.inputs['Subsurface Weight'].default_value=.035
 if k in ('cloth','redcloth','bluecloth','paper','chalk'):rough=.91;strength=.055;distance=.003
 if k in ('earth','earth_path','sand'):rough=.95;strength=.19;distance=.012
 if k=='water':rough=.16;metal=.05;scale=.8;detail_scale=22;strength=.07;distance=.003;b.inputs['Coat Weight'].default_value=.23
 if k in ('mountain','farleaf'):rough=.92;scale=.32;detail_scale=12;strength=.008;distance=.002
 if k=='water_deep':rough=.3;metal=.07;strength=.08
 if k=='water_hi':rough=.35;metal=.08;strength=.04
 if k=='torch':b.inputs['Emission Color'].default_value=col('#ffad40');b.inputs['Emission Strength'].default_value=1.6
 if k=='light':b.inputs['Emission Color'].default_value=col('#e4d491');b.inputs['Emission Strength'].default_value=.12
 b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Specular IOR Level'].default_value=.23 if metal<.1 else .36
 coord=n.new('ShaderNodeNewGeometry').outputs['Position']
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=2;noise.inputs['Roughness'].default_value=.62;l.new(coord,noise.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='EASE';ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=col(c[0]);ramp.color_ramp.elements[1].position=.82;ramp.color_ramp.elements[1].color=col(c[2]);ramp.color_ramp.elements.new(.5).color=col(c[1]);l.new(noise.outputs['Fac'],ramp.inputs['Fac']);l.new(ramp.outputs['Color'],b.inputs['Base Color'])
 fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=detail_scale;fine.inputs['Detail'].default_value=2;l.new(coord,fine.inputs['Vector']);bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=distance;l.new(fine.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],b.inputs['Normal'])
 return m
class Cinema(Model):
 def __init__(self,seed,variant,ground):
  super().__init__(seed,variant,ground);self.group='world';self.lamps=[]
 def mesh(self,material,v,f):
  super().mesh(self.group+' | '+material,v,f)
 def tree(self,x,y,w,d,h,small=False):
  # connected tapered branch topology plus hundreds of individual folded leaves; no leaf spheres.
  h=max(h,1.0 if small else 2.4);w=max(w,.6 if small else 1.3);d=max(d,.55 if small else 1.2);r=max(.045,min(w,d)*.07)
  bendx=x+self.r.uniform(-.09,.09)*w;bendy=y+self.r.uniform(-.09,.09)*d
  self.beam('wood',(x,y,0),(bendx,bendy,h*.60),r,r*.52,14)
  for i in range(7 if not small else 4):
   a=i*2.39+self.r.uniform(-.2,.2);bx=x+math.cos(a)*w*self.r.uniform(.17,.38);by=y+math.sin(a)*d*self.r.uniform(.17,.38);bz=h*self.r.uniform(.72,1.03)
   self.beam('wood',(bendx,bendy,h*.40),(bx,by,bz),r*.48,r*.12,9)
   for j in range(7 if not small else 4):
    aa=a+j*2.1;tx=bx+math.cos(aa)*w*.18;ty=by+math.sin(aa)*d*.18;tz=bz+h*self.r.uniform(-.04,.09)
    self.beam('wood',(bx,by,bz),(tx,ty,tz),r*.15,r*.035,5)
    for k in range(26 if not small else 13):
     p=(tx+self.r.uniform(-.20,.20)*w,ty+self.r.uniform(-.20,.20)*d,tz+self.r.uniform(-.09,.11)*h)
     self.leaf(p,self.r.uniform(.08,.16)*w,self.r.uniform(.043,.09)*w,self.r.choice(['leaf1','leaf2','leaf3','leaf4']),self.r.uniform(-.8,.8))
  # exposed root flares join trunk to ground where appropriate.
  if not small:
   for i in range(4):
    a=i*math.tau/4+.25;xx=x+math.cos(a)*r*2.8;yy=y+math.sin(a)*r*2.8
    qx=x+math.cos(a)*r*1.45;qy=y+math.sin(a)*r*1.45
    self.beam('wood',(xx,yy,-.012),(qx,qy,.025),r*.15,r*.28,7);self.beam('wood',(qx,qy,.025),(x,y,h*.075),r*.28,r*.40,7)
 def leaf(self,p,length,width,k,tilt=0):
  az=self.r.random()*math.tau;a=Vector((math.cos(az)*math.cos(tilt),math.sin(az)*math.cos(tilt),math.sin(tilt)));u=Vector((-math.sin(az),math.cos(az),0));p=Vector(p);n=a.cross(u)*length*.13
  v=[tuple(p-a*length*.5),tuple(p-a*length*.13-u*width*.45),tuple(p+a*length*.25-u*width*.31),tuple(p+a*length*.5),tuple(p+a*length*.22+u*width*.34),tuple(p-a*length*.15+u*width*.45),tuple(p+n)]
  self.mesh(k,v,[(j,(j+1)%6,6) for j in range(6)])
 def reeds(self,x,y,w,d,n=24):
  for i in range(n):
   xx=x+self.r.uniform(-.5,.5)*w;yy=y+self.r.uniform(-.5,.5)*d;h=self.r.uniform(.2,.85);az=self.r.random()*math.tau
   k=self.r.choice(['leaf1','leaf2','leaf3','grass'])
   # actual blade width and curving tapered leaf, no vertical sticks.
   v=[(xx-.025*math.cos(az),yy-.025*math.sin(az),0),(xx+.025*math.cos(az),yy+.025*math.sin(az),0),(xx+.13*math.cos(az),yy+.13*math.sin(az),h*.53),(xx+.37*math.cos(az),yy+.37*math.sin(az),h)]
   self.mesh(k,v,[(0,1,2),(0,2,3)])
 def rock(self,m,x,y,w,d,h):
  self.blob(m,x,y,max(.08,h*.35),w*.52,d*.52,max(.10,h*.6),n=18,rings=8,rough=.14)
 def rock_mass(self,m,x,y,w,d,h):
  # broad irregular outcrops instead of rectangular stone cubes.
  n=max(4,int(max(w,d)/.72))
  for j in range(n):
   t=j/max(1,n-1)-.5;xx=x+t*w*.90 if w>d else x+self.r.uniform(-.11,.11)*w;yy=y+t*d*.90 if d>=w else y+self.r.uniform(-.10,.10)*d
   ww=max(.5,w*(.39 if w>d else .98));dd=max(.5,d*(.39 if d>=w else .98));ht=h*self.r.uniform(.67,1.10)
   self.rock(m,xx,yy,ww,dd,ht)
   if ht>.7:self.rock(self.r.choice([m,'stone_dark']),xx+ww*.15,yy-dd*.17,ww*.62,dd*.57,ht*.44)
 def wall(self,m,x,y,w,d,h,cut=False):
  if h<.3:self.box(m,x,y,0,w,d,max(.05,h));return
  if m in ('stone','dark','brick'):
   along_x=w>=d;length=max(w,d);rows=max(1,int(h/.40));base=h/rows;th=min(w,d)
   for row in range(rows):
    n=max(1,int(length/.72)+(row%2));delta=length/n
    for i in range(n):
     p=-length/2+(i+.5)*delta
     xx=x+p if along_x else x;yy=y if along_x else y+p
     mat=self.r.choice([m,m,m,'stone_dark' if m in ('stone','dark') else 'tile_lo'])
     self.box(mat,xx,yy,row*base,delta-.017 if along_x else th,th if along_x else delta-.017,base-.015)
  else:self.box(m,x,y,0,w,d,h)
  self.box('stone_dark',x,y,0,w+.035,d+.035,min(.18,h*.15));self.box('stone_pale' if m=='stone' else 'wood_hi' if m=='plaster' else m,x,y,h-.07,w+.055,d+.055,.07)
 def column(self,m,x,y,w,d,h):
  r=max(.12,min(w,d)*.34);h=max(.45,h);self.box('stone_dark' if m!='wood' else 'wood',x,y,0,w,d,min(.16,h*.13))
  self.lathe(m,x,y,h*.12,r,r,[(1.25,0),(1.06,h*.055),(.88,h*.13),(.82,h*.57),(1.04,h*.72),(1.27,max(h*.73,h*.88-.13))],20)
  for z in (h*.18,h*.72,h*.81):
   self.cyl('stone_pale' if m=='stone' else 'wood_hi' if m=='wood' else m,x,y,z,r*1.20,r*1.20,.045,20)
  self.box(m,x,y,h-.13,w*.97,d*.97,.13)
 def roof(self,x,y,z,w,d,rise,mat='tile'):
  # continuous gable plus layered curved terracotta tiles in multiple staggered rows.
  v=[(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z),(x-w/2,y,z+rise),(x+w/2,y,z+rise)]
  self.mesh(mat,v,[(0,1,5,4),(4,5,2,3),(0,4,3),(1,2,5),(0,3,2,1)])
  nx=max(4,int(w/.18));ny=max(2,int(d/.55))
  for side in (-1,1):
   for j in range(ny):
    y0=y+side*(d*.5)*(j/ny);y1=y+side*(d*.5)*((j+1)/ny)
    z0=z+rise*(1-j/ny)+.035;z1=z+rise*(1-(j+1)/ny)+.035
    for i in range(nx):
     xx=x-w/2+(i+.5)*w/nx;mk=self.r.choice(['tile','tile','tile','tile_hi']) if mat=='tile' else mat
     half=w/nx*.51
     vv=[]
     for yp,zp in ((y0,z0),(y1,z1)):
      for k in range(7):
       th=-math.pi/2+k*math.pi/6;vv.append((xx+half*math.sin(th),yp,zp+.037*math.cos(th)))
     self.mesh(mk,vv,[(k,k+1,7+k+1,7+k) for k in range(6)])
  self.beam('tile_hi' if mat=='tile' else mat,(x-w/2,y,z+rise+.07),(x+w/2,y,z+rise+.07),.075,n=10)
 def house(self,m,x,y,w,d,h):
  h=max(h,1.75);self.box('plaster' if m in ('wood','stone') else m,x,y,0,w,d,h)
  self.box('stone',x,y,0,w+.10,d+.10,.22)
  self.roof(x,y,h,w+.28,d+.34,max(.35,d*.28),'tile')
  # traditional carved door jamb and recessed shutters, two-sided due plan ambiguity.
  for side in (-1,1):
   yy=y+side*(d/2+.018);xx=x-w*.18
   dw=min(.78,w*.28);dh=min(1.7,h*.83)
   self.box('wood',xx,yy,.22,dw,.05,dh)
   self.box('stone_pale',xx,yy,.18,dw+.18,.16,.10)
   for j in range(1,6):self.box('wood_hi',xx-dw/2+j*dw/6,yy+side*.03,.24,.025,.018,dh-.07)
   for sx in (-1,1):self.box('wood_hi',xx+sx*(dw/2+.035),yy,.20,.08,.12,dh+.12)
   self.box('wood_hi',xx,yy,.20+dh,dw+.18,.12,.10)
   wx=x+w*.23;ww=min(.63,w*.22);wh=min(.58,h*.32)
   self.box('stone_pale',wx,yy,h*.45,ww+.12,.09,wh+.12)
   self.box('shadow',wx,yy+side*.055,h*.48,ww,.035,wh)
   for j in range(4):self.box('wood',wx-ww*.36+j*ww*.24,yy+side*.075,h*.48,.035,.035,wh)
 def canopy(self,x,y,w,d,h,m):
  ht=max(h,1.65)
  for dx in (-.43,.43):
   for dy in (-.43,.43):self.beam('wood',(x+dx*w,y+dy*d,0),(x+dx*w,y+dy*d,ht),.065,.055,8)
  nx,ny=16,8
  v=[(x-w/2+w*i/nx,y-d/2+d*j/ny,ht+.28*(1-abs(2*j/ny-1))-.10*math.sin(math.pi*i/nx)*math.sin(math.pi*j/ny)) for j in range(ny+1) for i in range(nx+1)]
  self.mesh(m,v,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)])
  for xx in (-w*.49,w*.49):self.beam('wood',(x+xx,y-d*.49,ht),(x+xx,y+d*.49,ht),.035,n=8)
  self.box('wood_hi',x,y,ht*.33,w*.79,d*.63,.09)
 def shore_factor(self,a):
  return 1+.038*math.cos(5*a)+.025*math.sin(9*a)
 def pond(self,f,x,y,w,d,h):
  k=f['kind'];raised=self.zbase>.015
  surface=.035 if raised else -.042
  if k=='C':
   rx=w*.48;ry=d*.48;N=96
   vs=[(x,y,surface)]+[(x+rx*self.shore_factor(a)*math.cos(a),y+ry*self.shore_factor(a)*math.sin(a),surface) for a in [i*math.tau/N for i in range(N)]]
   self.mesh('water',vs,[(0,i+1,(i+1)%N+1) for i in range(N)])
   # actual irregular earthen slope from waterline into contiguous terrain, no raised detached rim.
   ring=[]
   for scale,z in ((.88,surface-.018),(1.02,surface+.005),(1.16,-.005 if not raised else surface+.06)):
    for i in range(N):
     a=i*math.tau/N;r=self.shore_factor(a)*scale
     ring.append((x+rx*r*math.cos(a),y+ry*r*math.sin(a),z))
   self.mesh('stone' if raised else 'earth',ring,[(j*N+i,(j+1)*N+i,(j+1)*N+(i+1)%N,j*N+(i+1)%N) for j in range(2) for i in range(N)])
   for i in range(14):
    aa=i*2.399;rr=self.r.uniform(.94,1.04);xx=x+math.cos(aa)*rx*rr;yy=y+math.sin(aa)*ry*rr
    self.reeds(xx,yy,.38,.27,10)
    if i%3==0:self.rock('stone_dark',xx+.10,yy-.10,.20,.14,.09)
   if w*d>12:
    for i in range(11):
     aa=self.r.random()*math.tau;rr=self.r.uniform(.25,.83);xx=x+math.cos(aa)*rx*.87*rr;yy=y+math.sin(aa)*ry*.87*rr
     rad=self.r.uniform(.12,.24);zz=surface+.012
     v=[(xx,yy,zz)]+[(xx+rad*math.cos(j*math.tau/15+.35),yy+rad*math.sin(j*math.tau/15+.35),zz+.006*math.sin(j)) for j in range(14)]
     self.mesh('leaf2',v,[(0,j,j+1) for j in range(1,14)])
     if i%3==0:
      for j in range(8):
       aa=j*math.tau/8;self.leaf((xx+.055*math.cos(aa),yy+.055*math.sin(aa),zz+.06),.16,.08,'flower',.7)
      self.cyl('flower_gold',xx,yy,zz+.005,.035,.035,.065,12)
  else:
   self.box('water',x,y,surface-.012,w*.995,d*.995,.012)
 def dune(self,x,y,w,d,h):
  nx=25;ny=20;v=[]
  for j in range(ny+1):
   yy=-1+2*j/ny
   for i in range(nx+1):
    xx=-1+2*i/nx
    # asymmetric windward crest, smooth foot blend
    z=max(0,1-xx*xx)**1.5*max(0,1-yy*yy)**1.15*(.7+.3*(xx+1)/2)*max(.40,h)
    v.append((x+xx*w*.5,y+yy*d*.5,z-.012))
  self.mesh('sand',v,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)])
 def feature(self,f,allf,family):
  x=f['x']+f['w']/2-6;y=4-f['y']-f['h']/2;w,d=f['w'],f['h'];h=f['height'];l=f['label'].lower();m=f['material']
  if m=='water' or 'pond surface' in l or 'water body' in l or ('canal' in l and 'house' not in l and 'quay' not in l):self.pond(f,x,y,w,d,h);return
  if 'dune' in l or 'drift' in l or ('ridge' in l and family.startswith('desert')):self.dune(x,y,w,d,h);return
  if ('rock' in l and any(k in l for k in ('mass','face','wall','edge'))) or 'mountain ascent' in l and h>1.2:
   self.rock_mass(m,x,y,w,d,max(.6,h));return
  if 'bank ledge' in l or ('bank' in l and 'step' in l):
   ht=max(.12,h);N=18
   outline=[]
   for j in range(N):
    a=j*math.tau/N
    # squircle-like slab footprint with weathered corners and a shallow angled natural cut.
    xx=math.copysign(abs(math.cos(a))**.65,math.cos(a));yy=math.copysign(abs(math.sin(a))**.65,math.sin(a))
    dr=1+self.r.uniform(-.045,.045);outline.append((x+xx*w*.49*dr,y+yy*d*.49*dr))
   vs=[(xx,yy,z) for z in (0,ht*.8,ht) for xx,yy in outline]
   fs=[tuple(range(N-1,-1,-1)),tuple(2*N+j for j in range(N))]+[(k*N+j,k*N+(j+1)%N,(k+1)*N+(j+1)%N,(k+1)*N+j) for k in range(2) for j in range(N)]
   self.mesh('stone_pale',vs,fs);return
  if 'petal' in l and f['kind']=='C':
   # tapered, softly curved central and surrounding lotus petal platforms.
   ang=math.atan2(y,x) if abs(x)+abs(y)>.2 else 0;nx=14;ny=8;v=[]
   for j in range(ny+1):
    t=j/ny;shape=.25+.75*math.sin(math.pi*t)**.7
    for i in range(nx+1):
     u=-1+2*i/nx;xx=(t-.5)*w;yy=u*d*.5*shape;zz=max(.10,h)+.12*(u*u)+.12*t*t
     v.append((x+xx*math.cos(ang)-yy*math.sin(ang),y+xx*math.sin(ang)+yy*math.cos(ang),zz))
   self.mesh('stone_pale' if m=='stone' else 'light',v,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]);return
  if 'fire ring' in l or 'fire circle' in l or 'diya' in l or 'lamp zone' in l:
   self.lathe('stone_dark',x,y,0,w*.45,d*.45,[(1,0),(1,.13),(.78,.13),(.78,0),(1,0)],16,caps=False)
   for i in range(5):
    a=i*math.tau/5;self.beam('wood',(x+.17*math.cos(a),y+.17*math.sin(a),.04),(x,y,.17),.04,n=6)
   self.lathe('torch',x,y,.10,.08,.065,[(1,0),(.8,.13),(.34,.28),(0,.43)],12);self.lamps.append((x,y,self.zbase+.35,12));return
  super().feature(f,allf,family)
 def build_scene(self,data):
  g=self.ground;fam=data['layout_family']
  # Ground extension, world top continuous under exact family footprints, no cutaway tray.
  self.group='WORLD | continuous terrain'
  feats=data['layout']['features'];water_feats=[f for f in feats if f['material']=='water' or 'pond surface' in f['label'].lower() or 'water body' in f['label'].lower() or ('canal' in f['label'].lower() and not any(k in f['label'].lower() for k in ('house','quay')))]
  nx=96 if water_feats else 54;ny=nx;v=[]
  for j in range(ny+1):
   for i in range(nx+1):
    x=-23+46*i/nx;y=-23+46*j/ny;z=0
    if abs(x)>6.2 or abs(y)>4.2:
     damp=min(1,max(abs(x)-6.2,abs(y)-4.2)/7);z+=damp*(.12*math.sin(.32*x+.15*y)+.07*math.cos(.41*y-.13*x))
    if fam not in ('water_hall',):
     for f in water_feats:
      cx=f['x']+f['w']/2-6;cy=4-f['y']-f['h']/2
      xx=(x-cx)/max(.05,f['w']*.49);yy=(y-cy)/max(.05,f['h']*.49)
      q=math.hypot(xx,yy)/self.shore_factor(math.atan2(yy,xx)) if f['kind']=='C' else max(abs(xx),abs(yy))
      if q<1.08:z=min(z,-.25*max(0,min(1,(1.08-q)/.20)))
    v.append((x,y,z))
  self.mesh(g if g not in ('void','dark') else 'stone_dark' if g=='dark' else 'void',v,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)])
  feats=data['layout']['features'];tops=[];base_by_id={}
  # Exact disjoint planar path/clearing regions; common surfaces must not overlap coplanarly.
  patches=[p for p in feats if p['kind']=='R' and p['height']<=.012 and p['material'] in ('earth','grass','sand','stone') and any(k in p['label'].lower() for k in ('path','ground','route','road','lane','clearing','field','queue','approach','aisle','walk')) and not any(k in p['label'].lower() for k in ('water','wall','rail'))]
  if patches:
   xx0=sorted(set([q for f in patches for q in (f['x'],f['x']+f['w'])]));yy0=sorted(set([q for f in patches for q in (f['y'],f['y']+f['h'])]))
   natural_path=fam in ('forest','tree_rest','pond','pond_crossing','mountain_road','road_shelter','garden','desert','road_camp')
   def subdiv(a):
    res=[]
    for k in range(len(a)-1):
     n=max(1,math.ceil((a[k+1]-a[k])/.34)) if natural_path else 1
     res.extend(a[k]+(a[k+1]-a[k])*j/n for j in range(n))
    return res+[a[-1]]
   xx=subdiv(xx0);yy=subdiv(yy0)
   self.group='WORLD | grounded combined paths';self.zbase=0
   occupied={}
   for i in range(len(xx)-1):
    for j in range(len(yy)-1):
     xm=(xx[i]+xx[i+1])/2;ym=(yy[j]+yy[j+1])/2;inside=[q for q in patches if q['x']<=xm<q['x']+q['w'] and q['y']<=ym<q['y']+q['h']]
     if inside:occupied[(i,j)]=inside[-1]['material']
   def point(i,j):
    x=xx[i];y=yy[j]
    if natural_path:
     around=[(a,b) for a,b in ((i-1,j-1),(i-1,j),(i,j-1),(i,j)) if (a,b) in occupied]
     if 0<len(around)<4:
      # shared vertex irregularity follows outward normal, no cracks between cells.
      cx=sum((xx[a]+xx[a+1])/2 for a,b in around)/len(around);cy=sum((yy[b]+yy[b+1])/2 for a,b in around)/len(around);dx=x-cx;dy=y-cy;norm=max(.001,math.hypot(dx,dy))
      delta=.065*math.sin(5.2*x+2.7*y)+.040*math.cos(8.8*y-2.1*x)
      x+=dx/norm*delta;y+=dy/norm*delta
    return (x-6,4-y,.0008)
   for (i,j),material in occupied.items():
    self.mesh('earth_path' if material=='earth' else material,[point(i,j),point(i,j+1),point(i+1,j+1),point(i+1,j)],[(0,1,2,3)])
  patch_ids={p['id'] for p in patches}
  def supporting(p):
   l=p['label'].lower()
   return any(k in l for k in ('floor','paving','veranda','dais','platform','ledge','plinth','counter','worktable','table','court base','court ground','landing','terrace','round ring')) and not any(k in l for k in ('wall','parapet','safe ledge'))
  def frac(a,b):
   dx=max(0,min(a['x']+a['w'],b['x']+b['w'])-max(a['x'],b['x']));dy=max(0,min(a['y']+a['h'],b['y']+b['h'])-max(a['y'],b['y']))
   return dx*dy/max(.001,b['w']*b['h'])
  for f in sorted(feats,key=lambda p:(not supporting(p),-p['w']*p['h'] if supporting(p) else 0,p['id'])):
   if f['id'] in patch_ids:base_by_id[f['id']]=0;continue
   self.group=f['id']+' '+f['label'];self.zbase=max([z for sup,z in tops if sup['w']*sup['h']>f['w']*f['h']*1.04 and frac(sup,f)>=.82]+[0]);base_by_id[f['id']]=self.zbase;self.feature(f,feats,fam)
   if supporting(f):tops.append((f,self.zbase+max(f['height'],.035)))
  self.group='CONTEXT | continuity-unlocked additions';self.zbase=0
  ind=fam in ('academy_room','ledger','home_room','corridor','infirmary','kitchen','temple','fortress_corridor','fortress_prison','fortress_hidden','throne_hall','final_hall','patala_chamber','patala_passage','city_council','royal','inner_gate','hollow_court','gong','water_hall','temple_passage','ancestral')
  natural=fam in ('pond','pond_crossing','forest','garden','tree_rest','well','mountain_road','mountain_base','road_camp','road_shelter','desert','desert_camp','desert_shrine')
  if not ind:
   # Landscape silhouette, background architecture where canonical environment is built.
   if fam.startswith('desert'):
    for i in range(7):self.dune(-17+i*5.8,11+self.r.uniform(-2,2),8.5,7,self.r.uniform(1.3,3.4))
   elif g not in ('void','dark'):
    for level in range(2):
     nx,ny=76,20;vv=[]
     for j in range(ny+1):
      yy=14+level*8+j*.65
      for i in range(nx+1):
       xx=-35+i*70/nx;crest=(1.2+level*.8)*(1+.32*math.sin(xx*.19+level)+.17*math.cos(xx*.37+.8*level))
       zz=max(0,math.sin(math.pi*j/ny))**1.2*crest
       vv.append((xx,yy,zz-.018))
     self.mesh('farleaf' if level==0 else 'mountain',vv,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)])
    if not natural:
     village=fam in ('village_lane','village_hut','market','registration','village_square','testing','home','test_dais','archery','race','ring','pavilion')
     if village:
      for i,(x,y) in enumerate([(-7.7,6.6),(7.8,6.5),(-3.9,7.4),(4.5,8.35),(-1.95,12.0)]):
       self.house('plaster',x+self.r.uniform(-.3,.3),y,self.r.uniform(2.5,3.7),self.r.uniform(2.1,2.8),self.r.uniform(1.75,2.25))
      # adjacent-yard low fencing and margin plants leave the canonical lane itself open.
      for sign in (-1,1):
       for j in range(7):
        xx=sign*(3.2+j*.53);yy=5.2+self.r.uniform(-.06,.06)
        self.beam('wood',(xx,yy,0),(xx,yy,.65+self.r.uniform(-.10,.10)),.035,.03,7)
       self.beam('wood',(sign*3.2,5.2,.35),(sign*6.6,5.2,.33),.035,n=7)
      for xx,yy in [(-5.9,.8),(5.8,2.5),(-4.6,4.1),(4.9,-3.6)]:self.reeds(xx,yy,.42,.38,11)
     elif fam in ('academy_gate','academy_court','archery_terrace','observatory','watchtower','balcony'):
      for xx in (-7.2,7.2):
       self.wall('stone',xx,5.6,4.8,.35,2.5);self.box('stone_pale',xx,5.6,2.48,5.0,.47,.18)
       for j in range(4):self.column('stone',xx-1.7+j*1.13,5.35,.42,.42,2.48)
     else:
      for i,(x,y) in enumerate([(-7.7,6.6),(7.8,6.5)]):self.house('plaster',x,y,self.r.uniform(2.6,3.8),2.6,2.0)
    for i,(x,y) in enumerate([(-7.4,5.0),(6.9,5.1),(-5.8,8.1),(5.4,8.6)]):
     self.tree(x+self.r.uniform(-.6,.6),y+self.r.uniform(-.8,1.3),self.r.uniform(2.7,4.0),self.r.uniform(2.4,3.2),self.r.uniform(3.2,4.6))
    if natural:
     for x,y in [(-6.9,5.4),(-2.5,7.1),(2.3,6.5),(7.7,7.4)]:self.tree(x+self.r.uniform(-.5,.5),y+self.r.uniform(-.5,.5),self.r.uniform(2.7,3.8),2.8,self.r.uniform(3.2,4.7))
    for x in (-6.1,6.1):self.reeds(x,-.8,.55,3.8,32)
   elif g=='void':
    for i in range(7):self.blob('mountain',-22+i*7.5,19,-.9,6,8,self.r.uniform(2.3,5.8),n=22,rings=9,rough=.04)
   else:
    for i in range(6):self.rock_mass('dark',-16+i*6.3,10,4.8,3.8,4.0)
  if fam in ('home','kitchen','home_room'):
   # Roof/facing cues specific to domestic sets, no movement of plan features.
   back=next((f for f in feats if 'wall' in f['label'].lower() and f['w']>3),None)
   if back:
    wx=back['x']+back['w']/2-6;wy=4-back['y']-back['h']/2;ww=back['w'];hh=max(2.1,back['height'])
    if fam=='home':
     for sign in (-1,1):self.column('wood',wx+sign*ww*.40,wy-2.1,.24,.24,hh)
     self.box('wood',wx,wy-2.1,hh-.1,ww*.89,.24,.18)
     self.roof(wx,wy-1.05,hh+.07,ww*.99,2.6,.52,'tile')
     for x in (wx-ww*.27,wx+ww*.26):
      self.box('wood_hi',x,wy-.26,1.11,.58,.075,.59)
      self.box('shadow',x,wy-.33,1.17,.48,.035,.47)
      for j in range(3):self.box('wood',x-.16+j*.16,wy-.35,1.17,.035,.035,.47)
    else:
     # visible timber ceiling edge and modest roof shelter behind authored room.
     self.box('wood',wx,wy-.16,hh-.08,ww,.24,.18)
     for j in range(max(2,int(ww/.85))):
      xx=wx-ww/2+(j+.5)*ww/max(2,int(ww/.85));self.box('wood_hi',xx,wy-.47,hh,.10,.80,.09)
  if ind or fam in ('temple_court','temple_steps','academy_gate','academy_court','pavilion'):
   # architecture enclosure rear continuation only, not filling authored door openings.
   if ind and not any('back wall' in f['label'].lower() or 'rear' in f['label'].lower() for f in feats):
    self.wall('dark' if g=='dark' else 'plaster',0,4.35,11.4,.26,2.85)
   if fam in ('temple','royal','throne_hall','city_council','academy_court','pavilion','ancestral'):
    posts=[f for f in feats if 'pillar' in f['label'].lower() or 'post' in f['label'].lower()]
    if len(posts)>=2:
     # lintel over columns, actual top clearance based on authored post tops.
     byrow=defaultdict(list)
     for p in posts:byrow[round(p['y']+p['h']/2,1)].append(p)
     for y,ps in byrow.items():
      if len(ps)<2:continue
      a=min(p['x'] for p in ps)-6;b=max(p['x']+p['w'] for p in ps)-6;z=min(p['height']+base_by_id.get(p['id'],0) for p in ps)
      self.box('stone_pale' if g!='dark' else 'dark',(a+b)/2,4-y,z,.92*(b-a)+.24,.46,.24)
    # A coherent mandapam/hall structure: supported stone roof and cornice above the post grid.
    if len(posts)>=4 and fam in ('temple','royal','throne_hall','city_council','ancestral'):
     x0=min(p['x'] for p in posts)-6;x1=max(p['x']+p['w'] for p in posts)-6;y0=4-max(p['y']+p['h'] for p in posts);y1=4-min(p['y'] for p in posts)
     z=max(p['height']+base_by_id.get(p['id'],0) for p in posts);ww=x1-x0+0.62;dd=y1-y0+.58
     mk='stone_dark' if g=='dark' else 'stone'
     for xx in (x0+.20,x1-.20):self.box(mk,xx,(y0+y1)/2,z,.39,dd,.23)
     self.box(mk,(x0+x1)/2,(y0+y1)/2,z+.23,ww,dd,.20)
     self.box('stone_pale' if g!='dark' else 'dark',(x0+x1)/2,(y0+y1)/2,z+.43,ww+.21,dd+.20,.13)
     self.box(mk,(x0+x1)/2,(y0+y1)/2,z+.56,ww-.34,dd-.25,.17)
     rwall=next((f for f in feats if 'rear' in f['label'].lower() and 'wall' in f['label'].lower()),None)
     if rwall:
      rt=rwall['height']+base_by_id.get(rwall['id'],0);gap=z+.23-rt
      if gap>.045:self.box('dark' if g=='dark' else 'stone',rwall['x']+rwall['w']/2-6,4-rwall['y']-rwall['h']/2,rt,rwall['w'],rwall['h'],gap)
     # Fine carved running beam rhythm at the eaves; not a floating unsupported decoration.
     for j in range(max(4,int(ww/.62))):
      xx=x0+.10+j*ww/max(4,int(ww/.62))
      if xx<x1+.15:self.box('stone_pale' if g!='dark' else 'stone_dark',xx,y0-.16,z+.24,.22,.12,.18)
    if fam in ('temple','ancestral','temple_court','temple_steps'):
     for xx in (-6.6,6.6):
      self.wall('stone',xx,4.8,2.4,.30,1.6)
     for xx,yy in [(-6.1,6.0),(6.7,6.8)]:self.tree(xx,yy,2.9,2.6,3.7)
    # Deep architectural frieze above back wall without obstructing existing column route.
    if fam in ('temple','royal','throne_hall','city_council','ancestral'):
     for j in range(14):
      x=-4.6+j*.68;self.box('stone_pale' if g!='dark' else 'stone_dark',x,3.87,2.25,.47,.08,.12)
     if fam in ('royal','throne_hall'):
      # ceremonial textile at back, distinct material and dark/light rhythm.
      for i in (-1,1):self.box('redcloth' if g!='dark' else 'bluecloth',i*3.25,3.65,.55,.85,.035,1.65)
   if g=='dark' or fam in ('temple','temple_passage','patala_chamber','royal','throne_hall'):
    for side in (-1,1):
     x=side*4.8;y=2.7;self.beam('wood',(x,y,.72),(x,y,1.45),.04,.036,8)
     self.lathe('torch',x,y,1.42,.10,.08,[(1,0),(.66,.19),(0,.40)],12)
     self.lamps.append((x,y,1.70,20))
 def emit(self):
  mats={k:mat(k) for k in {k.split(' | ')[-1] for k in self.d}}
  for key,(v,f) in self.d.items():
   material=key.split(' | ')[-1];mesh=bpy.data.meshes.new(key);mesh.from_pydata(v,[],f);mesh.update();o=bpy.data.objects.new(key,mesh);bpy.context.collection.objects.link(o);mesh.materials.append(mats[material])
   if material.startswith('leaf') or material in ('sand','mountain','grass','water','farleaf','tree'):
    for p in mesh.polygons:p.use_smooth=True
   # thin architectural edge optical highlights, no topology modifications to canonical source.
   if material in ('plaster','stone','stone_dark','wood','wood_hi','brick') and 'WORLD' not in key and len(v)<20000:
    mod=o.modifiers.new('Subtle edge roll','BEVEL');mod.width=.012;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.6
  return mats
 def export_preview_mesh(self,path,data):
  # same Blender-source base mesh, Three.js preview omits non-destructive bevel shading.
  arr=[]
  for key,(v,f) in self.d.items():
   k=key.split(' | ')[-1];tri=[]
   for q in f:
    for i in range(1,len(q)-1):tri.extend((q[0],q[i],q[i+1]))
   arr.append({'group':key,'material':k,'color':[round(x,4) for x in col(COLOR.get(k,COLOR['stone'])[1])[:3]],'vertices_mm':[round(x*1000) for xyz in v for x in xyz],'indices':tri})
  path.write_text(json.dumps({'occurrence':data['place_sheet_id'],'family':data['layout_family'],'status':'CINEMATIC_FAMILY_CANDIDATE_UNAPPROVED','meshes':arr},separators=(',',':')))
def clear():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 for grp in [bpy.data.meshes,bpy.data.materials,bpy.data.cameras,bpy.data.lights,bpy.data.worlds]:
  for d in list(grp):
   if d.users==0:grp.remove(d)
def light(name,kind,loc,energy,color,target=None,size=None):
 d=bpy.data.lights.new(name,kind);d.energy=energy;d.color=color
 if size is not None:
  if kind=='AREA':d.size=size
  elif kind=='SUN':d.angle=size
  else:d.shadow_soft_size=size
 o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc
 if target is not None:o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 return o
def render(data):
 key=data['layout_family'];out=OUT/key;out.mkdir(exist_ok=True);start=time.monotonic()
 renderer_sha=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
 if (out/'Hero.png').exists() and (out/'Family.blend').exists() and (out/'QA.json').exists():
  prior=json.loads((out/'QA.json').read_text())
  if prior.get('renderer_sha256')==renderer_sha and prior.get('actual_render_sha256')==hashlib.sha256((out/'Hero.png').read_bytes()).hexdigest():return
 clear();sc=bpy.context.scene
 seed=int(hashlib.sha256(key.encode()).hexdigest()[:8],16);m=Cinema(seed,data.get('canonical_time_variant',''),data['layout']['ground']);m.build_scene(data);m.emit()
 t=data.get('canonical_time_variant','').lower();night=any(z in t for z in ('night','midnight','darkness','predawn')) or data['layout']['ground']=='dark'
 dusk=any(z in t for z in ('dawn','dusk','sunset','evening','twilight')) and not night
 # readable atmospheric lighting. No heavy bloom, sharpening, or black frame to hide geometry.
 sc.world=bpy.data.worlds.new('Family sky');sc.world.use_nodes=True;n=sc.world.node_tree.nodes;l=sc.world.node_tree.links;n.clear()
 world_out=n.new('ShaderNodeOutputWorld');tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Normal'],sep.inputs[0])
 # Camera sky and illumination separated; readable hue horizon to zenith.
 mp=n.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=-.10;mp.inputs['From Max'].default_value=.85;l.new(sep.outputs['Z'],mp.inputs['Value'])
 rr=n.new('ShaderNodeValToRGB');rr.color_ramp.elements[0].color=col('#253752' if night else '#d7c6a2' if dusk else '#bdd5e0');rr.color_ramp.elements[1].color=col('#101d36' if night else '#7894b0' if dusk else '#7399c4');l.new(mp.outputs['Result'],rr.inputs[0])
 camera_bg=n.new('ShaderNodeBackground');l.new(rr.outputs['Color'],camera_bg.inputs['Color']);camera_bg.inputs['Strength'].default_value=.85 if night else 1.
 ambient=n.new('ShaderNodeBackground');ambient.inputs['Color'].default_value=(.15,.22,.36,1) if night else (.43,.54,.70,1);ambient.inputs['Strength'].default_value=.30 if night else .48
 path=n.new('ShaderNodeLightPath');mix=n.new('ShaderNodeMixShader');l.new(path.outputs['Is Camera Ray'],mix.inputs[0]);l.new(ambient.outputs[0],mix.inputs[1]);l.new(camera_bg.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],world_out.inputs[0])
 if night:
  light('Moon key','AREA',(-5,-5,10),950,(.67,.78,1), (0,1,0),7)
  light('Warm reflected practical fill','AREA',(5,-2,4),130,(1,.69,.40),(0,0,.5),4)
  if key in ('temple','ancestral','throne_hall','royal','city_council','fortress_hidden','patala_chamber'):
   light('Motivated sanctuary/practical fill','AREA',(0,-1.8,2.0),85,(1,.77,.51),(0,1.3,.75),2.1)
 else:
  light('Sun key','SUN',(-6,-4,10),2.5 if not dusk else 1.8,(1,.90,.74) if not dusk else (1,.73,.48),(0,1,0),math.radians(7))
  light('Cool open sky','AREA',(5,-5,7),170,(.72,.85,1),(0,1,0),6)
  light('Soft bounce','AREA',(-4,2,3),60,(1,.89,.73),(0,0,1),4)
 for x,y,z,e in m.lamps:light('Local practical | scene proposal','POINT',(x,y,z),e,(1,.44,.12),size=.23)
 # Purposeful hero camera at human-ish eye level; no isometric composition.
 fam=key
 if fam in ('village_lane','village_hut'):
  loc=(.1,-8.75,2.01);target=(0,.55,1.10);lens=32
 elif fam in ('forest','garden','pond','pond_crossing','desert','desert_camp','mountain_road','tree_rest','road_shelter','road_camp'):
  loc=(2.2,-8.15,2.06);target=(0,.7,.94 if fam in ('pond','pond_crossing') else 1.1);lens=33
 elif fam in ('corridor','fortress_corridor','temple_passage','patala_passage','fortress_prison','inner_gate','fortress_hidden'):
  loc=(0,-7.8,1.87);target=(0,.8,1.20);lens=34
 elif fam in ('royal','throne_hall','city_council','temple','ancestral','academy_court','hollow_court','final_hall','temple_court'):
  loc=(1.45,-9.4,2.12);target=(0,.95,1.55);lens=31
 elif fam in ('home','home_room','kitchen','ledger','academy_room','infirmary','village_hut'):
  loc=(2.8,-7.0,1.95);target=(0,.65,1.03);lens=35
 elif fam in ('lotus_court','lotus_stairs','domains','summit','tower','observatory','city_bridge','ledge','patala_chamber','patala_gate'):
  loc=(3.7,-8.1,2.60);target=(0,.6,1.0);lens=34
 else:loc=(3.4,-9,2.25);target=(0,.55,1.0);lens=32
 cam=bpy.data.objects.new('Hero perspective',bpy.data.cameras.new('Hero perspective'));bpy.context.collection.objects.link(cam);cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;sc.camera=cam
 sc.view_settings.view_transform='AgX'
 try:sc.view_settings.look='AgX - Medium High Contrast'
 except:pass
 sc.view_settings.exposure=.15 if night else 0
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(os.environ.get('CZ_SAMPLES','12'));sc.cycles.use_denoising=True
 sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.adaptive_threshold=.085;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
 sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=int(os.environ.get('CZ_X','640'));sc.render.resolution_y=int(os.environ.get('CZ_Y','400'));sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=34
 sc.render.filepath=str(out/'Hero.png')
 m.export_preview_mesh(out/'ThreeMesh.json',data)
 # Save source before render; recovery can run exact source if computation interrupted.
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'Family.blend'),compress=True)
 bpy.ops.render.render(write_still=True)
 record={'family':key,'renderer_sha256':renderer_sha,'representative_occurrence':data['place_sheet_id'],'canonical_location':data['canonical_location'],'source_sha256':hashlib.sha256((INPUT/(data['place_sheet_id']+'_Place.json')).read_bytes()).hexdigest(),'camera':{'location':loc,'target':target,'lens':lens},'night_proposal':night,'dusk_proposal':dusk,'group_count':len(m.d),'vertices':sum(len(v) for v,f in m.d.values()),'actual_render_sha256':hashlib.sha256((out/'Hero.png').read_bytes()).hexdigest(),'state':'CINEMATIC_FAMILY_CANDIDATE_UNAPPROVED','render_seconds':round(time.monotonic()-start,2)}
 (out/'QA.json').write_text(json.dumps(record,indent=2))
 print('FAMILY_RENDERED',key,record['representative_occurrence'],record['vertices'],'seconds',record['render_seconds'],flush=True)
if __name__=='__main__':
 rows=defaultdict(list)
 for p in sorted(INPUT.glob('*_Place.json')):
  d=json.loads(p.read_text())
  if not d.get('native_source'):rows[d['layout_family']].append(d)
 keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sorted(rows)
 for k in keys:
  d=next((v for v in rows[k] if not v['canonical_time_variant'].startswith('Not specified')),rows[k][0])
  try:render(d)
  except Exception as exc:
   import traceback
   print('FAMILY_FAILED',k,repr(exc),flush=True);traceback.print_exc()
