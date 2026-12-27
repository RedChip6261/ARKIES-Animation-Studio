import sys,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent.parent;role=sys.argv[1];o=root/'output'/role
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH',str(root/'work'/'playwright'))
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle'])
 page=b.new_page(viewport={'width':1000,'height':900});errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
 page.goto((o/(role+'_360.html')).as_uri(),wait_until='load');page.wait_for_function("document.querySelector('aside').hidden===true",timeout=45000)
 page.screenshot(path=str(o/'three_live_preview.png'))
 canvas=page.locator('canvas');box=canvas.bounding_box();page.mouse.move(box['x']+box['width']*.55,box['y']+box['height']*.5);page.mouse.down();page.mouse.move(box['x']+box['width']*.72,box['y']+box['height']*.5,steps=6);page.mouse.up()
 page.get_by_role('button',name='Index curl test').click();page.wait_for_timeout(150)
 page.screenshot(path=str(o/'three_live_pose_preview.png'))
 assert not errors,errors
 b.close()
 q=json.load(open(o/'three_viewer_qa.json'));q['browser_runtime']='PASS: actual local Chromium WebGL2 canvas, drag orbit and index pose button executed; desktop headless only';q['page_errors']=errors;(o/'three_viewer_qa.json').write_text(json.dumps(q,indent=2))
 print(role,'BROWSER_PASS')
