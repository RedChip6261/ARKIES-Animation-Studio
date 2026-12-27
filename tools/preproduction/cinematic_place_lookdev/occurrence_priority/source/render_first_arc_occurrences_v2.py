"""23 additional exact first-arc occurrence camera-level design drafts, no actor animation.
Actual canonical metadata drives distinct stage, geometry, props and time-of-day. Preserve all prior checkpoints."""
import bpy,json,pathlib,sys,math,hashlib,time,os
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[2];OUT=B/'occurrence_priority/renders';M=B.parent/'places_recovery/generated/metadata'
if not M.is_dir():M=B.parent/'place_sheets/generated/metadata'
M=pathlib.Path(os.environ.get('PLACE_METADATA',M));sys.path.insert(0,str(B/'source'));sys.path.insert(0,str(B.parent/'places_render_catalog/source'));sys.path.insert(0,str(pathlib.Path(__file__).parent))
from render_family import Cinema,clear,light,col
from render_priority_occurrences import Occurrence
PLANS={
'E005_S2':('noon inherited proposed',(-2.4,-6.2,1.55),(-.3,.7,1.03),38,'Roadside two-character stage; near well proposal retained; reserve open center and close dusty-palm action; ring/actors not preplaced.'),
'E005_S3':('noon inherited proposed',(3.3,-8.2,1.7),(.1,-2.1,.8),34,'Side view of departing caravan road and shelters; actual unlit ash fire ring, water storage and clear travel path. Moving cart remains separate approved prop.'),
'E006_S1':('sunset',(2.2,-9.6,2.32),(-.95,.4,.82),30,'Golden pond, neutral static practice target on dry margin, bank ledge and unobstructed pebble throwing area.'),
'E006_S2':('sunset inherited proposed',(5.1,-5.2,1.28),(3.1,-1.2,.63),39,'Side view of open bank ledge and path to allow actors stand and offer hand; same target/shore static proposal.'),
'E006_S3':('sunset inherited proposed',(-1.3,-4.5,.72),(.6,-.25,.40),38,'Low pond reflection and supported bank stone for cub; preserve access along shore. No character reflections or magic prepainted.'),
'E007_S1':('afternoon',(3.25,-7.7,2.10),(0,.6,.78),36,'Wide swollen pond crossing: actual one narrow intact timber plank, supported by banks, broken adjacent remnants, near/far posts and floating leaves. Preserve plank approach.'),
'E007_S2':('afternoon inherited proposed',(-2.1,-5.5,1.05),(0,.0,.72),40,'Near-post low crossing stage: one intact plank, exposed hand-support post, open actor grip zone. No animated flex or actors.'),
'E007_S3':('sunset proposed from explicit far-bank action',(2.7,7.0,1.72),(0,-.45,.72),35,'Reverse far-bank relief view, exact same plank and posts; warm setting sun cue and clear rest area.'),
'E008_S1':('midnight',(1.8,-6.2,1.42),(1.0,1.0,.92),38,'Actual roofed village room with true window opening, bed/blanket, chest, ajar threshold door and ordinary little oil lamp. No sleeping actor.'),
'E008_S2':('midnight inherited proposed',(.4,-6.7,1.14),(-.25,1.55,.73),36,'Moonlit forest edge and left fork with actual roots and low brush; preserve worn footpath and actor-carried lamp route.'),
'E008_S3':('midnight inherited proposed',(2.7,-6.7,1.18),(-.1,1.5,1.7),34,'Huge banyan proposal with connected branches, hanging aerial roots and a real stone arch in a clear route. Relative tree height expanded per story, exact footprint unchanged.'),
'E009_S1':('night',(2.25,-6.6,1.20),(0,1.6,1.13),38,'Ruined mandapam and dark ancient earthen diya in actual stone niche; ordinary lit lamp nearby, supported altar, roots framing entrance.'),
'E009_S2':('night inherited proposed',(1.1,-2.2,1.32),(0,1.75,1.04),52,'Closer altar/niche view for cautious hand movement; ancient wick remains unlit, ordinary lamp offset. No active energy or hand contact staged.'),
'E009_S3':('night inherited proposed',(-2.0,-5.5,1.27),(0,2.0,1.45),38,'Temple entry with actual steps, structural stone frame, root silhouette and moonlit open doorway; reserve Tata approach, bell actor-held.'),
'E010_S1':('night',(2.3,-5.2,1.35),(0,1.6,1.12),39,'Doorway meeting stage: actual mat, supported water pitcher/cup and ordinary lit small wick; clear respectful seating separation.'),
'E010_S2':('night inherited proposed',(-1.3,-3.0,1.35),(-3.1,1.1,.83),36,'Pillar-side stage, ordinary lamp shifted to side near pillar, ancient diya remains unlit; actor-held cracked bell and palm untouched.'),
'E010_S3':('night inherited proposed from explicit dawn instruction',(0,2.68,1.65),(0,-3.3,.90),24,'Reverse viewpoint toward open mandapam threshold/roots and exit route; preserve story direction home and no invented actor.'),
'E011_S1':('following night',(2.1,-6.2,1.55),(0,.65,1.0),36,'Wider night altar training stage: actual woven mat, small ash bowl, ordinary lamp and dark ancient wick, open sitting area.'),
'E011_S2':('following night inherited proposed',(1.8,-3.8,1.40),(.2,.7,.55),37,'Closer altar dry wick, supported cool cloth near sitting mat, ash bowl and ordinary lamp off-axis; no ember/hand FX.'),
'E011_S3':('following night inherited proposed',(0,-6.45,1.1),(0,1.8,1.14),34,'Ruined passage with actual open recess frames instead of blocking slabs, side approach pillars, roots and outside warm lantern-like staging light only.'),
'E012_S1':('night',(0,-.75,2.60),(0,-.30,.22),26,'Overhead-biased floor stage: actual abstract ash circles, small counting pebbles and mat near still-unlit ancient altar; no real ritual instruction or actor.'),
'E012_S2':('night with pre-dawn cue proposed',(2.2,-4.6,1.65),(0,1.0,.95),36,'Moonlit altar close view, abstract static time-passage staging with ordinary lamps, ancient wick still unlit, no magical flicker prepainted.'),
'E012_S3':('dawn proposed from morning sky/rooster',(3.0,-6.8,1.65),(0,1.44,1.02),34,'Dawn temple steps, actual supported water pitcher/cup at side, clear route to morning village, remaining actor performance pending.')
}
def pos(a):return a['x']+a['w']/2-6,4-a['y']-a['h']/2
class Arc(Occurrence):
 def __init__(self,d):super().__init__(d);self.placed={}
 def column(self,m,x,y,w,d,h):
  # Actual continuous masonry plinth, shaft and capital, no floating lower ring.
  h=max(.45,h);r=max(.10,min(w,d)*.35);base=min(.18,h*.17);cap=min(.17,h*.15)
  self.box('stone_dark' if m!='wood' else 'wood',x,y,0,w,d,base)
  z0=base-.012;span=h-base-cap+.034
  self.lathe(m,x,y,z0,r,r,[(1.28,0),(1.13,span*.035),(.88,span*.09),(.82,span*.24),(.78,span*.52),(.83,span*.79),(1.05,span*.91),(1.24,span)],24)
  for q in (.12,.78,.89):
   self.cyl('stone_pale' if m in ('stone','dark') else 'wood_hi',x,y,z0+span*q,r*1.13,r*1.13,.043,24)
  self.box(m,x,y,h-cap,w*.98,d*.98,cap)
 def reeds(self,x,y,w,d,n=24):
  # Smooth curved tapered leaf ribbons with folded center keel, shared segment topology.
  for i in range(n):
   xx=x+self.r.uniform(-.48,.48)*w;yy=y+self.r.uniform(-.48,.48)*d;h=self.r.uniform(.23,.78);az=self.r.random()*math.tau;lean=self.r.uniform(.12,.33);width=self.r.uniform(.018,.040);N=9
   v=[]
   for j in range(N+1):
    t=j/N;cx=xx+lean*t*t*math.cos(az);cy=yy+lean*t*t*math.sin(az);z=h*(t-.12*t*t);ww=width*math.sin(math.pi*(.12+.88*t))**.72
    ux=-math.sin(az);uy=math.cos(az)
    v.extend([(cx-ux*ww/2,cy-uy*ww/2,z),(cx,cy,z+.016*math.sin(t*math.pi)),(cx+ux*ww/2,cy+uy*ww/2,z)])
   fs=[]
   for j in range(N):
    for a in (0,1):fs.append((3*j+a,3*j+a+1,3*(j+1)+a+1,3*(j+1)+a))
   self.mesh(self.r.choice(['leaf1','leaf2','leaf3','grass']),v,fs)
 def diya(self,x,y,z,lit=False,r=.13):
  N=48;profile=[(.36,0),(.70,.014),(1,.044),(1,.066),(.86,.066),(.66,.040),(.28,.016),(.12,.010)];v=[]
  for rr,zz in profile:
   for i in range(N):
    t=i*math.tau/N;front=max(0,-math.sin(t))**8;stretch=1+.23*front
    v.append((x+r*rr*math.cos(t),y+r*rr*math.sin(t)*stretch,z+zz+.015*front*rr))
  fs=[tuple(range(N-1,-1,-1)),tuple((len(profile)-1)*N+i for i in range(N))]+[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(len(profile)-1) for i in range(N)]
  self.mesh('tile',v,fs)
  self.beam('wood_hi',(x,y-r*.42,z+.042),(x,y-r*.81,z+.06),.010,.007,8)
  if lit:
   self.lathe('torch',x,y-r*.82,z+.055,.033,.029,[(.40,0),(.87,.025),(1,.038),(.70,.068),(.24,.10),(.025,.115)],24)
   self.lamps.append((x,y-r*.82,z+.15,14))
 def clothmat(self,x,y,z,w,d,material='cloth'):
  self.box(material,x,y,z,w,d,.025)
  for i in range(12):
   xx=x-w*.47+i*w*.94/11;self.box('wood_hi',xx,y,z+.025,.012,d*.91,.005)
 def ringflat(self,m,x,y,z,R,r=.013):
  n=64;v=[]
  for i in range(n):
   a=i*math.tau/n
   v.extend([(x+(R-r)*math.cos(a),y+(R-r)*math.sin(a),z),(x+(R+r)*math.cos(a),y+(R+r)*math.sin(a),z)])
  self.mesh(m,v,[(2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1) for i in range(n)])
 def leaf(self,*args,**kwargs):return super().leaf(*args,**kwargs)
 def well(self,x,y):
  r=.59;self.lathe('stone',x,y,0,r,r,[(.94,0),(1,.11),(.98,.58),(.94,.65),(.72,.65),(.72,.08),(.94,0)],36,caps=False);self.cyl('water_deep',x,y,.17,r*.70,r*.70,.026,36);self.lathe('stone_pale',x,y,.60,r,r,[(.98,0),(1.04,.035),(1.04,.09),(.70,.09),(.70,0)],36,caps=False)
  for dy in(-.52,.52):self.beam('wood',(x,y+dy,0),(x,y+dy,1.86),.048,.04,10)
  self.beam('wood',(x,y-.52,1.84),(x,y+.52,1.84),.07,n=10)
 def feature(self,f,allf,family):
  x,y=pos(f);w,d,h=f['w'],f['h'],f['height'];l=f['label'].lower();self.basez[f['id']]=self.zbase
  if family=='pond_crossing' and l=='water body':
   # Rounded but irregular bank geometry joined to actual rectangular depression, no black edge strip.
   # Use exact width/depth envelope with soft near-rectangular corners and continuous earth slope to z0.
   N=128;pts=[]
   for i in range(N):
    t=i*math.tau/N;u=math.copysign(abs(math.cos(t))**.21,math.cos(t));v=math.copysign(abs(math.sin(t))**.21,math.sin(t));rr=1+.013*math.sin(7*t)+.009*math.cos(13*t)
    pts.append((u*rr,v*rr))
   vs=[(x,y,-.035)]+[(x+w*.49*u,y+d*.49*v,-.035) for u,v in pts]
   self.mesh('water',vs,[(0,i+1,(i+1)%N+1) for i in range(N)])
   bank=[]
   for scale,z in ((.985,-.037),(1.025,-.028),(1.085,-.003)):
    for u,v in pts:bank.append((x+w*.49*u*scale,y+d*.49*v*scale,z))
   self.mesh('earth',bank,[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(2) for i in range(N)])
   return
  if family=='pond_crossing' and l=='causeway':
   # Narrative correct: broad template corridor reserves approach, only one intact wood plank
   # is actually traversable. No second full-width walkway substituted.
   # Actual one board, top .2m, end supports at dry-bank ends, with thin middle support not present
   # (story plank dips). Natural worn edges; no animated flex claimed.
   n=14;v=[]
   for z in (.075,.20):
    for j in range(n+1):
     yy=y-d*.495+j*d*.99/n;xx=x+.027*math.sin(j*.47)
     v.extend([(xx-.255,yy,z),(xx+.255,yy,z)])
   N=2*(n+1);fs=[(2*j,2*j+1,2*j+3,2*j+2) for j in range(n)]+[(N+2*j,N+2*j+2,N+2*j+3,N+2*j+1) for j in range(n)]
   fs += [(2*j,2*j+2,N+2*j+2,N+2*j) for j in range(n)]+[(2*j+1,N+2*j+1,N+2*j+3,2*j+3) for j in range(n)]
   fs += [(0,N,N+1,1),(2*n,2*n+1,N+2*n+1,N+2*n)]
   self.mesh('wood_hi',v,fs)
   for yy in (y-d*.46,y+d*.46):
    self.box('wood',x,yy,0,.9,.28,.085)
    for side in (-1,1):
     xx=x+side*.50;self.beam('wood',(xx,yy,-.16),(xx,yy,1.04),.073,.058,12)
     self.beam('wood_hi',(xx-.095,yy,.24),(xx+.095,yy,.24),.017,n=8)
   # Broken plank fragments terminate on banks, no unintended second traversable full span.
   for sign in(-1,1):
    for j in range(3):
     yy=y+sign*(d*.45-j*.19);self.box('wood',x+sign*.76,yy,.04,.34,.13,.06,rot=.14*sign)
   return
  if family=='pond_crossing' and 'bank step' in l:
   # Supported earthen/brick step above water (same exact footprint).
   self.box('brick',x,y,-.09,w,d,h+.09-.026);self.box('stone_pale',x,y,h-.025,w,d,.025);return
  if self.id=='E005_S3' and l=='fire circle':
   self.lathe('stone_dark',x,y,0,w*.45,d*.45,[(1,0),(1,.13),(.78,.13),(.78,0),(1,0)],24,caps=False)
   self.cyl('shadow',x,y,.015,w*.34,d*.34,.028,24)
   for j in range(4):
    a=j*math.tau/4;self.beam('wood',(x+.23*math.cos(a),y+.23*math.sin(a),.04),(x,y,.09),.03,n=8)
   return
  if self.id=='E008_S1' and l=='back wall':
   # True wall opening exactly at P06 x footprint and documented portrait-free room window position.
   win=next(f for f in allf if f['id']=='P06');wx,_=pos(win);ww=win['w']*.90;L=x-w/2;R=x+w/2;wl=wx-ww/2;wr=wx+ww/2
   self.box('plaster',(L+wl)/2,y,0,wl-L,d,h);self.box('plaster',(wr+R)/2,y,0,R-wr,d,h)
   self.box('plaster',wx,y,0,ww,d,1.0);self.box('plaster',wx,y,1.0+.72,ww,d,h-1.72)
   self.box('stone_dark',x,y,0,w+.03,d+.03,.16);return
  if self.id=='E008_S1' and l=='window':
   # Window model occupies actual opening, light enters true aperture, bars attached to frame.
   wy=y;ww=w*.90;z=1.0
   for dx in (-ww/2,ww/2):self.box('wood_hi',x+dx,wy-.04,z,.105,.24,.76)
   for zz in (z,z+.69):self.box('wood_hi',x,wy-.04,zz,ww+.12,.24,.08)
   for j in range(5):self.box('wood',x-ww*.40+j*ww*.2,wy-.055,z+.08,.036,.040,.61)
   # one shutter open beside opening, avoiding invented glass
   self.box('wood',x-ww*.64,wy-.19,z+.06,.43,.06,.62,rot=.38);return
  if self.id=='E008_S3' and l=='shade tree':
   # Story says enormous banyan. Exact plan root footprint retained, proposed expanded height to 5.2m.
   hh=5.15;self.tree(x,y,w*1.25,d*1.16,hh)
   for i in range(17):
    a=i*2.399;rr=self.r.uniform(.38,.88)*w/2;xx=x+math.cos(a)*rr;yy=y+math.sin(a)*rr
    # Root strands connected overhead, distinct varying lengths. Keep gateway x>0.6 clear.
    if xx>.62 and yy<2.7:continue
    end=self.r.uniform(.14,1.20);start=hh*.66+self.r.uniform(-.25,.35)
    pts=[]
    for j in range(7):
     t=j/6;cx=xx+.085*math.sin(t*math.pi*1.8+i*.4)*t;cy=yy+.06*math.sin(t*math.pi*2.1+i*.7)*t;zz=start*(1-t)+end*t;pts.append((cx,cy,zz))
    for j in range(6):self.beam('wood',pts[j],pts[j+1],.024*(1-j/8),.024*(1-(j+1)/8),9)
   return
  if self.id=='E008_S3' and l=='root base':
   n=32;v=[(x,y,h*.85)]
   for i in range(n):
    t=i*math.tau/n;rr=1+.09*math.sin(5*t);v.append((x+w*.47*rr*math.cos(t),y+d*.47*rr*math.sin(t),.01))
   self.mesh('earth',v,[(0,i+1,(i+1)%n+1) for i in range(n)]);return
  if family=='temple' and l=='altar object':
   # Template P04 is a 0.7m ceremonial object. Narrative specifies a small UNLIT clay diya in
   # actual niche. Use overall exact footprint/height as supporting carved stone niche, not giant lamp.
   self.box('stone_dark',x,y+.34,0,w*.90,.16,h*.93)
   for dx in(-w*.39,w*.39):self.box('stone',x+dx,y+.10,0,.15,.54,h*.82)
   self.box('stone_pale',x,y+.09,h*.80,w*.96,.62,.14)
   self.box('stone',x,y,0,w*.94,d*.88,.075)
   self.diya(x,y-.11,.075,False,.145)
   # Cold wick: no emission or practical light in ancient bowl.
   return
  if family=='temple_passage' and 'recess' in l:
   # Actual open two-jamb shallow portal, not a blocking slab.
   for sx in(-1,1):self.column('stone',x+sx*w*.40,y,.24,d,h)
   self.box('stone_pale',x,y,h-.13,w,d,.13);return
  super().feature(f,allf,family)
 def add_room(self):
  f={a['id']:a for a in self.data['layout']['features']};a=f['P01'];x1=a['x']-6;x2=x1+a['w'];y2=4-a['y'];y1=y2-a['h'];cx=(x1+x2)/2;cy=(y1+y2)/2;z=2.2
  self.box('plaster',x2-.14,cy,0,.28,a['h'],z);self.box('stone_dark',x2-.14,cy,0,.31,a['h'],.16)
  self.box('wood',cx,cy,z+.06,a['w']+.25,a['h']+.25,.16)
  for j in range(7):
   yy=y1+(j+.5)*a['h']/7;self.box('wood_hi',cx,yy,z-.11,a['w']+.25,.16,.20)
  self.box('wood_hi',cx,y1,z-.14,a['w']+.12,.23,.24)
  # Bed cover and pillow physically on exact mat top.
  bx,by=pos(f['P04']);self.box('bluecloth',bx+.45,by,.45,1.35,1.27,.06)
  self.box('cloth',bx-.80,by,.46,.36,1.08,.12)
  tx,ty=pos(f['P05']);self.diya(tx+.33,ty-.10,.438,True,.12)
  self.pot('tile',tx-.28,ty+.02,.438,.12,.12,.22)
  # Real ajar door joined to jamb at threshold; not a floating pasted block. Keep center viewpoint open.
  dx,dy=pos(f['P07']);self.box('wood_hi',dx-.66,dy,.16,.11,.17,1.78);self.box('wood_hi',dx+.66,dy,.16,.11,.17,1.78);self.box('wood_hi',dx,dy,1.91,1.42,.17,.12)
  theta=-.97;cx2=dx-.66+.57*math.cos(theta);cy2=dy+.57*math.sin(theta)
  self.box('wood',cx2,cy2,.17,1.14,.085,1.72,rot=theta)
  for j in range(5):
   xx=dx-.66+(.16+j*.19)*math.cos(theta);yy=dy+(.16+j*.19)*math.sin(theta)
   self.box('wood_hi',xx,yy,.22,.033,.105,1.62,rot=theta)
 def temple_roots(self):
  # Actual connected aerial roots from structural outer margins; preserve central actor entrance.
  for sign in(-1,1):
   x=sign*3.75;y=-1.75
   self.beam('wood',(x,y,2.62),(x+sign*.10,y-.13,1.4),.057,.044,10)
   self.beam('wood',(x+sign*.10,y-.13,1.4),(x+sign*.19,y+.18,.22),.044,.022,9)
   for j in range(4):
    xx=x+sign*(.08+j*.12);yy=y+.17*math.sin(j*1.2);zz=2.55-.20*j
    self.beam('wood',(xx,yy,2.65),(xx+.035,yy-.025,zz*.55),.017,.011,7);self.beam('wood',(xx+.035,yy-.025,zz*.55),(xx-.04,yy+.02,.33+.18*j),.011,.006,7)
 def stage_arc(self):
  k=self.id;fam=self.data['layout_family'];f={p['id']:p for p in self.data['layout']['features']};self.group='DRESSING | '+k;self.zbase=0
  if k=='E005_S2':self.well(-5.30,-.45);self.pot('tile',-4.55,-.22,0,.18,.18,.35);self.rock('stone',-2.45,-1.95,.21,.16,.095)
  elif k=='E005_S3':
   # Actual pots and tied packs on authored storage surfaces (not vehicle). Dust track is static material strip.
   a=f['P06'];x,y=pos(a);self.pot('tile',x-.44,y,.32,.17,.17,.35);self.pot('tile_lo',x+.24,y,.32,.15,.15,.29)
   a=f['P05'];x,y=pos(a);self.box('cloth',x-.26,y,.32,.62,.44,.16);self.box('bluecloth',x+.38,y,.32,.48,.37,.20)
   for yy in(-2.93,-3.31):
    v=[(-5.2,yy-.035,.003),(5.1,yy-.035,.003),(5.1,yy+.035,.003),(-5.2,yy+.035,.003)];self.mesh('earth_path',v,[(0,1,2,3)])
  elif fam=='pond':
   # Static target safely outside wet ellipse on west dry margin. Use same retained stage props in all 3 scenes.
   x=-4.55;y=-2.18;self.beam('wood',(x,y,0),(x,y,1.08),.045,.045,10)
   self.beam('wood',(x,y-.05,1.03),(x,y+.05,1.03),.36,.36,32)
   for i,ma in enumerate(('chalk','redcloth','chalk','gold')):self.beam(ma,(x,y-.053-i*.004,1.03),(x,y-.057-i*.004,1.03),.30-i*.067,.30-i*.067,32)
   # supported little bank stone on exact stone ledge for cub, away from actor route.
   a=f['P03'];xx,yy=pos(a);self.rock('stone',xx+.70,yy+.22,.42,.31,.20); # base rock shape bottom below ledge; lift explicitly
   # move only latest stone group vertex positions onto ledge upper surface (base group separate naming)
   key=self.group+' | stone'
   if key in self.d:
    v,faces=self.d[key];low=min(p[2] for p in v);delta=.20-low;self.d[key]=([(x,y,z+delta) for x,y,z in v],faces)
  elif fam=='pond_crossing':
   # Floating leaves are actual water-surface geometry; narrow bridge remains clear.
   for i in range(17):
    x=self.r.uniform(-4.5,4.7);y=self.r.uniform(-2.2,2.5)
    if abs(x)<.65:continue
    self.leaf((x,y,-.017),self.r.uniform(.11,.20),.064,'leaf3',.03)
   for sign in(-1,1):self.reeds(sign*3.9,-1.9,.46,.50,13)
  elif k=='E008_S1':self.add_room()
  elif k=='E008_S2':
   # Actual fork in worn footpath, within open clearing and across left margin. Actor path remains unblocked.
   # Single shared union mesh, no overlapping branch patch against source clearing.
   self.d={key:val for key,val in self.d.items() if not key.startswith('WORLD | grounded combined paths')}
   branch=[(-.4,.1),(-1.78,1.6),(-2.28,2.40),(-1.71,2.76),(-.94,1.9),(.3,.4)]
   def inside(x,y,poly):
    hit=False
    for i in range(len(poly)):
     x1,y1=poly[i];x2,y2=poly[(i+1)%len(poly)]
     if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1:hit=not hit
    return hit
   occupied=set();NX=44;NY=64;xx=[-3.3+6.6*i/NX for i in range(NX+1)];yy=[-4.2+8.4*j/NY for j in range(NY+1)]
   for i in range(NX):
    for j in range(NY):
     x=(xx[i]+xx[i+1])/2;y=(yy[j]+yy[j+1])/2
     if (-1.3<=x<=1.0 and -4<=y<=4) or (-1.9<=x<=1.9 and -.8<=y<=.8) or inside(x,y,branch):occupied.add((i,j))
   def point(i,j):
    x=xx[i];y=yy[j];around=[(a,b) for a,b in ((i-1,j-1),(i-1,j),(i,j-1),(i,j)) if (a,b) in occupied]
    if 0<len(around)<4:
     cx=sum((xx[a]+xx[a+1])/2 for a,b in around)/len(around);cy=sum((yy[b]+yy[b+1])/2 for a,b in around)/len(around);dx=x-cx;dy=y-cy;nn=max(.001,math.hypot(dx,dy));q=.034*math.sin(x*5.3+y*2.1)+.018*math.cos(x*6.7-y*4.3);x+=q*dx/nn;y+=q*dy/nn
    return(x,y,.003)
   group=self.group;self.group='WORLD | grounded combined paths exact fork union'
   for i,j in occupied:self.mesh('earth_path',[point(i,j),point(i,j+1),point(i+1,j+1),point(i+1,j)],[(0,1,2,3)])
   self.group=group
   for i in range(9):self.leaf((-1.55+self.r.uniform(-.3,.3),1.9+self.r.uniform(-.5,.5),.018),.13,.06,'leaf3',.04)
  elif k=='E008_S3':
   # Real stone arch between outer roots, still draft within canonical shade clearing.
   self.gate('stone',.77,1.95,1.38,.42,2.14)
   # actual recessed cavity behind open stone gate; side walls and dark rear depth, not an opaque front slab.
   for side in(-1,1):self.box('stone_dark',.77+side*.62,2.60,0,.20,1.14,2.05)
   self.box('stone_dark',.77,2.60,2.02,1.42,1.14,.19)
   self.box('shadow',.77,3.18,0,1.25,.16,2.02)
   for j in range(4):self.box('stone_pale',.45+j*.22,1.69,1.94,.08,.07,.09)
  elif fam=='temple':
   self.temple_roots()
   back=f['P02'];wx,wy=pos(back);self.box('dark',wx,wy+.10,0,back['w']+.03,.28,3.06)
   # weathered stone relief side panels, original abstract geometric ornament, no invented sacred icon.
   for xx in (-1.82,1.82):
    self.box('stone_dark',xx,wy-back['h']/2-.023,1.10,.55,.072,.91)
    self.box('stone_pale',xx,wy-back['h']/2-.07,1.13,.48,.032,.075)
    self.box('stone_pale',xx,wy-back['h']/2-.07,1.91,.48,.032,.075)
    for i in range(4):self.box('stone',xx-.16+i*.108,wy-back['h']/2-.083,1.29,.048,.045,.49)
    for i in range(8):
     t=i*math.tau/8;self.beam('stone_pale',(xx+.05*math.cos(t),wy-back['h']/2-.111,1.55+.05*math.sin(t)),(xx+.13*math.cos(t),wy-back['h']/2-.113,1.55+.13*math.sin(t)),.014,n=6)
   # Ordinary lit lamp support and distinct story-specific floor staging. Ancient P04 object always unlit.
   altar=f['P03'];ax,ay=pos(altar);az=self.basez.get('P03',.22)+altar['height']
   if k=='E009_S1':self.diya(ax+.88,ay-.28,az+.005,True,.115)
   elif k=='E009_S2':self.diya(ax+.88,ay+.12,az+.005,True,.115)
   elif k=='E010_S2':self.diya(-2.5,.26,.225,True,.13)
   elif k=='E010_S3':
    self.diya(ax+.88,ay-.25,az+.005,True,.115)
    # Actual scene exit prospect, not an empty dark infinity at reverse angle.
    for xx,yy in ((-3.2,-5.5),(3.2,-5.65),(-5.0,-7.9),(4.8,-7.8)):
     self.tree(xx,yy,3.2,3.0,3.6)
    self.reeds(-2.8,-5.2,.56,.75,17);self.reeds(2.9,-5.1,.52,.70,16)
    # real threshold route continues through forest; keep center unobstructed.
    self.mesh('earth_path',[(-1.45,-3.6,.006),(1.45,-3.6,.006),(1.33,-8.5,.006),(-1.26,-8.5,.006)],[(0,1,2,3)])
   elif k in ('E011_S1','E011_S2','E012_S1','E012_S2'):
    self.clothmat(.0,-.75,.225,1.58,1.15,'cloth')
    self.lathe('tile',-.89,-.55,.225,.18,.18,[(.42,0),(.80,.04),(1,.15),(.81,.15),(.63,.07),(.30,.04)],24)
    self.cyl('stone_pale',-.89,-.55,.28,.12,.12,.014,24)
    self.diya(ax+.87,ay-.23,az+.01,True,.12)
    if k=='E011_S2':self.box('bluecloth',.87,-.43,.231,.42,.32,.045)
    if k=='E012_S1':
     for rr in(.18,.33,.48):self.ringflat('chalk',-.25,-1.55,.228,rr,.012)
     for j in range(6):self.blob('stone_pale',-.72+j*.13,-1.08,.252,.035,.028,.018,n=10,rings=6,rough=.045)
    if k=='E012_S2':self.diya(-1.88,.20,.225,True,.10);self.diya(1.88,.20,.225,True,.10)
  elif fam=='temple_steps':
   # Root-framed actual doorway. Additional stone coping joins authored side pillars and gate frame.
   z=self.basez.get('P06',.75)+f['P06']['height'];self.box('stone',0,2.15,z-.05,8.75,.52,.23)
   for sign in(-1,1):
    xx=sign*3.7;self.beam('wood',(xx,2.25,z+.14),(xx+sign*.17,1.95,1.2),.050,.035,9);self.beam('wood',(xx+sign*.17,1.95,1.2),(xx+sign*.40,1.83,.75),.035,.020,9)
   if k=='E010_S1':self.clothmat(-1.40,1.08,.755,1.2,.82);self.pot('tile',1.82,1.11,.755,.18,.18,.32);self.lathe('bronze',1.47,1.10,.755,.09,.09,[(.65,0),(.93,.06),(1,.15),(.78,.15),(.65,.05)],24);self.diya(1.15,1.22,.755,True,.10);self.diya(-.7,1.17,.755,False,.10)
   if k=='E012_S3':self.pot('tile',2.28,1.25,.755,.19,.19,.36);self.lathe('bronze',1.89,1.25,.755,.09,.09,[(.65,0),(.93,.06),(1,.15),(.78,.15),(.65,.05)],24)
  elif fam=='temple_passage':
   # Partial supported roof fragment, path still open to outer visible night.
   self.box('stone_dark',0,.85,2.4,6.5,.45,.24);self.box('stone',0,2.65,2.4,6.5,.45,.20)
   for side in(-1,1):
    self.beam('wood',(side*3.0,2.35,2.55),(side*2.80,2.25,.75),.035,.015,8)
 def build(self):self.build_scene(self.data);self.stage_arc()
