"""Original, deterministic non-musical location effects in a separate stem."""
import numpy as np,sys,wave,math,json
from scipy.signal import butter,sosfilt
rate=48000;length=150*rate
def save(x,path):
 a=np.rint(x*32767)
 assert len(x)==length and np.max(abs(a))<32767
 with wave.open(path,'wb') as f:
  f.setparams((1,2,48000,0,'NONE',''));f.writeframes(a.astype('<i2').tobytes())
def read(n):
 with wave.open('build/'+n+'.wav') as f:return np.frombuffer(f.readframes(length),'<i2').astype(float)/32767.
def fx():
 rng=np.random.default_rng(10207);a=np.zeros(length)
 def put(t,x):
  i=round(t*rate);a[i:min(length,i+len(x))]+=x[:max(0,length-i)]
 def wind(t,d,lo,hi,g,att=.26,rel=.30,rate0=.71):
  n=int(rate*d);u=np.arange(n)/rate
  v=sosfilt(butter(3,[lo,hi],fs=rate,btype='band',output='sos'),rng.standard_normal(n))
  v*=g/np.std(v)
  amp=.68+.19*np.sin(rate0*u+.3)+.13*np.cos(u*rate0*3.2)
  put(t,v*amp*np.minimum(1,np.minimum(u/(d*att),(d-u)/(d*rel))).clip(0,1))
 def strike(t,fs,amt,decay):
  x=np.arange(round(6.1*decay*rate))/rate;v=np.zeros_like(x)
  for i,f in enumerate(fs):
   v+=np.exp(-x*(1+.39*i)/decay)*np.sin(2*math.pi*f*x)/(1+i*.68)
  v*=np.minimum(1,x*2700);put(t,amt*v)
 def bubbles(t,d,rate0,level):
  for tt in sorted(rng.uniform(t,t+d,int(rate0*d))):
   x=np.arange(3100)/rate;f=rng.lognormal(math.log(825),.59)
   q=rng.uniform(.003,.010)
   b=np.minimum(1,x*2100)*np.exp(-x/q)*np.sin(2*math.pi*x*f*(1+x*11))
   put(tt,b*level*rng.uniform(.38,1.23)*min(1,(tt-t)*10,(t+d-tt)*9))
 # Quiet moving air at the open doorway. Short shifts in the sound of the foliage.
 for t in np.arange(0,149,8.5):
  wind(t,min(12.,150-t),100,450,.00295,.22,.32,.85)
  wind(t,min(11.,150-t),660,2980,.00117,.31,.23,1.45)
 for t in [1.8,7.6,12.2,29.3,33.1,45.6,50.3,58.8,64.,73.1,83.3,93.6,105.3,111.6,123.4,134.4,144.7]:
  wind(t,rng.uniform(2.3,4.9),1200,4900,.0021,.42,.52,2.86)
 # Seating weight, fabric, cord and bedside movements.
 for t,d,g in [(.11,1.1,.013),(1.04,.42,.009),(4.5,.61,.005),(10.48,1.28,.006),(12.46,1.32,.011),(14.07,1.49,.009),(16.35,.87,.006),(20.85,.73,.012),(22.44,.81,.009),(23.65,.68,.006),(25.55,.26,.009),(26.19,.63,.008),(28.91,1.82,.009),(34.21,.76,.006),(41.28,.53,.005),(46.56,.88,.006),(53.76,.94,.005),(59.45,1.05,.008),(62.73,.77,.007),(76.42,1.33,.009),(80.35,1.35,.006),(84.53,.75,.006),(94.12,.86,.012),(95.28,1.30,.008),(97.34,1.06,.007),(105.09,.4,.005),(113,1.25,.007),(131.61,.99,.009),(133.91,1.4,.005),(137.26,.87,.006),(139.02,.76,.006)]:
  wind(t,d,510,4350,g,.46,.48,6.4)
 for t in [.49,1.09]:
  wind(t,.27,64,395,.025,.045,.96);strike(t,[97,164,229],.027,.049)
 # Earthenware contacts and the short stream. Spout open in pour frames 26 to 63.
 for t,g in [(13.34,.025),(14.96,.015),(21.98,.041),(22.57,.047),(94.87,.022),(96.75,.012)]:
  strike(t,[794,1341,2170,3650],g,.059);strike(t+.005,[154,288],1.14*g,.043)
  wind(t,.118,600,3600,g*.28,.017,.98)
 wind(18.19,1.65,570,4420,.018,.16,.21,8.7)
 wind(18.27,1.52,156,656,.012,.18,.23,6.8)
 bubbles(18.25,1.61,113,.022);bubbles(19.89,.24,13,.023)
 strike(82.69,[179,342,621],.033,.041)
 # Kitchen. Boil, small lid chatter, ember crackles and the seal's pulse.
 for t in np.arange(99.7,149,6.):
  wind(t,min(8.,150-t),125,740,.005,.16,.23)
  wind(t,min(8.,150-t),2110,6175,.00137,.20,.25)
 for t,d,g in [(100.,1.94,.011),(102.,8.9,.0028),(111.,2.4,.013),(113.5,34.9,.0024)]:
  bubbles(t,d,34,g)
 for t in [100.37,100.82,101.26,106.18,111.53,111.87,112.52,112.83,118.93,127.23,136.81]:
  g=.012 if t<102 or 111<t<113 else .0036
  strike(t,[526,1083,1766,2893],g,.051);strike(t+.051,[1001,1807,3390],g*.61,.023)
 for t in rng.uniform(100.13,149,125):
  wind(t,.036,870,5900,rng.uniform(.002,.01),.012,.95)
 for t in [125.43,126.27,127.36,147.10,147.87,148.89]:
  g=.038 if t<140 else .068
  strike(t,[67,95,142],g,.113);strike(t+.126,[51,102],g*.68,.103)
  wind(t-.147,.621,62,326,g*.25,.25,.76)
 a[-26000:]*=np.linspace(1,0,26000)
 return a
def mix():
 x=read('dry');y=read('courtyard')
 assert np.all(x[939200:1148800]==0)
 z=x+.88*y
 print('fx and mix peaks',np.max(abs(y)),np.max(abs(z)))
 return z
if __name__=='__main__':save(fx() if sys.argv[1]=='foley' else mix(),sys.argv[2])
