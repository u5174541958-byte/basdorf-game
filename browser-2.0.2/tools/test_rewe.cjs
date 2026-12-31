const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const h=fs.readFileSync('dist/index.html','utf8');
const map=JSON.parse(h.split('if(!window.__noboot)start(')[1].split('})')[0]+'}');
const chunks=[];
for(const k of ['1,-3','1,-2']){
 const b=require('node:zlib').gunzipSync(fs.readFileSync('dist/'+map.chunks[k][0]));
 const n=b.readUInt32LE(4),m=JSON.parse(b.toString('utf8',8,8+n)),off=(8+n+3)&~3;
 const j={y:m.y,get(key){const [s,l,t]=m.a[key];assert.equal(t,'f4');return new Float32Array(b.buffer,b.byteOffset+off+s,l)}};
 chunks.push({k,x:230.4,z:(m.c[1]+.5)*153.6,n:{J:j}});
}
const fakeCanvas={getContext:()=>({fillRect(){},fillText(){},measureText(){return {width:160}}})};
const context={terrain:require('./rewe_ground.cjs'),chunks,console,map,assert,document:{createElement:()=>fakeCanvas}};
const code=h.slice(h.indexOf('const E=614'),h.indexOf('const Q=['))+h.slice(h.indexOf('const $=s=>'),h.indexOf('// North 1.2: cartographic'));
vm.runInNewContext('const HEAD="",LIGHT="";'+code+`
const shop=Shop.design(true),G={storeHall:shop,J:map,parts:{list:chunks},ground:(x,z)=>1.04+terrain(...Shop.local(x,z))};
assert(shop.opaque.every(Number.isFinite)&&shop.glass.every(Number.isFinite));
console.log('walls, triangles',shop.boxes.length,(shop.opaque.length+shop.glass.length)/26);
const g=new Game(G),p=g.p,S=g.S;
const summer=Shop.design(false);assert.equal(summer.opaque.length,shop.winterStart);assert.equal(summer.boxes.length,shop.winterBox);
assert(shop.firstOutdoorBox>100);assert.equal(shop.boxes.length-shop.firstOutdoorBox,14);
for(const [x,z,w,d,hi,lo] of shop.boxes.slice(shop.firstOutdoorBox)){
 assert(S.hit(...Shop.world(x-w*.5,z),.11,1.04+lo+.16,1.04+hi));
}
assert(S.free(232.85,-333.99,.35,1,2.8));
const uv=()=>Shop.local(p.x,p.z);
function start(x,z){[p.x,p.z]=Shop.world(x,z);p.y=.97;p.vx=p.vz=0;p.gr=true}
function go(x,z,seconds=25){
 g.keys.add('KeyW');
 for(let i=0;i<60*seconds;i++){
  const [a,b]=uv();if(Math.hypot(x-a,z-b)<.072){p.vx=p.vz=0;return}
  g.yaw=Math.atan2(x-a,z-b)-Math.atan2(.22225,.97499);g.walk(1/60)
 }
 throw Error('blocked at '+uv()+' to '+[x,z]+' height '+p.y);
}
start(-1.32,-10);
for(const [x,z] of [[-1.32,7],[-1.32,15.46],[-1.32,34.38],[-10.2,34.38],[-10.2,15.41],[-10.2,14.4],[-1.32,14.4],[-1.32,-6]])go(x,z);
assert(S.hit(...Shop.world(-1.32,.22),.93,1.3,2.52));
for(let i=0;i<6;i++){
 const x=-20.8+i*2.985+1.48;
 start(x,14.11);go(x,7.23)
}
start(-1.32,-6);g.runT=true;go(-1.32,12);go(-1.32,-6);
console.log('Entry, exit, aisle, six checkouts, car barrier and running OK');
for(const path of [
 [[-1.32,7.44],[-24,7.57],[-24,9.6],[-31.57,9.6],[-35,9.6]],
 [[-31.57,9.6],[-31.57,6.93],[-29.65,6.93]],
 [[-31.57,9.6],[-31.57,13.39],[-28.76,13.39]],
 [[-31.57,9.6],[-31.57,14.9],[-34.18,14.9]],
 [[-31.57,9.6],[-31.57,25.8],[-31.57,29.05],[-37.51,29.05]],
 [[-14.52,25.8],[-31.57,25.8],[-31.5,36]],
 [[-1.32,34.38],[-2.43,34.38],[-2.43,42]],
 [[17.5,15.25],[32.22,15.25]]
]){
 start(...path[0]);for(const dest of path.slice(1))go(...dest);
 for(const dest of path.slice(0,-1).reverse())go(...dest);
}
for(const [i,[x,z]] of Shop.doors.entries()){
 const open=Shop.fireState([0,0,0],x,z,.01);
 assert.equal(open[i],1);
 assert.equal(Shop.fireState(open,0,0,1)[i],0);
 assert(S.hit(...Shop.world(x,z),.77,1.29,2.49));
 assert(S.free(...Shop.world(x,z),.32,1.29,2.49));
 for(const code of [2+i*2,3+i*2])assert(shop.opaque.some((v,n)=>n%13===12&&v===code))
}
console.log('Staff rooms, cooler and three exits in both directions OK');

// Trace normal to the display window. Fixed fixtures must leave exactly one pane in sight.
function intersections(buf,axis,lo,hi,lateral,y){
 let count=0;
 for(let i=0;i<buf.length;i+=52){
  if(buf[i+axis]<lo||buf[i+axis]>hi||Math.abs(buf[i+3+axis])<.999)continue;
  const a=buf[i+2-axis],b=buf[i+26+2-axis];
  if(lateral>Math.min(a,b)&&lateral<Math.max(a,b)&&y>Math.min(buf[i+1],buf[i+27])&&y<Math.max(buf[i+1],buf[i+27]))count++
 }
 return count
}

for(const x of [1.3,3.27,5.46,6.94,8.76]){
 const ray=[2,.27,5.68,x,1.55];
 assert.equal(intersections(shop.glass,...ray),1);
 assert.equal(intersections(shop.opaque,...ray),0);
 assert(S.hit(...Shop.world(x,.43),.18,1.25,2.71));
 assert.equal(Shop.floor(...Shop.world(x,3.16)),1.04)
}
// Doors and counter in Abholservice. The forecourt stays accessible to pedestrians.
start(-31.15,-6.15);go(-31.15,1);go(-31.55,2.77);go(-31.15,1);go(-31.15,-6.1);
assert(S.hit(...Shop.world(-31.15,3.37),.12,1.1,2.1));
for(const z of [16.34,20.94]){
 const low=[0,-42.23,-40.71,z+.21,1.53];
 assert.equal(intersections(shop.glass,...low),0);
 assert(intersections(shop.opaque,...low)>0);
 assert(S.hit(...Shop.world(-41.12,z),.16,1.29,2.4));
}
for(const [z,y] of [[6.2,5.25],[12.25,4.41],[16.53,4.35],[21.21,4.38],[28.17,4.07],[32.9,3.87]]){
 const ray=[0,-42.23,-40.94,z,y];
 assert.equal(intersections(shop.glass,...ray),1);
 assert.equal(intersections(shop.opaque,...ray),0);
}
// Both viewpoints use the same pane. Sample one ray per bay above the tills and bakery.
for(let j=0;j<30;j++){
 const x=-25.86+(j+.5)*55.05/30;
 for(let y of [4.23,5.68]){
  const ray=[2,4.52,5.54,x,y];
  assert.equal(intersections(shop.glass,...ray),1);
  assert.equal(intersections(shop.opaque,...ray),0);
 }
}
console.log("Pickup counter, sloping glazing and all front bays OK");
start(6.71,7.33);go(6.71,3.64);go(1.46,3.64);go(6.71,3.64);go(6.71,7.33)
// Verify the outer header has no interior paint, even if viewed at an oblique angle.
for(const [id,[px,pz]] of Shop.doors.entries()){
 let external=0;
 for(let j=0;j<shop.opaque.length;j+=52){
  const [x,y,z]=shop.opaque.slice(j,j+3),kind=shop.opaque[j+11];
  const [side,out]=id===2?[z-pz,x-px]:[x-px,z-pz];
  if(Math.abs(side)>.99||out<(id===0?.092:.323)||out>.78||y<2.32||y>3.74)continue;
  if(kind===5||kind===6)continue; // the sign face and lamp diffuser
  assert(kind===14||kind===15,'Interior material on exit '+id+' at '+[x,y,z]);
  external++;
 }
 assert(external>0,'Missing outer door surround '+id);
}
assert(S.hit(...Shop.world(-31.15,.501),.82,1.23,2.52));assert(S.free(...Shop.world(-31.15,.501),.32,1.23,2.52));
console.log("Storefront glazing, exit materials and collision OK");
`,context)
