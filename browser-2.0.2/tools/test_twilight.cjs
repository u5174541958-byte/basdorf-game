// Check registered lights, the timed decorations, mode switching, persistence and spawn settings.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const h=fs.readFileSync('dist/index.html','utf8');
const js=fs.readFileSync('dist/fronts.js','utf8');
const settings=h.split('/* Keep the old persisted indices')[1].split('*/')[1].split('</script>')[0];
let saved='2',hotkey;
const G={},controls={},document={createElement(){return {style:{},setAttribute(){}}},body:{appendChild(v){controls.last=v}}};
const context={G,window:{},document,addEventListener(key,callback){if(key==='keydown')hotkey=callback},assert,
 localStorage:{getItem:k=>saved,setItem:(k,v)=>saved=v},console};
vm.createContext(context);
vm.runInContext(js+'\n'+settings,context);
const press=()=>hotkey({code:'KeyN',repeat:false});
assert.equal(G.twilight,false);
assert.equal(G.dim,.61);
for(const id of ['0','1','3','2']){
 press();assert.equal(saved,id);assert.equal(G.twilight,id==='3');
}
context.window.basdorfTwilight();assert.equal(saved,'3');assert.equal(G.twilight,true);
const rebuilt={};context.window.applyBasdorfTime(rebuilt);assert.deepEqual(G,rebuilt);
controls.last.onclick({stopPropagation(){}});assert.equal(saved,'2');
assert.equal((h.match(/id="dusk(Netto|Street|Rewe)"/g)||[]).length,3);
vm.runInContext('G.J={};'+
'const sources=nettoLighting();assert.equal(sources.length,8);'+
'assert(sources.every(r=>r.length===4&&r.every(Number.isFinite)));'+
'const surface=nettoModel(true).tri;'+
'for(const [x,y,z] of sources){assert(surface.some(t=>t[0]===136&&Math.hypot(t[7]-x,t[8]-y,t[9]-z)<.61))}'+
'let total=0;'+
'for(const k of ["0,1","0,0"]){'+
' G.storeHall={winter:false};assert.equal(frontsFor(G,{k},true).length,0);'+
' G.storeHall.winter=true;assert.equal(frontsFor(G,{k},false).length,0);'+
' const {tri}=frontsFor(G,{k},true)[0];assert(tri.length>240);'+
' for(const t of tri){assert(t.every(Number.isFinite));assert([135,64].includes(t[0]));'+
'  for(let j=7;j<16;j+=3){assert(t[j+1]>5.30&&t[j+1]<6.79);assert.equal(Math.floor(t[j]/153.6)+","+Math.floor(t[j+2]/153.6),k)}'+
'  if(t[0]===135)total++;}'+
'} console.log("Twilight, regular modes, source matching and winter garlands OK. Bulbs",total/8);',context);

