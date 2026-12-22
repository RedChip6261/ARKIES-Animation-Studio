"""Sample the actual cel stage, independent of the editable proposal and JavaScript playback rate."""
from pathlib import Path
import base64,os,json,sys,time,hashlib,subprocess
from playwright.sync_api import sync_playwright
from render_studio import ROOT,LAUNCH,open_session

def render(mode='all',where=None,width=360):
    out=Path(where or ROOT/'qa'/'look')
    out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('CHROME') or None,args=LAUNCH,headless=True)
        errors=[];p=open_session(browser,ROOT/'ARKIES_Studio.html',None,'E001',errors)
        ep=p.evaluate('()=>arkies.script()')
        begin=time.perf_counter()
        items=[]
        def snap(label,f,**patch):
            stats,data=p.evaluate("""async ([e,patch,f,width])=>{
               const old=arkies.script(),cut=e.cuts.find(c=>c.start<=f&&c.end>f);
               Object.assign(cut,patch);
               arkies.set(e);
               try{return await arkies.snap(f,{width,subtitles:false})}
               finally{arkies.set(old)}
             }""",[ep,patch,f,width])
            if errors:raise RuntimeError(errors)
            pixels=base64.b64decode(data)
            (out/(label+'.jpg')).write_bytes(pixels)
            items.append(dict(label=label,frame=f,triangles=stats['triangles'],warnings=stats['warnings'],vertices=stats['verts'],
                              hash=hashlib.sha256(pixels).hexdigest(),blur=stats.get('blurPx'),focus=stats.get('focusDistance')))
            print(label,stats['triangles'],stats['warnings'],round(time.perf_counter()-begin,2),flush=True)
        if mode in ('pen','all'):
            for t in [0,25,42,57,80]:snap(f'pen{t}',1799+t)
        if mode in ('land','all'):
            for name,y,distance,angle,elevation,field in [('stairs',410,2060,0,2,39),('river',410,1970,-4,8,40),('cave',438,1850,0,3,42)]:
                cam=dict(mode='fixed',x=0,y=y,z=0,dist=distance,az=angle,el=elevation,fov=field)
                for n in (0,1):
                    snap(name+str(n),420+26*n,environment=name,actors=[dict(id='krishna',motion='breathe',x=0,z=0,yaw=-20)][:n],camera=cam,keys={})
        if mode in ('fx','all'):
            cam=dict(mode='portrait',dist=606,el=4,az=22)
            for name,opt in [('normal',{}),('blur',dict(defocus=7)),('rack',dict(defocus=7,focusOffset=830)),('glow',dict(defocus=7,roll=6)),('return',{})]:
                snap(name,439,camera={**cam,**opt},keys={},bloom=.65 if name=='glow' else 0)
            assert items[-1]['hash']==items[-5]['hash']
            assert len(set(d['hash'] for d in items[-4:]))==4
            for f in [417,435,460]:
                snap('sword'+str(f),f,camera=dict(mode='full',az=32,el=6,dist=1580),
                     actors=[dict(id='krishna',motion='sword')],fx='blade',environment='training',keys={})
            snap('pulse',6548,emitter=0)
            snap('pulseAuto',6548)
            assert items[-1]['hash']==items[-2]['hash']
        if mode in ('grasp','all'):
            snap('close',4092,camera=dict(mode='fixed',x=-60,y=384,z=207,az=-10,el=14,dist=215),keys={})
            for t in [0,26,44,64,84,101,109]:snap(f'grasp{t}',4028+t)
        if mode=='paths':
            for t in (4652,4711,4712,4746,4799,4800,5045,5320,5410,5433,5501,5566,5651,6549,6592,6638):
                snap(f'frame{t}',t)
        browser.close()
    (out/(mode+'.json')).write_text(json.dumps(items,indent=2))
    return items
if __name__=='__main__':render(*(sys.argv[1:3] or ['all']),width=int(sys.argv[3]) if len(sys.argv)>3 else 360)

