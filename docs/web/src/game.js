// BASDORF: walking, driving, camera, interface. World units are metres, x east, y up, z north.
const $=s=>document.querySelector(s),TAU2=Math.PI*2,hyp=Math.hypot;
const store={get(k){try{return localStorage.getItem('basdorf.'+k)}catch(e){return null}},set(k,v){try{localStorage.setItem('basdorf.'+k,v)}catch(e){}}};
// ---------- quaternions [x,y,z,w], same sense as Unity
const qm=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
const qx=a=>[Math.sin(a/2),0,0,Math.cos(a/2)],qy=a=>[0,Math.sin(a/2),0,Math.cos(a/2)],qz=a=>[0,0,Math.sin(a/2),Math.cos(a/2)];
const qv=(q,v)=>{const[x,y,z,w]=q,a=y*v[2]-z*v[1]+w*v[0],b=z*v[0]-x*v[2]+w*v[1],c=x*v[1]-y*v[0]+w*v[2];return[v[0]+2*(y*c-z*b),v[1]+2*(z*a-x*c),v[2]+2*(x*b-y*a)]};
const wrap=a=>{a%=TAU2;return a>Math.PI?a-TAU2:a<-Math.PI?a+TAU2:a};
// ---------- solid things: walls (their upper edge may slope), posts, boxes; low flat ones and roofs can be stood on. They come and go with the parts of the map
class Solid{
 constructor(G){this.G=G;this.C=5.12;this.N=240;this.L=Array.from({length:this.N*this.N},()=>null);this.tag=0}
 k(v){return Math.floor((v+E)/this.C)}
 i(a,b){const n=this.N;return(a%n+n)%n*n+(b%n+n)%n}
 add(J,p){const G=this.G,L=this.L,S=[],X=p.x,Y=J.y,Z=p.z,put=(s,x0,z0,x1,z1)=>{s.n=0;s.a=this.k(x0);s.b=this.k(x1);s.c=this.k(z0);s.d=this.k(z1);S.push(s);for(let i=s.a;i<=s.b;i++)for(let j=s.c;j<=s.d;j++){const k=this.i(i,j);(L[k]||(L[k]=[])).push(s)}};
  const seg=(x0,z0,x1,z1,y0,ya,yb)=>put({t:0,x0,z0,x1,z1,y0,y1:Math.max(ya,yb),ya,yb},Math.min(x0,x1),Math.min(z0,z1),Math.max(x0,x1),Math.max(z0,z1));
  const flat=(P,y)=>{let a=1e9,b=1e9,c=-1e9,d=-1e9;for(const p of P){a=Math.min(a,p[0]);b=Math.min(b,p[1]);c=Math.max(c,p[0]);d=Math.max(d,p[1])}put({t:2,P,y},a,b,c,d)};
  const more=G.J.surveyBuildings?.[p.k]||[];const W=Float32Array.from([...J.get('cs'),...more.flatMap(h=>h.walls.flatMap(([a,b,c,d,e,f,g])=>[a-X,b-Z,c-X,d-Z,e-Y,f-Y,g-Y]))]);let ring=[],r0=null,same=true;const close=()=>{if(same&&ring.length>2){const g=G.ground(ring[0][0],ring[0][1]);if(r0-g<2.2)flat(ring,r0)}ring=[]};
  for(let i=0;i<W.length;i+=7){const x0=W[i]+X,z0=W[i+1]+Z,x1=W[i+2]+X,z1=W[i+3]+Z,ya=W[i+5]+Y,yb=W[i+6]+Y;seg(x0,z0,x1,z1,W[i+4]+Y,ya,yb);if(!ring.length){r0=ya;same=true}if(ya!=yb||ya!=r0)same=false;ring.push([x0,z0]);if(hyp(x1-ring[0][0],z1-ring[0][1])<.03)close();else if(i+7>=W.length||hyp(W[i+7]+X-x1,W[i+8]+Z-z1)>.03)ring=[]}
  const P=J.get('cc');for(let i=0;i<P.length;i+=5){const x=P[i]+X,z=P[i+1]+Z,r=P[i+2];put({t:1,x,z,r,y0:P[i+3]+Y,y1:P[i+4]+Y},x-r,z-r,x+r,z+r)}
  const B=J.get('cb');for(let i=0;i<B.length;i+=7){const x=B[i]+X,y=B[i+1]+Y,z=B[i+2]+Z,a=B[i+3],w=B[i+4],h=B[i+5],d=B[i+6],c=Math.cos(a),s=Math.sin(a),q=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,v])=>[x+u*w/2*c+v*d/2*s,z-u*w/2*s+v*d/2*c]);for(let k=0;k<4;k++)seg(...q[k],...q[(k+1)%4],y-h/2,y+h/2,y+h/2);flat(q,y+h/2)}
  // roofs: three corners and the plane through them
  const T=Float32Array.from([...J.get('ct'),...more.flatMap(h=>h.roofs.flatMap(r=>r.map((v,i)=>v-[X,Y,Z][i%3])))]);for(let i=0;i<T.length;i+=9){const x0=T[i]+X,y0=T[i+1]+Y,z0=T[i+2]+Z,x1=T[i+3]+X,y1=T[i+4]+Y,z1=T[i+5]+Z,x2=T[i+6]+X,y2=T[i+7]+Y,z2=T[i+8]+Z,D=(x1-x0)*(z2-z0)-(x2-x0)*(z1-z0);if(Math.abs(D)<1e-6)continue;const gx=((y1-y0)*(z2-z0)-(y2-y0)*(z1-z0))/D,gz=((x1-x0)*(y2-y0)-(x2-x0)*(y1-y0))/D;put({t:3,x0,y0,z0,x1,z1,x2,z2,gx,gz,e:D>0?1:-1,l:.004*Math.sqrt(Math.abs(D))},Math.min(x0,x1,x2),Math.min(z0,z1,z2),Math.max(x0,x1,x2),Math.max(z0,z1,z2))}
  for(const [x,z,r,y0,y1] of [...(G.J.environmentCollision?.[p.k]||[]),...(G.J.landmarkCollision?.[p.k]||[])])put({t:1,x,z,r,y0,y1},x-r,z-r,x+r,z+r);
  return S}
 remove(S){if(S)for(const s of S)for(let i=s.a;i<=s.b;i++)for(let j=s.c;j<=s.d;j++){const l=this.L[this.i(i,j)],k=l?l.indexOf(s):-1;if(k>=0){l[k]=l[l.length-1];l.pop()}}}
 near(x,z,r,f){const t=++this.tag,a=this.k(x-r),b=this.k(x+r),c=this.k(z-r),d=this.k(z+r);for(let i=a;i<=b;i++)for(let j=c;j<=d;j++){const l=this.L[this.i(i,j)];if(l)for(const s of l)if(s.n!==t){s.n=t;f(s)}}}
 // height of a roof piece at a place, or null beside it
 roof(s,x,z){const l=-s.l,a=s.e*((s.x1-s.x0)*(z-s.z0)-(x-s.x0)*(s.z1-s.z0)),b=s.e*((s.x2-s.x1)*(z-s.z1)-(x-s.x1)*(s.z2-s.z1)),c=s.e*((s.x0-s.x2)*(z-s.z2)-(x-s.x2)*(s.z0-s.z2));return a<l||b<l||c<l?null:s.y0+(x-s.x0)*s.gx+(z-s.z0)*s.gz}
 // pushes a circle out of everything that reaches between y0 and y1; returns the summed normal
 push(p,r,y0,y1){let hit=null;for(let it=0;it<3;it++){let any=false;this.near(p[0],p[2],r,s=>{if(s.t>1||s.y1<=y0||s.y0>=y1)return;let cx,cz,rr=r;if(s.t==1){cx=s.x;cz=s.z;rr=r+s.r}else{const dx=s.x1-s.x0,dz=s.z1-s.z0,u=clamp(((p[0]-s.x0)*dx+(p[2]-s.z0)*dz)/(dx*dx+dz*dz+1e-9),0,1);if(s.ya!=s.yb&&s.ya+(s.yb-s.ya)*u<=y0)return;cx=s.x0+u*dx;cz=s.z0+u*dz}
   let nx=p[0]-cx,nz=p[2]-cz;const d=hyp(nx,nz);if(d>=rr)return;if(d<1e-5){nx=1;nz=0}else{nx/=d;nz/=d}const e=rr-d+1e-4;p[0]+=nx*e;p[2]+=nz*e;any=true;hit=hit||[0,0,0];hit[0]+=nx;hit[1]+=nz;hit[2]=Math.max(hit[2],e)});if(!any)break}
  if(hit){const l=hyp(hit[0],hit[1])||1;hit[0]/=l;hit[1]/=l}return hit}
 free(x,z,r,y0,y1){return !this.hit(x,z,r,y0,y1)}
 hit(x,z,r,y0,y1){const a=this.k(x-r),b=this.k(x+r),c=this.k(z-r),d=this.k(z+r);for(let i=a;i<=b;i++)for(let j=c;j<=d;j++){const l=this.L[this.i(i,j)];if(!l)continue;for(let n=0;n<l.length;n++){const s=l[n];if(s.t>1||s.y1<=y0||s.y0>=y1)continue;let cx,cz,R=r;if(s.t==1){cx=s.x;cz=s.z;R+=s.r}else{const ex=s.x1-s.x0,ez=s.z1-s.z0,u=clamp(((x-s.x0)*ex+(z-s.z0)*ez)/(ex*ex+ez*ez+1e-9),0,1);if(s.ya!=s.yb&&s.ya+(s.yb-s.ya)*u<=y0)continue;cx=s.x0+u*ex;cz=s.z0+u*ez}const nx=x-cx,nz=z-cz;if(nx*nx+nz*nz<R*R)return true}}return false}
 // a roof between two heights at this place
 under(x,z,y0,y1){let o=false;this.near(x,z,.02,s=>{if(s.t!=3||o)return;const v=this.roof(s,x,z);if(v!==null&&v>y0&&v<y1)o=true});return o}
 floor(x,z,y){let h=this.G.ground(x,z);this.near(x,z,.02,s=>{if(s.t==3){const v=this.roof(s,x,z);if(v!==null&&v<=y&&v>h)h=v;return}if(s.t!=2||s.y>y||s.y<=h)return;const P=s.P;let c=false;for(let i=0,j=P.length-1;i<P.length;j=i++)if(P[i][1]>z!=P[j][1]>z&&x<(P[j][0]-P[i][0])*(z-P[i][1])/(P[j][1]-P[i][1])+P[i][0])c=!c;if(c)h=s.y});return h}
 // share of the way from a to b that is free for the camera
 ray(a,b){let t=1;const mx=(a[0]+b[0])/2,mz=(a[2]+b[2])/2,R=hyp(a[0]-b[0],a[2]-b[2])/2+.3,dx=b[0]-a[0],dz=b[2]-a[2],dy=b[1]-a[1];this.near(mx,mz,R,s=>{
   if(s.t==3){for(const o of[0,.22]){const f=a[1]+o-s.y0-(a[0]-s.x0)*s.gx-(a[2]-s.z0)*s.gz,g=b[1]+o-s.y0-(b[0]-s.x0)*s.gx-(b[2]-s.z0)*s.gz;if(f>0==g>0)continue;const u=f/(f-g);if(u<t&&this.roof(s,a[0]+dx*u,a[2]+dz*u)!==null)t=u}return}      // upper and lower side of the eaves
   if(s.t!=0)return;const ex=s.x1-s.x0,ez=s.z1-s.z0,q=dx*ez-dz*ex;if(Math.abs(q)<1e-9)return;const u=((s.x0-a[0])*ez-(s.z0-a[2])*ex)/q,v=((s.x0-a[0])*dz-(s.z0-a[2])*dx)/q;if(u<0||u>t||v<-.02||v>1.02)return;const y=a[1]+dy*u;if(y>s.y0-.1&&y<s.ya+(s.yb-s.ya)*clamp(v,0,1)+.15)t=u});return t}}
