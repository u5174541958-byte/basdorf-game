/* BASDORF driving: original actor models, cockpit, local road navigation. */
const DRIVE={grid:null,load:null,route:[],status:'Выберите пункт назначения',name:'',request:0,lastPlan:null,progress:0,remaining:0,trip:0,rpm:800,gear:'P',lastUI:0,panel:false,tab:'nav',lastCar:null,checked:0};
const DRIVE_DEST=[['REWE',216.66,-337.83],['Вокзал Basdorf',-179,314],['Netto · Bahnstraße',-142,697],['Скейт-парк',-106.6,759.3],['Rosenstraße',725,14.18],['Восточная зона 3',1344.4,1052.4]];
const NW=1024,NS=2.4,NX=-614.4,NZ=1843.2;
function driveGrid(){if(!DRIVE.load)DRIVE.load=fetch('nav-roads.bin').then(r=>{if(!r.ok)throw Error('road data');return r.arrayBuffer()}).then(b=>{if(b.byteLength!==NW*NW/8)throw Error('road size');return DRIVE.grid=new Uint8Array(b)}).catch(e=>{DRIVE.load=null;throw e});return DRIVE.load}
function roadAt(g,n){return n>=0&&n<NW*NW&&(g[n>>3]&(1<<(n&7)))!==0}
function roadWorld(i){return[NX+(i%NW+.5)*NS,NZ-(Math.floor(i/NW)+.5)*NS]}
function roadSnap(g,x,z){const c=Math.floor((x-NX)/NS),r=Math.floor((NZ-z)/NS);let best=-1,bd=Infinity;
 for(let y=Math.max(0,r-24);y<=Math.min(NW-1,r+24);y++)for(let a=Math.max(0,c-24);a<=Math.min(NW-1,c+24);a++){const i=y*NW+a;if(!roadAt(g,i))continue;const d=(a-c)**2+(y-r)**2;if(d<bd){best=i;bd=d}}return best}
