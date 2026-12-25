// BASDORF: walking, driving, camera, interface. World units are metres, x east, y up, z north.
const $=s=>document.querySelector(s),TAU2=Math.PI*2,hyp=Math.hypot;
const store={get(k){try{return localStorage.getItem('basdorf.'+k)}catch(e){return null}},set(k,v){try{localStorage.setItem('basdorf.'+k,v)}catch(e){}}};
// ---------- quaternions [x,y,z,w], same sense as Unity
const qm=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
const qx=a=>[Math.sin(a/2),0,0,Math.cos(a/2)],qy=a=>[0,Math.sin(a/2),0,Math.cos(a/2)],qz=a=>[0,0,Math.sin(a/2),Math.cos(a/2)];
const qv=(q,v)=>{const[x,y,z,w]=q,a=y*v[2]-z*v[1]+w*v[0],b=z*v[0]-x*v[2]+w*v[1],c=x*v[1]-y*v[0]+w*v[2];return[v[0]+2*(y*c-z*b),v[1]+2*(z*a-x*c),v[2]+2*(x*b-y*a)]};
const wrap=a=>{a%=TAU2;return a>Math.PI?a-TAU2:a<-Math.PI?a+TAU2:a};
// ---------- solid things: wall segments, posts, boxes; low flat ones can be stood on
class Solid{
 constructor(G){const A=G.A;this.G=G;this.C=5.12;this.N=240;const L=this.L=Array.from({length:this.N*this.N},()=>null),S=[];
  const add=(s,x0,z0,x1,z1)=>{const a=this.k(x0),b=this.k(x1),c=this.k(z0),d=this.k(z1);for(let i=a;i<=b;i++)for(let j=c;j<=d;j++)(L[i*this.N+j]||(L[i*this.N+j]=[])).push(s)};
  const seg=(x0,z0,x1,z1,y0,y1)=>{const s={t:0,x0,z0,x1,z1,y0,y1,n:0};S.push(s);add(s,Math.min(x0,x1),Math.min(z0,z1),Math.max(x0,x1),Math.max(z0,z1));return s};
  const flat=(P,y)=>{let a=1e9,b=1e9,c=-1e9,d=-1e9;for(const p of P){a=Math.min(a,p[0]);b=Math.min(b,p[1]);c=Math.max(c,p[0]);d=Math.max(d,p[1])}const s={t:2,P,y};S.push(s);add(s,a,b,c,d)};
  const W=A.cs;let ring=[],r0=null;const close=()=>{if(ring.length>2){const g=G.ground(ring[0][0],ring[0][1]);if(r0-g<2.2)flat(ring,r0)}ring=[]};
  for(let i=0;i<W.length;i+=6){seg(W[i],W[i+1],W[i+2],W[i+3],W[i+4],W[i+5]);if(!ring.length)r0=W[i+5];ring.push([W[i],W[i+1]]);if(hyp(W[i+2]-ring[0][0],W[i+3]-ring[0][1])<.03)close();else if(i+6>=W.length||hyp(W[i+6]-W[i+2],W[i+7]-W[i+3])>.03)ring=[]}
  const P=A.cc;for(let i=0;i<P.length;i+=5){const s={t:1,x:P[i],z:P[i+1],r:P[i+2],y0:P[i+3],y1:P[i+4]};S.push(s);add(s,s.x-s.r,s.z-s.r,s.x+s.r,s.z+s.r)}
  const B=A.cb;for(let i=0;i<B.length;i+=7){const[x,y,z,a,w,h,d]=B.subarray(i,i+7),c=Math.cos(a),s=Math.sin(a),q=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,v])=>[x+u*w/2*c+v*d/2*s,z-u*w/2*s+v*d/2*c]);for(let k=0;k<4;k++)seg(...q[k],...q[(k+1)%4],y-h/2,y+h/2);flat(q,y+h/2)}
  this.S=S;this.tag=0}
 k(v){return clamp((v+E)/this.C|0,0,this.N-1)}
 near(x,z,r,f){const t=++this.tag,a=this.k(x-r),b=this.k(x+r),c=this.k(z-r),d=this.k(z+r);for(let i=a;i<=b;i++)for(let j=c;j<=d;j++){const l=this.L[i*this.N+j];if(l)for(const s of l)if(s.n!==t){s.n=t;f(s)}}}
 // pushes a circle out of everything that reaches between y0 and y1; returns the summed normal
 push(p,r,y0,y1){let hit=null;for(let it=0;it<3;it++){let any=false;this.near(p[0],p[2],r,s=>{if(s.t==2||s.y1<=y0||s.y0>=y1)return;let cx,cz,rr=r;if(s.t==1){cx=s.x;cz=s.z;rr=r+s.r}else{const dx=s.x1-s.x0,dz=s.z1-s.z0,u=clamp(((p[0]-s.x0)*dx+(p[2]-s.z0)*dz)/(dx*dx+dz*dz+1e-9),0,1);cx=s.x0+u*dx;cz=s.z0+u*dz}
   let nx=p[0]-cx,nz=p[2]-cz;const d=hyp(nx,nz);if(d>=rr)return;if(d<1e-5){nx=1;nz=0}else{nx/=d;nz/=d}const e=rr-d+1e-4;p[0]+=nx*e;p[2]+=nz*e;any=true;hit=hit||[0,0,0];hit[0]+=nx;hit[1]+=nz;hit[2]=Math.max(hit[2],e)});if(!any)break}
  if(hit){const l=hyp(hit[0],hit[1])||1;hit[0]/=l;hit[1]/=l}return hit}
 free(x,z,r,y0,y1){return !this.hit(x,z,r,y0,y1)}
 hit(x,z,r,y0,y1){const a=this.k(x-r),b=this.k(x+r),c=this.k(z-r),d=this.k(z+r);for(let i=a;i<=b;i++)for(let j=c;j<=d;j++){const l=this.L[i*this.N+j];if(!l)continue;for(let n=0;n<l.length;n++){const s=l[n];if(s.t==2||s.y1<=y0||s.y0>=y1)continue;let cx,cz,R=r;if(s.t==1){cx=s.x;cz=s.z;R+=s.r}else{const ex=s.x1-s.x0,ez=s.z1-s.z0,u=clamp(((x-s.x0)*ex+(z-s.z0)*ez)/(ex*ex+ez*ez+1e-9),0,1);cx=s.x0+u*ex;cz=s.z0+u*ez}const nx=x-cx,nz=z-cz;if(nx*nx+nz*nz<R*R)return true}}return false}
 floor(x,z,y){let h=this.G.ground(x,z);this.near(x,z,.02,s=>{if(s.t!=2||s.y>y||s.y<=h)return;const P=s.P;let c=false;for(let i=0,j=P.length-1;i<P.length;j=i++)if(P[i][1]>z!=P[j][1]>z&&x<(P[j][0]-P[i][0])*(z-P[i][1])/(P[j][1]-P[i][1])+P[i][0])c=!c;if(c)h=s.y});return h}
 // share of the way from a to b that is free for the camera
 ray(a,b){let t=1;const mx=(a[0]+b[0])/2,mz=(a[2]+b[2])/2,R=hyp(a[0]-b[0],a[2]-b[2])/2+.3,dx=b[0]-a[0],dz=b[2]-a[2],dy=b[1]-a[1];this.near(mx,mz,R,s=>{if(s.t!=0)return;const ex=s.x1-s.x0,ez=s.z1-s.z0,q=dx*ez-dz*ex;if(Math.abs(q)<1e-9)return;const u=((s.x0-a[0])*ez-(s.z0-a[2])*ex)/q,v=((s.x0-a[0])*dz-(s.z0-a[2])*dx)/q;if(u<0||u>t||v<-.02||v>1.02)return;const y=a[1]+dy*u;if(y>s.y0-.1&&y<s.y1+.15)t=u});return t}}