// ---------- the game
const CAR={L:2.84,a:1.44,b:-1.40,hw:.80,r:.325,W:1.83};
class Game{
 constructor(G){this.link(G);this.keys=new Set();this.stick=[0,0];this.runT=false;this.view=0;this.paused=true;this.res=1;this.acc=[];this.calm=0;this.rim=0;this.hold=0;this.lights=false;this.reset(true)}
 // ties the game to a (new) engine; place and mode of the player stay
 link(G){this.G=G;const S=this.S=G.phys=new Solid(G);for(const p of G.parts.list)if(p.n&&p.n.J){p.n.s=S.add(p.n.J,p);p.n.J=null}G.solid=(x,z)=>{const y=G.ground(x,z);return S.hit(x,z,.12,y+.02,y+.4)}}
 // short note of where everything is, and back from it
 note(){const p=this.p,c=this.c,r=v=>Math.round(v*1e3)/1e3;return[this.mode,...[p.x,p.y,p.z,p.yaw,c.x,c.z,c.yaw,this.yaw,this.pit].map(r),this.view,this.lights?1:0]}
 back(a){if(!Array.isArray(a)||a.length!=12||!a.slice(1).every(Number.isFinite)||!this.inside(a[1],a[3],1)||!this.inside(a[5],a[6],1))return false;const p=this.p,c=this.c,S=this.S;const gy=this.G.ground(a[1],a[3]);if(a[0]!='car'&&!S.free(a[1],a[3],.2,Math.max(a[2],gy)+.36,Math.max(a[2],gy)+1.7))return false;Object.assign(p,{x:a[1],z:a[3],y:Math.max(gy,a[2]),yaw:a[4],vx:0,vy:0,vz:0,gr:true,sp:0,air:0});Object.assign(c,{x:a[5],z:a[6],yaw:a[7],vx:0,vz:0,r:0,st:0,v:0,thr:0,brk:0});c.y=this.G.ground(c.x,c.z);this.mode=a[0]=='car'?'car':'foot';if(this.mode=='foot')p.y=Math.max(p.y,S.floor(p.x,p.z,p.y+.37));this.yaw=a[8];this.pit=clamp(a[9],rad(-6),rad(65));this.view=(a[10]|0)%3;this.lights=!!a[11];this.cp=null;return true}
 // the built part of the map; m: a little more or less
 inside(x,z,m){return this.G.J.limits.some(r=>x>=r[0]-m&&x<=r[2]+m&&z>=r[1]-m&&z<=r[3]+m)}
 // back to the last place when the way leads out of the map
 keepIn(q,x,z,m){if(this.inside(q.x,q.z,m))return;this.rim=1.6;if(this.inside(q.x,z,m))q.z=z;else if(this.inside(x,q.z,m))q.x=x;else{q.x=x;q.z=z}if(!this.inside(q.x,q.z,m)){let n=1e18,u=q.x,v=q.z;for(const r of this.G.J.limits){const a=clamp(q.x,r[0]-m,r[2]+m),b=clamp(q.z,r[1]-m,r[3]+m),d=(a-q.x)**2+(b-q.z)**2;if(d<n){n=d;u=a;v=b}}q.x=u;q.z=v}}
 reset(all){const J=this.G.J,g=this.S;this.mode='foot';this.p={x:J.start[0],z:J.start[1],y:0,vx:0,vy:0,vz:0,yaw:rad(J.start[2]),gr:true,ph:0,sp:0,air:0};this.p.y=g.floor(this.p.x,this.p.z,99);
  this.c={x:J.car[0],z:J.car[1],y:0,yaw:rad(J.car[2]),vx:0,vz:0,r:0,st:0,spin:0,pit:0,rol:0,py:0,ry:0,thr:0,brk:0,hb:0,ax:0,ay:0,v:0};this.c.y=this.G.ground(this.c.x,this.c.z);this.yaw=this.p.yaw;this.pit=rad(9);this.d=5;this.idle=9;this.cp=null}
 dist(){return hyp(this.p.x-this.c.x,this.p.z-this.c.z)}
 enter(){const c=this.c,p=this.p;if(this.mode=='foot'){if(this.dist()>3.6)return;this.mode='car';this.yaw=c.yaw;this.pit=rad(9);this.cp=null;return}
  if(Math.abs(c.v)>=1)return;const f=[Math.sin(c.yaw),Math.cos(c.yaw)];for(const[s,o]of[[-1.45,.1],[1.45,.1],[-1.5,-1.6],[1.5,-1.6],[0,-3.1],[0,3.1]]){const x=c.x+f[1]*s+f[0]*o,z=c.z-f[0]*s+f[1]*o,y=this.G.ground(x,z);if(this.S.free(x,z,.3,y+.36,y+1.75)){Object.assign(p,{x,z,y,vx:0,vy:0,vz:0,yaw:c.yaw,gr:true});c.vx=c.vz=0;this.mode='foot';this.cp=null;return}}}
 act(k){if(k=='use')this.enter();else if(k=='lights')this.lights=!this.lights;else if(k=='view')this.view=(this.view+1)%3;else if(k=='jump'&&this.mode=='foot'&&this.p.gr){this.p.vy=5.1;this.p.gr=false}if(run)hud()}
 look(dx,dy,k){this.yaw=wrap(this.yaw+dx*k);this.pit=clamp(this.pit+dy*k*.8,rad(-6),rad(65));this.idle=0}
 step(dt){this.mode=='foot'?this.walk(dt):this.drive(dt);if(this.mode=='foot')this.roll(dt);const p=this.p,c=this.c;if(isFinite(p.x+p.y+p.z+p.vx+p.vz+c.x+c.y+c.z+c.vx+c.vz+c.yaw+this.yaw))return;const k=this.good;this.reset();if(k)this.back(k)}
 walk(dt){const p=this.p,K=this.keys,k=(a,b)=>K.has(a)||K.has(b);let mx=(k('KeyD','ArrowRight')?1:0)-(k('KeyA','ArrowLeft')?1:0)+this.stick[0],my=(k('KeyW','ArrowUp')?1:0)-(k('KeyS','ArrowDown')?1:0)+this.stick[1],m=Math.min(1,hyp(mx,my));const run=k('ShiftLeft','ShiftRight')||this.runT,V=m*(run?5.6:2.15);if(m>.02){const l=hyp(mx,my);mx/=l;my/=l}const s=Math.sin(this.yaw),c=Math.cos(this.yaw),wx=(my*s+mx*c)*V*(m>.02),wz=(my*c-mx*s)*V*(m>.02),q=1-Math.exp(-dt*(p.gr?11:2.2));p.vx+=(wx-p.vx)*q;p.vz+=(wz-p.vz)*q;
  const ox=p.x,oz=p.z,P=[p.x+p.vx*dt,0,p.z+p.vz*dt],h=this.S.push(P,.28,p.y+.36,p.y+1.74);if(h){const n=p.vx*h[0]+p.vz*h[1];if(n<0){p.vx-=n*h[0];p.vz-=n*h[1]}}this.notCar(P,.28,p.y,p);const S=this.S,y0=p.y+.37,y1=p.y+1.74;if(S.under(P[0],P[2],y0,y1)&&!S.under(ox,oz,y0,y1)){if(!S.under(P[0],oz,y0,y1))P[2]=oz;else if(!S.under(ox,P[2],y0,y1))P[0]=ox;else{P[0]=ox;P[2]=oz}}p.x=P[0];p.z=P[2];this.keepIn(p,ox,oz,0);
  const f=this.S.floor(p.x,p.z,p.y+.37);if(p.gr){if(p.y-f<.40){const up=f-p.y;p.y=up>0?Math.min(f,p.y+Math.max(up*14*dt,1.6*dt)):Math.max(f,p.y-Math.max(-up*18*dt,1.6*dt));if(Math.abs(up)<.004)p.y=f;p.y=Math.max(p.y,this.G.ground(p.x,p.z)-.05)}else{p.gr=false;p.vy=0}}
  if(!p.gr){p.vy-=12*dt;p.y+=p.vy*dt;p.air+=dt;const c2=this.S.floor(p.x,p.z,Math.max(p.y,p.y-p.vy*dt)+(p.vy<=0?.36:.05));if(p.vy<=0&&p.y<=c2){p.y=c2;p.vy=0;p.gr=true}}else p.air=0;
  const mv=hyp(p.x-ox,p.z-oz),sp=mv/dt;p.sp+=(sp-p.sp)*(1-Math.exp(-dt*12));if(m>.02&&hyp(wx,wz)>.1){const t=Math.atan2(wx,wz);p.yaw=wrap(p.yaw+wrap(t-p.yaw)*(1-Math.exp(-dt*12)))}const R=clamp((p.sp-2.2)/3,0,1);if(p.gr)p.ph=(p.ph+mv/lerp(1.36,2.65,R)*TAU2)%TAU2;this.stuck(dt,m>.02)}
 // a slot between two houses can be too deep to jump out of: whoever tries for a while without getting anywhere and has no way out is set back to the last open place
 closed(x,z){const S=this.S,s=.35,n=13,w=2*n+1,seen=new Uint8Array(w*w),Q=[n*w+n];seen[Q[0]]=1;for(let h=0;h<Q.length;h++){const i=Q[h]/w|0,j=Q[h]%w;if(i==0||j==0||i==w-1||j==w-1)return false;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const k=(i+a)*w+j+b;if(seen[k])continue;seen[k]=1;const u=x+(i+a-n)*s,v=z+(j+b-n)*s,y=S.floor(u,v,this.p.y+.4);if(S.free(u,v,.26,y+1.36,y+2.6)&&!S.under(u,v,y+1.36,y+2.6))Q.push(k)}}return true}
 stuck(dt,want){const p=this.p,q=this.way||(this.way=[]);this.wt=(this.wt||0)+dt;if(this.wt>1){this.wt=0;if(p.gr){q.push([p.x,p.y,p.z]);if(q.length>40)q.shift()}}if(!want){this.tryT=0;return}if(!this.tryT)this.tryP=[p.x,p.z];this.tryT+=dt;if(this.tryT<4)return;this.tryT=0;if(hyp(p.x-this.tryP[0],p.z-this.tryP[1])>3||!this.closed(p.x,p.z))return;
  while(q.length){const a=q.pop();if(hyp(a[0]-p.x,a[2]-p.z)>2&&!this.closed(a[0],a[2])){p.x=a[0];p.y=a[1];p.z=a[2];p.vx=p.vy=p.vz=0;p.gr=true;this.cp=null;this.out=2.5;return}}}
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
  const x0=c.x,z0=c.z,D=hyp(c.vx,c.vz)*dt,n=Math.max(1,Math.ceil(D/.22));for(let i=0;i<n;i++){c.x+=c.vx*dt/n;c.z+=c.vz*dt/n;const s=Math.sin(c.yaw),o=Math.cos(c.yaw),y=c.y;for(const u of[1.46,.5,-.5,-1.46]){const P=[c.x+s*u,0,c.z+o*u],q=this.S.push(P,.88,y+.17,y+1.35);if(!q)continue;c.x=P[0]-s*u;c.z=P[2]-o*u;const vn=c.vx*q[0]+c.vz*q[1];if(vn<0){const e=1.12;c.vx-=vn*q[0]*e;c.vz-=vn*q[1]*e;const t=.985;c.vx*=t;c.vz*=t;c.r+=clamp((u*s*q[1]-u*o*q[0])*-vn*.10,-.6,.6)*-1;this.bump=Math.min(1,-vn*.2)}}}
  if(!this.inside(c.x,c.z,-2)){this.keepIn(c,x0,z0,-2);c.vx*=.5;c.vz*=.5}fx=Math.sin(c.yaw);fz=Math.cos(c.yaw);c.v=c.vx*fx+c.vz*fz;c.spin=(c.spin+c.v*dt/CAR.r)%TAU2;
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
// North 1.2: cartographic navigation, world coordinates in metres (X east, Z north).
const PLACES=[['REWE',232,-347,'R','#ffd9b2'],['Вокзал',-179,314,'B','#a9d8ff'],['Netto',57,420,'N','#f6dd86'],['Sparkasse',93,348,'S','#d4ddbe']];
let navWaypoint=null;
class Maps{
 constructor(G,g){this.G=G;this.g=g;this.mini=$('#mini');this.big=$('#big');this.pics=[];this.zm=1;this.vc=null;this.lastMini=0;this.range=95;
  const L=G.J.limits;this.bounds=[Math.min(...L.map(r=>r[0])),Math.min(...L.map(r=>r[1])),Math.max(...L.map(r=>r[2])),Math.max(...L.map(r=>r[3]))];this.mid=[(this.bounds[0]+this.bounds[2])/2,(this.bounds[1]+this.bounds[3])/2];
  this.ready=Promise.all((G.J.pics||[]).map(async ([a,b,f])=>{const r=await fetch((G.J.dir||'')+f);if(!r.ok)throw Error('Карта: '+f);return [a,b,await G.img(await r.blob())]})).then(p=>{this.pics=p;if(!p.length)this.pics=[[0,0,G.mapImg]]});
 }
 dispose(){for(const [,,im] of this.pics)if(im!==this.G.mapImg&&im.close)im.close();this.pics=[]}
 player(){const g=this.g;if(typeof DEV!='undefined'&&DEV.on)return {x:DEV.p[0],z:DEV.p[2],yaw:g.yaw,fly:true,car:false};const car=g.mode=='car',q=car?g.c:g.p;return{x:q.x,z:q.z,yaw:q.yaw,car,fly:false}}
 size(c){const r=c.getBoundingClientRect(),s=Math.min(2,devicePixelRatio||1),w=Math.max(1,Math.round(r.width*s)),h=Math.max(1,Math.round(r.height*s));if(!r.width||!r.height)return null;if(c.width!==w||c.height!==h){c.width=w;c.height=h}const x=c.getContext('2d');x.setTransform(s,0,0,s,0,0);return{x,w:w/s,h:h/s,s}}
 project(v,X,Z){return[v.w/2+(X-v.cx)*v.k,v.h/2-(Z-v.cz)*v.k]}
 inverse(v,x,y){return[v.cx+(x-v.w/2)/v.k,v.cz-(y-v.h/2)/v.k]}
 ground(v){const{x,w,h,k,cx,cz}=v;x.fillStyle='#1a2423';x.fillRect(0,0,w,h);x.save();x.beginPath();for(const [l,b,r,t]of this.G.J.limits){const p=this.project(v,l,t);x.rect(p[0],p[1],(r-l)*k,(t-b)*k)}x.clip();x.imageSmoothingEnabled=true;x.imageSmoothingQuality='medium';const dx=w/2/k,dz=h/2/k;
  for(const[a,b,im]of this.pics){const bounds=this.G.J.mapAtlas||[(2*a-1)*E,(2*b-1)*E,(2*a+1)*E,(2*b+1)*E], [x0,z0,x1,z1]=bounds,mx=im.width/(x1-x0),mz=im.height/(z1-z0),l=Math.max(cx-dx,x0),r=Math.min(cx+dx,x1),t=Math.min(cz+dz,z1),q=Math.max(cz-dz,z0);if(r>l&&t>q){const p=this.project(v,l,t);x.drawImage(im,(l-x0)*mx,(z1-t)*mz,(r-l)*mx,(t-q)*mz,p[0],p[1],(r-l)*k,(t-q)*k)}}x.restore()}
 text(x,t,a,b,size=11,align='center',color='#e8eee8'){x.font=`600 ${size}px system-ui`;x.textAlign=align;x.textBaseline='middle';x.lineJoin='round';x.lineWidth=3;x.strokeStyle='#162421';x.strokeText(t,a,b);x.fillStyle=color;x.fillText(t,a,b)}
 names(v,mini){const{x,w,h,k}=v,labels=[];if(mini&&k<.42||!mini&&k<.23)return;for(const [n,X,Z,turn] of this.G.J.streets||[]){const [a,b]=this.project(v,X,Z);if(a<35||a>w-35||b<15||b>h-15||mini&&Math.hypot(a-w/2,b-h/2)<25)continue;if(!mini&&k<.52&&!['Prenzlauer Straße','Bahnstraße','Zühlsdorfer Straße','Mühlenbecker Damm','Fontanestraße','Waldheimtrift','Am Dorfanger','Dimitroffstraße'].includes(n))continue;const fs=mini?9:Math.min(13,Math.max(10,9+k));x.font=`600 ${fs}px system-ui`;const tw=x.measureText(n).width+8;if(labels.some(r=>Math.abs(a-r[0])<(tw+r[2])/2&&Math.abs(b-r[1])<16))continue;if(a-tw/2<3||a+tw/2>w-3)continue;labels.push([a,b,tw]);x.save();x.translate(a,b);if(!mini&&k>=.52)x.rotate(-turn*Math.PI/180);this.text(x,n,0,0,fs,'center','#f2f1e4');x.restore();if(mini&&labels.length>=3)break}}
 icon(v,X,Z,type,color,label,edge=false){const{x,w,h}=v;let[a,b]=this.project(v,X,Z);const m=15,off=a<m||a>w-m||b<m||b>h-m;if(off){if(!edge)return;const dx=a-w/2,dy=b-h/2,f=Math.min((w/2-m)/(Math.abs(dx)||.001),(h/2-m)/(Math.abs(dy)||.001));a=w/2+dx*f;b=h/2+dy*f}x.save();x.translate(a,b);x.strokeStyle='#182523';x.lineWidth=2.3;x.fillStyle=color;x.beginPath();if(type==='way'){x.moveTo(0,-8);x.lineTo(7,0);x.lineTo(0,8);x.lineTo(-7,0);x.closePath()}else{x.roundRect(-7,-7,14,14,4)}x.fill();x.stroke();if(type!=='way'){x.font='800 9px system-ui';x.textAlign='center';x.textBaseline='middle';x.fillStyle='#192725';x.fillText(type,0,.4)}x.restore();if(label&&!off)this.text(x,label,a,b-15,11,'center',color)}
 playerIcon(v,q,mini){const{x,w,h}=v,[a,b]=this.project(v,q.x,q.z);if(a<8||a>w-8||b<8||b>h-8)return;x.save();x.translate(a,b);x.fillStyle='#a9d8ff27';x.beginPath();x.arc(0,0,15,0,Math.PI*2);x.fill();x.rotate(q.yaw||0);x.beginPath();x.moveTo(0,-11);x.lineTo(7,8);x.lineTo(0,4);x.lineTo(-7,8);x.closePath();x.fillStyle='#b8e3ff';x.strokeStyle='#14292f';x.lineWidth=2.1;x.fill();x.stroke();x.restore();if(!mini)this.text(x,q.fly?'Камера':'Вы',a,b+22,11)}
 compass(v){const{x,w}=v;x.fillStyle='#152322c9';x.beginPath();x.roundRect(7,7,30,39,7);x.fill();this.text(x,'N',22,15,11);x.fillStyle='#edf4ed';x.beginPath();x.moveTo(22,22);x.lineTo(27,35);x.lineTo(22,32);x.lineTo(17,35);x.closePath();x.fill()}
 scale(v){const{x,h,k}=v,target=50/k,steps=[10,20,25,50,100,200,250,500,1000],n=steps.reduce((a,b)=>Math.abs(b-target)<Math.abs(a-target)?b:a),s=n*k,a=12,b=h-12;x.strokeStyle='#182523';x.lineWidth=4;x.beginPath();x.moveTo(a,b-4);x.lineTo(a,b);x.lineTo(a+s,b);x.lineTo(a+s,b-4);x.stroke();x.strokeStyle='#d5e0d9';x.lineWidth=1.5;x.stroke();this.text(x,`${n} м`,a+s/2,b-8,10)}
 render(v,mini){this.ground(v);if(!mini&&this.zm===1&&this.G.J.zone.length===4){
  const c=v.x;c.save();c.strokeStyle='#e5fffa60';c.lineWidth=1;c.setLineDash([4,6]);c.beginPath();
  for(const [x,z,u,w] of [[500,-500,500,1500],[-500,500,1500,500]]){c.moveTo(...this.project(v,x,z));c.lineTo(...this.project(v,u,w))}c.stroke();c.setLineDash([]);
  for(let i=0;i<4;i++){const [x,y]=this.project(v,-500+1000*(i>>1),1500-1000*(1-i%2));c.fillStyle=i<2?'#172722e8':'#135369ed';c.beginPath();c.roundRect(x+6,y+6,25,22,6);c.fill();this.text(c,String(i),x+18,y+17,13)}
  c.restore()}this.names(v,mini);const q=this.player(),g=this.g;for(const[n,X,Z,t,c]of PLACES)this.icon(v,X,Z,t,c,!mini?n:null);for(const[n,X,Z,t,c]of [["Netto",-160.6,631,"N","#efd34d"],["The Loop",-125,751,"S","#9fe1d1"],["Переезд",-117.223,806.609,"R","#e4b491"],["Переезд",-200,481,"R","#e4b491"]])if(mini||v.k>.38)this.icon(v,X,Z,t,c,!mini?n:null);if(!q.car&&(!mini||Math.hypot(g.c.x-q.x,g.c.z-q.z)>10))this.icon(v,g.c.x,g.c.z,'C','#8fc7e8',mini?null:'Машина',mini&&Math.hypot(g.c.x-q.x,g.c.z-q.z)<600);if(navWaypoint){this.icon(v,...navWaypoint,'way','#e0b5ff',mini?null:'Метка',mini)}this.playerIcon(v,q,mini);this.compass(v);this.scale(v)}
 drawMini(force=false){const now=performance.now();if(!force&&now-this.lastMini<45)return;this.lastMini=now;const v=this.size(this.mini);if(!v)return;const q=this.player(),target=q.fly?150:q.car?95+Math.min(100,Math.abs(this.g.c.v)*3.2):85;this.range+=(target-this.range)*.18;Object.assign(v,{cx:q.x,cz:q.z,k:Math.min(v.w,v.h)/2/this.range});this.render(v,true);const d=navWaypoint&&Math.hypot(q.x-navWaypoint[0],q.z-navWaypoint[1]);$('#mapStatus').textContent=navWaypoint?`Метка · ${Math.round(d)} м`:`Басдорф · ${q.fly?'Полёт':q.car?'Авто':'Пешком'}`}
 view(){const v=this.size(this.big);if(!v)return null;const [l,b,r,t]=this.bounds;v.fit=Math.max(.01,Math.min((v.w-36)/(r-l),(v.h-36)/(t-b)));v.k=v.fit*this.zm;[v.cx,v.cz]=this.vc||this.mid;return v}
 constrain(){if(!this.vc)return;const [l,b,r,t]=this.bounds;this.vc[0]=clamp(this.vc[0],l,r);this.vc[1]=clamp(this.vc[1],b,t)}
 drawBig(){const v=this.view();if(!v)return;this.render(v,false);const q=this.player();$('#mapClear').disabled=!navWaypoint;$('#mapMinus').disabled=this.zm<=1.001;$('#mapPlus').disabled=this.zm>=12;$('#waypointStatus').textContent=navWaypoint?`Метка · ${Math.round(Math.hypot(q.x-navWaypoint[0],q.z-navWaypoint[1]))} м по прямой`:'Коснись карты, чтобы поставить метку'}
 zoom(f,x,y){const v=this.view();if(!v)return;x??=v.w/2;y??=v.h/2;const a=this.inverse(v,x,y);this.zm=clamp(this.zm*f,1,12);const k=v.fit*this.zm;this.vc=[a[0]-(x-v.w/2)/k,a[1]+(y-v.h/2)/k];if(this.zm===1)this.vc=null;this.constrain();this.drawBig()}
 pan(dx,dy){const v=this.view();if(!v||this.zm<=1)return;this.vc=[v.cx-dx/v.k,v.cz+dy/v.k];this.constrain();this.drawBig()}
 waypoint(x,y){const v=this.view();if(!v)return;const p=this.inverse(v,x,y);if(this.G.J.limits.some(([l,b,r,t])=>p[0]>=l&&p[0]<=r&&p[1]>=b&&p[1]<=t)){navWaypoint=p;this.drawBig();this.drawMini(true)}}
}
function mapControls(){const c=$('#big'),P=new Map();let moved=0,multi=false;
 const pos=e=>{const r=c.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top]};
 c.addEventListener('wheel',e=>{e.preventDefault();maps.zoom(Math.exp(-e.deltaY*.0015),...pos(e))},{passive:false});
 c.addEventListener('pointerdown',e=>{e.preventDefault();if(!P.size){moved=0;multi=false}P.set(e.pointerId,pos(e));if(P.size>1)multi=true;try{c.setPointerCapture(e.pointerId)}catch(_){}c.classList.add('dragging')});
 c.addEventListener('pointermove',e=>{const old=P.get(e.pointerId);if(!old)return;const n=pos(e),d=[n[0]-old[0],n[1]-old[1]];moved+=Math.hypot(...d);if(P.size===2){const other=[...P.entries()].find(([id])=>id!==e.pointerId)[1],before=Math.hypot(old[0]-other[0],old[1]-other[1]),after=Math.hypot(n[0]-other[0],n[1]-other[1]);if(before>4)maps.zoom(after/before,(n[0]+other[0])/2,(n[1]+other[1])/2);maps.pan(d[0]/2,d[1]/2)}else if(moved>4)maps.pan(...d);P.set(e.pointerId,n)});
 const up=e=>{if(!P.has(e.pointerId))return;P.delete(e.pointerId);if(!P.size){c.classList.remove('dragging');if(e.type==='pointerup'&&!multi&&moved<5)maps.waypoint(...pos(e))}};for(const n of ['pointerup','pointercancel','lostpointercapture'])c.addEventListener(n,up);
 $('#mapPlus').onclick=()=>maps.zoom(1.6);$('#mapMinus').onclick=()=>maps.zoom(1/1.6);$('#mapFit').onclick=()=>{maps.zm=1;maps.vc=null;maps.drawBig()};$('#mapCenter').onclick=()=>{const q=maps.player();maps.vc=[q.x,q.z];maps.zm=Math.max(3,maps.zm);maps.constrain();maps.drawBig()};$('#mapClear').onclick=()=>{navWaypoint=null;maps.drawBig();maps.drawMini(true)};$('#mapClose').onclick=toggleMap;$('#miniDock').onclick=toggleMap;
}
let cv=$('#c'),G,game,maps,last=0,fps=60,run=false,bigOpen=false,fr=0,errs=0,busy=false,FILES=null,saved=0,played=0,falls=[];const touch=matchMedia('(pointer:coarse)').matches||navigator.maxTouchPoints>1,tablet=touch&&!/Windows|X11|CrOS/.test(navigator.userAgent);
function level(){const s=store.get('q');if(s!==null&&s!==''&&s>=0&&s<=3)return +s;return touch?1:2}
// where the player is, kept in the browser: after a crash the game goes on from there
function keep(){if(!game||!game.p)return;if(run)store.set('live',Date.now());game.good=game.note();store.set('place',JSON.stringify(game.good));saved=performance.now()}
function setPause(v){run=!v;game.paused=v;$('#menu').hidden=!v;document.body.classList.toggle('play',!v);game.keys.clear();game.stick=[0,0];game.hand=false;knob(0,0);if(v)store.set('live','');keep();if(!v){say('');last=performance.now();$('#scene').focus()}}
function hud(){const g=game,car=g.mode=='car',d=g.dist(),use=$('#use');use.textContent=car?'Выйти':'Сесть';use.classList.toggle('dim',car?Math.abs(g.c.v)>=1:d>3.6);$('#jump').textContent=car?'Ручник':'Прыжок';$('#run').hidden=car;$('#run').classList.toggle('on',g.runT);$('#lights').classList.toggle('on',g.lights);const h=$('#hint'),t=g.hold>.3?(G.parts.err?'Нет связи: участок карты не загрузился':'Загружаю участок карты…'):g.rim>0?'Край карты: дальше ещё не построено':g.out>0?'Отсюда не выбраться. Возвращаю назад':car?'':d<=3.6?(touch?'Нажми «Сесть»':'F — сесть в седан'):'';if(h.textContent!=t)h.textContent=t;const s=$('#speed');s.hidden=!car;if(car)s.innerHTML=`<b>${Math.round(Math.abs(g.c.v)*3.6)}</b> км/ч <i>${g.c.v<-.3||g.c.thr<0?'R':'D'}</i>`;$('#fps').textContent=Math.round(fps)+' FPS'}
function tick(now){requestAnimationFrame(tick);if(!run||busy)return;let dt=(now-last)/1000;last=now;if(dt<=0)return;fps+=(1/Math.max(dt,.004)-fps)*.05;adapt(dt);
 try{frame(Math.min(dt,.066));errs=0}catch(e){if(errs++<2)console.error(e);if(errs>90&&!G.gl.isContextLost()){setPause(true);fail(e)}return}
 if(now-saved>3000){keep();played+=3;if(played==180)store.set('fell','')}}
