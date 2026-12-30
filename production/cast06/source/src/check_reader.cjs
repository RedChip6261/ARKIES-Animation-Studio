const fs=require('fs'), vm=require('vm'),assert=require('assert');
const markup=fs.readFileSync(process.argv[2],'utf8');
const src=markup.split('<script>')[1].split('</script>')[0];
assert(markup.indexOf('</style>')!==-1);
const obj=()=>({style:{},dataset:{},setAttribute(n,v){this[n]=v},add(o){this.opts.push(o)},replaceChildren(...args){this.nodes=args},opts:[],setPointerCapture(){}});
let el={},tabs=[],snaps=[];
for (const m of markup.matchAll(/ id="([^"]+)"/g)) el[m[1]]=obj();
for(const m of markup.matchAll(/data-mode="([^"]+)"/g)) {let e=obj();e.dataset.mode=m[1];tabs.push(e)}
for(const m of markup.matchAll(/data-step="([^"]+)"/g)) {let e=obj();e.dataset.step=m[1];snaps.push(e)}
el.stage.dataset.tab='compare';
let document={getElementById:n=>el[n],querySelectorAll:s=>s==='[data-mode]'?tabs:snaps,createElement:obj};
let ctx={document,window:{addEventListener(){}},Option:function(s,i){this.label=s;this.value=i},setInterval(){},clearInterval(){}};
vm.runInNewContext(src,ctx);
assert.strictEqual(el.choose.opts.length,38);
assert.strictEqual(tabs.length,4);assert.strictEqual(snaps.length,4)
let total=0;
for (let i=0;i<38;i++){
  const test=new Set();
  el.choose.value=i;el.choose.onchange();
  assert(el.name.textContent.length>1);
  for(const t of tabs) {
    t.onclick();
    for(let f=0;f<24;f++) {
      el.range.value=f;el.range.oninput();
      assert(el.reference.src.startsWith('data:image/'));assert(el.render.src.startsWith('data:image/'));
      if(t.dataset.mode==='compare')test.add(el.render.src);
    }
  }
  assert.strictEqual(test.size,24);
  total+=test.size;
}
el.next.onclick();assert.strictEqual(el.name.textContent,'Krishna');
el.previous.onclick();assert.strictEqual(el.choose.value,37);
console.log(total,'angles, 4 modes, 38 characters. All controls exercised with simulated DOM.');
