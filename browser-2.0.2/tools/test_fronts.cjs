const fs=require('fs'),vm=require('vm'),z=require('zlib'),assert=require('assert'),exec=require('child_process').execFileSync;
const html=fs.readFileSync('dist/index.html','utf8'),read=h=>JSON.parse(h.split('if(!window.__noboot)start(')[1].split('})')[0]+'}');
const map=read(html),old=read(exec('git',['show','fde3678:dist/index.html'],{encoding:'utf8',maxBuffer:8000000}));
delete old.build;delete map.build;
// Only the audited road overlay may extend the original world metadata.
assert.deepStrictEqual(map.roadPass,JSON.parse(fs.readFileSync('dist/roads-198.json','utf8')));
const {roadPass,...unchanged}=map;
assert.deepStrictEqual(unchanged,old);
const before=exec('git',['show','fde3678:dist/index.html'],{encoding:'utf8',maxBuffer:8000000});
const base=before.slice(before.indexOf(' mesh(p,J,own){'),before.indexOf(' vao(own,b,ix,st){')).replace(' mesh(',' oldMesh(');
const fronts=fs.readFileSync('dist/fronts.js','utf8'),data=JSON.parse(fs.readFileSync('dist/fronts.json'));
const {yards}=JSON.parse(fs.readFileSync('dist/streets.json'));const scope={yards,map,fs,z,assert,console,TextDecoder,Buffer,data};vm.createContext(scope);
vm.runInContext(fronts+'\n'+html.slice(html.indexOf('const TYP='),html.indexOf('class Parts{'))+'\nconst test={'+base+','+html.slice(html.indexOf(' mesh(p,J,own){'),html.indexOf(' vao(own,b,ix,st){'))+`,G:{J:map,facades:data,yards,gl:{}},map,vao(own,buf,ix){own.b=Buffer.from(buf);own.ix=ix}};const toss=b=>{};
let chunks=0,changed=0,doors=0,guard=0;
for(const [k,c] of Object.entries(map.chunks)){
 const [a,d]=k.split(',').map(Number),p={x:(a+.5)*153.6,z:(d+.5)*153.6,c,k};
 for(const near of [true,false]){
  const raw=z.gunzipSync(fs.readFileSync('dist/'+c[near?0:3])),J=openPart(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.length)),own={};
  const H=frontsFor(test.G,p,near);
  for(const h of H)for(const t of h.tri){
   assert(t.length===16||t.length===22);assert(t.every(Number.isFinite));
   for(let j=7;j<16;j+=3){if(!map.surveyBuildings?.[k]?.includes(h))assert(t[j]>500||t[j+2]>500);assert(Math.abs(t[j]-p.x)<163.83&&Math.abs(t[j+2]-p.z)<163.83)}
   if(t.length===22)assert(t.slice(16).every(x=>x>=0&&x<=1));
  }
  if(near)doors+=data[k]?.doors.length||0;
  test.mesh(p,J,own);chunks++;if(!own.b)continue;
  const B=own.b,I=own.ix;for(let i=0;i<I.length;i+=3){
   const o=I[i]*20,m=B[o+11];assert(o<B.length);
   if(m>=108){changed++;assert(B[I[i+1]*20+11]===m&&B[I[i+2]*20+11]===m);for(let t of [o,I[i+1]*20,I[i+2]*20])assert(B.readInt16LE(t)/200+p.x>500||B.readInt16LE(t+4)/200+p.z>500)}
  }
  if(a<4&&d<4){
  const check={};test.oldMesh(p,J,check);
  const old=check.b,prev=check.ix;
  for(let o=0;o<old.length;o+=20)if(old.readInt16LE(o)/200+p.x<=500&&old.readInt16LE(o+4)/200+p.z<=500){
   assert(old.compare(B,o,o+20,o,o+20)===0);
  }
  for(let i=0;i<prev.length;i++){const o=prev[i]*20;if(old.readInt16LE(o)/200+p.x<=500&&old.readInt16LE(o+4)/200+p.z<=500)assert(I[i]===prev[i])}
  for(let t=0;t<B.length;t+=20)if(B.readInt16LE(t)/200+p.x<500&&B.readInt16LE(t+4)/200+p.z<500){assert(B[t+11]<108);guard++}}
  if(near&&['-2,4','-1,4','-1,5'].includes(k)){fs.writeFileSync('/tmp/b'+k,B);fs.writeFileSync('/tmp/i'+k,Buffer.from(Uint32Array.from(I).buffer));fs.writeFileSync('/tmp/y'+k,String(J.y))}
 }
}
console.log({chunks,changed,doors,guard});assert(chunks===512&&doors===235&&guard>0);
`,scope);
