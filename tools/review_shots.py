"""Capture an actual performance frame in each shot and make a contact sheet."""
from pathlib import Path
import base64,json,os,sys,subprocess,time
from playwright.sync_api import sync_playwright
from render_studio import LAUNCH,open_session,ROOT
def review(eid='E001',width=234,at=.54,folder=None,selection=None):
    out=Path(folder or ROOT/'qa'/'layout');img=out/('frames_'+eid);img.mkdir(parents=True,exist_ok=True)
    started=time.time()
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.getenv('CHROME') or None,headless=True,args=LAUNCH)
        errors=[];p=open_session(b,ROOT/'ARKIES_Studio.html',None,eid,errors)
        cuts=p.evaluate('()=>arkies.script().cuts')
        rows=[]
        for i,c in enumerate(cuts):
            if selection and i not in selection:continue
            f=c['start']+int((c['end']-c['start'])*at)
            data,jpg=p.evaluate('([f,width])=>arkies.snap(f,{width,subtitles:true})',[f,width])
            if errors:raise RuntimeError(errors)
            (img/f'{i:03}.jpg').write_bytes(base64.b64decode(jpg))
            rows.append(data);print(i,f,c['label'],data['warnings'],round(time.time()-started,1),flush=True)
        b.close()
    (out/(eid+'_shots.json')).write_text(json.dumps(rows,indent=2))
    nx=min(6,len(cuts));ny=(len(cuts)+nx-1)//nx
    if not selection or all((img/f'{i:03}.jpg').exists() for i in range(len(cuts))):
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(img/'%03d.jpg'),'-vf',f'tile={nx}x{ny}:padding=3:color=0x23212d','-frames:v','1','-q:v','2',str(out/(eid+'_contact.jpg'))],check=True)
if __name__=='__main__':review(*(sys.argv[1:2] or ['E001']),selection=[int(i) for i in sys.argv[2:]] or None)
