def fit(x,z,back=False,extra=.006):
 # Project onto both the shirt and its wearer. Bridge folds to avoid accidental valleys.
 x,z=np.broadcast_arrays(x,z);x=x.copy();z=z.copy()
 out=np.empty_like(x);sgn=1 if back else -1
 for j,(a,b) in enumerate(zip(x.ravel(),z.ravel())):
  p=tree.ray_cast((a,.37*sgn,b),(0,-sgn,0),.76)[0]
  out.flat[j]=p.y if p is not None else np.nan
 for row in out:
  ok=np.isfinite(row)
  if ok.any():row[~ok]=np.interp(np.where(~ok)[0],np.where(ok)[0],row[ok])
  else:row[:]=wy+sgn*wd*.70
 for _ in range(6):
  out[1:-1]=.28*out[2:]+.44*out[1:-1]+.28*out[:-2]
  out[:,1:-1]=.28*out[:,2:]+.44*out[:,1:-1]+.28*out[:,:-2]
 return out+sgn*extra
def shouldercloth(side,c,ed,sweep=.075,width=.061,length=.36,kind=0):
 # Construct one continuous woven panel from breast to nape, around the
 # shoulder arc and down the back. No disconnected flat shoulder cards.
 u,v=grid(66,39,False);L=u-.5
 top=zc-.025;xx=side*(.076+L*(width*.86))
 x=side*mix(.074+.86*width*L,sweep+width*L*(1.21 if kind==1 else 1),v)
 z=mix(top,wz-.03 if kind!=1 else wz-.157,v)+v*L*.019
 if kind==1:z+=.017*v*cos(pi*L)
 edge=fit(x,z,False,.0125 if kind==0 else .016)
 y=edge+.0036*cos(2*pi*(4*u+.32*sin(pi*v)))
 if kind==2 or kind==3:
  y=mix(y,np.minimum(y,wy-(wd+.011)*np.sqrt(np.clip(1-(x/(wx+.028))**2,.2,1))),sm(wz+.075,wz+.02,z))
 if kind==1 or kind==3:
  y=mix(y,np.minimum(y,wy-wd*.86-.018*sm(.77,.6,z)+.003*sin(8*pi*u)),sm(0,.21,v))
 if kind==4:y-=.039*gauss((z-.76)/.074)
 if role=='tata':y=mix(y,np.minimum(y,-.093+.003*sin(7*pi*u)),sm(0,.18,v))
 if role=='king':y-=.009*sm(.81,.72,z)
 if role in ['kalanemi','wind_master','devadatta','delegate']:
  y-=.009*sm(.829,.76,z)
 y+=.003*cos(6*pi*u)*sm(.71,.59,z)
 y2=fit(xx[:1],z[:1],True,.011)
 p=surface(x,y,z)
 u,t=grid(24,39,False);a=pi*t
 cap=surface(xx[:1],mix(y[:1],y2,.5-.5*cos(a)),top+(.020+.0015*cos(8*pi*u)-.023*(u-.5))*sin(a))
 u,t=grid(64,39,False);l=u-.5
 drop=mix(top,length,t)+t*(.016*sin(2*pi*u)+.041*l)
 x=mix(xx[:1],side*(.06+l*width*1.33+.022*sin(pi*t)),t)
 y=fit(x,drop,True,.017)
 y=np.maximum(y,mix(y2,.087+.004*sin(pi*t),sm(0,.59,t)))
 if role in ['wind_master','kalanemi','devadatta','delegate','dronavarma','gatekeeper']:y=np.minimum(y,.080-.009*t)
 y+=.004*sin(10*pi*u+3*t)
 b=surface(x,y,drop)
 spec=np.vstack((p[::-1],cap[1:],b[1:]))
 u,t=grid(len(spec),39,False)
 c=paint(c,u.shape)*(.96+.063*cos(pi*8*u+4*t)+.026*sin(57*u))[...,None]
 g=np.minimum(u,1-u);q=np.minimum(t,1-t)
 E=col(ed)
 c[(g<=.053)|(q<=.018)]=E
 c[(abs(g-.105)<.011)|(abs(q-.034)<.0036)]=E*.81
 if role in ['king','karthik','announcer','delegate','wind_master','kalanemi','karthik_follower']:
  mask=(abs((u*5)%1-.5)+abs((t*45)%1-.5)<.223)&(g>.134)
  c[mask]=E*1.1
 cloth('Handwoven shoulder fall',spec,c,False,'core',.0018,.0049)