function frame(dt){const g=game,q=g.mode=='car'?g.c:g.p;G.stream(q.x,q.z,3.5);g.hold=G.parts.ready(q.x,q.z,g.mode=='car'?26:12)?0:g.hold+dt;g.rim=Math.max(0,g.rim-dt);g.out=Math.max(0,(g.out||0)-dt);game.time=(game.time||0)+dt;const n=Math.max(1,Math.ceil(dt*60-.2));if(!g.hold)for(let i=0;i<n;i++)game.step(dt/n);game.pose();G.resize(game.res);G.frame(game.camera(dt),dt);maps.drawMini();if(fr++%6==0)hud()}
// keeps the frame rate by changing only the number of drawn pixels; back up slowly. If four steps down bring nothing (the device itself holds 30 pictures a second), the full picture comes back
function adapt(dt){const g=game,a=g.acc;a.push(dt);if(a.length<45)return;const m=a.slice().sort((x,y)=>x-y)[22];a.length=0;if(g.wait>0){g.wait--;return}
 if(m>.0225){if(!g.m0||m<g.m0*.94){g.m0=m;g.r0=g.res;g.low=0}else if(g.low>3){g.res=g.r0;g.m0=0;g.wait=80<<Math.min(3,g.hn=(g.hn|0)+1);return}g.res=Math.max(.5,g.res*(m>.034?.85:.93));g.low++;g.calm=0}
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
 $('#pause').onclick=()=>setPause(true);$('#go').onclick=()=>{setPause(false);$('#go').textContent='Продолжить'};$('#home').onclick=()=>travelTo(...G.J.start,G.J.car);
 $('#east2').onclick=()=>travelTo(725,14.18,155);
 $('#east3').onclick=()=>travelTo(1344.4,1052.4,151);
 $('#info').onclick=()=>{$('#about').hidden=!$('#about').hidden};mapControls();
 document.querySelectorAll('#q button').forEach((b,i)=>b.onclick=()=>quality(i));addEventListener('resize',()=>{if(bigOpen&&maps)maps.drawBig();else if(!run&&!busy)still()})}