// ---------- the game
const CAR={L:2.84,a:1.44,b:-1.40,hw:.80,r:.325,W:1.83};
class Game{
 constructor(G){this.link(G);this.keys=new Set();this.stick=[0,0];this.runT=false;this.view=0;this.paused=true;this.res=1;this.acc=[];this.calm=0;this.lights=false;this.reset(true)}
 // ties the game to a (new) engine; place and mode of the player stay
 link(G){this.G=G;const S=this.S=new Solid(G);G.solid=(x,z)=>{const y=G.ground(x,z);return S.hit(x,z,.12,y+.02,y+.4)}}
 // short note of where everything is, and back from it
 note(){const p=this.p,c=this.c,r=v=>Math.round(v*1e3)/1e3;return[this.mode,...[p.x,p.y,p.z,p.yaw,c.x,c.z,c.yaw,this.yaw,this.pit].map(r),this.view,this.lights?1:0]}
 back(a){if(!Array.isArray(a)||a.length!=12||!a.slice(1).every(Number.isFinite)||[1,3,5,6].some(i=>Math.abs(a[i])>506))return false;const p=this.p,c=this.c,S=this.S;const gy=this.G.ground(a[1],a[3]);if(a[0]!='car'&&!S.free(a[1],a[3],.2,Math.max(a[2],gy)+.36,Math.max(a[2],gy)+1.7))return false;Object.assign(p,{x:a[1],z:a[3],y:Math.max(gy,a[2]),yaw:a[4],vx:0,vy:0,vz:0,gr:true,sp:0,air:0});Object.assign(c,{x:a[5],z:a[6],yaw:a[7],vx:0,vz:0,r:0,st:0,v:0,thr:0,brk:0});c.y=this.G.ground(c.x,c.z);this.mode=a[0]=='car'?'car':'foot';if(this.mode=='foot')p.y=Math.max(p.y,S.floor(p.x,p.z,p.y+.37));this.yaw=a[8];this.pit=clamp(a[9],rad(-6),rad(65));this.view=(a[10]|0)%3;this.lights=!!a[11];this.cp=null;return true}
 reset(all){const J=this.G.J,g=this.S;this.mode='foot';this.p={x:J.start[0],z:J.start[1],y:0,vx:0,vy:0,vz:0,yaw:rad(J.start[2]),gr:true,ph:0,sp:0,air:0};this.p.y=g.floor(this.p.x,this.p.z,99);
  this.c={x:J.car[0],z:J.car[1],y:0,yaw:rad(J.car[2]),vx:0,vz:0,r:0,st:0,spin:0,pit:0,rol:0,py:0,ry:0,thr:0,brk:0,hb:0,ax:0,ay:0,v:0};this.c.y=this.G.ground(this.c.x,this.c.z);this.yaw=this.p.yaw;this.pit=rad(9);this.d=5;this.idle=9;this.cp=null}
 dist(){return hyp(this.p.x-this.c.x,this.p.z-this.c.z)}
 enter(){const c=this.c,p=this.p;if(this.mode=='foot'){if(this.dist()>3.6)return;this.mode='car';this.yaw=c.yaw;this.pit=rad(9);this.cp=null;return}
  if(Math.abs(c.v)>=1)return;const f=[Math.sin(c.yaw),Math.cos(c.yaw)];for(const[s,o]of[[-1.45,.1],[1.45,.1],[-1.5,-1.6],[1.5,-1.6],[0,-3.1],[0,3.1]]){const x=c.x+f[1]*s+f[0]*o,z=c.z-f[0]*s+f[1]*o,y=this.G.ground(x,z);if(this.S.free(x,z,.3,y+.36,y+1.75)){Object.assign(p,{x,z,y,vx:0,vy:0,vz:0,yaw:c.yaw,gr:true});c.vx=c.vz=0;this.mode='foot';this.cp=null;return}}}
 act(k){if(k=='use')this.enter();else if(k=='lights')this.lights=!this.lights;else if(k=='view')this.view=(this.view+1)%3;else if(k=='jump'&&this.mode=='foot'&&this.p.gr){this.p.vy=5.1;this.p.gr=false}if(run)hud()}
 look(dx,dy,k){this.yaw=wrap(this.yaw+dx*k);this.pit=clamp(this.pit+dy*k*.8,rad(-6),rad(65));this.idle=0}
 step(dt){this.mode=='foot'?this.walk(dt):this.drive(dt);if(this.mode=='foot')this.roll(dt);const p=this.p,c=this.c;if(isFinite(p.x+p.y+p.z+p.vx+p.vz+c.x+c.y+c.z+c.vx+c.vz+c.yaw+this.yaw))return;const k=this.good;this.reset();if(k)this.back(k)}
 walk(dt){const p=this.p,K=this.keys,k=(a,b)=>K.has(a)||K.has(b);let mx=(k('KeyD','ArrowRight')?1:0)-(k('KeyA','ArrowLeft')?1:0)+this.stick[0],my=(k('KeyW','ArrowUp')?1:0)-(k('KeyS','ArrowDown')?1:0)+this.stick[1],m=Math.min(1,hyp(mx,my));const run=k('ShiftLeft','ShiftRight')||this.runT,V=m*(run?5.6:2.15);if(m>.02){const l=hyp(mx,my);mx/=l;my/=l}const s=Math.sin(this.yaw),c=Math.cos(this.yaw),wx=(my*s+mx*c)*V*(m>.02),wz=(my*c-mx*s)*V*(m>.02),q=1-Math.exp(-dt*(p.gr?11:2.2));p.vx+=(wx-p.vx)*q;p.vz+=(wz-p.vz)*q;
  const ox=p.x,oz=p.z,P=[p.x+p.vx*dt,0,p.z+p.vz*dt],h=this.S.push(P,.28,p.y+.36,p.y+1.74);if(h){const n=p.vx*h[0]+p.vz*h[1];if(n<0){p.vx-=n*h[0];p.vz-=n*h[1]}}this.notCar(P,.28,p.y,p);p.x=clamp(P[0],-505,505);p.z=clamp(P[2],-505,505);
  const f=this.S.floor(p.x,p.z,p.y+.37);if(p.gr){if(p.y-f<.40){const up=f-p.y;p.y=up>0?Math.min(f,p.y+Math.max(up*14*dt,1.6*dt)):Math.max(f,p.y-Math.max(-up*18*dt,1.6*dt));if(Math.abs(up)<.004)p.y=f;p.y=Math.max(p.y,this.G.ground(p.x,p.z)-.05)}else{p.gr=false;p.vy=0}}
  if(!p.gr){p.vy-=12*dt;p.y+=p.vy*dt;p.air+=dt;const c2=this.S.floor(p.x,p.z,Math.max(p.y,p.y-p.vy*dt)+.05);if(p.vy<=0&&p.y<=c2){p.y=c2;p.vy=0;p.gr=true}}else p.air=0;
  const mv=hyp(p.x-ox,p.z-oz),sp=mv/dt;p.sp+=(sp-p.sp)*(1-Math.exp(-dt*12));if(m>.02&&hyp(wx,wz)>.1){const t=Math.atan2(wx,wz);p.yaw=wrap(p.yaw+wrap(t-p.yaw)*(1-Math.exp(-dt*12)))}const R=clamp((p.sp-2.2)/3,0,1);if(p.gr)p.ph=(p.ph+mv/lerp(1.36,2.65,R)*TAU2)%TAU2}
 notCar(P,r,y,p){const c=this.c;if(y>c.y+1.35)return;const f=[Math.sin(c.yaw),Math.cos(c.yaw)],dx=P[0]-c.x,dz=P[2]-c.z;let u=dx*f[1]-dz*f[0],v=dx*f[0]+dz*f[1];const a=CAR.W/2+r,b=2.36+r;if(Math.abs(u)<a&&Math.abs(v)<b){if(a-Math.abs(u)<b-Math.abs(v))u=u<0?-a:a;else v=v<0?-b:b;P[0]=c.x+u*f[1]+v*f[0];P[2]=c.z-u*f[0]+v*f[1]}}
 roll(dt){const c=this.c;c.thr=0;c.brk=0;c.hb=1;c.st*=.9;this.carStep(dt,0,1,0,1)}
 drive(dt){const K=this.keys,k=(a,b)=>K.has(a)||K.has(b),c=this.c,sx=clamp((k('KeyD','ArrowRight')?1:0)-(k('KeyA','ArrowLeft')?1:0)+this.stick[0],-1,1),sy=clamp((k('KeyW','ArrowUp')?1:0)-(k('KeyS','ArrowDown')?1:0)+this.stick[1],-1,1),hb=K.has('Space')||this.hand?1:0;let th=0,br=0;if(sy>0)c.v<-.6?br=sy:th=sy;else if(sy<0)c.v>.6?br=-sy:th=sy;this.carStep(dt,th,br,sx,hb);this.p.x=c.x;this.p.z=c.z;this.p.y=c.y}
 carStep(dt,th,br,sx,hb){const c=this.c,mx=rad(32)/(1+Math.abs(c.v)*.045);c.st=mv(c.st,sx*mx,rad(75)*dt);c.brk=br>0||hb&&this.mode=='car'?1:0;c.thr=th;
  let fx=Math.sin(c.yaw),fz=Math.cos(c.yaw),vf=c.vx*fx+c.vz*fz,vs=c.vx*fz-c.vz*fx;const G=this.G,h=(u,v)=>G.ground(c.x+fz*u+fx*v,c.z-fx*u+fz*v);
  const g0=(h(-.8,CAR.a)+h(.8,CAR.a))/2,g1=(h(-.8,CAR.b)+h(.8,CAR.b))/2,sl=(g0-g1)/CAR.L;let a=0;if(th>0)a=vf<30?Math.min(4.7,62/Math.max(vf,1))*th:0;else if(th<0)a=vf>-8?3.2*th:0;a-=9.81*sl/Math.hypot(1,sl);const kd=G.surf(c.x,c.z),soft=kd==0||kd==5?1.1:kd==4?.45:0;
  const rs=(.13+soft*.9+(th==0&&vf!=0?.55:0))+.00042*vf*vf,b=br*8.6+hb*4.6+rs;let nv=vf+a*dt;nv=nv>0?Math.max(0,nv-b*dt):Math.min(0,nv+b*dt);if((br>0||hb)&&Math.abs(nv)<.03||th==0&&Math.abs(nv)<.05&&Math.abs(sl)<.03)nv=0;const acc=(nv-vf)/dt;vf=nv;
  const mu=(soft?.62:.92)*9.81,gl=hb&&Math.abs(vf)>3?.34:1;let r=vf*Math.tan(c.st)/CAR.L;const lim=mu/Math.max(Math.abs(vf),2);r=clamp(r,-lim,lim)*(gl<1?1.55:1);c.r+=(r-c.r)*(1-Math.exp(-dt*9));const n0=c.yaw;c.yaw=wrap(c.yaw+c.r*dt);
  // the body turns, the velocity follows as far as the tyres hold
  const ox=c.vx,oz=c.vz;let sx2=Math.sin(c.yaw),cz2=Math.cos(c.yaw);const wx=fx*vf+fz*vs,wz=fz*vf-fx*vs;let lf=wx*sx2+wz*cz2,ls=wx*cz2-wz*sx2;const keep=Math.sign(vf)*Math.sqrt(Math.max(0,vf*vf));lf=gl<1?lf:lerp(lf,keep,.9);ls=mv(ls,0,mu*gl*1.15*dt);c.vx=sx2*lf+cz2*ls;c.vz=cz2*lf-sx2*ls;c.v=lf;
  // move in short steps and keep the body out of solid things
  const D=hyp(c.vx,c.vz)*dt,n=Math.max(1,Math.ceil(D/.22));for(let i=0;i<n;i++){c.x+=c.vx*dt/n;c.z+=c.vz*dt/n;const s=Math.sin(c.yaw),o=Math.cos(c.yaw),y=c.y;for(const u of[1.46,.5,-.5,-1.46]){const P=[c.x+s*u,0,c.z+o*u],q=this.S.push(P,.88,y+.17,y+1.35);if(!q)continue;c.x=P[0]-s*u;c.z=P[2]-o*u;const vn=c.vx*q[0]+c.vz*q[1];if(vn<0){const e=1.12;c.vx-=vn*q[0]*e;c.vz-=vn*q[1]*e;const t=.985;c.vx*=t;c.vz*=t;c.r+=clamp((u*s*q[1]-u*o*q[0])*-vn*.10,-.6,.6)*-1;this.bump=Math.min(1,-vn*.2)}}}
  c.x=clamp(c.x,-503,503);c.z=clamp(c.z,-503,503);fx=Math.sin(c.yaw);fz=Math.cos(c.yaw);c.v=c.vx*fx+c.vz*fz;c.spin=(c.spin+c.v*dt/CAR.r)%TAU2;
  // chassis follows the four wheels; weight transfer
  const w=[h(-.8,CAR.a),h(.8,CAR.a),h(-.8,CAR.b),h(.8,CAR.b)],f=(w[0]+w[1])/2,k=(w[2]+w[3])/2,ty=(f+k)/2+(CAR.a+CAR.b)/-2*0,tp=Math.atan2(k-f,CAR.L),tr=Math.atan2((w[1]+w[3]-w[0]-w[2])/2,1.6),e=1-Math.exp(-dt*13);c.w=w;c.y+=(ty-c.y)*(1-Math.exp(-dt*24));c.pit+=(tp-c.pit)*e;c.rol+=(tr-c.rol)*e;c.ax+=((isFinite(acc)?clamp(acc,-9,6):0)-c.ax)*(1-Math.exp(-dt*7));c.ay+=(c.r*c.v-c.ay)*(1-Math.exp(-dt*7))}
 // ---------- figures
 pose(){const L=[],G=this.G,c=this.c,q=qm(qm(qy(c.yaw),qx(c.pit-c.ax*.0042)),qz(c.rol+c.ay*.0050)),paint=[.018,.055,.125];L.push({m:'mycar',p:[c.x,c.y+.012,c.z],q,c:paint,f:2});const fx=Math.sin(c.yaw),fz=Math.cos(c.yaw);
  [[-1,CAR.a],[1,CAR.a],[-1,CAR.b],[1,CAR.b]].forEach(([s,z],i)=>{const o=qv(qm(qm(qy(c.yaw),qx(c.pit)),qz(c.rol)),[s*CAR.hw,CAR.r,z]),g=c.w?c.w[i]:c.y,y=clamp(g+CAR.r,c.y+o[1]-.07,c.y+o[1]+.07);let r=qm(qm(qy(c.yaw),qx(c.pit)),qy(i<2?c.st:0));r=s>0?qm(r,qx(c.spin)):qm(qm(r,qy(Math.PI)),qx(-c.spin));L.push({m:'wheel',p:[c.x+o[0],y,c.z+o[2]],q:r,f:0})});
  if(this.mode=='foot'){const p=this.p,R=clamp((p.sp-2.3)/2.6,0,1),W=clamp(p.sp/1.2,0,1),A=lerp(.43,.80,R)*W,t=this.time||0,leg=s=>{const f=p.ph+(s<0?0:Math.PI);let h=A*Math.sin(f)+R*.10*W,k=.06+W*lerp(.95,1.65,R)*Math.pow(Math.max(0,Math.cos(f-.25)),1.6)+R*.22*W;if(!p.gr&&p.air>.06){h=s<0?.55:.12;k=s<0?1.05:.75}return[h,k]},a=leg(-1),b=leg(1),ft=([h,k])=>-.025-.42*Math.cos(h)-.47*Math.cos(h-k),drop=Math.min(ft(a),ft(b)),Y=qy(p.yaw),lean=qm(Y,qx(R*.20*W+(p.gr?0:.08))),hip=[p.x,p.y-drop+.002,p.z],at=(o,q)=>{const r=qv(q||Y,o);return[hip[0]+r[0],hip[1]+r[1],hip[2]+r[2]]},add=(m,p,q)=>L.push({m,p,q});
   const tw=qm(lean,qy(Math.sin(p.ph)*.10*W));add('p_body',hip,tw);for(const[s,l]of[[-1,a],[1,b]]){const j=at([s*.095,-.025,0]),q1=qm(Y,qx(-l[0])),kn=qv(q1,[0,-.42,0]),q2=qm(q1,qx(l[1]));add('p_thigh',j,q1);add('p_shin',[j[0]+kn[0],j[1]+kn[1],j[2]+kn[2]],q2);
    const sw=-Math.sin(p.ph+(s<0?0:Math.PI))*lerp(.42,.75,R)*W+(p.gr?0:.35),el=lerp(.18+.12*W,1.45,R*W)+Math.max(0,sw)*.35,sh=at([s*.222,.475,0],tw),q3=qm(qm(tw,qz(s*(.10+.02*Math.sin(t*1.7)))),qx(-sw)),e=qv(q3,[0,-.285,0]);add('p_uarm',sh,q3);add('p_farm',[sh[0]+e[0],sh[1]+e[1],sh[2]+e[2]],qm(q3,qx(-el)))}}
  G.setActors(L);const o=qv(q,[0,.68,2.2]);G.lampP=[c.x+o[0],c.y+o[1],c.z+o[2]];G.lampF=qv(q,[0,-.10,.995]);G.lampOn=this.lights?1:0;G.brake=c.brk&&this.mode=='car'?1:this.lights?.4:0}
 // ---------- camera
 camera(dt){const car=this.mode=='car',c=this.c,D=(car?[7.25,10,4.6]:[4.2,6.65,2.6])[this.view],H=car?1.14:1.46;this.idle+=dt;if(car&&this.idle>1.75&&Math.abs(c.v)>1.2){const t=c.v<-1.2?c.yaw:c.yaw;this.yaw=wrap(this.yaw+wrap(t-this.yaw)*(1-Math.exp(-dt*2.6)));this.pit+=(rad(9)-this.pit)*(1-Math.exp(-dt*1.6))}
  const T=car?[c.x,c.y+H,c.z]:[this.p.x,this.p.y+H,this.p.z];if(!this.cp||hyp(this.cp[0]-T[0],this.cp[2]-T[2])>6)this.cp=T.slice();const e=1-Math.exp(-dt*(car?26:20));for(let i=0;i<3;i++)this.cp[i]+=(T[i]-this.cp[i])*(i==1?1-Math.exp(-dt*11):e);
  const F=this.cp,cp=Math.cos(this.pit),d=[Math.sin(this.yaw)*cp,-Math.sin(this.pit),Math.cos(this.yaw)*cp],to=k=>[F[0]-d[0]*k,F[1]-d[1]*k,F[2]-d[2]*k];let t=this.S.ray(F,to(D+.35)),L=Math.max(.75,t*(D+.35)-.35);for(let k=1;k<=6;k++){const q=to(L*k/6),g=this.G.ground(q[0],q[2])+.28;if(q[1]<g&&k>1){L=Math.max(.9,L*(k-1)/6);break}}
  this.d+=(L-this.d)*(1-Math.exp(-dt*(L<this.d?22:3.2)));const p=to(this.d);p[1]=Math.max(p[1],this.G.ground(p[0],p[2])+.26);return{p,f:d,fov:rad(car?62+clamp(Math.abs(c.v)*.35,0,9):60),focus:[F[0],F[1],F[2]]}}
}
// ---------- maps
const PLACES=[['REWE',210,-310],['Basdorf Bf',-190,269],['Netto',-26,408],['Sparkasse',8,372]];
class Maps{
 constructor(G,g){this.G=G;this.g=g;this.mini=$('#mini');this.big=$('#big');this.src=G.mapImg}
 marks(x,w,k,cx,cz,r){const g=this.g,p=(X,Z)=>{let a=(X-cx)*k,b=(cz-Z)*k;const l=Math.max(Math.abs(a),Math.abs(b));let o=0;if(r&&l>r){a*=r/l;b*=r/l;o=1}return[w/2+a,w/2+b,o]};x.textAlign='center';x.textBaseline='middle';
  for(const[n,X,Z]of[...PLACES,['Седан',g.c.x,g.c.z,1]]){if(n=='Седан'&&g.mode=='car')continue;const[a,b,o]=p(X,Z);if(o&&n!='Седан'&&n!='REWE')continue;x.fillStyle=n=='Седан'?'#7fd1ff':n=='REWE'?'#ff6b61':n.startsWith('Basdorf')?'#9be27a':'#ffd86b';x.beginPath();x.arc(a,b,this.s*4.4,0,7);x.fill();x.lineWidth=this.s*1.4;x.strokeStyle='#0d1a1e';x.stroke();if(!o){x.font=`600 ${this.s*11}px system-ui`;x.lineWidth=this.s*3;x.strokeStyle='#0d1a1ecc';x.strokeText(n,a,b-this.s*11);x.fillStyle='#fff';x.fillText(n,a,b-this.s*11)}}
  const car=g.mode=='car',X=car?g.c.x:g.p.x,Z=car?g.c.z:g.p.z,[a,b]=p(X,Z),y=car?g.c.yaw:g.p.yaw,s=this.s;x.save();x.translate(a,b);x.rotate(y);x.beginPath();x.moveTo(0,-9*s);x.lineTo(6*s,7*s);x.lineTo(0,3.6*s);x.lineTo(-6*s,7*s);x.closePath();x.fillStyle='#fff';x.fill();x.lineWidth=1.6*s;x.strokeStyle='#0d1a1e';x.stroke();x.restore()}
 drawMini(){const c=this.mini,s=this.s=Math.min(2,devicePixelRatio||1),w=Math.round(c.clientWidth*s);if(!w)return;if(c.width!=w)c.width=c.height=w;const x=c.getContext('2d'),g=this.g,car=g.mode=='car',X=car?g.c.x:g.p.x,Z=car?g.c.z:g.p.z,R=95,m=this.src.width/(2*E);x.fillStyle='#33473a';x.fillRect(0,0,w,w);x.imageSmoothingQuality='high';x.drawImage(this.src,(X-R+E)*m,(E-Z-R)*m,2*R*m,2*R*m,0,0,w,w);this.marks(x,w,w/2/R,X,Z,w/2-9*s);x.font=`700 ${11*s}px system-ui`;x.fillStyle='#fff';x.textAlign='center';x.fillText('N',w/2,9*s)}
 drawBig(){const c=this.big,s=this.s=Math.min(2,devicePixelRatio||1),w=Math.round(Math.min(c.parentNode.clientWidth,c.parentNode.clientHeight)*.94*s);c.style.width=c.style.height=w/s+'px';c.width=c.height=w;const x=c.getContext('2d'),R=512,m=this.src.width/(2*E);x.imageSmoothingQuality='high';x.drawImage(this.src,(E-R)*m,(E-R)*m,2*R*m,2*R*m,0,0,w,w);const k=w/2/R;x.save();x.beginPath();x.rect(w/2-500*k,w/2-500*k,1000*k,1000*k);x.strokeStyle='#ffffff66';x.lineWidth=1.5*s;x.stroke();x.restore();x.textAlign='center';x.textBaseline='middle';for(const[n,X,Z,a]of this.G.J.streets||[]){x.save();x.translate(w/2+X*k,w/2-Z*k);x.rotate(rad(a));x.font=`600 ${Math.max(9,10.5)*s}px system-ui`;x.lineWidth=3*s;x.strokeStyle='#0d1a1ebb';x.strokeText(n,0,0);x.fillStyle='#f3f7ef';x.fillText(n,0,0);x.restore()}this.marks(x,w,k,0,0,0)}
}
// ---------- page
let cv=$('#c'),G,game,maps,last=0,fps=60,run=false,bigOpen=false,fr=0,errs=0,busy=false,FILES=null,saved=0,played=0,falls=[];const touch=matchMedia('(pointer:coarse)').matches||navigator.maxTouchPoints>1,tablet=touch&&!/Windows|X11|CrOS/.test(navigator.userAgent);
function level(){const s=store.get('q');if(s!==null&&s!==''&&s>=0&&s<=3)return +s;return touch?1:2}
// where the player is, kept in the browser: after a crash the game goes on from there
function keep(){if(!game||!game.p)return;if(run)store.set('live',Date.now());game.good=game.note();store.set('place',JSON.stringify(game.good));saved=performance.now()}
function setPause(v){run=!v;game.paused=v;$('#menu').hidden=!v;document.body.classList.toggle('play',!v);game.keys.clear();game.stick=[0,0];game.hand=false;knob(0,0);if(v)store.set('live','');keep();if(!v){say('');last=performance.now();$('#scene').focus()}}
function hud(){const g=game,car=g.mode=='car',d=g.dist(),use=$('#use');use.textContent=car?'Выйти':'Сесть';use.classList.toggle('dim',car?Math.abs(g.c.v)>=1:d>3.6);$('#jump').textContent=car?'Ручник':'Прыжок';$('#run').hidden=car;$('#run').classList.toggle('on',g.runT);$('#lights').classList.toggle('on',g.lights);const h=$('#hint'),t=car?'':d<=3.6?(touch?'Нажми «Сесть»':'F — сесть в седан'):'';if(h.textContent!=t)h.textContent=t;const s=$('#speed');s.hidden=!car;if(car)s.innerHTML=`<b>${Math.round(Math.abs(g.c.v)*3.6)}</b> км/ч <i>${g.c.v<-.3||g.c.thr<0?'R':'D'}</i>`;$('#fps').textContent=Math.round(fps)+' FPS'}
function tick(now){requestAnimationFrame(tick);if(!run||busy)return;let dt=(now-last)/1000;last=now;if(dt<=0)return;fps+=(1/Math.max(dt,.004)-fps)*.05;adapt(dt);
 try{frame(Math.min(dt,.066));errs=0}catch(e){if(errs++<2)console.error(e);if(errs>90&&!G.gl.isContextLost()){setPause(true);fail(e)}return}
 if(now-saved>3000){keep();played+=3;if(played==180)store.set('fell','')}}
