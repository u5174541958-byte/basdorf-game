// Run from the repository root. Tests use production map blobs, not mock plots.
const fs=require('fs'),vm=require('vm'),z=require('zlib'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync('dist/'+f,'utf8'),html=read('index.html');
const map=JSON.parse(html.split('if(!window.__noboot)start(')[1].split('})')[0]+'}');
const {yards,lamps}=JSON.parse(read('streets.json'));
const scope={TextDecoder,hyp:Math.hypot,clamp:(v,a,b)=>Math.max(a,Math.min(v,b))};
vm.runInNewContext([read('fronts.js'),read('oldtown.js'),'const E=614.4;',
 html.slice(html.indexOf('const TYP='),html.indexOf('function inDelta')),
 html.slice(html.indexOf('class Solid{'),html.indexOf('class Game{')),
 'this.B=OldTown;this.World=Solid;'].join('\n'),scope);
const G={J:map,ground:()=>-4,yards,streetLights:lamps,districts:JSON.parse(read('districts.json')),avenue:JSON.parse(read('prenzlauer/route.json'))};
const B=scope.B,S=new scope.World(G);
let count=0,surfaces=0;
for(const k of B.keys){
 for(const yard of yards[k]||[]){const [x,,z]=yard.rows[0][0];yard.oldTown=B.garden(x,z)}
 const [a,d]=k.split(',').map(Number),p={x:(a+.5)*153.6,z:(d+.5)*153.6,c:map.chunks[k],k};
 for(const near of [true,false]){
  const raw=z.gunzipSync(fs.readFileSync('dist/'+p.c[near?0:3]));
  const J=scope.openPart(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.length));
  const {out,walls,pavingTris}=B.model(k,near);
  for(const cell of out)for(const t of cell.tri){
   assert([16,22].includes(t.length)&&t.every(Number.isFinite));
   assert(Math.abs(Math.hypot(...t.slice(4,7))-1)<.002);
   for(let j=7;j<16;j+=3){
    assert(Math.abs(t[j]-p.x)<163.835&&Math.abs(t[j+2]-p.z)<163.835);
    assert(Math.abs(t[j+1]-J.y)<163.835);
   }
   count++;
  }
  assert(pavingTris.length%9===0&&pavingTris.every(Number.isFinite));
  surfaces+=pavingTris.length/9;
  for(const row of walls)assert(row.length===7&&row.every(Number.isFinite));
  if(near){J.oldWalls=walls;J.oldPaving=pavingTris;S.add(J,p)}
 }
}
assert(B.model('0,0').out.length===0);
function walkable(x,z,r=.29){
 const y=S.floor(x,z,1.3);
 return S.free(x,z,r,y+.21,y+1.79)
}
for(const [x,z] of [[-145.8,1225],[-143,1254],[-98.8,1391]])assert(walkable(x,z),'Blocked jump '+[x,z]);
assert(!walkable(-151.86-.172*6,1229.13-.985*6),'Fence lost');
assert(!walkable(-167.66+2.54*.872,1218.11+2.54*.4896),'Front bay lost');
for(let i=-1;i<=35;i+=.25){
 const x=-151.437-.997*i,z=1231.92-.077*i;
 assert(walkable(x,z),'Blocked path '+[x,z]);
 if(i>=2)assert(S.floor(x,z,1)>-3.6,'Missing pavement '+[x,z])
}
console.log('Mesh and collision checks passed.',count,'triangles in both LODs,',surfaces,'paving triangles.');