async function travelTo(x,z,yaw,car){
 if(busy)return;
 busy=true;run=false;$('#load').hidden=false;$('#menu').hidden=true;
 const angle=rad(yaw);
 try{
  await G.parts.settle(x,z,125,t=>{$('#bar').style.transform='scaleX('+t+')';$('#msg').textContent='Загружаем район'});
  game.reset();const p=game.p,c=game.c;
  if(!car){car=[x+Math.sin(angle)*2.95,z+Math.cos(angle)*2.95,yaw]}
  Object.assign(p,{x,z,y:game.S.floor(x,z,99),yaw:angle});Object.assign(c,{x:car[0],z:car[1],y:G.ground(car[0],car[1]),yaw:rad(car[2])});
  game.yaw=angle;game.good=null;game.cp=null;game.hold=0;game.acc.length=0;
  busy=false;$('#load').hidden=true;setPause(false);$('#go').textContent='Продолжить';maps.drawMini(true)
 }catch(e){fail(e)}
}
function toggleMap(){if(!maps||busy)return;bigOpen=!bigOpen;$('#bigmap').hidden=!bigOpen;game.keys.clear();game.stick=[0,0];game.hand=false;if(typeof DEV!='undefined')DEV.k.clear();if(bigOpen){run=false;store.set('live','');maps.drawBig();$('#mapClose').focus()}else{if($('#menu').hidden){run=true;last=performance.now();keep();$('#scene').focus();maps.drawMini(true)}}}
function marksQ(){document.querySelectorAll('#q button').forEach((b,i)=>b.classList.toggle('on',i==G.level))}
function say(t){const n=$('#note');n.textContent=t;n.hidden=!t}
function still(){if(!game||busy||G.dead||G.gl.isContextLost())return;const q=game.mode=='car'?game.c:game.p;G.stream(q.x,q.z,30);game.pose();G.resize(game.res);G.tick=0;G.frame(game.camera(.001),.001)}
function fail(e){console.error(e);busy=true;run=false;const p=$('#msg');$('#load').hidden=false;$('#menu').hidden=true;p.textContent=(e&&e.say)||'Ошибка запуска: '+String(e&&e.message||e).slice(0,260);if(!$('#again')){const b=document.createElement('button');b.id='again';b.textContent='Повторить';b.onclick=()=>location.reload();p.after(b)}}
// ---------- loading, also after a change of quality and after the browser has dropped the picture
async function build(l,what){busy=true;run=false;$('#load').hidden=false;store.set('live',Date.now());if(G){if(game)game.S=null;if(maps)maps.dispose();maps=null;G.dispose();await nap(60)}
 G=new Engine(cv,Q[l].ms&&!(touch&&(devicePixelRatio||1)>2.4),tablet);G.full=!!window.__full;G.setQuality(l);G.loaded=l;G.compile();const q=game&&game.p?(game.mode=='car'?game.c:game.p):null;await G.load(FILES,(v,t)=>{$('#bar').style.transform=`scaleX(${v})`;$('#msg').textContent=(what||t)+' '+Math.round(v*100)+' %'},q?[q.x,q.z]:first(FILES));
 if(game){game.link(G);game.good=null;game.acc.length=0}else game=new Game(G);maps=new Maps(G,game);await maps.ready;marksQ();busy=false;$('#load').hidden=true;store.set('live','');still()}
// where the game will begin: the saved place or the start
function first(J){try{const a=JSON.parse(store.get('place')),i=a[0]=='car'?5:1,x=a[i],z=a[i+(i==5?1:2)];if(J.limits.some(r=>x>=r[0]-1&&x<=r[2]+1&&z>=r[1]-1&&z<=r[3]+1))return[x,z]}catch(e){}return J.start}
// other pictures need a new load; the old ones are given back first, so both never lie in memory together
async function quality(i){if(busy)return;store.set('q',i);store.set('fell','');say('');const a=Q[i],b=Q[G.loaded];game.res=1;game.acc.length=0;if(a.tex==b.tex&&a.map==b.map&&a.ms==b.ms&&a.far>1100==b.far>1100){G.setQuality(i);G.parts.at=null;marksQ();still();return}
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