def setup(data,m,plan):
 tt,loc,target,lens,desc=plan;night=any(x in tt for x in ('night','midnight','pre-dawn'));dawn=tt.startswith('dawn');dusk='sunset' in tt and not night;noon='noon' in tt
 sc=bpy.context.scene;sc.world=bpy.data.worlds.new('Exact arc occurrence sky');sc.world.use_nodes=True;n=sc.world.node_tree.nodes;l=sc.world.node_tree.links;n.clear()
 out=n.new('ShaderNodeOutputWorld');tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Normal'],sep.inputs[0]);mp=n.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=-.10;mp.inputs['From Max'].default_value=.85;l.new(sep.outputs['Z'],mp.inputs['Value'])
 r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=col('#233454' if night else '#cba686' if dawn or dusk else '#c0d4e3');r.color_ramp.elements[1].color=col('#0d1932' if night else '#7695ba' if dawn or dusk else '#7299c4');l.new(mp.outputs['Result'],r.inputs['Fac'])
 bg=n.new('ShaderNodeBackground');l.new(r.outputs['Color'],bg.inputs['Color']);bg.inputs['Strength'].default_value=.8 if night else 1.0
 amb=n.new('ShaderNodeBackground');amb.inputs['Color'].default_value=(.12,.20,.37,1) if night else (.32,.43,.64,1) if dawn or dusk else (.48,.58,.72,1);amb.inputs['Strength'].default_value=.22 if night else .40
 path=n.new('ShaderNodeLightPath');mix=n.new('ShaderNodeMixShader');l.new(path.outputs['Is Camera Ray'],mix.inputs[0]);l.new(amb.outputs[0],mix.inputs[1]);l.new(bg.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs[0])
 fam=data['layout_family']
 if night:
  light('Moon motivating key','AREA',(-5,-5,8),590,(.58,.70,1),(0,1,.8),7)
  light('Cool night bounced fill','AREA',(4,-3,3.5),90,(.50,.68,1),(0,1,.7),4.5)
  if fam in ('temple','temple_steps','temple_passage','home_room'):
   light('Local restrained warm reflection','AREA',(2,-1,1.7),25 if fam=='home_room' else 68,(1,.79,.55) if fam=='home_room' else (1,.67,.37),(0,1,.7),2.5)
  if data['place_sheet_id']=='E008_S1':
   light('Actual moonlight through open window','AREA',(2.2,3.7,1.58),95,(.48,.65,1),(1.8,-.8,.62),.80)
  if data['place_sheet_id']=='E011_S3':light('Approaching practical motivated spill, source not shown','AREA',(0,-4.2,1.45),92,(1,.59,.26),(0,1,.8),1.5)
 else:
  locsun=(-5,4 if dusk else -5,3.8 if dawn or dusk else 9 if noon else 6.5)
  light('Sun key time-specific','SUN',locsun,1.68 if dawn or dusk else 2.15,(1,.76,.48) if dawn or dusk else (1,.91,.73),(0,1,.5),math.radians(13))
  light('Open sky cool fill','AREA',(5,-4,6.0),145,(.68,.80,1),(0,.5,.6),6)
  if dusk or dawn:light('Restrained warm rim','AREA',(-6,4.2,2.6),250,(1,.58,.30),(0,-1,.7),5.8)
 for x,y,z,e in m.lamps:light('Actual ordinary wick / practical','POINT',(x,y,z),e,(1,.48,.15),size=.18)
 # Cold ancient lamp is not emissive. Restrained readable water reflections (no blown reflection).
 for q in bpy.data.materials:
  if q.name=='Place PBR | water':
   b=next((n for n in q.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
   if b:b.inputs['Roughness'].default_value=.28;b.inputs['Coat Weight'].default_value=.08;b.inputs['Specular IOR Level'].default_value=.20
 cam=bpy.data.objects.new('Arc occurrence hero perspective',bpy.data.cameras.new('Arc occurrence hero perspective'));bpy.context.collection.objects.link(cam);cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;sc.camera=cam
 sc.view_settings.view_transform='AgX'
 try:sc.view_settings.look='AgX - Medium High Contrast'
 except:pass
 sc.view_settings.exposure=.20 if night else 0
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(os.environ.get('CZ_SAMPLES','12'));sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.adaptive_threshold=.07;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
 sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('CZ_THREADS','2'));sc.render.resolution_x=int(os.environ.get('CZ_X','768'));sc.render.resolution_y=int(os.environ.get('CZ_Y','480'));sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 return sc
def render(k):
 p=M/(k+'_Place.json');d=json.loads(p.read_text());assert d['place_sheet_id']==k and not d.get('native_source')
 q=OUT/k;q.mkdir(parents=True,exist_ok=True);t=time.monotonic();clear();m=Arc(d);m.build();m.emit();sc=setup(d,m,PLANS[k]);sc.render.filepath=str(q/'Hero.png')
 m.export_preview_mesh(q/'ThreeMesh.json',d);mesh=json.loads((q/'ThreeMesh.json').read_text());mesh['status']='EXACT_OCCURRENCE_CINEMATIC_DRAFT_UNAPPROVED';(q/'ThreeMesh.json').write_text(json.dumps(mesh,separators=(',',':')))
 bpy.ops.wm.save_as_mainfile(filepath=str(q/'Occurrence.blend'),compress=True);bpy.ops.render.render(write_still=True)
 bounds={}
 for name,(v,fs) in m.d.items():
  if name.startswith('P'):
   key=name.split(' ')[0];acc=bounds.setdefault(key,[[],[],[]])
   for vertex in v:
    for i,x in enumerate(vertex):acc[i].append(x)
 plan=PLANS[k]
 qa={'occurrence_id':k,'layout_family':d['layout_family'],'canonical_location':d['canonical_location'],'canonical_source_sha256':d['canonical_source_sha256'],'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'renderer_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),'base_family_renderer_sha256':hashlib.sha256((B/'source/render_family.py').read_bytes()).hexdigest(),'exact_layout_features':d['layout']['features'],'actual_feature_mesh_bounds':{key:[[min(a),max(a)] for a in v] for key,v in bounds.items()},'canonical_action_beats':d['canonical_action_beats'],'canonical_props':d['canonical_landmark_and_prop_mentions'],'scene_specific_director_proposal':{'time':plan[0],'camera':[plan[1],plan[2],plan[3]],'stage':plan[4]},'physical_set_identity_status':d['physical_set_identity_status'],'time_is_proposal':'proposed' in plan[0],'actual_render_sha256':hashlib.sha256((q/'Hero.png').read_bytes()).hexdigest(),'vertices':sum(len(v) for v,f in m.d.values()),'render_seconds':round(time.monotonic()-t,2),'visual_correction':'Targeted actual visual diagnosis: connected pillar support; closed rear wall mortar light leaks; organic curved reeds; water-bank join and coplanar cap corrected; banyan cavity open, forest path union, night lamp/window lighting and ordinary earthen diya anatomy improved where scene applies.','state':'EXACT_OCCURRENCE_CINEMATIC_DRAFT_UNAPPROVED','visual_approval':False,'storyboard_allowed':False}
 (q/'QA.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2));print('ARC_RENDERED',k,qa['vertices'],qa['render_seconds'],flush=True)
if __name__=='__main__':
 keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(PLANS)
 for k in keys:
  try:render(k)
  except Exception as exc:
   import traceback;print('ARC_FAILED',k,repr(exc),flush=True);traceback.print_exc()