def mantle(colour,edge,end):
 u,t=grid(72,103,False)
 a=(u-.5)*pi*1.17
 z=mix(zc-.022-.024*(abs(sin(a))**3),end+.054*sin(a)**2,t)
 w=mix(.098,.17,sm(0,.77,t))+.029*gauss((t-.16)/.098)
 if role=='spy':w*=1.10
 x=w*sin(a)
 y=-.008+(.036+.068*sm(0,.33,t))*cos(a)+.027*sm(.11,.52,t)
 y+=.013*cos(19*a+1.5*t)*(.31+.69*t)
 y+=.007*sin(pi*t)
 z+=.009*cos(12*a)*t-.025*t*sin(a)
 # The train leaves the deltoids free before widening out at the foot.
 dr=surface(x,y,z)
 colr=paint(colour,z.shape)*(.955+.057*cos(15*a+t*2))[...,None]
 colr[(u<.019)|(u>.981)|(t>.974)|(abs(t-.937)<.007)]=col(edge)
 cloth('Mantle • shaped train',dr,colr,False,'cape',.0022,.012)
def overcollar(fabric,trim):
 u,t=grid(36,136)
 a=2*pi*u
 standing=role in ('ila','vishakha','karthik','scribe','delegate','guard','king','kalanemi','dronavarma','gatekeeper')
 wrap=role in ('messenger','spy','traveller','vishakha')
 tall=.011 if standing else -.002
 if wrap:tall=.016
 depth=.038 if role in ('boy','family_b','villager','announcer','attendant','boatman','traveller','guru','competitor','student','karthik_follower') else .014
 grow=sm(.22 if standing else .0,1,t)
 wid=.037 if (not lady and jaw>1.07) or wrap else .032
 cut=(np.abs(sin(a))*.93+.23)*sm(.65,1,cos(a))
 z=zc+tall-(.056+tall)*t**1.39-.017*(1-t)*sm(.02,.93,cos(a))*(.28 if standing or wrap else 1.)
 z-=depth*sm(.63,.97,cos(a))*(1-cut)*(.42+.58*t)
 wx0=wid+.057*grow
 dy=wid+.001+(.032 if lady else .034)*grow-.011*sm(.78,1,t)
 ymid=mix(basey-.003,wy+.006,t**1.55)
 if role in ('tata','family_c'):ymid=mix(basey-.005,basey+.021,t**1.55)
 if wrap:
  wx0+=.010+.031*sin(pi*t);dy+=.008+.022*sin(pi*t)
  z+=.0084*sin(a+4*t);dy+=.005*sin(27*t-2*a)
 x=wx0*sin(a);y=ymid-dy*cos(a)
 C=paint(fabric,u.shape)
 zone=np.minimum(u,1-u)
 if wrap:
  C*=(.9+.092*sin(27*t-2*a))[...,None]
  C[(t<.049)|(abs(t-.121)<.012)]=trim
 else:
  # Hand-turned upper rim and stitched centre opening.
  C[(t<.037)|((zone<.006)&(cos(a)>.70)&(standing or depth>.014))]=trim
  C[(t>.076)&(t<.101)]=col(trim)*.80
  C*=(.963+.041*cos(a*7-3*t))[...,None]
 cloth('Collar • bound and faced',surface(x,y,z),C,True,'pin',.0014)
