from pathlib import Path
from playwright.sync_api import sync_playwright
import base64,time,json,sys,os
def launch(p):
 return p.chromium.launch(executable_path=os.environ.get('CHROME'),headless=True,args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--autoplay-policy=no-user-gesture-required','--disable-dev-shm-usage'])
def tab(b,url='render',w=430,h=815):
 page=b.new_page(viewport={'width':w,'height':h})
 page.on('pageerror',lambda e:print('ERR',e,e.stack[:350]))
 page.on('console',lambda m:print('>',m.type,m.text[:320]))
 page.goto(Path('Krishna_360.html').resolve().as_uri()+'?'+url)
 page.wait_for_function('!!window.snap',timeout=15000)
 return page
def run(dest,shots):
 folder=Path(dest);folder.mkdir(parents=True,exist_ok=True)
 with sync_playwright() as p:
  b=launch(p);page=tab(b)
  st=time.time()
  for k,(name,frame,opts) in enumerate(shots):
   if k==0: print('Rendering',dest,frame,opts,flush=True)
   stat,dat=page.evaluate('([f,o])=>snap(f,o)',[frame,opts])
   if not dat:raise RuntimeError('no frame')
   (folder/(str(name)+'.jpg')).write_bytes(base64.b64decode(dat))
   if not k%24:print(k+1,stat,round(time.time()-st,1),flush=True)
  b.close()
if __name__=='__main__':
 args=sys.argv[1:];d,mode,res=args[:3];w,h=map(int,res.split('x'))
 run(d,[(i,*((lambda f,a=None,e=None,z=None:(float(f),dict(width=w,height=h,mode=mode,az=a,el=e,zoom=z)))(*map(float,v.split(','))))) for i,v in enumerate(args[3:])])