function frame(dt){game.time=(game.time||0)+dt;const n=Math.max(1,Math.ceil(dt*60-.2));for(let i=0;i<n;i++)game.step(dt/n);game.pose();G.resize(game.res);G.frame(game.camera(dt),dt);if(fr++%6==0){hud();maps.drawMini()}}
// keeps the frame rate by changing only the number of drawn pixels; back up slowly. If four steps down bring nothing (the device itself holds 30 pictures a second), the full picture comes back
function adapt(dt){const g=game,a=g.acc;a.push(dt);if(a.length<45)return;const m=a.slice().sort((x,y)=>x-y)[22];a.length=0;if(g.hold>0){g.hold--;return}
 if(m>.0225){if(!g.m0||m<g.m0*.94){g.m0=m;g.r0=g.res;g.low=0}else if(g.low>3){g.res=g.r0;g.m0=0;g.hold=80<<Math.min(3,g.hn=(g.hn|0)+1);return}g.res=Math.max(.5,g.res*(m>.034?.85:.93));g.low++;g.calm=0}
 else{g.m0=0;if(m<.0175&&g.res<1&&++g.calm>3){g.res=Math.min(1,g.res*1.05);g.calm=0}}}
const base={x:0,y:0,id:null};
function knob(x,y){const k=$('#knob');k.style.transform=`translate(${x}px,${y}px)`}
function ui(){const K=game.keys,vw=$('#scene');
 addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey)return;const c=e.code;if(['Space','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(c))e.preventDefault();if(e.repeat||busy)return;if(c=='Escape'){if(bigOpen)toggleMap();else setPause(run);return}if(c=='KeyM'&&(run||bigOpen)){toggleMap();return}if(!run)return;K.add(c);if(c=='KeyF')game.act('use');if(c=='KeyL')game.act('lights');if(c=='KeyC')game.act('view');if(c=='Space')game.act('jump')});
 addEventListener('keyup',e=>K.delete(e.code));addEventListener('blur',()=>{K.clear();if(run&&!touch&&document.activeElement&&!document.hasFocus())setPause(true)});document.addEventListener('visibilitychange',()=>{if(document.hidden){if(run)setPause(true);store.set('live','')}});addEventListener('pagehide',()=>{keep();store.set('live','')});
 const P=new Map(),pad=$('#pad');vw.addEventListener('contextmenu',e=>e.preventDefault());
 vw.addEventListener('pointerdown',e=>{if(!run)return;e.preventDefault();try{vw.setPointerCapture(e.pointerId)}catch(_){}const w=innerWidth,h=innerHeight;if(e.pointerType!='mouse'&&base.id===null&&e.clientX<w*.42&&e.clientY>h*.38){base.id=e.pointerId;const r=pad.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2;if(hyp(e.clientX-cx,e.clientY-cy)<r.width*.75){base.x=cx;base.y=cy}else{base.x=e.clientX;base.y=e.clientY}pad.style.transform=`translate(${base.x-cx}px,${base.y-cy}px)`;stick(e)}else P.set(e.pointerId,[e.clientX,e.clientY])});
 const stick=e=>{const R=52;let x=e.clientX-base.x,y=e.clientY-base.y;const l=hyp(x,y);if(l>R){x*=R/l;y*=R/l}knob(x,y);const dz=v=>Math.abs(v)<.10?0:v;game.stick=[dz(x/R),dz(-y/R)]};
 vw.addEventListener('pointermove',e=>{if(e.pointerId===base.id){stick(e);return}const p=P.get(e.pointerId);if(!p||!run)return;game.look(e.clientX-p[0],e.clientY-p[1],rad(e.pointerType=='mouse'?.29:.27));p[0]=e.clientX;p[1]=e.clientY});
 const up=e=>{if(e.pointerId===base.id){base.id=null;game.stick=[0,0];knob(0,0);pad.style.transform=''}P.delete(e.pointerId)};for(const n of['pointerup','pointercancel','lostpointercapture'])vw.addEventListener(n,up);
 const tap=(s,f)=>$(s).addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();f(e)});tap('#use',()=>game.act('use'));tap('#lights',()=>game.act('lights'));tap('#view',()=>game.act('view'));tap('#run',()=>{game.runT=!game.runT});tap('#jump',e=>{if(game.mode=='foot')game.act('jump');else game.hand=true});for(const n of['pointerup','pointercancel','pointerleave'])$('#jump').addEventListener(n,()=>{game.hand=false});
 $('#pause').onclick=()=>setPause(true);$('#go').onclick=()=>{setPause(false);$('#go').textContent='Продолжить'};$('#home').onclick=()=>{game.reset();setPause(false);$('#go').textContent='Продолжить'};$('#info').onclick=()=>{$('#about').hidden=!$('#about').hidden};$('#mini').onclick=toggleMap;$('#bigmap').onclick=toggleMap;
 document.querySelectorAll('#q button').forEach((b,i)=>b.onclick=()=>quality(i));addEventListener('resize',()=>{if(!run&&!busy)still()})}
