// BASDORF 2.0.5 - what the open street photos show: colours of walls and roofs, window dressing, signs, banners, flags, railings.
// Seen on KartaView and Mapillary pictures (CC BY-SA 4.0, looked at only); where no photo exists the window dressing is invented, one way of doing it per house.
const Real=(()=>{
 const hy=Math.hypot;let H=null,B=null,o0=0;
 async function prep(map){
  const r=await fetch((map.dir||'')+'real.bin');if(!r.ok)throw Error('real.bin: '+r.status);
  let u=new Uint8Array(await r.arrayBuffer());if(u[0]===31&&u[1]===139)u=new Uint8Array(await gunzip(u));
  B=u.slice().buffer;const n=new DataView(B).getUint32(0,true);H=JSON.parse(new TextDecoder().decode(new Uint8Array(B,4,n)));o0=4+n
 }
 // new colours for corners of the town mesh; only while the part is the one that was measured
 function paint(p,near,buf,count){
  const q=H&&!globalThis.__nofix&&H.c[near?'n':'f'][p.k];if(!q)return;if(q[0]!==count){console.warn('real: part '+p.k+' has changed, colours skipped');return}
  const u=new Uint8Array(buf),s=new Uint8Array(B,o0);
  for(const[m,r,g,b,at,n]of q[1]){let i=0,k=at;for(let a=0;a<n;a++){let d=0,e=0,c;do{c=s[k++];d|=(c&127)<<e;e+=7}while(c&128);i+=d;const o=i*20;u[o+11]=m;u[o+16]=r;u[o+17]=g;u[o+18]=b}}
 }
 // ---- window dressing
 const sh=(c,k)=>c.map(v=>Math.max(0,Math.min(255,Math.round(v*k))));
 function dress(T,x,y,z,tx,tz,w,h,f,A,C,seed){
  const nx=tz,nz=-tx,P=(u,v,d)=>[x+tx*u+nx*d,y+v,z+tz*u+nz*d];let R=(seed*2654435761)>>>0||1;const rnd=()=>{R^=R<<13;R^=R>>>17;R^=R<<5;R>>>=0;return R/4294967296};
  const tri=(m,c,a,b,d,n)=>{const e=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],g=[d[0]-a[0],d[1]-a[1],d[2]-a[2]],s=(e[1]*g[2]-e[2]*g[1])*n[0]+(e[2]*g[0]-e[0]*g[2])*n[1]+(e[0]*g[1]-e[1]*g[0])*n[2];if(s<0){const t=b;b=d;d=t}T.push([m,c[0],c[1],c[2],n[0],n[1],n[2],...a,...b,...d])};
  const quad=(m,c,a,b,d,e,n)=>{tri(m,c,a,b,d,n);tri(m,c,a,d,e,n)},F=[nx,0,nz],K=[tx,0,tz],Kn=[-tx,0,-tz],U=[0,1,0],D=[0,-1,0];
  const box=(l,r,b,t,k,d,m,c,s='')=>{quad(m,c,P(l,b,d),P(r,b,d),P(r,t,d),P(l,t,d),F);if(!s.includes('s')){quad(m,sh(c,.94),P(r,b,k),P(r,b,d),P(r,t,d),P(r,t,k),K);quad(m,sh(c,.94),P(l,b,k),P(l,b,d),P(l,t,d),P(l,t,k),Kn)}if(!s.includes('t'))quad(m,c,P(l,t,k),P(r,t,k),P(r,t,d),P(l,t,d),U);if(!s.includes('b'))quad(m,sh(c,.8),P(l,b,k),P(r,b,k),P(r,b,d),P(l,b,d),D)};
  const kind=f&3,roll=f>>3&3;
  if(kind===1){const b=.105,d=.022;box(-b,0,-.02,h+b,-.02,d,64,A,'b');box(w,w+b,-.02,h+b,-.02,d,64,A,'b');box(0,w,h,h+b,-.02,d,64,A,'s');box(-b-.03,w+b+.03,-.075,-.02,-.02,.075,64,sh(A,.92))}
  if(kind===2){box(-.12,w+.12,h,h+.235,-.02,.018,1,A);box(-.10,w+.10,-.085,-.01,-.02,.055,1,sh(A,.95))}
  if(kind===3){const b=.13,d=.03;box(-b,0,-.02,h+.10,-.02,d,64,A,'b');box(w,w+b,-.02,h+.10,-.02,d,64,A,'b');box(-b,w+b,h+.10,h+.20,-.02,.05,64,A);box(-b-.06,w+b+.06,h+.20,h+.265,-.02,.12,64,sh(A,1.02));box(-b-.03,w+b+.03,-.10,-.02,-.02,.09,64,sh(A,.92))}
  if(f&4){const s=Math.min(.62,Math.max(.22,w*.5));for(const l of[-s-.05,w+.05]){const r=l+s,c=sh(C,.95+.1*rnd());box(l,r,-.02,h+.02,.0,.032,64,c);for(const v of[h*.12,h*.80])box(l+.025,r-.025,v,v+.085,.032,.052,64,sh(c,1.12));const a=l<0,q=a?l+.03:r-.03,e=a?l+.10:r-.10,g=a?r-.10:l+.10,i=a?r-.03:l+.03;quad(64,sh(c,1.12),P(q,h*.12+.085,.048),P(e,h*.12+.085,.048),P(i,h*.80,.048),P(g,h*.80,.048),F)}}
  if(roll){const c=A;box(-.045,w+.045,h-.005,h+.155,-.02,.125,64,c);for(const l of[-.045,w+.005])box(l,l+.04,0,h,-.02,.03,64,c,'tb');const e=roll===1?.04:roll===2?.38+.2*rnd():.985,b=h*(1-e);quad(64,sh(c,.93),P(0,b,.016),P(w,b,.016),P(w,h,.016),P(0,h,.016),F);for(let v=h-.09;v>b+.02;v-=.11)quad(64,sh(c,.80),P(0,v-.010,.0175),P(w,v-.010,.0175),P(w,v,.0175),P(0,v,.0175),F);if(roll>1)box(0,w,b-.03,b,.004,.024,64,sh(c,.85))}
  if(f&32){const c=[[150,84,58],[232,228,220],[64,74,62],[104,74,54]][seed&3],y0=-.20,l=.04,r=w-.04;box(l,r,y0,y0+.17,.05,.23,64,c);const n=Math.max(3,Math.round((r-l)/.16)),Q=[[214,40,60],[236,96,140],[240,238,232],[220,60,40],[196,70,170],[244,190,60]],q=Q[(seed>>2)%6],q2=Q[(seed>>5)%6];
   for(let i=0;i<n;i++){const u=l+(i+.5)*(r-l)/n+(rnd()-.5)*.05,s=.085+.05*rnd(),v=y0+.17,d=.14+(rnd()-.5)*.05,t=v+.10+.10*rnd();for(let j=0;j<4;j++){const a=j*Math.PI/2+.5,b=a+Math.PI/2,X=[tx*Math.cos(a)+nx*Math.sin(a),.4,tz*Math.cos(a)+nz*Math.sin(a)];tri(64,sh([70,112,50],.8+.4*rnd()),P(u+Math.cos(a)*s,v,d+Math.sin(a)*s),P(u+Math.cos(b)*s,v,d+Math.sin(b)*s),P(u,t,d),X)}
    for(let j=0;j<3;j++){const g=u+(rnd()-.5)*.14,e=t-.03+rnd()*.06,b=d+(rnd()-.3)*.12,z=.030+.016*rnd(),k=rnd()<.7?q:q2;for(const a of[[F,1],[U,0]]){if(a[1])quad(64,k,P(g-z,e,b),P(g,e-z,b),P(g+z,e,b),P(g,e+z,b),F);else quad(64,sh(k,1.05),P(g-z,e,b-z),P(g+z,e,b-z),P(g+z,e,b+z),P(g-z,e,b+z),U)}}}
   }
  if(f&64){const y0=h+.12,o=1.5,q=.42,l=-.35,r=w+.35,n=Math.max(4,Math.round((r-l)/.32));box(l,r,y0-.04,y0+.10,-.02,.14,64,[226,226,222]);for(let i=0;i<n;i++){const a=l+(r-l)*i/n,b=l+(r-l)*(i+1)/n,c=i&1?[240,236,226]:C,N=[nx*q/o,1,nz*q/o];quad(64,c,P(a,y0,.12),P(b,y0,.12),P(b,y0-q,.12+o),P(a,y0-q,.12+o),N);quad(64,sh(c,.72),P(a,y0-.008,.12),P(b,y0-.008,.12),P(b,y0-q-.008,.12+o),P(a,y0-q-.008,.12+o),N.map(v=>-v));for(const s of[1,-1])quad(64,sh(c,s>0?1:.8),P(a,y0-q-.17,.12+o+.004*s),P(b,y0-q-.17,.12+o+.004*s),P(b,y0-q,.12+o+.004*s),P(a,y0-q,.12+o+.004*s),F.map(v=>v*s))}
   for(const u of[l+.12,r-.12]){box(u-.015,u+.015,y0-.02,y0+.01,.1,.12,64,[200,202,204]);quad(64,[206,208,210],P(u-.015,y0-.05,.12),P(u+.015,y0-.05,.12),P(u+.015,y0-q-.03,.1+o),P(u-.015,y0-q-.03,.1+o),D)}}
 }
 const FAR={20:3,21:4,23:6};          // tiles close by and from afar
 // old bodies of houses whose height was wrong: their triangles go, the measured house comes with tris()
 function hide(p,near,ix){const h=H&&!globalThis.__nofix&&H.z[p.k];if(!h)return;const l=h[near?0:1];for(let i=0;i<l.length;i+=2)for(let t=l[i]*3,e=t+l[i+1]*3;t<e;t+=3)ix[t+1]=ix[t+2]=ix[t]}
 function tris(p,near){
  if(!H||globalThis.__nofix)return null;const T=[],t=H.t[p.k],k=near&&H.k[p.k],W=p.win,nt=t?near?t[1]:t[2]||0:0;          // from far away only the walls and roofs of the added buildings
  if(nt){const d=new DataView(B,o0+t[0],nt*32);for(let i=0,o=0;i<nt;i++,o+=32){const a=[near?d.getUint8(o):FAR[d.getUint8(o)]??d.getUint8(o),d.getUint8(o+1),d.getUint8(o+2),d.getUint8(o+3)];for(let j=0;j<3;j++)a.push(d.getInt8(o+4+j)/120);for(let j=0;j<3;j++)a.push(d.getInt16(o+8+j*8,true)/200+p.x,d.getInt32(o+10+j*8,true)/1000,d.getInt16(o+14+j*8,true)/200+p.z);T.push(a)}}
  if(k&&W&&W.length===k[1]*7){const s=new Uint8Array(B,o0+k[0],k[1]*3);for(let i=0;i<k[1];i++){const f=s[i*3];if(f)dress(T,W[i*7],W[i*7+1],W[i*7+2],W[i*7+3],W[i*7+4],W[i*7+5],W[i*7+6],f,H.p[s[i*3+1]]||H.p[0],H.p[s[i*3+2]]||H.p[8],i*37+k[1])}}
  else if(k&&W)console.warn('real: windows of part '+p.k+': '+W.length/7+' instead of '+k[1]);
  return T.length?{id:'real_'+p.k,tri:T}:null
 }
 function solid(k,put,seg){if(!H)return;for(const[x,z,r,a,b]of H.s[k]||[])put({t:1,x,z,r,y0:a,y1:b},x-r,z-r,x+r,z+r);for(const[a,b,c,d,y0,y1]of H.g[k]||[])seg(a,b,c,d,y0,y1,y1)}
 // plants without a colour of their own get a slightly different green each, the same spread as the trees of the map
 const tone=q=>{if(q[0]>17||q.length>8)return q;const f=n=>{const v=Math.sin(q[1]*12.9898+q[3]*78.233+n*37.7)*43758.5453;return v-Math.floor(v)},v=.80+.20*f(1);q.push(v*(.93+.07*f(2)),v,v*(.86+.12*f(3)));return q};
 const inst=k=>H&&!globalThis.__nofix&&(H.i[k]||[]).map(tone)||[];
 // trees of the first map that are another kind on the photos: the old model stays away, the right one comes with inst()
 const gone=(k,m,x,z)=>!!(H&&!globalThis.__nofix&&H.q[k]?.includes(m+','+Math.round(x*100)+','+Math.round(z*100)));
 // a parked car that stood in a hedge is pushed along its bay
 const move=(k,x,z)=>{for(const q of H&&!globalThis.__nofix&&H.m[k]||[])if(Math.abs(q[0]/100-x)<.35&&Math.abs(q[1]/100-z)<.35)return[q[2]/100,q[3]/100];return null};
 return{prep,paint,tris,hide,has:(k,near)=>!!(H&&H.t[k]&&(near||H.t[k][2])),solid,inst,gone,move,dress,get data(){return H}}
})();
