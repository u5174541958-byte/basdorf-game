// Rebuild a portable, self-contained GLB per high-detail asset with Node, sharp and @napi-rs/canvas.
// Run "node tools/export_library.cjs OUTPUT_DIRECTORY" outside the deployed site.
'use strict';
const fs=require('fs'),path=require('path'),sharp=require('sharp'),assert=require('node:assert/strict');
const {createCanvas}=require('@napi-rs/canvas');
const {read,J,api,open,G,json}=require('./world_context.cjs')(true);
const target=process.argv[2];if(!target)throw Error('Provide a folder for the library');
fs.mkdirSync(target,{recursive:true});
const save=(f,b)=>fs.writeFileSync(path.join(target,f),b);
const tex=new Map(),catalog=[],models=open(J.core);
const white=[1,1,1],linear=v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4;
const srgb=arr=>arr.map(x=>linear(x/255));
const sub=(a,b)=>a.map((v,i)=>v-b[i]),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function unit(a){const l=Math.hypot(...a);return l>1e-10?a.map(v=>v/l):[0,1,0]}
function vertex(p,n,c,u=[0,0]){return {p,n,c,u}}
function start(name,cat,origin='local'){
 const g={asset:{version:'2.0',generator:'BASDORF 1.9.28'},scene:0,scenes:[{nodes:[]}],nodes:[],meshes:[],materials:[],images:[],textures:[],accessors:[],bufferViews:[],buffers:[]};
 let mats=new Map(),textures=new Map(),chunks=[],bytes=0,faces=0,active;
 const lo=[Infinity,Infinity,Infinity],hi=lo.map(x=>-x);
 function buffer(b,attr=false){
  const v={buffer:0,byteOffset:bytes,byteLength:b.length};if(attr){v.target=34962;v.byteStride=44}
  const fill=(-b.length)&3;chunks.push(b,Buffer.alloc(fill));bytes+=b.length+fill;return g.bufferViews.push(v)-1
 }
 function mat(o){
  let key=JSON.stringify(o);if(mats.has(key))return mats.get(key);
  const p={baseColorFactor:[1,1,1,o.alpha??1],roughnessFactor:o.ro??.72,metallicFactor:o.me??0};
  const m={name:o.label||String(o.id),pbrMetallicRoughness:p,doubleSided:true};
  if(o.alpha)m.alphaMode='BLEND';
  if(o.mask){m.alphaMode='MASK';m.alphaCutoff=.41}
  if(o.lit)m.emissiveFactor=o.lit;
  if(o.tex){
   if(!textures.has(o.tex)){
    const b=tex.get(o.tex);assert(b,o.tex);
    const source=g.images.push({bufferView:buffer(b),mimeType:b[0]===137?'image/png':'image/jpeg',name:o.tex})-1;
    textures.set(o.tex,g.textures.push({source})-1)
   }
   p.baseColorTexture={index:textures.get(o.tex)}
  }
  const id=g.materials.push(m)-1;mats.set(key,id);return id
 }
 function node(id,at=[0,0,0]){
  const groups=new Map(),translation=[at[0],at[1],-at[2]];
  active={id,groups,translation};return active
 }
 function tri(obj,a,b,c){
  const cr=cross(sub(b.p,a.p),sub(c.p,a.p));
  if(dot(cr,cr)<1e-19)return;
  const id=mat(obj);
  let packed=active.groups.get(id);if(!packed){packed={array:[],min:[Infinity,Infinity,Infinity],max:[-Infinity,-Infinity,-Infinity]};active.groups.set(id,packed)}
  // The original map uses a left-handed frame. Reflect +Z, reverse winding if needed.
  for(const v of dot(cr,a.n)>0?[a,c,b]:[a,b,c]){
   const p=[v.p[0],v.p[1],-v.p[2]],n=unit(v.n);
   for(let j=0;j<3;j++){
    const x=Math.fround(p[j]);packed.min[j]=Math.min(packed.min[j],x);packed.max[j]=Math.max(packed.max[j],x);
    lo[j]=Math.min(lo[j],x+active.translation[j]);hi[j]=Math.max(hi[j],x+active.translation[j]);
   }
   packed.array.push(...p,n[0],n[1],-n[2],...v.c.map(k=>Math.min(1,Math.max(0,k))),...v.u)
  }
  faces++
 }
 function emit(){
  const primitives=[];
  for(const [material,t] of active.groups){
   const array=Float32Array.from(t.array);assert(array.every(Number.isFinite),active.id);assert(!(array.length%33));
   const bufferView=buffer(Buffer.from(array.buffer),true);
   const attr=(byteOffset,extra={})=>g.accessors.push({bufferView,byteOffset,count:array.length/11,componentType:5126,type:byteOffset===36?'VEC2':'VEC3',...extra})-1;
   const attributes={POSITION:attr(0,{min:t.min,max:t.max}),NORMAL:attr(12),COLOR_0:attr(24)};
   if(g.materials[material].pbrMetallicRoughness.baseColorTexture)attributes.TEXCOORD_0=attr(36);
   primitives.push({attributes,material})
  }
  if(primitives.length){
   const mesh=g.meshes.push({name:active.id,primitives})-1;
   g.scenes[0].nodes.push(g.nodes.push({name:active.id,mesh,translation:active.translation})-1)
  }
  active=null
 }
 function finish(){
  if(active)emit();assert(faces>0,name);
  if(!g.textures.length){delete g.textures;delete g.images}
  g.buffers.push({byteLength:bytes});
  const raw=Buffer.from(JSON.stringify(g)),hdr=Buffer.alloc(20),bin=Buffer.alloc(8),jsonBuf=Buffer.concat([raw,Buffer.alloc((-raw.length)&3,32)]);
  hdr.write('glTF');hdr.writeUInt32LE(2,4);hdr.writeUInt32LE(28+bytes+jsonBuf.length,8);hdr.writeUInt32LE(jsonBuf.length,12);hdr.write('JSON',16);
  bin.writeUInt32LE(bytes);bin.write('BIN',4);
  const data=Buffer.concat([hdr,jsonBuf,bin,...chunks]);
  const file=cat+'_'+name+'.glb';assert(!catalog.some(r=>r.file===file));save(file,data);
  catalog.push({file,category:cat,origin,triangles:faces,nodes:g.nodes.length,textures:g.images?.length||0,sizeXYZ:hi.map((x,i)=>+(x-lo[i]).toFixed(3)),min:lo,max:hi,bytes:data.length});
  console.log(file,faces,data.length)
 }
 return {node,tri,emit,finish}
}
async function setup(){
 const b=read(J.tex[0]),len=b.readUInt32LE(),dict=JSON.parse(b.subarray(4,len+4));
 function image(k){const [a,s]=dict[k];return b.subarray(4+len+a,4+len+a+s)}
 const jpg=async(k,b)=>tex.set(k,await sharp(b).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toBuffer());
 const rgba=async k=>{
  const {data,info}=await sharp(image(k+'a')).extractChannel(0).raw().toBuffer({resolveWithObject:true});
  const {data:rgba,info:meta}=await sharp(image(k)).ensureAlpha().raw().toBuffer({resolveWithObject:true});
  assert(meta.channels===4&&info.channels===1&&meta.width===info.width&&meta.height===info.height);
  for(let i=0;i<data.length;i++)rgba[i*4+3]=data[i];
  return sharp(rgba,{raw:{width:meta.width,height:meta.height,channels:4}}).png().toBuffer()
 };
 const atlas=await rgba('leaf'),{width:w}=await sharp(atlas).metadata();
 for(let i=0;i<16;i++){
  const part=sharp(atlas).extract({left:i%4*w/4,top:Math.floor(i/4)*w/4,width:w/4,height:w/4});
  tex.set('plant'+i,await part.png().toBuffer())
 }
 for(const i of [0,1,2,3,4,5,6]){const k='x'+i;tex.set(k,dict[k+'a']?await rgba(k):await sharp(image(k)).png().toBuffer())}
 await jpg('metal',image('a6'));
 for(const [i,k] of json('mercedes-model.json').textures.entries())await jpg('car'+i,read('mercedes/'+k+'.webp'));
 for(const k of ['rewe-stock','rewe-fresh','dm-stock'])await jpg(k,read(k+'.webp'));
 for(const k of ['landmark-atlas','home-atlas','rewe-front'])tex.set(k,read(k+'.png'));
 for(const k of ['clay_roof_tiles_02','grey_roof_tiles_02','brick_wall_08','plastered_wall_04','weathered_plank_siding'])await jpg(k,read('streets/'+k+'.webp'));
 for(const [key,draw] of [['oldtown',api.OldTown.atlas],['netto',api.frontSigns],['avenue',c=>api.avenueSigns(c,G.avenue)]]){
  const cv=createCanvas(1254,1254);draw(cv);tex.set(key,cv.toBuffer('image/png'))
 }
}
const mp=models.get('mp'),mn=models.get('mn'),mc=models.get('mc'),mu=models.get('mu'),mi=models.get('mi');
function coreMesh(o,m,pose){
 const [first,count]=m.lod[0],rotate=a=>pose?api.qv(pose.q,a):a;
 o.node(m.name,pose?.p);
 for(let n=first;n<first+count;n+=3){
  const id=mn[mi[n]*4+3]&255,prop={id},car=id>=80&&id<=97;
  if(car){prop.tex='car'+(id>=96?9:id-80);prop.ro=(id===90?.08:.61);prop.me=id===90?.76:0}
  if(id===6){prop.tex='metal';prop.me=.35}
  if(id===74||id>=32&&id<=38){prop.tex='x'+(id===74?6:id-32);prop.mask=true}
  if([66,67,100,101,102].includes(id)){prop.me=id===102?.91:.57;prop.ro=id===66?.45:.23}
  if(id===98){prop.alpha=.24;prop.ro=.09}
  if(id===68||id===69)prop.ro=.14;
  const v=[];
  for(let k=n;k<n+3;k++){
   const i=mi[k],s=i>=models.positionScaleAt?models.positionScale:200;
   let p=rotate([mp[i*3]/s,mp[i*3+1]/s,mp[i*3+2]/s]),norm=rotate(Array.from(mn.subarray(i*4,i*4+3)));
   let c=car?white:srgb(Array.from(mc.subarray(i*4,i*4+3)));
   if(m.leaf)c=Array(3).fill(.6+.4*mc[i*4]/255);
   if(id===98)c=[.12,.195,.245];if(id===68)c=[.019,.027,.033];if(id===105)c=[.025,.055,.073];
   v.push(vertex(p,norm,c,[mu[i*2],mu[i*2+1]].map(q=>q/32767*(car?4:1))))
  }
  if(m.leaf){
   const at=[0,1].map(j=>Math.min(3,Math.max(0,Math.floor(v.reduce((s,r)=>s+r.u[j],0)*4/3))));
   prop.tex='plant'+(at[0]+at[1]*4);prop.mask=mc[mi[n]*4+2]>127;prop.ro=.91;
   for(const r of v)r.u=r.u.map((x,j)=>Math.max(.002,Math.min(.998,x*4-at[j])))
  }
  o.tri(prop,...v)
 }
 o.emit()
}
function coreLibrary(){
 for(const m of G.models){
  if(!(m.i<36||m.i>=43&&m.i<=57))continue;
  const cat=m.i<23||m.i>=54?'Nature':m.i<30?'Light':m.i<36?'Vehicle':'Street';
  let o=start(m.name,cat);coreMesh(o,m);o.finish()
 }
 const car=start('Mercedes','Vehicle','car'),list=[],c={x:0,y:0,z:0,yaw:0,pit:0,rol:0,ax:0,ay:0,st:0,spin:0,v:0};
 api.cockpitActors(list,{mode:'foot',view:0},c,[0,0,0,1],white);api.mercedesWheels(list,c);
 for(const pose of list)coreMesh(car,G.models.find(m=>m.name===pose.m),pose);
 car.finish()
}
function geometry(name,cat,arr,frame){
 if(!arr.length)return;
 const o=start(name,cat,frame?'facade':'base');o.node(name);
 let min=[Infinity,Infinity,Infinity],max=min.map(x=>-x);
 if(!frame){
  for(const t of arr)for(let i=7;i<16;i++) {let j=(i-7)%3;min[j]=Math.min(min[j],t[i]);max[j]=Math.max(max[j],t[i])}
  frame=[(max[0]+min[0])/2,(max[2]+min[2])/2,0,-1,min[1]];
 }
 let [x,z,a,b,y]=frame,scale=Math.hypot(a,b);a/=scale;b/=scale;
 const rot=([u,h,v])=>[-u*b+v*a,h,u*a+v*b];
 for(const t of arr){
  const id=t[0],m={id},n=rot(t.slice(4,7)),v=[];
  let c=srgb(t.slice(1,4)),project=0;
  const img={112:'home-atlas',113:'landmark-atlas',114:'landmark-atlas',115:'netto',120:'home-atlas',127:'avenue',140:'oldtown'}[id];
  if(img){m.tex=img;c=white}
  if(id===141){m.tex=t[1]>138?'clay_roof_tiles_02':'grey_roof_tiles_02';project=2.5;c=white}
  if(id===144){m.tex='weathered_plank_siding';project=1.76;c=c.map(k=>Math.min(1,k*2.3+.036))}
  if(id===147||id===108){m.tex='brick_wall_08';project=1.8;c=white}
  if(id===153||id===109){m.tex='plastered_wall_04';project=2.6;c=c.map(k=>Math.min(1,k*1.55))}
  if([66,146,111].includes(id)){m.ro=.38;m.me=.54}
  if([142,143,151,152].includes(id)){c=[.089,.143,.181];m.ro=.14;m.me=.51}
  const T=Math.abs(n[1])<.999?unit([-n[2],0,n[0]]):[1,0,0],B=cross(T,n);
  for(let i=0;i<3;i++){
   const p=rot(sub(t.slice(7+i*3,10+i*3),[x,y,z]));
   const uv=project?[dot(T,p)/project,dot(B,p)/project]:t.length===22?t.slice(16+i*2,18+i*2):[0,0];
   v.push(vertex(p,n,c,uv))
  }
  o.tri(m,...v)
 }
 o.finish()
}
function customLibrary(){
 const all=[...api.OldTown.keys].flatMap(k=>api.OldTown.model(k,true).out);
 for(const [key,plot] of Object.entries(api.OldTown.plots)){
  const faces=all.filter(t=>t.origin===key).flatMap(t=>t.tri);assert(faces.length,key);
  geometry(key,'Building',faces,plot)
 }
 geometry('Netto','Facade',api.nettoModel(true).tri,[...api.nettoFrontFrame,-1.23]);
 const samples={};
 for(const [k,items] of Object.entries(G.avenue.groups)){
  for(const [i,obj] of api.avenueObjects(G,k).entries()){
   const [key]=items[i];if(!samples[key]||samples[key].length<obj.tri.length)samples[key]=obj.tri
  }
 }
 for(const [k,a] of Object.entries(samples))geometry(k,['fire','rescue'].includes(k)?'Facade':'Street',a);
 const park=new Map();
 for(const h of Object.values(J.surveyBuildings).flat()){
  const key=h.id.replace(/_-?\d+_-?\d+$/,'').replace(/^landmark_|^park_/,'');
  if(!/^(bank_|funbox|rail_|quarter|grind_rail|fence|entrance|rules|shelter|netto_pylon|netto_loading_ramp)/.test(key))continue;
  const t=api.skateDetail(h);if(!t||!t.tri.length)continue;
  if(!park.has(key))park.set(key,[]);park.get(key).push(...t.tri)
 }
 for(const [k,a] of park)geometry(k,k.startsWith('netto')?'Street':'Skate',a)
}
function storeLayout(shop,name){
 const d=shop.design(false),dm=name==='dm',o=start(name,'Retail','hall');
 tex.set(name+'-labels',d.text.toBuffer('image/png'));
 for(let [list,glass] of [[d.opaque,false],[d.glass,true]]){
  assert.equal(list.length%52,0);let last;
  for(let at=0;at<list.length;at+=52){
   const id=list[at+11],m={id},code=list[at+12];
   const tag=glass?'Glass':at>=d.hallEnd?'Exterior':dm&&at>=d.stockStart?'Stock':'Interior';
   if(tag!==last){if(last)o.emit();o.node(name+'_'+tag);last=tag}
   if(id===3||id===4)m.tex=id===4&&!dm?'rewe-fresh':name+'-stock';
   if(id===5||id===12)m.tex=name+'-labels';
   if(id===16||id===17)m.tex=dm?'dm-stock':'rewe-front';
   if(id===6)m.lit=[.76,.724,.678];
   if(id===15||id===8){m.me=.50;m.ro=.37}
   if(glass){m.alpha=.24;m.ro=.115}
   const v=[];
   for(let i=at;i<at+52;i+=13)v.push(vertex(list.slice(i,i+3),list.slice(i+3,i+6),list.slice(i+6,i+9),list.slice(i+9,i+11)));
   o.tri(m,v[0],v[1],v[2]);o.tri(m,v[0],v[2],v[3])
  }
  if(last)o.emit()
 }
 o.finish()
}
(async()=>{
 await setup();coreLibrary();customLibrary();
 storeLayout(api.Shop,'rewe');storeLayout(api.Dm,'dm');
 save('catalog.json',JSON.stringify(catalog,null,2));
 save('catalog.csv','\ufefffile,category,origin,triangles,nodes,textures,X_m,Y_m,Z_m,bytes\r\n'+catalog.map(a=>[a.file,a.category,a.origin,a.triangles,a.nodes,a.textures,...a.sizeXYZ,a.bytes].join(',')).join('\r\n'));
 console.log('Exported',catalog.length,catalog.reduce((s,r)=>s+r.triangles,0))
})().catch(e=>{console.error(e.stack);process.exitCode=1});