function toggleMap(){bigOpen=!bigOpen;$('#bigmap').hidden=!bigOpen;if(bigOpen){run=false;store.set('live','');game.keys.clear();maps.drawBig()}else{maps.big.width=maps.big.height=0;if($('#menu').hidden){run=true;last=performance.now();keep()}}}
function marksQ(){document.querySelectorAll('#q button').forEach((b,i)=>b.classList.toggle('on',i==G.level))}
function say(t){const n=$('#note');n.textContent=t;n.hidden=!t}
function still(){if(!game||busy||G.dead||G.gl.isContextLost())return;game.pose();G.resize(game.res);G.tick=0;G.frame(game.camera(.001),.001)}
function fail(e){console.error(e);busy=true;run=false;const p=$('#msg');$('#load').hidden=false;$('#menu').hidden=true;p.textContent=(e&&e.say)||'Ошибка запуска: '+String(e&&e.message||e).slice(0,260);if(!$('#again')){const b=document.createElement('button');b.id='again';b.textContent='Повторить';b.onclick=()=>location.reload();p.after(b)}}
// ---------- loading, also after a change of quality and after the browser has dropped the picture
async function build(l,what){busy=true;run=false;$('#load').hidden=false;store.set('live',Date.now());if(G){if(game)game.S=null;maps=null;G.dispose();await nap(60)}
 G=new Engine(cv,Q[l].ms&&!(touch&&(devicePixelRatio||1)>2.4),tablet);G.setQuality(l);G.loaded=l;G.compile();await G.load(FILES,(v,t)=>{$('#bar').style.transform=`scaleX(${v})`;$('#msg').textContent=(what||t)+' '+Math.round(v*100)+' %'});
 if(game){game.link(G);game.good=null;game.acc.length=0}else game=new Game(G);maps=new Maps(G,game);marksQ();busy=false;$('#load').hidden=true;store.set('live','');still()}