def apron(tone,edge,end):
 u,t=grid(54,143);a=2*pi*u
 h0=wz+.004
 fold=.0053*cos(18*a+2*t)+.0024*sin(11*a-2*t)
 q=sm(.06,.88,t)
 w=wx+.006+.038*q
 d=wd+.006+.030*q
 if role=='traveller':end+=.023*sin(5*a)+.015*cos(11*a+.9)
 if role in ('competitor','vishakha','karthik','messenger'):end+=.036*sin(a)
 z=mix(h0,end+.008*cos(3*a),t)
 p=surface((w+fold*q)*sin(a),wy-(d+fold*q)*cos(a),z)
 co=paint(tone,t.shape)*(.966+.05*cos(18*a+2*t)*q-.047*gauss((t-.085)/.12))[...,None]
 co[(t>.96)|(abs(t-.902)<.013)]=edge
 co[(abs(t-.93)<.009)&(cos(86*a)>.1)]=col(edge)*1.27
 if role in ('vishakha','guard'):
  q=(u*29-(np.floor(t*9)%2)*.5)%1
  v=(t*9)%1
  co[(v>.91-.75*(q-.5)**2)|(q<.052)]=col(edge)*.71
 cloth('Tunic • pleated skirt and split edge',p,co,True,'core',.0018,.005)
def tie(tone,trim,side=1):
 x0=side*wx*.53;y0=wy-wd*.896-.008
 sphere('Sash • knot',[x0,y0,wz],[.021,.016,.017],tone,'core')
 for j in [0,1]:
  u,t=grid(43,23,False);end=.096+.061*j
  x=x0+(u-.5)*(.024+.012*t)+side*t*(.032-.041*j)+.006*sin(4*t)
  y=y0-(.014+.012*j)*sm(0,.66,t)-.003*sin(4*pi*u+.54*sin(t*5))-.009*sin(t*pi)
  z=wz-end*t+.005*sin(2*pi*u)*t
  c=paint(tone,u.shape)*(.96+.076*cos(4*pi*u))[...,None]
  c[(abs(t-.89)<.023)|(t>.965)]=trim
  cloth('Sash • folded tails',surface(x,y,z),c,False,'core',.0013,.006)
def change_colour(ob,c):
 a=ob.data.color_attributes.active_color;b=raw(a.data,'color_srgb',len(a.data),4)[:,:3];f=b.mean(1);avg=np.median(f)
 tone=col(c)[None,:]*np.clip((f/(avg+.00001))[:,None],.65,1.24)
 if ob.name.startswith('Handloom'):tone=mix(tone,b,sm(.149,.263,abs(f-avg))[:,None])
 dye(ob,tone)
def attach(name,center,radii,c):
 return sphere(name,center,radii,c,'core',dim=(16,27))
