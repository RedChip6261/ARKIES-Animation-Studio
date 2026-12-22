"""Smoke-test the real loopback launcher, its bundled editor, FFmpeg and result downloads."""
import json,os,sys,tempfile,threading,time,hashlib,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from render_studio import LAUNCH,ROOT
from launch_studio import LocalHTTP

def main():
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)
        for name in ('tools','data','audio','ARKIES_Studio.html'):
            if (ROOT/name).is_file():
                shutil.copyfile(ROOT/name,base/name)
            else:
                shutil.copytree(ROOT/name,base/name,ignore=shutil.ignore_patterns('.cache','__pycache__'))
        with LocalHTTP(0,base) as server, sync_playwright() as pw:
            t=threading.Thread(target=server.serve_forever,daemon=True)
            t.start()
            b=pw.chromium.launch(headless=True,executable_path=os.getenv('CHROME') or None,args=LAUNCH)
            page=b.new_page(viewport={'width':1140,'height':808})
            page.set_default_timeout(90000)
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('console',lambda m:errors.append(m.text[:240]) if m.type=='error' else None)
            try:
                page.goto(server.start_url)
                page.wait_for_function("window.arkies&&document.querySelector('#message').hidden")
                page.locator('#render').click()
                page.locator('#modal input[type=number]').nth(1).fill("6")
                page.locator('#modal select').first.select_option('360')
                page.get_by_role('button',name='Add range').click()
                page.locator('#submitLocal').click()
                page.wait_for_function("()=>/done|failed|cancelled/.test(document.querySelector('#localJobs').innerText)",timeout=180000)
                data=page.evaluate("()=>ARKIES_LOCAL.request('/api/status')")
                job=data['jobs'][0]
                print('Live local worker',job['name'],job['state'],job['done'],job['message'],flush=True)
                assert job['state']=='done' and job['done']==job['total']==3
                items={}
                for link in job['links']:
                    with page.expect_download(timeout=10000) as d:
                        page.get_by_role('link',name=link['label'],exact=True).click()
                    download=d.value
                    items[link['label']]=download.path().read_bytes()
                    print(download.suggested_filename,len(items[link['label']]),flush=True)
                report=json.loads(items['QA report'])
                assert report['technical_pass'] and report['decoded_frames']==3
                assert hashlib.sha256(items['MP4']).hexdigest()==report['sha256']
                assert items['Contact sheet'][:2]==b'\xff\xd8'
                assert len(json.loads(items['Frame log']))>0
                assert not errors,errors
                print('Browser submission and all four authenticated result downloads verified.')
            finally:
                if errors:print(errors,file=sys.stderr)
                b.close()
                server.shutdown()
                t.join(timeout=3)
if __name__=='__main__':main()
