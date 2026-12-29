// Run from the repository root with node scripts/test_rank.cjs
const assert=require('node:assert/strict');
const html=require('node:fs').readFileSync('ui.html','utf8');
const part=(start,end)=>html.split(start)[1].split(end)[0];
const elements={}, $=id=>elements[id]??={value:'',focus(){}};
const Option=function(textContent,value){Object.assign(this,{textContent,value})};
const select=$('weights');
select.replaceChildren=function(...items){this.options=items;this.value=items[0]?.value||''};
Object.defineProperty(select,'selectedIndex',{get(){return this.options.findIndex(o=>o.value===this.value)}});
const setup=Function('$','Option','function autoFit('+part('function autoFit(','let hubPlans')+
 'function rankGGUF('+part('function rankGGUF(','function showDrive(')+';return setupAutoFit')($,Option);
const G=2**30, gpu=[{dedicated:8*G,name:'test'}];
const files=[['huge',40],['medium',18],['small',4],['large',12],['other',24],['adapter',1],['split-01-of-02',8],['mid',16]]
 .map(([name,n])=>({path:name+'.gguf',size:n*G,format:'GGUF'}));
const names=()=>select.options.map(o=>o.value.split('.')[0]);
setup(files,16*G,gpu,true);
assert.deepEqual(names(),['large','small','medium','mid','other','huge','adapter']);
assert.equal(select.value,'large.gguf');
$('hybridPick').onclick();
assert.equal(select.value,'medium.gguf');
const layers=$('gpuLayers');
layers.value='0';layers.valueAsNumber=0;layers.oninput();
assert.deepEqual(names().slice(2,4),['mid','medium']);
assert.equal(select.value,'medium.gguf');
assert.match($('fitDetail').textContent,/Over estimated budget.*18\.00 GiB/);
layers.value='';layers.oninput();
assert.match($('fitDetail').textContent,/Hybrid trial/);
setup(files,null,gpu,false);
assert.equal(names()[0],'huge');
assert.equal($('launch').disabled,true);
setup([],0,[],true);
assert.equal(select.options.length,0);
assert.equal($('launch').disabled,true);
