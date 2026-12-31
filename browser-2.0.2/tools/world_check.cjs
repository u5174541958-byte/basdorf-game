// Reconstruct real streamed buffers including post-load façades, roads and yard patches.
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const {createCanvas}=require('@napi-rs/canvas');
const {D,read,json,h,J,api,open,G}=require('./world_context.cjs')();
const dir=process.argv[2];if(!dir)throw Error('Pass a temporary output directory');
fs.mkdirSync(dir,{recursive:true});
const save=(f,data)=>fs.writeFileSync(path.join(dir,f),data);
let mask;G.gl={activeTexture(){},bindTexture(){},texImage2D(){},pixelStorei(){},texSubImage2D(t,l,x,y,w,h,f,type,data){if(!l&&data.length===262144)mask=Buffer.from(data)}};
const base=process.argv.includes('--raw');
if(!base)G.clearance=api.clearanceMap(json('clearance-1928.json'));
const {yards,lamps,drives}=json('streets.json');Object.assign(G,{yards,streetLights:lamps,drives});
for(const k of api.OldTown.keys)for(const y of yards[k]||[]){const [x,,z]=y.rows[0][0];y.oldTown=api.OldTown.garden(x,z)}
const cv=createCanvas(1254,1254);api.avenueSigns(cv,G.avenue);api.districtSigns(cv,G);
const P=G.parts=new api.Parts(G,J);P.S={m:{u:4,n:1},a:{u:5,n:1}};
P.vao=(o,b,i)=>{o.b=Buffer.from(b.slice(0));o.i=Uint32Array.from(i)};
const report={files:0,near:0,far:0,hidden:0,badNormal:{},mixed:{},uv:{},materials:{},seams:0,seamPeak:0,triangles:0,instances:0,physics:0},inc=(o,k)=>o[k]=(o[k]||0)+1;
const atlas=new Set([32,33,34,35,36,37,38,39,74,112,113,114,115,120,127,130,131,132,137,140]);
const data=[],collision=[],records=[],grid=Array.from({length:6400},(_,i)=>({x:-487.5+25*(i%80),z:-487.5+25*Math.floor(i/80),tri:0,inst:0})),cell=(x,z)=>x>=-500&&z>=-500&&x<1500&&z<1500?grid[Math.floor((z+500)/25)*80+Math.floor((x+500)/25)]:null;
function check(p,j,o,near){
 const b=o.b,I=o.i;if(!I)return;
 assert.equal(I.length%3,0);const m=new Int16Array(b.buffer,b.byteOffset,b.length/2);
 for(let i=0;i<I.length;i+=3){
  let a=I[i]*10,c=I[i+1]*10,d=I[i+2]*10;assert(Math.max(a,c,d)+9<m.length,p.k);
  if(a===c||c===d||d===a){report.hidden++;continue}
  let mat=b[2*a+11];inc(report.materials,mat);
  if(mat!==b[2*c+11]||mat!==b[2*d+11])inc(report.mixed,mat);
  let X=p.x+(m[a]+m[c]+m[d])/600,Z=p.z+(m[a+2]+m[c+2]+m[d+2])/600;
  let issue='';
  for(const t of [a,c,d])if((b[t*2+8]|b[t*2+9]|b[t*2+10])===0){inc(report.badNormal,mat);issue='N';break}
  if(atlas.has(mat)){
   let ar=(m[a+6]-m[c+6])*(m[a+7]-m[d+7])-(m[a+6]-m[d+6])*(m[a+7]-m[c+7]);
   const swatch=[6,7].every(q=>m[a+q]===m[c+q]&&m[a+q]===m[d+q]);
   if(swatch&&mat===36)report.solidSamples=(report.solidSamples||0)+1;
   else {
    const neg=Math.min(m[a+6],m[a+7],m[c+6],m[c+7],m[d+6],m[d+7])<0;
    if(!base&&mat>=33&&mat<40&&h.includes('vM>=33.&&vM<40.?clamp(uv')){
      if(neg)report.atlasClamps=(report.atlasClamps||0)+1;
      const [a0,a1,c0,c1,d0,d1]=[a,a+1,c,c+1,d,d+1].map(t=>Math.max(47.5,Math.min(32719.5,mat===37?Math.abs(m[t+6]):m[t+6])));
      ar=(a0-c0)*(a1-d1)-(a1-c1)*(a0-d0);
    }else if(neg)ar=0;
    if(!ar){inc(report.uv,mat);issue='UV'}
   }
  }
  if(issue)records.push([p.k,near,i/3,issue,mat,X,Z]);
  const g=near&&cell(X,Z);if(g)g.tri++;
  report[near?'near':'far']++;
 }
}
(async()=>{
 await api.loadTrails(G,J);
 G.storeHall=api.Shop.design(true);G.dmHall=api.Dm.design();
 const solid=new api.Solid(G),H=new Map();
 for(let p of P.list){
  for(const near of [true,false]){
   const j=open(p.c,near?0:3),o={};assert.equal(j.c.join(','),p.k);report.files++;
   P.mesh(p,j,o);check(p,j,o,near);
   const groups=P.things(p,j);
   for(const g of groups)for(const [m,a,n] of g.l){
    assert(m&&m.lod);assert(a+n<=g.D.length/11);
    for(let i=a;i<a+n;i++){
     const vals=Array.from(g.D.subarray(11*i,11*i+11));
     assert(vals.every(Number.isFinite)&&vals.slice(4,7).every(s=>s>0));
     data.push([p.k,+near,m.i,...vals.slice(0,7)]);
     if(near){report.instances++;const g=cell(vals[0],vals[2]);if(g)g.inst++}
    }
   }
   if(!near)continue;
   const gi=api.inIndex(j.get('gi'));for(let i of gi)assert(i<j.get('gp').c/3);report.triangles+=gi.length/3;
   const a=api.inGrid(j.get('hg'));assert.equal(a.length,129*129);
   const hf=j.get('hf'),hk=j.get('hk'),x0=((p.ix+4)&7)*128,z0=((3-p.iz)&7)*128;
   H.set(p.k,Float64Array.from(a,y=>j.y+(j.h+y)/1000));
   for(let z=0;z<129;z++)for(let x=0;x<129;x++){
    const at=((z0+z)&1023)*1024+((x0+x)&1023),i=z*129+x;
    P.H[at]=H.get(p.k)[i];P.HF[at]=hf[i];P.HK[at]=hk[i];
   }
   mask=null;for(const _ of P.masks(j,x0*2,z0*2)){}assert(mask);save(p.k+'.mask',mask);
   const S=solid.add(j,p);report.physics+=S.length;
   for(let s of S){assert(Object.values(s).filter(v=>typeof v==='number').every(Number.isFinite));if(s.t===1)collision.push([p.k,s.x,s.z,s.r,s.y0,s.y1])}
   solid.remove(S);
  }
 }
 for(const p of P.list)for(const [dx,dz] of [[1,0],[0,1]]){
   const u=H.get(p.k),v=H.get([p.ix+dx,p.iz+dz].join(','));if(!v)continue;
   for(let i=0;i<129;i++){
    const dif=Math.abs(u[dx?129*i+128:i]-v[dx?129*i:16512+i]);report.seamPeak=Math.max(report.seamPeak,dif);
    report.seams++;
   }
 }
 for(let p of grid){assert(P.part(p.x,p.z));}
 assert.equal(report.files,512);assert.equal(report.seams,61920);assert(report.seamPeak<.0011);assert.deepEqual(report.mixed,{});assert.deepEqual(report.badNormal,{});
 for(let [f,d] of Object.entries({report,records,collision,data,grid}))save(f+'.json',JSON.stringify(d));
 console.log(report)
})().catch(e=>{console.error(e);process.exitCode=1});
