from pathlib import Path
import http.server,socketserver,threading
from playwright.sync_api import sync_playwright
class Server(socketserver.TCPServer):allow_reuse_address=True
http=Server(('127.0.0.1',0),http.server.SimpleHTTPRequestHandler);port=http.server_address[1]
threading.Thread(target=http.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    page=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
    errors=[];page.on('pageerror',lambda err: errors.append(str(err)))
    page.goto(f'http://127.0.0.1:{port}/index.html',wait_until='networkidle')
    page.wait_for_function('window.__propReady && window.__propReady.sections > 0',timeout=30000)
    assert page.evaluate('window.__propCatalog.length')==67
    for prop in ['P015','P010','P036','P067']:
        page.locator('#filter').fill(prop);page.locator('#entries button').first.click()
        page.wait_for_function(f'window.__propReady.id==="{prop}" && window.__propReady.sections>0',timeout=30000)
        print('VIEWER PASS',prop,page.evaluate('window.__propReady'))
        assert page.locator('#front').evaluate('(im)=>im.complete&&im.naturalWidth===360')
    page.locator('#filter').fill('P010');page.locator('#entries button').first.click();page.wait_for_function('window.__propReady.id==="P010"',timeout=30000)
    page.screenshot(path='ThreeJS_Prop_Viewer_Mobile.png',full_page=True)
    print('errors',errors);assert not errors;b.close()
http.shutdown()