// other pictures need a new load; the old ones are given back first, so both never lie in memory together
async function quality(i){if(busy)return;store.set('q',i);store.set('fell','');say('');const a=Q[i],b=Q[G.loaded];game.res=1;game.acc.length=0;if(a.tex==b.tex&&a.map==b.map&&a.ms==b.ms){G.setQuality(i);marksQ();still();return}
 try{await build(i,'Меняю графику')}catch(e){await heal(e)}}
// the browser may take the graphics away at any time (little memory, app in the background). Then everything is built again and the game goes on
function guard(){const c=cv;c.addEventListener('webglcontextlost',e=>{e.preventDefault();if(c!==cv)return;if(G)G.gone=true;if(!busy)heal(null)})}
let healing=false;
async function heal(err){if(healing)return;if(err&&!(G&&G.gl&&G.gl.isContextLost())&&err.message!='lost'){fail(err);return}healing=true;const was=run;if(game&&game.p&&!busy)keep();run=false;busy=true;$('#load').hidden=false;$('#msg').textContent='Браузер сбросил картинку. Восстанавливаю…';$('#bar').style.transform='scaleX(0)';
 for(let k=0;k<3;k++){const now=Date.now();falls=falls.filter(t=>now-t<240000);falls.push(now);let l=G?G.level:level();if(falls.length>1&&l>0){l--;store.set('q',l)}
  while(document.hidden)await nap(300);const c=cv,gl=G&&G.gl;if(gl&&gl.isContextLost())await Promise.race([new Promise(r=>c.addEventListener('webglcontextrestored',r,{once:true})),nap(3500)]);
  if(!gl||gl.isContextLost()){const n=cv.cloneNode(false);cv.replaceWith(n);cv=n;guard()}
  try{await build(l,'Возвращаю картинку');healing=false;if(was&&!document.hidden){setPause(false)}else{setPause(true);say('Браузер сбросил картинку. Игра восстановлена на том же месте.')}return}catch(e){err=e;console.warn('again: '+(e&&e.message));busy=true;await nap(1200)}}
 healing=false;const x=Error('lost');x.say='Браузер не отдаёт видеопамять. Закрой другие вкладки и приложения, полностью закрой браузер и открой игру снова: место сохранено.';fail(x)}
async function start(files){FILES=files;let l=level(),t='';const live=+store.get('live')||0,place=(()=>{try{return JSON.parse(store.get('place'))}catch(e){return null}})();
 // the last visit ended a moment ago in the middle of the game, without being closed: the browser has thrown the page out. Twice in a row: one level lower
 if(live&&Date.now()-live<180000){const n=(+store.get('fell')||0)+1;store.set('fell',n);if(n>1&&l>0){l--;store.set('q',l);store.set('fell','');t='Браузер дважды закрыл игру. Я снизил графику до «'+Q[l].n+'». Место сохранено.'}else t='Прошлый раз игра прервалась. Место сохранено.'}
 guard();try{await build(l)}catch(e){if(G&&G.gl&&G.gl.isContextLost()||e&&e.message=='lost')await heal(e);else{fail(e);return}if(!game)return}
 ui();document.body.classList.toggle('touch',touch);const b=place&&game.back(place);still();setPause(true);$('#go').textContent=b?'Продолжить':'Начать';say(t);requestAnimationFrame(tick)}
