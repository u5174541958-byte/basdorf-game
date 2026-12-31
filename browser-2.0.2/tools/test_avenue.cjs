// Validate the shipping geometry and camera controls without WebGL.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync('dist/index.html','utf8'),avenue=JSON.parse(fs.readFileSync('dist/prenzlauer/route.json'));
for(const [,source] of html.matchAll(/<script>([\s\S]*?)<\/script>/g))new vm.Script(source);
const nodes={},game={res:1},history=[],G={avenue,ground:()=>1,gl:{isContextLost:()=>false},resize(){},stream(){},parts:{ready:()=>true},frame({p,f}){assert.ok([...p,...f].every(Number.isFinite));assert.ok(Math.abs(Math.hypot(...f)-1)<1e-6);history.push(p)}};
const $=sel=>{assert.ok(html.includes('id="'+sel.slice(1)+'"'),sel);return nodes[sel]??={focus(){},setPointerCapture(){}}};
const ctx=vm.createContext({G,game,performance,$,addEventListener(){},rad:v=>v*Math.PI/180,still(){},busy:false,last:0});
vm.runInContext(fs.readFileSync('dist/fronts.js','utf8')+'\n'+html.slice(html.indexOf('const tour='),html.indexOf('function tick(now)'))+'\ntourUI();this.state=tour;',ctx);
ctx.avenueSigns({width:1254,getContext:()=>new Proxy({},{get:()=>()=>{}})},avenue);
let count=0;
for(const [k,group] of Object.entries(avenue.groups)){
 const cells=ctx.avenueObjects(G,k);assert.equal(cells.length,group.length);count+=cells.length;
 const [x,z]=k.split(',').map(x=>(Number(x)+.5)*153.6);
 cells.forEach(({tri})=>{
  assert.ok(tri.length);
  for(const t of tri){
   assert.ok(t.length===22&&t.every(Number.isFinite));assert.ok(t.slice(16).every(v=>v>=0&&v<=1));
   for(let i=7;i<16;i+=3){assert.ok(Math.abs(t[i]-x)<163&&Math.abs(t[i+2]-z)<163);assert.ok(Math.hypot(t[i]-20,t[i+2]-320)>26)}
  }
 })
}
const P=avenue.path;
assert.equal(P.length,452);assert.equal(P.at(-1)[0],2251.49);
for(let j=1;j<P.length;j++){const [m,x,z]=P[j], [l,u,v]=P[j-1];assert.ok(m-l<=5&&m>l);assert.ok(Math.hypot(x-u,z-v)<5.01)}
$('#tourOpen').onclick();assert.ok(ctx.state.active);$('#tourNext').onclick();assert.equal(ctx.state.index,1);
$('#tourPrev').onclick();$('#tourAuto').onclick();
for(let d=0;d<2;d++){
 for(let i=0;i<452;i++)ctx.tourFrame(.95);
 assert.equal(ctx.state.index,d?0:451);assert.ok(!ctx.state.auto);
 if(!d){$('#tourTurn').onclick();$('#tourAuto').onclick()}
}
assert.deepEqual(history.map(p=>[p[0],p[2]]),[...P,...P.slice().reverse()].map(p=>p.slice(1,3)));
$('#tourSeek').value=137;$('#tourSeek').oninput();assert.equal(ctx.state.index,137);
const pad=$('#tourPan');pad.onpointerdown({pointerId:0,clientX:1,clientY:2});pad.onpointermove({pointerId:0,clientX:50,clientY:200});pad.onlostpointercapture();assert.ok(ctx.state.offset&&ctx.state.pitch);
$('#tourBack').onclick();assert.ok(!ctx.state.active);assert.ok(!$('#menu').hidden);
console.log(count,'objects,',history.length,'camera stops, both directions, seek, turn, pan and close OK');
// Garage openings use a glazed upper section, with opaque doors underneath.
for(const [type,expected] of [['fire',36],['rescue',12]]){
 const mesh=[];
 ctx.stationFront(mesh,type,avenue.labels);
 const panels=mesh.filter(t=>t[0]===67&&t[8]<1.26&&t[8]>-1.4&&t[5]===0&&t[4]!==0);
 assert(panels.length>=expected*2);
 assert(mesh.some(t=>t[0]===129));
 const [a,b,c,d]=avenue.labels[type],[l,u,r,v]=avenue.labels.vertical;
 assert(c<=l||a>=r||d<=u||b>=v,'overlap in sign artwork');
}