def tailor():
 global tree,wy,wd,wx,wz
 a,b,c=paintset
 bust={
 'ila':b,'tata':a,'karthik':a,'vishakha':b,'kalanemi':a,'devadatta':b,'dronavarma':b,'king':a,'guru':a,'boy':a,'child':a,'mother':b,
 'healer':a,'sister':a,'villager':a,'boatman':a,'messenger':b,'scribe':a,'guard':a,'gatekeeper':a,'delegate':a,'announcer':a,'wind_master':a,'attendant':a,
 'elder':a,'competitor':a,'student':a,'traveller':a,'karthik_follower':a,'spy':a,'family_a':b,'family_b':a,'family_c':b,'family_d':a
 }[role]
 trim=c if role not in ['king','karthik','announcer','vishakha','guard','delegate','karthik_follower','healer','wind_master','child'] else b
 if role in ['vishakha','guard','karthik_follower']:trim=c if role!='karthik_follower' else gold
 bot=b if role in ('boy','boatman','messenger','guard','announcer','attendant','competitor','student','traveller','family_d') else c if role in ('guru','villager','elder','family_b') else a
 if role=='karthik_follower':bot=col('c27f35')
 if role=='vishakha':bot=col('294132')
 if role=='spy':bot=col('695c4b')
 if role=='guru':bot=b
 if role=='devadatta':bot=b
 belt={'karthik':c,'guard':b,'vishakha':b,'family_b':b,'spy':b,'dronavarma':c,'gatekeeper':c,'sister':b,'kalanemi':a,'devadatta':col('734338'),'king':b,'karthik_follower':c,'delegate':b,'announcer':a,'boatman':col('ead1a5'),'child':c,'student':c,'family_d':a,'scribe':b}.get(role,c)
 obs=[o for o in sc.objects if o.type=='MESH' and not o.hide_render]
 shirt=next((o for o in obs if o.name.startswith(('Wardrobe • fitted','Wardrobe • smoothly','Continuous fitted'))),None)
 sash=next(o for o in obs if o.name.startswith('Handloom • folded'))
 qa=verts(sash)
 wx,wd,wb=(qa.max(0)-qa.min(0))*.5
 _,wy,wz=(qa.max(0)+qa.min(0))*.5
 traces=[];pf=[]
 for ob in [body,shirt]:
  if not ob:continue
  old=len(traces);traces.extend(verts(ob).tolist())
  pf.extend([[(v+old) for v in f.vertices] for f in ob.data.polygons])
 tree=BVHTree.FromPolygons(traces,pf)
 if shirt:change_colour(shirt,bust)
 # Line the inside edge of the shirt so the original neckline cannot break
 # through between the shoulder and the new band on a raised arm.
 bc=raw(body.data.color_attributes.active_color.data,'color_srgb',len(body.data.vertices),4)[:,:3]
 vx,vy,vz=verts(body).T
 patch=(vz>zc-.126)&(vz<zc+.012)&(abs(vx)<.105)
 if role=='tata':
  patch=((vz>.536)&(vz<zc+.01)&((abs(vx)<.105)|(vz>.703)))
  bc[patch]=bust
 else:bc[patch]=bust
 dye(body,bc)
 if shirt and role in ['guard','scribe','wind_master','king','delegate','kalanemi','devadatta','dronavarma','gatekeeper','spy']:
  bc[(vz>.62)&(vz<zc)&(abs(vx)>.084)]=bust
  dye(body,bc)
 change_colour(sash,belt)
 for o in obs:
  nm=o.name
  if nm.startswith(('Handloom • continuous bifurcated','Handloom • bias')):
   change_colour(o,bot)
   def folds(v):
    x,y,z=v.T
    L=sm(wz+.015,wz-.101,z)*sm(.09,.24,z)
    if 'bifurcated' in nm:
     # Cloth wrinkles bend toward the inside of the knee.
     q=np.abs(x)-.060
     theta=125*z+34*q+2.6*sin(z*26+abs(x)*19)
     x+=L*.0011*sin(theta)*np.sign(q);y+=L*.0017*cos(theta+.76)*np.sign(y-wy)
    else:
     x+=np.sign(x)*L*(.007*gauss((z-.126)/.14))
     y+=L*.004*sin(65*x+15*z)*gauss((z-.51)/.23)
   edit(o,folds)
  if nm.startswith('Handloom • continuous draped'):
   if role in ('tata','boatman','dronavarma','gatekeeper','traveller','villager','announcer','karthik_follower','family_b','sister','elder','guru','healer','messenger'):
    bpy.data.objects.remove(o,do_unlink=True);continue
   if role in ('ila','mother','family_a','family_c'):
    q=verts(o);cc=paint(a,(len(q),));u=np.arange(len(q))%37/36;t=np.floor(np.arange(len(q))/37)/(len(q)/37)
    cc*=(.96+.067*cos(8*pi*u+3*t)+.023*sin(16*pi*u-t))[:,None]
    f=np.minimum(u,1-u);cc[(f<.069)|(t>.95)]=c
    cc[(abs(f-.108)<.009)|(abs(t-.916)<.005)]=c
    cc[(f<.022)]=b
    dye(o,cc)
    def fan(v):
     x,y,z=v.T;g=sm(.83,.63,z)*sm(.475,.58,z)
     x+=(u-.5)*.022*g;y-=.004*g
    edit(o,fan)
  if nm.startswith('Ash seal'):
   def seat(v):v[:,1]+=.037
   edit(o,seat)
  if nm.startswith('Armour') and role=='vishakha':change_colour(o,col('544e3f'))
  if nm.startswith('Armour') and role=='guard':change_colour(o,col('af8745'))
 if role=='tata':
  apron(a,c,.442)
  covered=body.vertex_groups.get('Covered by tailored garment')
  if covered:covered.remove(np.flatnonzero(vz>wz-.023).tolist())
  u,t=grid(34,121);ang=2*pi*u
  v=surface((.09+.002*sin(14*ang))*sin(ang),-.021-(.067+.002*cos(11*ang))*cos(ang),mix(wz-.021,wz+.067,t))
  cloth('Tata • lower shirt tuck',v,a,True,'core',.0013)
  # Tied shoulder loop from the outer pack to the same armhole.
  pts=smoothpath([[.087,.094,.655],[.072,.066,.712],[.075,.036,.76],[.075,.015,.814],[.072,-.033,.837],[.066,-.082,.819],[.045,-.103,.747],[.036,-.112,.691],[.045,-.098,.573]])
  tube('Cord • pack strap',pts,.0074,'704326','core',.65)

  for o in obs:
   try:n=o.name
   except ReferenceError:continue
   if n.startswith('Wardrobe • Tata'):
    change_colour(o,col('875032'))
    def lower(v):
     x,y,z=v.T;y-=.042*sm(.6,.719,z)+.024
    edit(o,lower)
 if role=='guru':
  u,t=grid(32,136);ang=2*pi*u
  rad=.101+.003*sin(12*ang)*sin(pi*t)
  v=surface(rad*sin(ang),wy-.077*cos(ang),mix(wz-.06,wz+.098,t))
  cloth('Guru • tunic waist facing',v,bust,True,'core',.002)
  v=surface((wx+.009+.002*cos(9*t))*sin(ang),wy-(wd+.016+.003*sin(9*t))*cos(ang),wz+.067*(t-.37)+.003*sin(ang))
  cloth('Guru • wrap belt',v,c,True,'core',.0019)
 if role in ('karthik','vishakha','guard','boy','guru','attendant','student','elder','scribe','villager','traveller','family_b','family_d','karthik_follower','messenger','competitor','announcer','boatman','healer'):
  L={'scribe':.342,'elder':.416,'healer':.329,'vishakha':.386,'guard':.417,'boatman':.50,'family_d':.414,'karthik':.473,'traveller':.373}.get(role,.431)
  apron(bust,trim if role not in ['attendant','family_b','villager','boatman'] else bust*.80,L)
 overcollar({'messenger':a,'traveller':b,'vishakha':a}.get(role,bust),trim)
 if role in ('delegate','devadatta','kalanemi','spy','vishakha'):
  mantle({'king':a,'vishakha':a,'kalanemi':b}.get(role,a),trim,.071 if role!='spy' else .164)
 # The drape widths, ends and crossing angles are costume-specific.
 if role in ('kalanemi','devadatta','delegate','wind_master'):
  F=b if role in ('kalanemi','wind_master') else a
  for s in [-1,1]:
   shouldercloth(s,F,c if role!='wind_master' else a,.015 if role!='delegate' else .065,.051 if role!='delegate' else .082,.185,2)
   if role=='devadatta':
    attach('Metal • cloak pin',[s*.073,-.096,.788],[.017,.010,.017],gold)
 if role in ('king','tata','karthik','sister','villager'):
  s=-1 if role in ('tata','karthik') else 1
  shouldercloth(s,(c if role=='karthik' else b),c if role!='karthik' else b,.067 if role!='sister' else .058,.084 if role=='king' else .069,.152 if role in ['karthik','king'] else .402,1)
 if role in ('dronavarma','gatekeeper','guru','healer','elder','announcer','competitor','student','karthik_follower','messenger','sister'):
  size=.062 if role not in ['competitor','student','messenger'] else .026
  F={'dronavarma':a,'gatekeeper':b,'guru':b,'healer':b,'elder':b,'announcer':b,'competitor':a*.73,'student':b,'karthik_follower':a,'king':a,'messenger':col('5b3624'),'sister':b}[role]
  shouldercloth(1,F,c if role!='king' else b,-.069,size,.427,2)
 if role not in ('devadatta','wind_master','announcer','ila','family_a','family_c','mother','healer','sister','vishakha','karthik','king','delegate','scribe','kalanemi','spy'):
  tie(belt,trim,-1 if role in ('tata','villager','child','messenger','boatman') else 1)
 if role in ('king','karthik','devadatta','kalanemi','wind_master','announcer'):
  # Three graduated folds and the fabric turn at the gold border.
  u,t=grid(35,124);ang=2*pi*u
  off=.009+.003*cos(5*pi*t+.95*cos(2*ang))
  width=wx+off;depth=wd+off
  v=surface(width*sin(ang),wy-depth*cos(ang),wz+.056*(t-.45)+.005*sin(ang+.8*t))
  G=paint(belt,u.shape)*(.92+.085*cos(5*pi*t+.95*cos(2*ang)))[...,None]
  G[(t<.05)|(t>.96)]=trim
  cloth('Folded belt • woven return',v,G,True,'core',.0015)
  if role in ('king','karthik'):
   for j in range(3):attach('Metal • lion roundel',[.011,wy-wd-.015-.004*j,wz],[.025-.006*j,.005,.025-.006*j],gold*(1-.17*(j%2)))
  else:tie(belt,trim)
 if role=='ila':
  attach('Silver • mirror rim',[0,wy-wd-.002,wz],[.015,.004,.015],col('dfd6c8'))
  attach('Silver • mirror',[0,wy-wd-.005,wz],[.011,.004,.011],col('a2bac9'))
 if role in ('healer','traveller'):
  pt=np.array([-.082,wy-wd*.87,wz-.056])
  attach('Leather • medicine pouch',pt,[.034,.018,.041],'77432b')
  attach('Cord • gathered neck',pt+[0,0,.041],[.020,.011,.017],'bc873b')
  tube('Cord • belt loop',smoothpath([pt+[0,0,.047],pt+[0,.02,.073],pt+[0,.046,.044]]),.005,'4c2b20','core')
 if role=='boatman':
  for i in range(4):
   t=np.linspace(0,2*pi,42)
   tube('Rope • coil',surface(.084+(.039-i*.002)*cos(t),wy-.099-.004*i+.006*sin(2*t),wz-.069+(.066-i*.004)*sin(t)),.0042,'c58e47','core')
 if role in ['guard','vishakha']:
  u,t=grid(76,83,False);x=(u-.50)*(.169-.015*t)
  z=mix(wz+.018,.767-.032*abs(sin(2*pi*u)),t)
  y=fit(x,z,False,.014)+.004*cos(pi*u*8)
  v=surface(x,y,z)
  D=paint('39443a' if role=='vishakha' else '504734',u.shape)
  A=9*u-.5*(np.floor(8*t)%2)
  D*=(.86+.13*cos(2*pi*A))[...,None]
  D[((t*8)%1<.11+.49*(A%1-.5)**2)|(A%1<.058)]=trim*.81
  cloth('Armour • quilted foundation',v,D,False,'core',.0018)
 if role=='guard':
  t=np.linspace(0,2*pi,34)
  tube('Metal • key ring',surface(-.056+.016*cos(t),wy-wd-.003+0*t,wz-.013+.02*sin(t)),.0026,gold,'core')
  for i in range(3):
   t=np.linspace(0,1,9);x=-.058+(i-1)*(.009+t*.008)
   tube('Metal • prison key',surface(x,wy-wd-.004-.006*t,wz-.023-.046*t),.0033,gold,'core')
   attach('Metal • ward',[x[-1],wy-wd-.010,wz-.066],[.007,.004,.005],gold)
