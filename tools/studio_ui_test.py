"""Interaction and WebGL smoke test for the self-contained editor."""
from pathlib import Path
import os,json,time
from playwright.sync_api import sync_playwright
def check():
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.getenv('CHROME') or None,headless=True,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required'])
  t=b.new_page(viewport={'width':1392,'height':870});t.set_default_timeout(120000)
  errors=[]
  def err(e):print('ERROR',str(e),flush=True);errors.append(str(e))
  t.on('pageerror',err);t.on('console',lambda m:err(m.text[:650]) if m.type=='error' else None)
  t.goto(Path('ARKIES_Studio.html').resolve().as_uri())
  t.wait_for_function("window.arkies&&document.querySelector('#message').hidden",timeout=150000)
  print('Open',t.evaluate("arkies.info()"),flush=True)
  Path('qa/ui').mkdir(exist_ok=True,parents=True)
  t.screenshot(path='qa/ui/Desktop.png')
  def run(s):return t.evaluate(s)
  print(run("""()=>{const $=i=>document.getElementById(i),click=i=>$(i).click(),panel=name=>Array.from($('panels').children).find(i=>i.innerText===name).click();const checks=[];function test(n,x){if(!x)throw Error(n);checks.push(n)}
   const init=+ $('clock').value;click('next');test('step',+$('clock').value===init+1);
   click('split');test('split',arkies.script().cuts.length===6);click('undo');test('undo',arkies.script().cuts.length===5);click('redo');test('redo',arkies.script().cuts.length===6);click('undo');
   panel('Cast');let s=document.querySelectorAll('#inspector select')[1];s.value='meditate';s.dispatchEvent(new Event('change'));test('motion',arkies.script().cuts[0].actors[0].motion==='meditate');click('undo');
   panel('Pose');panel('Camera');panel('Light & FX');panel('Dialogue');panel('Curves');click('addKey');test('curve',arkies.script().cuts[0].keys['camera.dist'].length===3);click('undo');
   click('render');Array.from($('modal').querySelectorAll('button')).find(b=>b.textContent==='Add range').click();test('queue',$('modal').innerText.includes('queue.json'));click('close');click('undo');
   const ep=id=>{$('episode').value=id;$('episode').dispatchEvent(new Event('change'))};ep('E108');test('script lock',!arkies.info().ready);ep('E001');test('54 cuts',arkies.script().cuts.length===54);
   panel('Dialogue');test('Telugu',document.querySelector('#inspector textarea').value.length>4);panel('Scene');ep('PERF');click('rig');click('rig');return checks}"""),flush=True)
  t.set_viewport_size({'width':412,'height':888});t.wait_for_timeout(1000);t.screenshot(path='qa/ui/Phone.png')
  print('Phone',run("({w:document.body.scrollWidth, viewport:innerWidth,canvas:document.querySelector('#screen').getBoundingClientRect().height})"),flush=True)
  print('GL',run('arkies.stage.renderer.getContext().getParameter(7938)'),flush=True)
  assert not errors,errors
  b.close()
if __name__=='__main__':check()
