// An unhosted editor stays self-contained. Only the loopback launcher supplies a bridge.
export function localQueue(container,packet){
  const client=window.ARKIES_LOCAL;
  if(!client)return;
  const dialog=container.closest('dialog');
  function make(kind,where,props={}){
    const n=document.createElement(kind);Object.assign(n,props);where.appendChild(n);return n;
  }
  const panel=make('section',container,{className:'local-render'});
  const bar=make('div',panel,{className:'row'});
  make('h3',bar,{textContent:'This computer'});
  make('span',bar,{className:'spacer'});
  const send=packet.jobs.length?make('button',bar,{id:'submitLocal',className:'hot',textContent:'Render locally'}):null;
  const note=make('p',panel,{className:'hint',textContent:'Checking local jobs…'});
  note.setAttribute('role','status');
  const list=make('div',panel,{id:'localJobs'});
  let timer,request=0,previous='';
  const alive=()=>dialog.open&&panel.isConnected;
  const stop=()=>{clearTimeout(timer);request++};
  dialog.addEventListener('close',stop,{once:true});
  function show(jobs){
    if(!alive())return;
    const key=JSON.stringify(jobs);
    if(previous===key)return;
    previous=key;
    list.replaceChildren();
    for(const job of jobs.slice().reverse()){
      const row=make('article',list,{className:'job'});
      const heading=make('div',row,{className:'row'});
      make('strong',heading,{textContent:job.name});
      make('span',heading,{className:'spacer'});
      make('small',heading,{textContent:job.state+' · '+job.done+' / '+job.total});
      make('progress',row,{max:job.total,value:job.done});
      make('p',row,{className:'hint',textContent:job.message});
      const actions=make('div',row,{className:'row'});
      const cmd=({queued:'Cancel',running:'Cancel',failed:'Retry',cancelled:'Retry'})[job.state];
      if(cmd){
        const b=make('button',actions,{textContent:cmd});
        b.onclick=()=>{b.disabled=true;run('/api/'+cmd.toLowerCase(),{id:job.id},b)};
      }
      for(const {label,url} of job.links)if(/^\/files\/[a-f0-9]{24}\/[a-z]+$/.test(url)){
        make('a',actions,{href:url,textContent:label,download:''});
      }
    }
  }
  async function run(path,body,button){
    const id=++request;
    clearTimeout(timer);
    const post=!!body;
    if(post)note.textContent='Sending to the local worker…';
    if(send)send.disabled=post;
    try{
      const {jobs}=await client.request(path,body);
      if(id!==request||!alive())return;
      show(jobs);
      const count=jobs.filter(v=>['queued','running','cancelling'].includes(v.state)).length;
      note.textContent=count?count+' pending. Progress updates every 24 rendered frames. You can close this panel. Keep the launcher open.':
        jobs.length?'Open a result below. Sending an identical job again reuses this session’s result.':
        'One CPU job runs at a time. Saved project changes and the queued ranges will be sent together.';
      if(count)timer=setTimeout(()=>run('/api/status'),1450);
    }catch(e){
      if(!alive()||id!==request)return;
      note.textContent=e.message+' ';
      make('button',note,{textContent:'Refresh',onclick:()=>run('/api/status')});
    }finally{if(id===request){if(send)send.disabled=false;if(button)button.disabled=false}}
  }
  if(send)send.onclick=()=>run('/api/queue',packet,send);
  run('/api/status');
}
