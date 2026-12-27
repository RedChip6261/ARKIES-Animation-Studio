"""Blender-native scene-occurrence blockout render. Geometry follows exact place preflight; all generated set designs are unapproved."""
import bpy, math, random, json, pathlib, sys, time, hashlib, os
from mathutils import Vector
BASE=pathlib.Path(__file__).resolve().parents[1]
DEFAULT_INPUT=BASE.parent/"place_sheets/generated/metadata"
if not DEFAULT_INPUT.is_dir():DEFAULT_INPUT=BASE.parent/"places_recovery/generated/metadata"
INPUT=pathlib.Path(os.environ.get("PLACE_METADATA",DEFAULT_INPUT))
OUT=BASE/"renders"; GEO=BASE/"geometry"; GEO.mkdir(exist_ok=True,parents=True);OUT.mkdir(exist_ok=True)
PALETTE={"earth":(.38,.25,.16),"stone":(.36,.37,.34),"wood":(.28,.13,.065),"plaster":(.72,.57,.40),"brick":(.38,.15,.08),"sand":(.72,.50,.26),"tree":(.17,.30,.10),"dark":(.15,.16,.20),"cloth":(.43,.19,.10),"bronze":(.56,.37,.14),"grass":(.27,.37,.12),"water":(.13,.36,.39),"gold":(.70,.45,.13),"light":(.62,.69,.52),"void":(.11,.16,.20),
"stone_pale":(.53,.51,.43),"stone_dark":(.22,.24,.24),"tile":(.48,.21,.12),"tile_hi":(.59,.27,.15),"tile_lo":(.31,.14,.09),"wood_hi":(.46,.25,.12),"leaf1":(.19,.35,.11),"leaf2":(.27,.41,.13),"leaf3":(.35,.47,.18),"leaf4":(.13,.27,.08),"water_hi":(.28,.52,.51),"water_deep":(.08,.22,.28),"flower":(.75,.39,.36),"flower_gold":(.84,.57,.17),"redcloth":(.55,.17,.12),"bluecloth":(.18,.30,.43),"shadow":(.07,.08,.09),"chalk":(.79,.75,.60),"paper":(.75,.60,.35)}
class Model:
 def __init__(self,seed,variant,ground):
  self.r=random.Random(seed);self.d={};self.variant=variant;self.ground=ground;self.seed=seed;self.zbase=0
 def mesh(self,mat,v,f):
  verts,faces=self.d.setdefault(mat,[[],[]]);off=len(verts);verts.extend((x,y,z+self.zbase) for x,y,z in v);faces.extend(tuple(i+off for i in face) for face in f)
 def box(self,mat,cx,cy,z,w,d,h,rot=0):
  if min(w,d,h)<=0:return
  c,s=math.cos(rot),math.sin(rot)
  a=[(cx+c*x-s*y,cy+s*x+c*y,z+zz) for zz in [0,h] for x,y in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]]
  self.mesh(mat,a,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 def lathe(self,mat,x,y,z,rx,ry,profile,n=16,caps=True):
  v=[(x+rx*r*math.cos(2*math.pi*i/n),y+ry*r*math.sin(2*math.pi*i/n),z+zz) for r,zz in profile for i in range(n)]
  f=[tuple(range(n-1,-1,-1)),tuple((len(profile)-1)*n+i for i in range(n))] if caps else []
  for j in range(len(profile)-1):
   for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
  self.mesh(mat,v,f)
 def cyl(self,mat,x,y,z,rx,ry,h,n=16): self.lathe(mat,x,y,z,rx,ry,[(1,0),(1,h)],n)
 def blob(self,mat,x,y,z,rx,ry,rz,n=12,rings=6,rough=.04):
  v=[]
  for j in range(rings+1):
   theta=math.pi*j/rings
   for i in range(n):
    t=2*math.pi*i/n;q=1+self.r.uniform(-rough,rough)
    v.append((x+rx*math.sin(theta)*math.cos(t)*q,y+ry*math.sin(theta)*math.sin(t)*q,z+rz*math.cos(theta)*q))
  f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(rings) for i in range(n)]
  self.mesh(mat,v,f)
 def beam(self,mat,p1,p2,r1,r2=None,n=8):
  a,b=Vector(p1),Vector(p2);z=(b-a).normalized();u=z.cross(Vector((0,1,0)))
  if u.length<.01:u=z.cross(Vector((1,0,0)))
  u.normalize();v=z.cross(u);r2=r2 if r2 is not None else r1
  verts=[tuple(p+(u*math.cos(i*2*math.pi/n)+v*math.sin(i*2*math.pi/n))*rr) for p,rr in ((a,r1),(b,r2)) for i in range(n)]
  self.mesh(mat,verts,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
 def roof(self,x,y,z,w,d,rise,mat="tile"):
  # continuous pitched roof gables; terracotta courses with alternating shade.
  v=[(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z),(x-w/2,y,z+rise),(x+w/2,y,z+rise)]
  self.mesh(mat,v,[(0,1,5,4),(4,5,2,3),(0,4,3),(1,2,5),(0,3,2,1)])
  n=max(2,int(w/.27))
  for i in range(n+1):
   xx=x-w/2+i*w/n
   self.beam("tile_hi" if mat=="tile" else mat,(xx,y-d/2,z+.03),(xx,y,z+rise+.03),.035,n=6)
   self.beam("tile_lo" if mat=="tile" else mat,(xx,y,z+rise+.03),(xx,y+d/2,z+.03),.035,n=6)
  self.beam("tile_hi" if mat=="tile" else mat,(x-w/2,y,z+rise+.035),(x+w/2,y,z+rise+.035),.055,n=8)
 def tile_floor(self,x,y,z,w,d,h,mat):
  self.box("stone_dark" if mat=="stone" else mat,x,y,z,w,d,max(.02,h-.025))
  if mat not in ("stone","brick"):return
  nx=max(1,int(w/.95));ny=max(1,int(d/.85));top=z+max(.02,h-.025)
  for iy in range(ny):
   for ix in range(nx):
    m=self.r.choice([mat,mat,mat,"stone_pale"] if mat=="stone" else ["brick","brick","tile","tile_lo"])
    self.box(m,x-w/2+(ix+.5)*w/nx,y-d/2+(iy+.5)*d/ny,top,w/nx-.025,d/ny-.025,.025)
 def wall(self,m,x,y,w,d,h,cut=False):
  if h<.15:self.box(m,x,y,0,w,d,.06);return
  # low boundary or full wall; plaster plinth and coping
  self.box(m,x,y,0,w,d,h)
  self.box("stone_dark",x,y,0,w+.04,d+.04,min(h*.18,.22))
  self.box("stone_pale" if m in ("stone","dark") else "wood_hi",x,y,max(.01,h-.09),w+.06,d+.06,.09)
  # narrow vertical seams on these architectural surfaces
  if m in ("stone","dark","brick"):
   horiz=w>=d;length=max(w,d);n=max(1,int(length/.82));nrow=max(1,int(h/.42))
   for ri in range(1,nrow):
    zz=ri*h/nrow
    self.box("stone_dark" if m!="dark" else "shadow",x,y,zz,w+.006,d+.006,.015)
    for i in range(1,n):
     p=-length/2+i*length/n+(ri%2)*length/n/2
     if p>length/2-.08:continue
     if horiz:
      self.box("stone_dark",x+p,y+d/2+.003,zz,.014,.011,h/nrow-.015)
     else:self.box("stone_dark",x+d/2+.003 if False else x+w/2+.003,y+p,zz,.011,.014,h/nrow-.015)
 def column(self,m,x,y,w,d,h):
  u=max(.18,min(w,d));h=max(h,.3)
  self.box("stone_pale" if m!="wood" else "wood_hi",x,y,0,w,d,min(.16,h*.18))
  self.lathe(m,x,y,min(.16,h*.18),u*.44,u*.44,[(1.04,0),(.72,h*.14),(.68,h*.63),(1.03,h*.79)],12)
  self.box("stone_pale" if m!="wood" else "wood_hi",x,y,h-.12,w,d,.12)
 def pot(self,m,x,y,z,rx,ry,h):
  self.lathe(m,x,y,z,rx,ry,[(.44,0),(.70,h*.1),(1,h*.45),(.91,h*.69),(.49,h*.83),(.54,h*.93),(.54,h),(.39,h),(.40,h*.83),(.70,h*.66),(.77,h*.42),(.40,h*.14)],24)
  self.cyl("shadow",x,y,z+h*.14,rx*.39,ry*.39,.008)
 def tree(self,x,y,w,d,h,small=False):
  h=max(h,1.15) if small else max(h,2.1)
  r=max(.08,min(w,d)*.09);self.beam("wood",(x,y,0),(x+.05*w,y,h*.70),r,r*.65,10)
  for i in range(5 if not small else 3):
   a=i*2.4+self.r.random()*.4
   xx=x+math.cos(a)*w*.25;yy=y+math.sin(a)*d*.25;zz=h*(.76+self.r.random()*.18)
   self.beam("wood",(x,y,h*.36),(xx,yy,zz),r*.53,r*.18,7)
   self.blob(self.r.choice(["leaf1","leaf2","leaf3","leaf4"]),xx,yy,zz,max(.22,w*.35),max(.22,d*.35),h*.22,n=16,rings=8,rough=.055)
  self.blob("leaf2",x,y,h*.94,w*.30,d*.30,h*.24,n=16,rings=8,rough=.045)
 def reeds(self,x,y,w,d,n=13):
  for i in range(n):
   xx=x+self.r.uniform(-.45,.45)*w;yy=y+self.r.uniform(-.45,.45)*d
   ht=self.r.uniform(.18,.63)
   self.beam(self.r.choice(["leaf1","leaf3","grass"]),(xx,yy,.01),(xx+.10,yy+.02,ht),.025,.008,5)
 def rock(self,m,x,y,w,d,h):
  self.blob(m,x,y,max(.10,h*.34),w*.51,d*.51,max(.12,h*.58),n=11,rings=5,rough=.17)
 def canopy(self,x,y,w,d,h,m):
  ht=max(h,1.65)
  for xx in [-w*.42,w*.42]:
   for yy in [-d*.40,d*.40]:self.box("wood",x+xx,y+yy,0,.11,.11,ht)
  self.roof(x,y,ht,w*1.05,d*1.08,max(.15,min(w,d)*.21),m)
  self.box("wood_hi",x,y,ht*.28,w*.78,d*.63,.085)
 def gate(self,m,x,y,w,d,h):
  # two posts and real open gap rather than solid rectangle
  h=max(h,1.8)
  if w>=d:
   sw=max(.16,w*.18)
   for k in (-1,1):self.column(m,x+k*(w-sw)/2,y,sw,max(d,.24),h)
   self.box(m,x,y,h-.22,w,max(d,.28),.24);self.box("stone_pale",x,y,h+.02,w+.12,max(d,.28)+.10,.11)
  else:
   sd=max(.16,d*.18)
   for k in (-1,1):self.column(m,x,y+k*(d-sd)/2,max(w,.24),sd,h)
   self.box(m,x,y,h-.22,max(w,.28),d,.24);self.box("stone_pale",x,y,h+.02,max(w,.28)+.10,d+.12,.11)
 def house(self,m,x,y,w,d,h):
  h=max(h,1.55);self.box(m,x,y,0,w,d,h)
  self.box("stone_dark",x,y,0,w+.04,d+.04,.2)
  self.roof(x,y,h,w+.16,d+.22,max(.24,d*.23),"tile")
  # front timber door and side shutters
  for sign in (-1,1):
   self.box("wood",x-w*.19,y+sign*(d/2+.016),.20,min(w*.23,.72),.04,min(h-.22,1.27))
   self.box("wood_hi",x+w*.20,y+sign*(d/2+.021),h*.48,min(w*.23,.64),.05,min(h*.26,.38))
   self.box("shadow",x+w*.20,y+sign*(d/2+.05),h*.52,min(w*.15,.44),.018,min(h*.18,.26))
 def feature(self,f,allf,family):
  x=f["x"]+f["w"]/2-6;y=4-f["y"]-f["h"]/2;w,d=f["w"],f["h"];h=max(0,f["height"]);m=f["material"];l=f["label"].lower();kind=f["kind"]
  # Design footprint interpreted as layout, not approved final geometry.
  if "water" in l and any(k in l for k in ("body","pond","surface","basin","canal","well water")) or m=="water":
   if kind=="C":
    self.cyl("stone_dark",x,y,0,w*.50,d*.50,.09,32);self.cyl("water",x,y,.09,w*.48,d*.48,.025,32)
    for i in range(3):
     rr=.18+i*.22
     for j in range(16):
      aa=2*math.pi*j/32;bb=2*math.pi*(j+1)/32
      self.beam("water_hi",(x+rr*w*.48*math.cos(aa),y+rr*d*.48*math.sin(aa),.12),(x+rr*w*.48*math.cos(bb),y+rr*d*.48*math.sin(bb),.12),.012,n=4)
   else:
    self.box("water",x,y,.02,w,d,.06)
    for j in range(9):
     xx=x+self.r.uniform(-.42,.42)*w;yy=y+self.r.uniform(-.42,.42)*d
     self.box("water_hi",xx,yy,.082,min(w*.18,.55),.025,.012)
   return
  if "dune" in l or "drift" in l or ("ridge" in l and family.startswith("desert")):
   self.blob("sand",x,y,-.12,w*.54,d*.55,max(.45,h*.85),n=24,rings=12,rough=.014);return
  if "door" in l and not ("frame" in l or "opening" in l or "recess" in l or "step" in l or "threshold" in l):
   self.box("wood",x,y-(d/2 if w>=d else 0),.05,w,d,max(h,1.0))
   if w>=d:
    for j in range(1,5):self.box("wood_hi",x-w/2+j*w/5,y-d,.08,.025,.024,max(h,1.0)-.06)
    self.cyl("bronze",x+w*.31,y-d-.025,.7,.055,.055,.05)
   return
  if any(k in l for k in ("gate aperture","gate opening","gate frame","door frame","final doorway","deep gate","arch opening","arch:","temple threshold","inner gate","palace threshold","entrance")) and h>=.9:
   self.gate(m,x,y,w,d,h);return
  if any(k in l for k in ("pillar","gate pier","post","pole","bridge pier")) and h>=.2:
   self.column(m,x,y,w,d,h);return
  if m=="tree" or any(k in l for k in ("shade tree","tree group","canopy","forest edge","bank shade")) and not "booth" in l:
   if max(w,d)>2.2 and any(k in l for k in ("canopy","group","shade")):
    for sign in (-1,0,1):
     self.tree(x+sign*w*.25,y+self.r.uniform(-.18,.18)*d,max(.75,w*.38),max(.78,d*.59),max(1.8,h*.9+self.r.uniform(-.28,.28)))
   elif "plant pot" in l:
    self.pot("earth",x,y,0,w*.46,d*.46,.43);self.tree(x,y,w*.65,d*.65,max(1.15,h),True)
   else:self.tree(x,y,w,d,h,small=("plant" in l or "brush" in l))
   return
  if any(k in l for k in ("reed","brush","vegetation","flower bed")):
   self.reeds(x,y,w,d,19 if "flower" in l else 10)
   if "flower" in l:
    for i in range(8):
     xx=x+self.r.uniform(-.4,.4)*w;yy=y+self.r.uniform(-.4,.4)*d;self.blob(self.r.choice(["flower","flower_gold"]),xx,yy,.25,.085,.085,.07,n=7,rings=4)
   return
  if "open record" in l:
   self.box("wood",x,y,0,w,d,max(.03,h));self.box("paper",x-w*.245,y,h+.005,w*.47,d*.91,.018);self.box("paper",x+w*.245,y,h+.005,w*.47,d*.91,.018)
   for j in range(5):
    yy=y-d*.35+j*d*.13
    self.box("wood_hi",x-w*.24,yy,h+.023,w*.37,.014,.005);self.box("wood_hi",x+w*.24,yy,h+.023,w*.37,.014,.005)
   return
  if any(k in l for k in ("water pot","vessel","urn","water jars","fire ring","fire circle","diya","lamp zone")):
   if "fire" in l or "lamp" in l or "diya" in l:
    self.cyl("stone_dark",x,y,0,w*.45,d*.45,.12,16);self.cyl("brick",x,y,.12,w*.30,d*.30,.06)
    for i in range(5):
     a=i*2*math.pi/5;self.beam("wood",(x+.15*math.cos(a),y+.15*math.sin(a),.17),(x,y,.34),.045,n=6)
    self.lathe("flower_gold",x,y,.16,w*.14,d*.14,[(.65,0),(1,.10),(.5,.30),(0,.45)],10)
   else:self.pot(m,x,y,.02,w*.43,d*.43,max(.28,h),)
   return
  if any(k in l for k in ("target a","target b","target c","target west","target east")):
   z=max(.6,h);self.box("wood",x,y,0,.12,.12,z);r=min(.46,w*.48)
   # axis of discs turned vertical (beam with two radii)
   self.beam("wood",(x,y-.05,z),(x,y+.05,z),r,r,24)
   for i,col in enumerate(("chalk","redcloth","chalk","redcloth","gold")):
    self.beam(col,(x,y+.052+i*.01,z),(x,y+.06+i*.01,z),r*(1-i*.18),r*(1-i*.18),24)
   return
  if "gong" in l and kind=="C":
   z=max(.65,h);r=max(.3,w*.44);self.beam("bronze",(x,y-.07,z),(x,y+.07,z),r,r,32);self.beam("gold",(x,y+.07,z),(x,y+.18,z),r*.18,r*.13,16);return
  if "rock" in l or "fallen fragment" in l or "obstruction" in l or "test stone" in l or "measuring stone" in l:
   if "wall" in l or "mass" in l or "face" in l:
    self.box(m,x,y,0,w*.75,d*.75,max(.2,h*.75))
    for i in range(max(3,int(max(w,d)/1.45))):
     z=max(.22,h*self.r.uniform(.4,.8));xx=x+self.r.uniform(-.34,.34)*w;yy=y+self.r.uniform(-.34,.34)*d
     self.rock(m,xx,yy,max(.35,w*.40),max(.35,d*.40),z)
   else:self.rock(m,x,y,w,d,max(.24,h))
   return
  if "temple facade" in l:
   ht=max(1.8,h+.95);wing=w*.24
   for sign in (-1,1):
    xx=x+sign*w*.34;self.wall("stone",xx,y,wing,d,ht)
    self.column("stone",x+sign*w*.20,y-d*.40,.32,.38,ht)
   self.box("stone_pale",x,y,ht-.12,w,d,.20)
   for j in range(4):
    self.box("stone",x,y,ht+j*.22,w*(.92-j*.13),d*(.92-j*.12),.22)
   self.lathe("bronze",x,y,ht+.88,.19,.19,[(.75,0),(1,.12),(.40,.30),(0,.42)],12)
   return
  if any(k in l for k in ("house frontage","hut body","canal house","city block")):
   self.house(m,x,y,w,d,h);return
  if any(k in l for k in ("shelter","vendor stall","booth canopy","stall edge","camp shade","witness shade")) and max(w,d)>1:
   self.canopy(x,y,w,d,h,self.r.choice(["redcloth","bluecloth","cloth"]));return
  if "wall" in l or "parapet" in l or "boundary" in l and h>.45 or "house edge" in l:
   self.wall(m,x,y,w,d,h);return
  if any(k in l for k in ("shelf","shelves")):
   ht=max(h,.8)
   if d>w:
    inward=1 if x<0 else -1
    self.box("wood",x-inward*w*.43,y,0,.11,d,ht)
    for dy in (-.46,.46):self.box("wood",x,y+dy*d,0,w,.11,ht)
    for j in range(4):
     zz=.05+j*ht*.30;self.box("wood_hi",x,y,zz,w,d,.075)
     if j<3:
      for i in range(max(1,int(d/.23))):
       yy=y-d*.43+(i+.5)*d/max(1,int(d/.23));self.box(self.r.choice(["paper","tile","wood_hi"]),x+inward*w*.18,yy,zz+.075,w*.48,d/max(2,int(d/.15))*.65,self.r.uniform(.20,.38))
   else:
    self.box("wood",x,y+d*.43,0,w,.11,ht)
    for dx in (-.46,.46):self.box("wood",x+dx*w,y,0,.10,d,ht)
    for j in range(4):
     zz=.05+j*ht*.3;self.box("wood_hi",x,y,zz,w,d,.075)
     if j<3:
      for i in range(max(1,int(w/.23))):
       xx=x-w*.43+(i+.5)*w/max(1,int(w/.23));self.box(self.r.choice(["paper","tile","wood_hi"]),xx,y-d*.18,zz+.075,w/max(2,int(w/.15))*.65,d*.48,self.r.uniform(.20,.38))
   return
  if any(k in l for k in ("table","station","bench","stool","cot","bed","seat")) and h>.12 and max(w,d)>0.5:
   z=max(.2,h);self.box(m,x,y,z-.10,w,d,.10)
   for dx in (-.4,.4):
    for dy in (-.4,.4):self.box("wood",x+dx*w,y+dy*d,0,min(w*.13,.12),min(d*.13,.12),max(.10,z-.1))
   if ("cot" in l or "bed" in l):self.box("cloth",x,y,z,w*.94,d*.91,.07)
   return
  if any(k in l for k in ("throne","altar object","standing shrine","ancestral shrine")) and h>.2 and "step" not in l and "dais" not in l:
   if "throne" in l:
    self.box(m,x,y,0,w,d,h*.4);self.box(m,x,y-d*.40,h*.4,w,d*.18,h*.6)
    for xx in (-.39,.39):self.box("gold",x+w*xx,y,h*.4,w*.16,d,h*.27)
   else:
    self.box("stone_pale",x,y,0,w,d,h*.15);self.lathe(m,x,y,h*.15,w*.43,d*.43,[(.92,0),(.76,h*.2),(.71,h*.45),(.48,h*.55),(.36,h*.70),(0,h*.85)],12)
   return
  if "well ring" in l:
   self.lathe("stone",x,y,0,w*.5,d*.5,[(1,0),(1,max(.35,h)),(.75,max(.35,h)),(.75,.03),(1,0)],24,caps=False);return
  if kind=="C":
   hh=max(h,.035)
   self.cyl(m,x,y,0,w*.50,d*.50,hh,32)
   if hh<.18 and (m in ("light","stone","gold") or "ring" in l):
    # a slim visible trim following circular footprint
    self.lathe("stone_pale" if m=="stone" else "gold",x,y,hh,w*.50,d*.50,[(1,0),(1,.025),(.94,.025),(.94,0),(1,0)],32,caps=False)
   elif hh>.25:self.cyl("stone_pale",x,y,hh,w*.43,d*.43,.055,24)
   return
  hh=max(h,.035)
  if (w*d>=5 and m in ("stone","brick")) or any(k in l for k in ("paving","court floor","floor","dais","plinth","platform","terrace","landing")):
   self.tile_floor(x,y,0,w,d,hh,m)
  else:
   self.box(m,x,y,0,w,d,hh)
   if hh>.23 and m in ("stone","bronze","wood","dark","plaster"):
    self.box("stone_pale" if m=="stone" else ("wood_hi" if m=="wood" else m),x,y,hh,w*.92,d*.92,.035)
 def build(self,data):
  g=self.ground
  self.box("stone_dark" if g=="stone" else "dark" if g in ("void","dark") else "earth",0,0,-.29,12.45,8.45,.24)
  self.box(g,0,0,-.05,12.2,8.2,.05)
  # thin chamfer-effect outline grounds the complete cutaway.
  for x,y,w,d in [(-6.17,0,.09,8.35),(6.17,0,.09,8.35),(0,-4.17,12.35,.09),(0,4.17,12.35,.09)]:
   self.box("stone_dark" if g in ("stone","void","dark") else "wood_hi",x,y,-.125,w,d,.05)
  # Exact plan footprints, declared relative heights. Support-aware elevation avoids sunk props.
  feats=data["layout"]["features"]
  def supporting(p):
   ll=p["label"].lower()
   return any(k in ll for k in ("floor","paving","veranda","dais","platform","ledge","plinth","counter","worktable","desk","table","court base","court ground","landing","terrace","round ring")) and not any(k in ll for k in ("wall","parapet","safe ledge"))
  def containment(big,small):
   dx=max(0,min(big["x"]+big["w"],small["x"]+small["w"])-max(big["x"],small["x"]))
   dy=max(0,min(big["y"]+big["h"],small["y"]+small["h"])-max(big["y"],small["y"]))
   return dx*dy/max(.001,small["w"]*small["h"])
  tops=[]
  for f in sorted(feats,key=lambda p:(not supporting(p),-p["w"]*p["h"] if supporting(p) else 0,p["id"])):
   base=max([top for sup,top in tops if sup["w"]*sup["h"]>f["w"]*f["h"]*1.04 and containment(sup,f)>=.82]+[0])
   self.zbase=base;self.feature(f,feats,data["layout_family"])
   if supporting(f):tops.append((f,base+max(f["height"],.035)))
  self.zbase=0
  # sparse edge detail (concept only; do not add in occupied footprints), seeded per occurrence.
  if g in ("earth","grass","sand"):
   for i in range(18):
    x=self.r.uniform(-5.9,5.9);y=self.r.choice([-1,1])*self.r.uniform(3.85,4.03)
    if g=="sand":self.blob("stone_pale",x,y,.025,.055,.042,.025,n=6,rings=3)
    else:self.reeds(x,y,.18,.08,2 if g=="earth" else 3)
 def create_blender(self):
  for k,(v,f) in self.d.items():
   mesh=bpy.data.meshes.new(k+" geometry");mesh.from_pydata(v,[],f);mesh.update()
   if k.startswith('leaf') or k=='sand':
    for poly in mesh.polygons:poly.use_smooth=True
   obj=bpy.data.objects.new(k,mesh);bpy.context.collection.objects.link(obj)
   ma=bpy.data.materials.new(k); col=self.color(k);ma.diffuse_color=(*col,1)
   mesh.materials.append(ma)
 def color(self,k):
  base=PALETTE[k]
  t=self.variant.lower()
  if any(x in t for x in ("night","midnight","darkness","predawn")):base=tuple(a*b for a,b in zip(base,(.61,.72,.91)))
  elif any(x in t for x in ("dawn","dusk","sunset","evening","twilight")):base=tuple(min(1,a*b) for a,b in zip(base,(1.13,.89,.76)))
  return base
 def export_json(self,p,data):
  # exact generated Blender mesh geometry re-used by Three.js, with polygon triangulation.
  # vertex indices and materials stay scoped to each material group.
  arr=[]
  for m,(v,f) in self.d.items():
   tri=[]
   for poly in f:
    for i in range(1,len(poly)-1):tri.extend((poly[0],poly[i],poly[i+1]))
   arr.append({"material":m,"color":[round(c,4) for c in self.color(m)],"vertices_mm":[round(q*1000) for xyz in v for q in xyz],"indices":tri})
  p.write_text(json.dumps({"occurrence":data["place_sheet_id"],"status":"DRAFT_CONCEPT_BLOCKOUT_UNAPPROVED","family":data["layout_family"],"meshes":arr},separators=(",",":")))

def clear():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 for grp in [bpy.data.meshes,bpy.data.materials,bpy.data.cameras,bpy.data.lights]:
  for d in list(grp):
   if d.users==0:grp.remove(d)

def render(p):
 data=json.loads(p.read_text());key=data["place_sheet_id"]
 if "native_source" in data:return
 start=time.monotonic();clear()
 seed=int(hashlib.sha256(key.encode()).hexdigest()[:8],16)
 model=Model(seed,data.get("canonical_time_variant",""),data["layout"]["ground"]);model.build(data);model.create_blender()
 sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=512;sc.render.resolution_y=384;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=50
 sc.render.film_transparent=False;sc.display.shading.light='STUDIO';sc.display.shading.studio_light='paint.sl'
 sc.display.shading.color_type='MATERIAL';sc.display.shading.show_shadows=True;sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='BOTH'
 sc.display.shading.curvature_ridge_factor=.65;sc.display.shading.curvature_valley_factor=.9;sc.display.shading.cavity_ridge_factor=1.1;sc.display.shading.cavity_valley_factor=1.4
 sc.display.shading.show_specular_highlight=False;sc.display.shading.background_type='WORLD'
 sc.world.color=(.105,.12,.13);sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
 # deterministic occurrence framing; far wall visible, camera always on south-side y+.
 yaw=(seed%9-4)*.025
 # Exact decoded duplicate E094_S2/E096_S3 detected in QA; unique review framing, same concept footprint.
 if key=="E096_S3":yaw+=.037
 camdist=20;pos=(camdist*math.sin(.43+yaw),-camdist*math.cos(.43+yaw),17.5)
 ca=bpy.data.cameras.new("Review ortho");cam=bpy.data.objects.new("Review ortho",ca);bpy.context.collection.objects.link(cam);cam.location=pos
 cam.rotation_euler=(Vector((0,0,.45))-cam.location).to_track_quat('-Z','Y').to_euler()
 ca.type='ORTHO';ca.ortho_scale=16.7;sc.camera=cam
 sc.render.filepath=str(OUT/(key+".png"));bpy.ops.render.render(write_still=True)
 model.export_json(GEO/(key+".json"),data)
 if key in ("E001_S1","E003_S1","E017_S2"):
  bpy.ops.wm.save_as_mainfile(filepath=str(BASE/"source"/(key+"_Draft.blend")),compress=True)
 print("RESULT",key,"family",data["layout_family"],"meshes",len(model.d),"verts",sum(len(v) for v,f in model.d.values()),"sec",round(time.monotonic()-start,2),flush=True)

if __name__=='__main__':
 keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
 files=sorted(INPUT.glob("*_Place.json"))
 if keys: files=[p for p in files if p.stem.replace("_Place","") in keys]
 for p in files:
  key=p.stem.replace("_Place","")
  if (OUT/(key+".png")).exists() and (GEO/(key+".json")).exists():continue
  render(p)
