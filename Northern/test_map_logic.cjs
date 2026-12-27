// Fast test of the actual navigation code with a real Canvas2D backing store.
// npm install @napi-rs/canvas (headless raster); does not claim to test the WebGL game.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const {createCanvas,loadImage}=require('@napi-rs/canvas');
const root=path.resolve(__dirname,'..'),out=process.env.QA_OUT||'/tmp/basdorf-qa';fs.mkdirSync(out,{recursive:true});
const html=fs.readFileSync(path.join(root,'browser/index.html'),'utf8'),manifest=JSON.parse(html.match(/if\(!window\.__noboot\)start\((\{[^\n]*\})\)/)[1]);
function wrap(w,h){let c=createCanvas(w,h);c.getBoundingClientRect=()=>({width:w,height:h,left:0,top:0});return c}
const el={'#mini':wrap(216,216),'#big':wrap(1320,640),'#mapStatus':{},'#waypointStatus':{},'#mapClear':{},'#mapPlus':{},'#mapMinus':{}};
const g={mode:'foot',p:{x:216,z:-338,yaw:0.6},c:{x:218,z:-335,yaw:1.6,v:0},yaw:0.6};
const G={J:manifest,img:async b=>loadImage(b)};
const ctx=vm.createContext({console,performance,devicePixelRatio:1,$:s=>el[s],E:614.4,clamp:(v,a,b)=>Math.max(a,Math.min(v,b)),fetch:async f=>({ok:true,blob:async()=>fs.readFileSync(path.join(root,'browser',f))}),G,g,DEV:{on:false,p:[-150,20,950]},Math});
vm.runInContext(fs.readFileSync(path.join(root,'Northern/web/navigation.js'),'utf8')+'\nvar maps=new Maps(G,g);',ctx);
(async()=>{let m=ctx.maps;await m.ready;const check=(n,v)=>{assert(v,n);console.log('PASS',n)};
check('unified atlas decoded',m.pics.length===1&&m.pics[0][2].width===4096&&m.pics[0][2].height===4096);
const save=(n,c)=>fs.writeFileSync(path.join(out,n),c.toBuffer('image/png'));
m.drawMini(true);save('mini-south.png',el['#mini']);check('map center follows foot',m.player().x===216&&m.player().z===-338);
m.drawBig();save('world-map.png',el['#big']);let v=m.view();check('map fits area',v.k>0&&m.project(v,-505,-505)[1]<=v.h&&m.project(v,505,1500)[1]>=0);
let p=m.project(v,-155,950),q=m.inverse(v,...p);check('coordinate conversion',Math.hypot(q[0]+155,q[1]-950)<.00001);m.waypoint(...p);check('waypoint correct',vm.runInContext('Math.hypot(navWaypoint[0]+155,navWaypoint[1]-950)<.01',ctx));
m.zoom(3,...p);check('anchored zoom',m.zm===3&&Math.hypot(...m.project(m.view(),-155,950).map((x,i)=>x-p[i]))<.01);m.pan(-40,-20);check('panning',m.vc[0]>-500);save('world-map-zoom.png',el['#big']);
m.zm=1;m.vc=null;m.drawBig();g.mode='car';g.c.x=-155;g.c.z=950;g.c.v=22;m.drawMini(true);check('vehicle navigation',m.player().car&&m.player().z===950);save('mini-north.png',el['#mini']);ctx.DEV.on=true;m.drawMini(true);check('developer camera navigation',m.player().fly&&m.player().x===-150);ctx.DEV.on=false;
for(const [w,h]of [[730,880],[358,691],[786,275]]){el['#big']=m.big=wrap(w,h);m.drawBig();v=m.view();check(`fit ${w}x${h}`,m.project(v,-505,-505)[1]<=h&&m.project(v,505,1500)[1]>=0);save(`map-${w}x${h}.png`,m.big)}
const starting=vm.runInContext('navWaypoint.slice()',ctx);m.waypoint(0,0);check('reject out of bounds',vm.runInContext('navWaypoint.slice()',ctx).every((x,i)=>x===starting[i]));
console.log('Canvas2D test complete');})().catch(e=>{console.error(e);process.exit(1)});
