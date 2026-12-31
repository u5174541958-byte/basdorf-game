// Confirm that every lamp has its own emitter at bulb height, including opposite arms.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const dir=path.join(__dirname,'../dist');
const read=f=>fs.readFileSync(path.join(dir,f));
const html=read('index.html').toString();
const map=JSON.parse(html.split('if(!window.__noboot)start(')[1].split('})')[0]+'}');
const src=JSON.parse(html.match(/lights=(\[\[.*?\]\]), walls=atob/)[1]);
assert(src.every(row=>row.length===4&&row.every(Number.isFinite)));
const walls=Buffer.from(html.match(/walls=atob\('([A-Za-z0-9+=/]+)'\)/)[1],'base64');
const lamps=src.filter(q=>q[3]<7),counts=[0,0,0,0];
const found=new Set();
function test(mi,x,y,z,yaw,sx,sy,sz){
 if(mi<23||mi>29)return;
 counts[+(x>500)*2+ +(z>500)]++;
 const c=Math.cos(yaw),s=Math.sin(yaw);
 for(const offset of mi===24?[-.62,.62]:[0]){
  const X=x+offset*sx*c+(mi===28?.98:0)*sz*s;
  const Y=y+[4.14,3.98,4.11,4.11,4.11,6.91,3.62][mi-23]*sy;
  const Z=z-offset*sx*s+(mi===28?.98:0)*sz*c;
  const id=lamps.findIndex(([a,b,d,k],i)=>mi-23===k&&!found.has(i)&&Math.hypot(X-a,Y-b,Z-d)<.002);
  assert(id>=0,'missing fixture at '+[X,Y,Z]);
  found.add(id);
 }
}
for(const [file] of Object.values(map.chunks)){
 const buf=require('node:zlib').gunzipSync(read(file));
 const end=8+buf.readUInt32LE(4),meta=JSON.parse(buf.toString('utf8',8,end));
 const [o]=meta.a.id;
 const base=((end+3)&~3)+o;
 for(const [mi,start,n] of meta.inst)if(mi>=23&&mi<=29)
  for(let j=start;j<start+n;j++){
   const v=Array.from({length:7},(_,i)=>buf.readFloatLE(base+4*(11*j+i)));
   v[0]+=(meta.c[0]+.5)*153.6;v[1]+=meta.y;v[2]+=(meta.c[1]+.5)*153.6;
   test(mi,...v);
  }
}
for(const group of Object.values(JSON.parse(read('streets.json')).lamps))for(const row of group)test(...row);
assert.equal(found.size,lamps.length);
assert.equal(src.filter(q=>q[3]===12).length,11);
assert.equal(src.filter(q=>q[3]===13).length,14);
assert.equal(src.filter(q=>q[3]===7).length,12);
assert.equal(walls.length,src.filter(v=>v[3]<8).length*64);
assert(src.slice(0,walls.length/64).every(v=>v[3]<8));
assert(walls.some(v=>v<240)&&walls.every(v=>v<=240));
console.log({counts,bulbs:found.size,allSources:src.length,wallRays:walls.length});
