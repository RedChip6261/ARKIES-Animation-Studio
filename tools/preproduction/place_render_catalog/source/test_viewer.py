import contextlib, http.server, threading, pathlib, functools, sys
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(sys.argv[1]).resolve(); QA=pathlib.Path(sys.argv[2]).resolve()
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT))
svr=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=svr.serve_forever,daemon=True).start()
with sync_playwright() as p:
 br=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
 page=br.new_page(viewport={'width':780,'height':850})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:'+str(svr.server_port)+'/index.html',wait_until='networkidle')
 page.locator('.card').first.click();page.locator('#show3D').click()
 page.wait_for_function("document.querySelector('#webglStatus').textContent.startsWith('Loaded ')",timeout=30000)
 print(page.locator('#webglStatus').inner_text())
 canvas=page.locator('#viewport canvas');canvas.screenshot(path=str(QA/'three_webgl_before.png'))
 box=canvas.bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2
 page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+90,y+35,steps=10);page.mouse.up();page.wait_for_timeout(350)
 canvas.screenshot(path=str(QA/'three_webgl_after.png'))
 page.locator('#showStill').click();assert page.locator('#large').is_visible();assert not page.locator('#viewerWrap').is_visible()
 assert not errors,errors
 br.close()
svr.shutdown()
from PIL import Image,ImageStat,ImageChops
a=Image.open(QA/'three_webgl_before.png').convert('RGB');b=Image.open(QA/'three_webgl_after.png').convert('RGB')
assert max(ImageStat.Stat(a).stddev)>10
assert ImageChops.difference(a,b).getbbox() is not None
print('PASS browser actual Three.js canvas, visible rendered geometry, drag orbit changed pixels, back to Blender still')
