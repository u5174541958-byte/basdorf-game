const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const h=fs.readFileSync('dist/index.html','utf8'),js=['driving','avatar','console'].map(n=>fs.readFileSync('dist/'+n+'.js','utf8')).join('\n');
const math=h.slice(h.indexOf('const qv='),h.indexOf('const qv=')+1800);
console.log(math.slice(0,600));
const cls=h.slice(h.indexOf('class Game{'),h.indexOf('// North 1.2: cartographic'));
const pre=`const clamp=(a,b,c)=>Math.max(b,Math.min(c,a)),rad=x=>x*Math.PI/180,wrap=x=>Math.atan2(Math.sin(x),Math.cos(x)),hyp=Math.hypot,lerp=(a,b,t)=>a+(b-a)*t,TAU2=Math.PI*2;
const CAR={L:3.175,a:1.588,b:-1.587,hw:.804,r:.344,W:1.94}; const mv=(a,b,d)=>a<b?Math.min(a+d,b):Math.max(a-d,b);
const DEV={on:false};let run=false;const qy=a=>[0,Math.sin(a/2),0,Math.cos(a/2)],qx=a=>[Math.sin(a/2),0,0,Math.cos(a/2)],qz=a=>[0,0,Math.sin(a/2),Math.cos(a/2)];
const qm=(a,b)=>{const[x,y,z,w]=a,[X,Y,Z,W]=b;return[w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z]};
`+math.slice(0,math.indexOf(';\n')+1);
const ctx={console,assert,buf:new Uint8Array(fs.readFileSync('dist/nav-roads.bin')),innerWidth:1280,innerHeight:800};vm.createContext(ctx);
vm.runInContext(pre+'\n'+js+'\n'+cls+`
const origin=[218.4,-335.1];for(const [name,x,z] of DRIVE_DEST){const t=Date.now(),p=routeRoads(buf,...origin,x,z);assert(p&&p.length>1,name);let d=0;for(let i=1;i<p.length;i++){const hop=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);assert(hop<3.41);d+=hop}console.log(name,p.length,Math.round(d)+' m',Date.now()-t+'ms')}
const c={x:50,z:30,y:20,yaw:0,pit:0,rol:0,ax:0,ay:0,st:.2,v:10,spin:0,w:[20,20,20,20],brk:0};let L;
const g=Object.create(Game.prototype);Object.assign(g,{c,p:{x:50,z:33,y:20,ph:0,sp:0,gr:true,yaw:0},G:{setActors:a=>{L=a}},mode:'car',view:3,yaw:0,pit:rad(8),idle:0});
g.pose();assert.equal(L[0].m,'mercedes_body');assert(L.some(a=>a.m==='mercedes_steering'));assert(L.some(a=>a.m==='mercedes_speedneedle'));assert(L.some(a=>a.m==='mercedes_rpmneedle'));assert.equal(L.filter(a=>/^mercedes_(fl|fr|bl|br)$/.test(a.m)).length,4);assert(L.some(a=>a.glass));assert(!L.some(a=>a.m==='p_head'));assert.equal(L.filter(a=>a.m==='hand_grip').length,2);
assert(L.some(a=>a.m==='car_display'));
for(const [w,h] of [[1280,800],[1024,1366],[844,390],[390,844]]){
 innerWidth=w;innerHeight=h;const ca=displayCamera(c),screen=displayFrame(c);
 for(const [a,b] of [[0,0],[-.135,.071],[.135,-.071]]){
  const pt=screen.center.map((v,i)=>v+screen.r[i]*a+screen.u[i]*b);
  const [px,py]=projectCabin(ca,pt);assert(px>0&&px<w&&py>0&&py<h);
  const [u,v]=displayXY(ca,c,px,py);assert(Math.abs(u-960*(.5+a/.288))<.001&&Math.abs(v-540*(.5-b/.162))<.001)
 }
}
innerWidth=1280;innerHeight=800;const cam=g.camera(.016);assert(cam.p.every(Number.isFinite));const q=carQuaternion(c);const screen=projectCabin(cam,cabinPoint(c,q,[.048,.883,.596]));console.log('camera',cam.p,'screen projected',screen);assert(screen[0]>0&&screen[0]<innerWidth&&screen[1]>0&&screen[1]<innerHeight);
g.act('view');assert.equal(g.view,4);assert(g.camera(.016).p.every(Number.isFinite));g.pose();assert(L.some(a=>a.m==='p_head'));g.act('view');assert.equal(g.view,0);g.pose();assert.equal(L[0].m,'mercedes_body');assert(L.some(a=>a.m==='p_head'));g.mode='foot';g.view=0;g.pose();assert(L.some(a=>a.m==='p_head'));assert(L.some(a=>a.m==='p_body'));g.view=3;g.pose();assert(!L.some(a=>a.m==='p_body'));assert(g.camera(.016).p.every(Number.isFinite));
g.mode='car';g.view=3;g.G.ground=()=>20;g.G.surf=()=>1;g.G.J={limits:[[-1000,-1000,1000,1000]]};g.S={push:()=>null,free:()=>true};Object.assign(c,{x:0,z:0,v:0,vx:0,vz:0,r:0,st:0,thr:0,brk:0,spin:0,pit:0,rol:0,ax:0,ay:0});
for(let i=0;i<180;i++)g.carStep(1/60,1,0,0,0);assert(c.v>4&&c.z>8);const before=c.yaw;for(let i=0;i<90;i++)g.carStep(1/60,1,0,.7,0);assert(Math.abs(c.yaw-before)>.1);const v=c.v;for(let i=0;i<180;i++)g.carStep(1/60,0,1,0,0);assert(c.v<v&&Math.abs(c.v)<1);for(let i=0;i<60;i++)g.carStep(1/60,-1,0,0,0);assert(c.v<-.3);g.pose();assert(L.every(a=>a.p.every(Number.isFinite)&&a.q.every(Number.isFinite)));console.log('camera, route, actor and acceleration/braking/reverse/steering tests passed');
`,ctx);
