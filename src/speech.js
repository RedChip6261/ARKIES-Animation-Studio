// Telugu spelling -> estimated articulatory events. Measured alignments can
// use the same [{start, end, viseme, mouth}] format in seconds.
export const VISEMES = ["rest","A","I","O","U","M","E","F","S","L"];
const vowels = {
  A:"అఆా", I:"ఇఈిీృౄఋౠ", O:"ఒఓొో", U:"ఉఊుూ", E:"ఎఏెే",
  AI:"ఐై", AU:"ఔౌ"
};
const consonants = {M:"పఫబభమంఁ",F:"వ",S:"శషసచఛజఝ",L:"లళరఱటఠడఢణతథదధన"};
const find=(table,c)=>Object.keys(table).find(key=>table[key].includes(c));
export function teluguVisemes(text, durationSecs) {
  if(!Number.isFinite(durationSecs)||durationSecs<=0)return [];
  const chars=Array.from(String(text).normalize("NFC")), cues=[];
  let total=0;
  function push(v,d,m=1){
    const p=cues.at(-1);
    if(v==='rest'&&p?.viseme==='rest'){p.end=total+=d;return}
    cues.push({start:total,end:total+=d,viseme:v,mouth:m});
  }
  push('rest',.15,0);
  for(let i=0;i<chars.length;i++){
    const c=chars[i], next=chars[i+1]||" ", v=find(vowels,c);
    if(v){
      if(v==="AI"||v==="AU"){push("A",.74);push(v[1],.72)}
      else push(v,"ఆాఈీఊూఏేఓో".includes(c)?1.58:1);
    } else if(/[క-హఱళఴఁంః]/u.test(c)){
      const closed=next==="్", id=find(consonants,c);
      if(id)push(id,closed?.50:.68);
      else push("A",closed?.29:.46,.27);
      if(!closed&&!/[ఁంః]/u.test(c)&&!/[ా-ౌౢౣ]/u.test(next))push("A",.85,.73);
    } else if(/[ఽ్‌‍]/u.test(c)){continue}
    else if(/\s/u.test(c))push("rest",.47,0);
    else if(/[,;:–-]/u.test(c))push("rest",1.7,0);
    else if(/[.!?।…]/u.test(c))push("rest",2.35,0);
    else if(/[a-z0-9]/i.test(c))push(/[bpm]/i.test(c)?"M":/[ei]/i.test(c)?"I":/[ou]/i.test(c)?"O":"A",.9,.68);
  }
  push("rest",.35,0);
  return cues.map(c=>({...c,start:c.start*durationSecs/total,end:c.end*durationSecs/total}));
}
export function speechAt(cues,t) {
  let lo=0,hi=cues.length;
  while(lo<hi){const j=(lo+hi)>>1;if(cues[j].end<=t)lo=j+1;else hi=j}
  let x=cues[lo];
  if(!x||!(t>=x.start))return {viseme:"rest",mouth:0};
  // Overlap adjacent shapes to prevent abrupt width and jaw changes.
  const span=Math.min(.043,(x.end-x.start)*.48);
  const prev=cues[lo-1], next=cues[lo+1];
  let other=null,b=0;
  if(prev&&prev.end===x.start&&t-x.start<span){other=prev;b=.5*(1-(t-x.start)/span)}
  if(next&&next.start===x.end&&x.end-t<span){other=next;b=.5*(1-(x.end-t)/span)}
  return {viseme:x.viseme,mouth:x.mouth??1,coarticulation:other?{viseme:other.viseme,mouth:other.mouth??1,blend:b}:null};
}
export function validateAlignment(cues, durationSecs) {
  const issues=[];
  if(!Array.isArray(cues)||!cues.length)return {ok:false,issues:['Empty alignment']};
  let prevEnd=0;
  for(let i=0;i<cues.length;i++){
    const c=cues[i];
    if(!VISEMES.includes(c.viseme))issues.push(`cue[${i}] unknown viseme ${c.viseme}`);
    if(!(Number.isFinite(c.start)&&Number.isFinite(c.end)&&c.end>=c.start))issues.push(`cue[${i}] invalid interval`);
    if(c.start<prevEnd-1e-4)issues.push(`cue[${i}] overlaps previous`);
    if(Number.isFinite(durationSecs)&&c.end>durationSecs+0.05)issues.push(`cue[${i}] exceeds duration`);
    prevEnd=Math.max(prevEnd,c.end||0);
  }
  return {ok:issues.length===0,cues:cues.length,issues};
}

