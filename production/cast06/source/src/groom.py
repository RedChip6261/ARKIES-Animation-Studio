# Locks and regalia use the same local volume as the skull.
def hair():
 pale=role in ('tata','elder','dronavarma','family_c','gatekeeper')
 C=col('dad1c5' if pale else '21191f')
 if role in ('karthik','sister','child','student','karthik_follower','attendant'):C+=np.array([.03,.019,.004])
 def lock(P,r,c=C,name='Hair • swept lock',k=16):
  p=smoothpath(P,28);t=np.linspace(0,1,len(p));thick=(.026+.97*(1-t**2.45)**.79)*(.61+.47*sin(pi*t))
  tube(name,org+p*S,S*r*thick,c,'head',.88,k)
 def knot(o,r):
  sphere('Hair • chignon',org+S*np.array(o),S*np.array(r),C)
  t=np.linspace(.04,3.12,23)
  for i in range(9):
   a=i*2*pi/9+t*.6
   p=np.array(o)+surface(cos(a)*sin(t),sin(a)*sin(t),cos(t))*r*.95
   tube('Hair • twisted knot',org+p*S,.048*sin(t)*S,C*(.91+.19*cos(i)),'head',.93,12)
 bald=style in ['bald','teacher']
 hood=style in ['veil','hood']
 u,t=grid(62,148);a=2*pi*u;f=cos(a);d=sin(a)
 height=.718 if style in ['boy','flat','crop'] else .758
 edge=.163+.338*sm(-.84,.13,f)+sm(.22,.73,f)*(height-.49)-.033*gauss((f-.27)/.145)
 if style in ['part','bun','twintail']:edge+=.035*gauss((abs(d)-.36)/.21)*sm(0,.7,f)
 if bald:edge=np.maximum(edge,.774+.42*f)
 if hood:edge-=.042
 if style=='iron':edge-=.12*sm(.3,-.21,f)
 p=(1-t)*np.arccos(np.clip((edge-.536)/.524,-.999,.998))+.002*t
 if bald:p+=t*np.arccos(np.clip((.864-.10*f-.536)/.524,-.999,.999))
 A=16*a+2.9*sin(p*2)+.5*cos(7*a)
 v=(.006 if hood else .013)*cos(A)+.006*sin(A*1.73)
 if bald:v*=.56
 x=(W+(.032 if hood else .055)+v)*sin(p)*d
 y=.014-(.492+v)*sin(p)*f
 z=.536+(.539+v*sm(0,.43,p))*cos(p)
 y-=.159*sm(-.25,-1,f)*sm(.526,.11,z)
 if style in ["turban","wrap","travel"]:z-=.063*sm(.79,1,z)
 if style=='wave':z+=.044*sm(.79,1,z)
 if style=='crop' and role=='competitor':x*=1-.061*sm(.38,.89,d)
 color=paint(C,z.shape)*(.968+.146*cos(A)+.078*cos(A*2.01)+.043*sin(A*4))[...,None]
 if role in ['healer','wind_master','devadatta','delegate','villager','king']:
  g=sm(.66,.94,abs(d))*.54*sm(.8,.47,z) if role!='healer' else gauss((a-5.43-.31*t)/.058)
  color=mix(color,col('ccc6b9'),g[...,None])
 if bald:
  # A receding rim leaves the scalp visible.
  allow=sm(.38,-.15,f)
  x*=.71+.29*allow;y*=.71+.29*allow;z-=.22*(1-allow)
  y*=.89+.11*sm(.14,.56,z)
 cloth('Hair • shaped mass',org+S*surface(x,y,z),color,True,'head',.0013)
 for i in [-1,1]:
  if not hood:
   for j in range(5):
    a=1.25+.40*j
    X=i*(W+.015)*sin(a);Y=.022-.453*cos(a)
    end=.335-.046*j
    if style in ['bald','teacher']:end+=.012
    if bald:
     XX=(W+.014)*sin(a)*i;YY=.025-.411*cos(a)
     for m in [0,1]:
      lock([(XX*.63,YY*.69,.768),(XX*.943,YY*.91,.696-.041*j),(XX*1.098,YY,.559-.046*j),(XX*1.123,YY+.060,.487-.046*j),(XX*(1.24-.093*m),YY+.1+.04*m,.485-.046*j+.036*sin(j+m))],.083,C*(.84+.19*cos(j+m)))
     continue
    if role in ['king','wind_master','announcer','family_b','kalanemi']:end-=.089
    if role=='kalanemi':end=-.33
    lock([(X*.84,Y*.91,.705),(X,Y,.546),(X*1.02,Y+.058,.384),(X*1.07,Y+.118,end+.07),(X*1.12,Y+.115-.026*j,end)],.054 if j==0 else .079,C*(1+.061*(j%3)))
  if style in ('part','bun','twintail','veil','iron'):
   for j in range(3):
    a=.081*j
    lock([(i*.006,-.336+a,.797+a),(i*.114,-.397+a,.831+a*.75),(i*.248,-.313+a,.733+a*.67),(i*W,-.183+a,.617+a*.45),(i*(W+.039),.038+a,.508)],.045+.013*j,C*(1+.14*j))
   lock([(i*.268,-.28,.677),(i*(W-.026),-.247,.543),(i*(W-.046),-.213,.443),(i*(W+.034),-.157,.332),(i*(W+.026),-.142,.265),(i*(W+.006),-.164,.225)],.016 if role!='kalanemi' else .029)
   if role in ['mother','sister','ila','family_c']:
    lock([(i*W,-.203,.675),(i*(W+.091),-.142,.566),(i*(W+.056),-.136,.437),(i*(W+.118),-.096,.268),(i*(W+.092),-.104,.166)],.009)
 if style in ('boy','flat') or role=='family_d':
  t=1 if role!='student' else -1
  for j in range(-4,5):
   x=.081*j;f=x/W;z=.59+.048*cos(j*3.1)+.018*abs(j) if style=='boy' else .626-.04*j
   z=max(.518,z)
   lock([(x*.67-.074*t,-.18,.966),(x*.859-.066*t,-.354+.083*f*f,.853),(x*.94,-.443+.18*f*f,.730),(x+.049*t,-.456+.196*f*f,z+.07),(x+.074*t,-.446+.159*f*f,z+.028*sin(j*4))],.067 if style=='flat' else .072,C*(.90+.19*cos(2*j)))
  if role=='family_d':lock([[0,-.258,.92],[-.062,-.239,1.031],[.045,-.232,1.109],[.182,-.25,1.085]],.061)
 if style in ('wave','smooth','crop','prince','silver','band','warrior','royal','hood'):
  high=style in ['wave','prince','smooth','crop','hood']
  s=1 if role in ['karthik','attendant','spy','villager'] else -1
  count=5 if high else 3
  for j in range(count):
   a=j/(count-1);e=.58+.23*a
   f=.054 if role in ('karthik_follower','competitor','announcer') else 0.
   lock([(s*-.208,-.291+.18*a,.715+.193*a),(s*-.056,-.425+.172*a,.792+.155*a+f),(s*.157,-.408+.183*a,.774+.185*a+f),(s*.303,-.287+.145*a,.67+.21*a),(s*(W+.053),-.192+.21*a,e),(s*(W+.112),-.099+.239*a,e+.047)],.069 if high else .053,C*(.93+.21*a))
  if high:
   lock([(s*-.05,-.376,.815),(s*.088,-.444,.801),(s*.175,-.445,.685),(s*.238,-.379,.641),(s*.315,-.323,.680)],.041)
   lock([(s*-.058,-.359,.828),(s*-.209,-.348,.786),(s*-.314,-.223,.671),(s*-.393,-.149,.592),(s*-.458,-.093,.637)],.062)
 if style in ['teacher','prince','bun','warrior']:
  high=style in ['teacher','prince']
  knot([0,.244 if high else .455,1.011 if high else .318],[.17,.18,.15] if high else [.214,.166,.188])
  if high:
   t=np.linspace(0,2*pi,48);tube('Metal • knot tie',org+surface(.169*cos(t),.23+.164*sin(t),.957+0*t)*S,.019*S,gold if role=='karthik' else '6b3025',axis=(0,0,1))
 if role in ('announcer','competitor','karthik_follower','boy','family_d','villager','student'):
  # A different parting and offset silhouette for each adolescent and adult.
  s=-1 if role in ['competitor','announcer','student'] else 1
  rise={'announcer':.151,'karthik_follower':.126,'competitor':.096,'villager':.044,'student':.024,'boy':.019,'family_d':.039}[role]
  for j in range(6):
   t=j/5;z=.91+rise-.203*t
   x=s*(.06+.27*t)
   lock([(s*-.216,-.111-.263*t,.942-.125*t),(s*-.05,-.154-.257*t,z+.062),(x,-.211-.213*t,z+.088),(x+.126*s,-.238-.114*t,z+.023),(x+.112*s,-.243-.11*t,z-.051),(x+.04*s,-.272-.165*t,z-.126)],.076*(1-.25*t),C*(1.04+.21*sin(j)))
   if role in ['competitor','announcer']:
    a=j*.42+.872;l=-1 if role=='competitor' else 1
    lock([(l*.17,-.16,.793),(l*.268,-.266,.817),(l*.39*sin(a),-.379*cos(a),.89-.071*j),(l*.496*sin(a),-.497*cos(a),.761-.089*j),(l*.46*sin(a),-.467*cos(a),.711-.08*j),(l*.397*sin(a),-.422*cos(a),.785-.076*j)],.092,C*(.91+j*.041))
 if style=='twintail':
  for i in (-1,1):
   X=i*(W+.045)
   for j in [-1,0,1]:
    lock([(X*.72,.082,.439),(X*.91,.078,.297),(X*1.098,.101,.194),(X*1.12+.069*j,.161,.082),(X*1.04+.067*j,.233,.005+.023*j)],.079,C*(1+.134*j))
   for j in [-1,1]:
    lock([(X,.061,.299),(X*1.126,.034,.316+.057*j),(X*1.26,.021,.322+.094*j),(X*1.344,.015,.341+.118*j)],.049,'a32422','Ribbon • double bow')
   sphere('Ribbon • tie',org+S*np.array([X,.024,.298]),S*np.array([.082,.082,.061]),'b22e22')
 if style in ['part','veil']:
  # A crown plait leaves the head and settles onto the moving upper back.
  n=114;t=np.linspace(0,1,n);end=.523 if role in ['ila','mother'] else .585
  p=smoothpath([[0,org[1]+.32*S,org[2]+.37*S],[0,.044,zc+.023],[.008,.069,zc-.045],[.004,.078,.694],[-.011,.083,end]],n)
  if role=='vishakha':p[:,1]+=.075*sm(0,.56,t)
  for i in range(3):
   a=10.7*pi*t+i*2*pi/3
   r=.012*(1-.47*t)
   tube('Braid • plait',p+surface(cos(a)*r,.73*r*sin(2*a),0),.0108*(1-.46*t),C*(.94+.13*i),'core',k=12)
  if role=='ila':
   t=np.linspace(.0,1,252);a=2*pi*10*t
   tube('Silver wire • braid spiral',np.column_stack([np.interp(t,np.linspace(0,1,n),v) for v in p.T])+surface(.022*cos(a)*(1-.46*t),.020*sin(a)*(1-.46*t),0),.00175,'ede6db','core')
  sphere('Metal • braid ferrule',p[-1],[.013,.013,.007],gold if role!='ila' else 'd4d0c1','core')
  t=np.linspace(0,1,20);tube('Hair • braid end',p[-1]+surface(.008*t*t,.002*sin(pi*t),-.064*t),.012*(1.08-t**3),C,'core')
 if style in ('iron','royal','prince','wrap','turban','travel','band'):
  u,v=grid(39,146);a=2*pi*u
  reg=style in ['iron','royal','prince']
  color=col({'iron':'433a42','prince':'f0bc55','royal':'d7a23f','travel':'aa866a','turban':'8c2930','wrap':'4b4146','band':'546b8d'}[style])
  z0=.672 if reg or style=='band' else .619
  top={'iron':.972,'prince':.729,'royal':1.042,'travel':1.084,'turban':1.116,'wrap':1.073,'band':.804}[style]
  z=z0+(top-z0)*v-.061*(1-cos(a))*(1-v)
  if style=='iron':z+=v**2*(.253*np.maximum(cos(11*a),0)**2+.136*gauss(np.minimum(a,2*pi-a)/.12))
  if style=='royal':z+=.102*v**2*cos(6*a)**6
  rad=.042-.036*v if reg else (.032+.016*sin(pi*v) if style=="band" else .070+.029*sin(pi*v))
  if not reg:
   F=pi*(4.3*v+.557*sin(a*2+3*v))
   rad+=.009*sin(F*2);z+=.044*sin(a+.35)*cos(v*pi)*sm(1,.758,v)
   if style!='band':z+=.05*sm(.56,1,v)
  if style in ('wrap','travel','turban','royal'):rad-=.404*sm(.73,1,v)**1.71
  p=surface((W+rad+.021)*sin(a),.015-(.501+rad)*cos(a),z)
  cs=paint(color,a.shape)
  if reg:
   cs*=(.89+.091*cos(18*a)+.137*cos(20*pi*v))[...,None]
   cs=np.where((((v<.075)|(abs(v-.78)<.04))|(cos(a*11)>.95))[:,:,None],color*1.24,cs)
  else:
   cs*=(.92+.113*sin(F*2))[...,None]
   if style=='turban':cs[np.abs(v-.467-.277*sin(a))<.052]=gold
  cloth('Crown • raised edge' if reg else 'Cloth • folded headwrap',org+S*p,cs,True,'head',.0014)
  if reg or style=='turban':
   pt=org+S*np.array([0,-.576 if not reg else -.534,z0+.066])
   sphere('Crown • rosette',pt,S*np.array([.096,.047,.105])*(.56 if style=='prince' else 1),color if style=='iron' else gold)
   sphere('Gem • central stone',pt+[0,-.035*S,0],S*np.array([.044,.029,.067])*(.6 if style=='prince' else 1),'841b27' if style!='iron' else '231d29')
  if style=='band':
   for j in [0,1]:
    u,t=grid(36,9,False);l=.336 if role=='wind_master' else .103
    v=surface(-.018-.023*j-(.09-.018*j)*sin(t*pi*.73)+.017*(u-.5),org[1]+.432*S+.055*sm(0,.33,t)+.01*sin(t*9+j),org[2]+.62*S-l*t*(1-j*.179))
    cloth('Ribbon • tails',v,color,False,'core',.001,wind=.009)
 if style=='iron':
  for i in [-1,1]:
   for j in range(9):
    a=1.045+.223*j;X=i*W*sin(a);Y=.033-.475*cos(a)
    pts=[(X*.77,Y*.79,.945),(X,Y,.706),(X*1.132,Y+.036,.44),(X*1.163,Y+.097,.087),(X*1.29,Y+.159+.23*sm(0,4,j),-.39),(X*1.64,Y+.163+.27*sm(0,4,j),-1.12),(X*1.7,Y+.215+.34*sm(0,4,j),-1.73-.311*sin(1.43*j))]
    if j<2:pts=pts[:4]+[(i*.423,-.252,-.254),(i*.583,-.543,-.552),(i*.716,-.679,-1.245+.271*j)]
    lock(pts,.099 if j>=2 else .053,C*(.83+.21*cos(j)))
 if hood:
  u,v=grid(64,85,False);a=(u*2-1)*pi
  hairlong=style=='iron'
  H=1.162 if not hairlong else .87
  ang=pi*.747+.371*sm(.598,.90,v)+.07*sm(.23,0,v)
  A=(u*2-1)*ang
  radius=np.sqrt(np.maximum(.001,1-np.maximum(0,(v-.605)/.395)**2))
  z=-.566+(H+.566)*v-.109*sm(.34,0,v)*cos(A)**2
  w=.515+.051*sm(.3,.8,v)+.32*sm(.37,0,v)
  rad=radius*(w+.024*cos(9*A+.51*sin(9*v)))
  p=surface(rad*sin(A),.108+radius*(.699+.023*cos(14*A))*cos(A),z)
  if not hairlong:
   p[:,:,1]-=.319*sm(.74,1,v)
   p[:,:,1]-=.158*sm(.32,0,v)*sm(.15,-.56,cos(A))
   p[:,:,1]+=.093*sm(.51,.02,v)*sm(.15,.56,cos(A))
  else:
   p[:,:,1]+=.553*sm(.72,.16,v)
  cc=paint({'vishakha':'243529','messenger':'d08c26','spy':'32392c','kalanemi':'201b22'}[role],u.shape)
  cc*=(.969+.068*cos(10*A+3*v))[...,None]
  if not hairlong:cc[(np.minimum(u,1-u)<.026)&(np.minimum(u,1-u)>.009)]=gold if role!='spy' else col('766954')
  cloth('Hood • folded edge' if not hairlong else 'Hair • long mantle',org+S*p,cc,False,'head',.0016)
