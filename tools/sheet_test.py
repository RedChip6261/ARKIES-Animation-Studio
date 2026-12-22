"""Exercise the user-facing model library, preserve actor sheets and confirm the shot is unchanged."""
import sys,os,time,hashlib,json
from pathlib import Path
from playwright.sync_api import sync_playwright
from render_studio import LAUNCH,ROOT

def main(names):
    out=ROOT/'qa'/'sheets'
    out.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,executable_path=os.getenv('CHROME') or None,args=LAUNCH)
        p=browser.new_page(viewport={'width':1300,'height':884},offline=True)
        p.set_default_timeout(240000)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda m:errors.append(m.text[:500]) if m.type=='error' else None)
        p.goto((ROOT/'ARKIES_Studio.html').as_uri())
        p.wait_for_function("window.arkies && document.querySelector('#message').hidden")
        p.get_by_role('button',name='Models',exact=True).click()
        before=p.evaluate("JSON.stringify(arkies.script())")
        for index,name in enumerate(['krishna','shiva','guru','boy','student','ila','tata']):
            if names and name not in names:continue
            start=time.monotonic()
            p.locator('#library .clip').nth(index).click()
            p.get_by_role('button',name='Render sheet',exact=True).click()
            p.wait_for_function("document.querySelector('.model-sheet')||!document.querySelector('#modal button.hot').disabled")
            assert p.locator('.model-sheet').count(),(p.locator('#modal').inner_text(),errors)
            with p.expect_download() as d:
                p.get_by_role('button',name='Save sheet',exact=True).click()
            path=out/d.value.suggested_filename
            d.value.save_as(path)
            pixels=path.read_bytes()
            assert pixels[:2]==b'\xff\xd8' and len(pixels)>50000
            p.locator('#close').click()
            assert p.evaluate("JSON.stringify(arkies.script())")==before
            print(name,round(time.monotonic()-start,2),'s',len(pixels),'bytes',hashlib.sha256(pixels).hexdigest(),flush=True)
            assert not errors,errors
        browser.close()
if __name__=='__main__':main(sys.argv[1:])