def monkey():
 # Broaden the ear rims and sweep the tips of Chinni's crest in the same
 # direction as the high curl of the tail. Keep all four paws on their rig.
 for o in parts:
  if 'ember crest' in o.name:
   def lick(v):
    x,y,z=v.T;j=sm(.847,1,z);x-=.058*j**1.55;y+=.053*j;z+=.042*j
   edit(o,lick)
  if 'rounded ear' in o.name:
   def ear(v):
    x,y,z=v.T;x*=1.065;z=.754+1.097*(z-.754)
   edit(o,ear)
  if 'cheek fur' in o.name:
   def fluff(v):
    x,y,z=v.T;x*=1.082;y-=.011;z-=.025
   edit(o,fluff)
 q=verts(body);cs=raw(body.data.color_attributes.active_color.data,'color_srgb',len(q),4)[:,:3]
 x,y,z=q.T;g=sm(.279,.449,y)*sm(.067,.223,z)
 cc=mix(cs,col('ffb33a'),.84*g[:,None]);dye(body,cc)
 for i in [-1,0,1]:
  t=np.linspace(0,1,24)
  tube('Chinni • chest ruff',surface(.049*i+.021*t,-.105-.036*sin(t*pi)+.001*t,.50-(.155-.049*abs(i))*t),.035*(1.032-t**1.5),'f2bc81','pin',.65)
