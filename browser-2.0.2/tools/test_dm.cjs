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
const shop=Dm.design(),G={storeHall:Shop.design(false),dmHall:shop,J:map,parts:{list:chunks},ground:(x,z)=>1.04+terrain(...Shop.local(x,z))};
assert(shop.opaque.every(Number.isFinite)&&shop.glass.every(Number.isFinite));
console.log('walls, triangles',shop.boxes.length,(shop.opaque.length+shop.glass.length)/26);
const g=new Game(G),p=g.p,S=g.S;
const uv=()=>Dm.local(p.x,p.z);
function start(x,z){[p.x,p.z]=Dm.world(x,z);p.y=-.56;p.vx=p.vz=0;p.gr=true}
function go(x,z,seconds=25){
 g.keys.add('KeyW');
 for(let i=0;i<60*seconds;i++){
  const [a,b]=uv();if(Math.hypot(x-a,z-b)<.072){p.vx=p.vz=0;return}
  g.yaw=Math.atan2(x-a,z-b)-Math.atan2(-.97499,.22225);g.walk(1/60)
 }
 throw Error('blocked at '+uv()+' to '+[x,z]+' height '+p.y);
}

for(const path of [
 [[-6.55,-9.15],[-6.55,3.05],[-6.55,8.26],[-8.11,8.26],[-8.11,13.5],[-11.92,13.5]],
 [[-6.55,3.12],[-6.55,8.55],[-2.61,8.55],[-2.61,6.507],[1.17,6.507],[1.17,12.84],[0,12.84],[0,33.88]],
 [[0,12.7],[0,25.2],[11.85,25.2]],
 [[0,33.88],[-3.09,33.88]],[[0,33.88],[5.29,33.88]],
 [[0,33.88],[0,36.712],[-4.37,36.712]],[[0,36.712],[5.45,36.712]],
 [[0,33.88],[0,39.1],[-11.73,39.1]],
 [[0,39.12],[0,42.53],[7.42,42.53]],
 [[-6.55,3.005],[-3.72,3.005],[-3.72,1.908],[7.99,1.908],[8.29,6.679]]
]){
 start(...path[0]);for(const dest of path.slice(1))go(...dest);
 for(const dest of path.slice(0,-1).reverse())go(...dest)
}
for(let i=0;i<5;i++){
 let x=-5.56+2.78*i;
 start(x,13.276);go(x,31.51);go(x,13.276)
}
for(let x of [-.13,4.136,6.7]){start(x,2.139);go(x,6.316)}
for(const [i,[x,z]] of Dm.doors.entries()){
 const state=Dm.fireState([0,0,0],x,z,.02);
 assert.equal(state[i],1);assert.equal(Dm.fireState(state,0,0,1)[i],0);
 assert(S.hit(...Dm.world(x,z),.75,-.42,1.33));
 assert(S.free(...Dm.world(x,z),.324,-.42,1.33));
 for(const code of [2+2*i,3+2*i])assert(shop.opaque.some((v,n)=>n%13===12&&v===code))
}
start(-6.55,-8);g.runT=true;go(-6.55,7.9);go(-6.55,-6);
console.log('dm • all aisles, staff rooms, warehouse, checkouts, entry and three exits OK');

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

// Ground level originally crossed the slab before the cosmetics stands and in stock.
const slab=(x,z)=>Dm.floor(...Dm.world(x,z));
for(let u of [-8,-6.55,-5.1]){
 let prev=slab(u,-1.385);
 for(let v=-1.38;v<3.19;v+=.04){
  let y=slab(u,v);assert(y!=null&&Math.abs(prev-y)<.004);prev=y
 }
}
for(const [x,z] of [[-5.56,11.76],[-4.8,8.14],[8.95,44.22]]){
 const [a,b]=Dm.world(x,z);
 assert(G.ground(a,b)>-.56);assert.equal(S.floor(a,b,.72),-.56);
}
start(-6.55,-6.34);go(-6.55,3.08);go(-5.84,3.08);go(-5.84,7.931);go(-4.3,8.15);
assert(shop.productsMade>1800);
console.log('Modeled merchandise',shop.productsMade);
assert(shop.stockStart<shop.hallEnd&&shop.stockStart%52===0);
for(const z of [4.2,8.13,17.42,21.43,27.11,31.75]){
 const ray=[0,-10.55,-8.73,z,1.55];
 assert.equal(intersections(shop.glass,...ray),1);
 assert.equal(intersections(shop.opaque,...ray),0);
 assert(S.hit(...Dm.world(-10.33,z),.16,-.42,1.37));
 assert.equal(Dm.floor(...Dm.world(-9.96,z)),-.56)
}
for(let x=-10;x<=10;x+=.5)for(let z=.1;z<46;z+=.5)assert(retailClearance(...Dm.world(x,z)));
for(let [x,z] of Dm.doors)assert(retailClearance(...Dm.world(x+Math.sign(x)*2.36,z)));
start(-8.4,39.1);go(-11.7,39.1);go(-2.14,39.1);
// Verify the outer header has no interior paint, even if viewed at an oblique angle.
for(const [id,[px,pz]] of Dm.doors.entries()){
 let external=0;
 for(let j=0;j<shop.opaque.length;j+=52){
  const [x,y,z]=shop.opaque.slice(j,j+3),kind=shop.opaque[j+11];
  const [side,out]=[z-pz,(x-px)*Math.sign(px)];
  if(Math.abs(side)>.99||out<.38||out>.78||y<2.32||y>3.74)continue;
  if(kind===5||kind===6)continue; // the sign face and lamp diffuser
  assert(kind===14||kind===15,'Interior material on exit '+id+' at '+[x,y,z]);
  external++;
 }
 assert(external>0,'Missing outer door surround');
}
console.log("Storefront glazing, exit materials and collision OK");
`,context)