function routeRoads(g,x,z,X,Z){
 const s=roadSnap(g,x,z),t=roadSnap(g,X,Z);if(s<0||t<0)return null;
 const n=NW*NW,dist=new Float32Array(n),parent=new Int32Array(n),done=new Uint8Array(n),heap=[],f=[],tc=t%NW,tr=t/NW|0;dist.fill(Infinity);parent.fill(-1);
 const H=i=>{const a=Math.abs(i%NW-tc),b=Math.abs((i/NW|0)-tr);return Math.max(a,b)+.41421356*Math.min(a,b)};
 function push(i,p){let k=heap.length;heap.push(i);f.push(p);while(k){const a=(k-1)>>1;if(f[a]<=p)break;heap[k]=heap[a];f[k]=f[a];k=a}heap[k]=i;f[k]=p}
 function pop(){const a=heap[0],v=heap.pop(),p=f.pop();if(heap.length){let k=0;while(k*2+1<heap.length){let l=k*2+1;if(l+1<heap.length&&f[l+1]<f[l])l++;if(f[l]>=p)break;heap[k]=heap[l];f[k]=f[l];k=l}heap[k]=v;f[k]=p}return a}
 dist[s]=0;push(s,H(s));const dirs=[[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[-1,1],[1,-1],[1,1]];
 let visits=0;
 while(heap.length&&visits<300000){const i=pop();if(done[i])continue;done[i]=1;visits++;if(i===t){const rev=[];for(let k=t;k>=0;k=parent[k]){rev.push(roadWorld(k));if(k===s)break}return rev.reverse()}
  const c=i%NW,r=i/NW|0;for(const [dx,dy] of dirs){const a=c+dx,b=r+dy,j=b*NW+a;if(a<0||a>=NW||b<0||b>=NW||done[j]||!roadAt(g,j))continue;if(dx&&dy&&!roadAt(g,i+dx)&&!roadAt(g,i+dy*NW))continue;const cost=dist[i]+(dx&&dy?Math.SQRT2:1);if(cost+1e-5<dist[j]){dist[j]=cost;parent[j]=i;push(j,cost+H(j))}}}
 return null;
}
function driveDistance(n){return n>=1000?(n/1000).toFixed(1)+' км':Math.round(n)+' м'}
function clearDriveRoute(){DRIVE.request++;DRIVE.route=[];DRIVE.lastPlan=null;DRIVE.remaining=0;DRIVE.progress=0;DRIVE.name='';DRIVE.status='Выберите пункт назначения';renderDrivePanel()}
async function planDriveRoute(name,way){
 if(!way||!game)return;const id=++DRIVE.request;DRIVE.name=name||'Метка на карте';DRIVE.route=[];DRIVE.progress=0;DRIVE.status='Построение маршрута…';renderDrivePanel();
 const c=game.mode==='car'?game.c:game.p;DRIVE.lastPlan=[c.x,c.z];const origin=DRIVE.lastPlan.slice();
 try{const g=await driveGrid();if(id!==DRIVE.request)return;const p=routeRoads(g,...origin,...way);
  if(!p||!p.length){DRIVE.status='Нет связанного маршрута по дорогам';DRIVE.remaining=0}else{DRIVE.route=p;DRIVE.status='Маршрут по игровым дорогам';updateDriveNav(true)}}
 catch(e){if(id===DRIVE.request)DRIVE.status='Не удалось загрузить дорожную сеть'}
 if(id===DRIVE.request){renderDrivePanel();if(maps){maps.drawMini(true);if(bigOpen)maps.drawBig()}}
}
function updateDriveNav(force=false){
 if(!game||!navWaypoint)return;const c=game.mode==='car'?game.c:game.p,rr=DRIVE.route;
 if(!rr.length)return;let best=Infinity,idx=DRIVE.progress;
 for(let i=Math.max(0,DRIVE.progress-8);i<Math.min(rr.length,DRIVE.progress+100);i++){const d=Math.hypot(c.x-rr[i][0],c.z-rr[i][1]);if(d<best){best=d;idx=i}}
 DRIVE.progress=idx;let rem=best;for(let i=idx+1;i<rr.length;i++)rem+=Math.hypot(rr[i][0]-rr[i-1][0],rr[i][1]-rr[i-1][1]);DRIVE.remaining=rem;
 if(rem<9){DRIVE.status='Вы у точки назначения';return}
 if(best>25&&!force&&game.mode==='car'&&DRIVE.lastPlan&&Math.hypot(c.x-DRIVE.lastPlan[0],c.z-DRIVE.lastPlan[1])>25){planDriveRoute(DRIVE.name,navWaypoint);return}
 const p=rr[Math.min(rr.length-1,idx+7)],d=wrap(Math.atan2(p[0]-c.x,p[1]-c.z)-c.yaw);
 DRIVE.status=best>14?'Выезжайте на отмеченную дорогу':Math.abs(d)>2.35?'Развернитесь':d>.55?'Держитесь правее':d<-.55?'Держитесь левее':'Продолжайте прямо';
}
function drawDriveRoute(m,v){const r=DRIVE.route;if(!r.length)return;const c=v.x;c.save();c.lineCap='round';c.lineJoin='round';c.beginPath();for(let i=DRIVE.progress;i<r.length;i++){const p=m.project(v,...r[i]);i===DRIVE.progress?c.moveTo(...p):c.lineTo(...p)}c.strokeStyle='#183f62';c.lineWidth=7;c.stroke();c.strokeStyle='#76c6ff';c.lineWidth=3.5;c.stroke();c.restore()}
function carQuaternion(c){return qm(qm(qy(c.yaw),qx(c.pit-c.ax*.0042)),qz(c.rol+c.ay*.0050))}
function cabinPoint(c,q,o){const p=qv(q,o);return[c.x+p[0],c.y+.012+p[1],c.z+p[2]]}
const MERCEDES={"wheels":{"FL":[-0.7994144380092622,0.3421564276723075,1.5870899528861049],"FR":[0.799414686113596,0.34215642777999167,1.5882383451461792],"BL":[-0.8081694886088372,0.34162649054487704,-1.5877638130784035],"BR":[0.8081690199673177,0.34162651832739355,-1.5857164561152457]},"steering":[-0.3855929493904114,0.9162038743495942,0.3648477424532175],"steerAxis":[-0.0004597502814618406,-0.2748676109807511,0.9614819733429291],"hands":true,"speedPivot":[-0.383796375,0.97584725,0.6847775],"rpmPivot":[-0.289400125,0.9832195,0.6849625]};
function axisQ(a,t){const o=Math.sin(t*.5);return[a[0]*o,a[1]*o,a[2]*o,Math.cos(t*.5)]}
function cockpitActors(L,g,c,q,paint){
 const fp=g.mode==='car'&&g.view===3&&!(typeof DEV!=='undefined'&&DEV.on),pos=[c.x,c.y+.012,c.z];
 L.push({m:'mercedes_body',p:pos,q,c:paint,f:2});
 L.push({m:'mercedes_glass',p:pos,q,glass:true,f:0});
 const t=-clamp(c.st*14,-7.8,7.8),wheelRot=axisQ(MERCEDES.steerAxis,t),p=cabinPoint(c,q,MERCEDES.steering);
 L.push({m:'mercedes_steering',p,q:qm(q,wheelRot),f:0});
 const speed=clamp(Math.abs(c.v)*3.6/257,0,1),rpm=clamp(DRIVE.rpm/7000,0,1);
 L.push({m:'mercedes_speedneedle',p:cabinPoint(c,q,MERCEDES.speedPivot),q:qm(q,qz(-rad(265)*speed)),f:0});
 L.push({m:'mercedes_rpmneedle',p:cabinPoint(c,q,MERCEDES.rpmPivot),q:qm(q,qz(-rad(265)*rpm)),f:0});
 const display=displayFrame(c);L.push({m:'car_display',p:display.p,q:display.q});
 if(g.mode==='car')seatDriver(L,g,c,q,fp);
}
function mercedesWheels(L,c){
 const q=qm(qm(qy(c.yaw),qx(c.pit)),qz(c.rol));
 for(const [i,n] of ['FL','FR','BL','BR'].entries()){
  const w=MERCEDES.wheels[n],o=qv(q,w),g=c.w?c.w[i]:c.y,y=clamp(g+CAR.r,c.y+o[1]-.09,c.y+o[1]+.09);
  L.push({m:'mercedes_'+n.toLowerCase(),p:[c.x+o[0],y,c.z+o[2]],q:qm(qm(q,qy(i<2?c.st:0)),qx(c.spin)),f:0});
 }
}
function firstPersonCamera(g,dt){
 g.idle+=dt;const c=g.c,car=g.mode==='car';
 if(car){
  if(g.idle>2.7&&Math.abs(c.v)>1.2){g.yaw=wrap(g.yaw+wrap(c.yaw-g.yaw)*(1-Math.exp(-dt*1.6)));g.pit+=(rad(12)-g.pit)*(1-Math.exp(-dt*1.2))}
  const q=carQuaternion(c),yaw=clamp(wrap(g.yaw-c.yaw),-1.6,1.6);g.yaw=wrap(c.yaw+yaw);
  const pitch=clamp(g.pit,rad(-25),rad(63)),d=qv(q,[Math.sin(yaw)*Math.cos(pitch),-Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch)]);
  const p=cabinPoint(c,q,[-.386,1.249,-.1665]);return{p,f:d,fov:rad(70),focus:[c.x,c.y+1,c.z]}
 }
 const p=g.p,bob=p.gr?Math.sin(p.ph*2)*.018*clamp(p.sp/2,0,1):0,cp=Math.cos(g.pit);
 return{p:[p.x,p.y+1.65+bob,p.z],f:[Math.sin(g.yaw)*cp,-Math.sin(g.pit),Math.cos(g.yaw)*cp],fov:rad(69),focus:[p.x,p.y+1.5,p.z]}
}
function projectCabin(cam,point){const f=cam.f,rl=Math.hypot(f[2],f[0]);if(rl<.001)return null;const r=[f[2]/rl,0,-f[0]/rl],u=[f[1]*r[2],f[2]*r[0]-f[0]*r[2],-f[1]*r[0]],v=point.map((x,i)=>x-cam.p[i]),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),d=dot(f,v);if(d<.13)return null;const k=innerHeight/(2*Math.tan(cam.fov/2));return[innerWidth/2+dot(r,v)*k/d,innerHeight/2-dot(u,v)*k/d,d]}
function drivingUI(cam,dt){
 const c=game.c,car=game.mode==='car',active=run&&!bigOpen&&!DEV.on&&car;
 $('#driveOpen').hidden=!active;
 if(car){if(DRIVE.lastCar!==c){DRIVE.lastCar=c;DRIVE.trip=0;DRIVE.rpm=800}
  const sp=Math.abs(c.v)*3.6;DRIVE.trip+=Math.abs(c.v)*dt/1000;const g=sp<.5?(c.thr<0?'R':c.thr>0?'D1':'P'):c.v<-.2?'R':'D'+(sp<19?1:sp<37?2:sp<57?3:sp<84?4:sp<114?5:6);
  DRIVE.gear=g;const gear=Number(g.slice(1))||1,base=[0,0,19,37,57,84,114][gear],target=sp<.5?800+Math.abs(c.thr)*1200:Math.min(6500,1100+(sp-base)*Math.max(58,145-gear*15)+Math.abs(c.thr)*950);
  DRIVE.rpm+=(target-DRIVE.rpm)*(1-Math.exp(-dt*5));
  const now=performance.now();if(now-DRIVE.checked>500){DRIVE.checked=now;updateDriveNav()}
 }
}
