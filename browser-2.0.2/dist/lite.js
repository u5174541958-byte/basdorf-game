// BASDORF 2.0.5 - light: rooms behind the windows, lamps at the doors, strings of lights, stars, glow of the street lamps, reflections on damp asphalt.
// Which window is lit, which house is decorated: invented (tools/light/plan.py). Places of doors, eaves, fences and trees: the town itself.
const Lite=(()=>{
 const PS=153.6,CS=51.2,hy=Math.hypot,STR=20;let H=null,B=null,O=null,L=null;
 async function prep(map){
  const r=await fetch((map.dir||'')+'lite.bin');if(!r.ok)throw Error('Освещение');
  let u=new Uint8Array(await r.arrayBuffer());if(u[0]===31&&u[1]===139)u=new Uint8Array(await gunzip(u));
  B=u.slice().buffer;const n=new DataView(B).getUint32(0,true);H=JSON.parse(new TextDecoder().decode(new Uint8Array(B,4,n)));O=H.o.map(v=>v+4+n);
  const f=new Float32Array(B,O[3],H.l*8);L=[];for(let i=0;i<H.l;i++)L.push(Array.from(f.subarray(i*8,i*8+8)))
 }
 const lamps=()=>L||[],posts=()=>H?H.q:[],walls=()=>H&&H.w?atob(H.w):'',inst=k=>H&&!globalThis.__nofix&&H.i[k]||[];
 function solid(k,put){for(const[x,z,r,a,b]of H&&H.c[k]||[])put({t:1,x,z,r,y0:a,y1:b},x-r,z-r,x+r,z+r)}
 // the state of every window goes into the spare byte of its corners: lit or dark, colour, decoration, kind of room
 function seed(p,near,buf,count,y0=0){
  const s=H&&H.s[p.k];if(!s)return;const at=O[2]+s[near?0:2],n=s[near?1:3],b=new Uint8Array(buf),q=new Int16Array(buf),g=new Int8Array(buf),S=new Uint8Array(B,at,n);let k=-1,a=0,c=0,d=0,w0=-1,h0=-1,e0=-1;const W=near?new Float32Array(n*7):null;
  for(let i=0;i<count;i++){const o=i*20;if(b[o+11]!==32)continue;const j=i*10;
   let nx=g[o+8],ny=g[o+9],nz=g[o+10],l=hy(nx,ny,nz)||1;nx/=l;ny/=l;nz/=l;l=hy(nz,nx)||1;const tx=-nz/l,tz=nx/l;let bx=-tz*ny,by=tz*nx-tx*nz,bz=tx*ny;if(by<0){bx=-bx;by=-by;bz=-bz}
   const w=b[o+16],h=b[o+17],e=b[o+18],u=q[j+6]/32767*w/255*6,v=q[j+7]/32767*h/255*6,x=q[j]/200-tx*u-bx*v,y=q[j+1]/200-by*v,z=q[j+2]/200-tz*u-bz*v;
   if(k<0||w!==w0||h!==h0||e!==e0||(x-a)**2+(y-c)**2+(z-d)**2>.01){k++;w0=w;h0=h;e0=e;a=x;c=y;d=z;if(W&&k<n)W.set([p.x+x,y0+y,p.z+z,tx,tz,w/255*6,h/255*6],k*7)}
   b[o+19]=k<n?S[k]:0}
  p.win=W;if(k+1!==n)console.warn('lite: windows of part '+p.k+(near?'':' (far)')+': '+(k+1)+' instead of '+n)
 }
 function tris(p,near){
  const t=near&&H&&!globalThis.__nofix&&H.t[p.k];if(!t)return null;const d=new DataView(B,O[1]+t[0]*26,t[1]*26),tri=[];
  for(let i=0,o=0;i<t[1];i++,o+=26){const a=[d.getUint8(o),d.getUint8(o+1),d.getUint8(o+2),d.getUint8(o+3)];for(let j=0;j<3;j++)a.push(d.getInt8(o+4+j)/120);
   for(let j=0;j<9;j++)a.push(d.getInt16(o+8+j*2,true)/200+(j%3===0?p.x:j%3===2?p.z:0));tri.push(a)}
  return{id:'lite_'+p.k,tri}
 }
 // ---- points of light
 const VS=`#version 300 es
precision highp float;layout(std140) uniform Frame{mat4 VP;mat4 SM[3];vec4 cam;vec4 sun;vec4 sunC;vec4 split;vec4 par;vec4 lamp;vec4 lampD;vec4 opt;};
layout(location=0) in vec4 aP;layout(location=1) in vec4 aC;layout(location=2) in vec4 aK;uniform vec4 uV;out vec3 vC;out vec2 vK;
void main(){vec3 w=aP.xyz,e=cam.xyz-w;float d=length(e);w+=e/max(d,.01)*min(.26,d*.25)*min(1.,aP.w*1.6);gl_Position=VP*vec4(w,1.);
 float m=floor(aK.x*255.+.5),f=aK.y,t=cam.w,g=1.;
 if(m==1.)g=.35+.65*step(.5,fract(t*.7+f));else if(m==2.)g=.12+.88*smoothstep(.0,.35,abs(fract(t*.16+f)*2.-1.)-.30);else if(m==4.)g=.55+.45*sin(t*(5.+f*9.)+f*40.);else if(m==5.)g=.86+.14*sin(t*31.+f*9.)*sin(t*17.);
 float px=aP.w*uV.x/max(gl_Position.w,.3),s=max(px,uV.y);gl_PointSize=min(s,uV.w);float k=px/s;
 vC=aC.rgb*aC.rgb*g*aK.z*uV.z*min(1.,k*k*2.2)*exp(-d*par.x*1.35);vK=vec2(clamp((s-3.)/9.,0.,1.),smoothstep(260.,20.,s));if(d<.35)gl_Position=vec4(0.,0.,9.,1.);}`;
 const FS=`#version 300 es
precision highp float;in vec3 vC;in vec2 vK;out vec4 o;
void main(){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);if(r>1.)discard;float a=1.-r,h=.030/(r+.030)*a*a,core=exp(-r*95.)*1.7;
 vec3 c=mix(vC*a*1.25,vC*(h*.95+.075*a*a*a)*vK.y+mix(vC,vec3(dot(vC,vec3(.34))),.45)*core,vK.x);o=vec4(c*(1.+.6*vK.y),1.);}`;
 const KIND={0:[255,226,196,1.9,.6],1:[255,170,84,2.4,.8],2:[255,226,196,2.5,.8],3:[255,214,160,2.3,.85],4:[255,226,196,2.2,.8],5:[255,172,88,3.0,.95],6:[255,176,92,2.0,.7],7:[232,240,255,3.0,.9],8:[255,206,150,.8,.42]};
 let S=null;
 function cell(i,j){const q=H.p[i+','+j];if(!q)return null;if(q.d)return q.d;const n=q[1],d=new DataView(B,O[0]+q[0]*14,n*14),f=new Float32Array(n*6),u=new Uint8Array(f.buffer);for(let a=0,o=0;a<n;a++,o+=14){const k=a*6,e=k*4+16;f[k]=i*CS+d.getUint16(o,true)/100;f[k+2]=j*CS+d.getUint16(o+2,true)/100;f[k+1]=d.getInt16(o+4,true)/100;f[k+3]=d.getUint8(o+9)/50;u[e]=d.getUint8(o+6);u[e+1]=d.getUint8(o+7);u[e+2]=d.getUint8(o+8);u[e+3]=255;u[e+4]=d.getUint8(o+10);u[e+5]=d.getUint8(o+11);u[e+6]=d.getUint8(o+12)}return q.d=f}
 function setup(G){
  const gl=G.gl,T={tQ:10},p=G.fin(G.prog(VS,FS,T)),v=G.mk('VertexArray'),b=G.mk('Buffer');gl.bindVertexArray(v);gl.bindBuffer(gl.ARRAY_BUFFER,b);
  const at=(l,n,t,no,o)=>{gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,n,t,no,24,o)};at(0,4,gl.FLOAT,false,0);at(1,4,gl.UNSIGNED_BYTE,true,16);at(2,4,gl.UNSIGNED_BYTE,true,20);gl.bindVertexArray(null);
  S={G,p,v,b,n:0,at:null,cap:0,near:new Float32Array(32*4),nn:0,pick:0};
  const l=(G.cityList||[]).filter(q=>KIND[q[3]]),f=new Float32Array(l.length*6),u=new Uint8Array(f.buffer);l.forEach((q,i)=>{const k=KIND[q[3]],o=i*24+16;f[i*6]=q[0];f[i*6+1]=q[1];f[i*6+2]=q[2];f[i*6+3]=k[3];u[o]=k[0];u[o+1]=k[1];u[o+2]=k[2];u[o+3]=255;u[o+4]=0;u[o+5]=i*37;u[o+6]=k[4]*255});S.street=f;
  // the strong lights for the shine on the ground
  const c={0:[1,.9,.75],1:[1,.6,.25],2:[1,.88,.72],3:[1,.80,.52],4:[1,.88,.72],5:[1,.60,.26],6:[1,.6,.26],7:[.86,.92,1]};S.big=(G.cityList||[]).filter(q=>c[q[3]]&&q[1]>1||q[3]===32&&q[6]>2.9).map(q=>q[3]===32?[q[0],q[1],q[2],q[6]*2.6,(q[5]>>16)/255,(q[5]>>8&255)/255,(q[5]&255)/255]:[q[0],q[1],q[2],[28,30,89,89,89,170,35,170][q[3]]*.42,...c[q[3]]])
 }
 function gather(G,x,z){
  const R=[70,95,140,190][(G.level|0)]||120,gl=G.gl;S.at=[x,z];const P=[S.street];let n=S.street.length;
  for(let i=Math.floor((x-R)/CS);i<=Math.floor((x+R)/CS);i++)for(let j=Math.floor((z-R)/CS);j<=Math.floor((z+R)/CS);j++){const c=cell(i,j);if(c){P.push(c);n+=c.length}}
  const f=new Float32Array(n);let o=0;for(const q of P){f.set(q,o);o+=q.length}if(G.ax||G.az)for(let i=0;i<n;i+=6){f[i]-=G.ax;f[i+2]-=G.az}
  gl.bindBuffer(gl.ARRAY_BUFFER,S.b);if(n*4>S.cap){S.cap=n*4;gl.bufferData(gl.ARRAY_BUFFER,f,gl.DYNAMIC_DRAW)}else gl.bufferSubData(gl.ARRAY_BUFFER,0,f);S.n=n/6
 }
 const dark=G=>{const c=G.sunC;if(G.twilight)return .82;if(!c)return 0;const t=Math.min(1,Math.max(0,(c[1]-.12)/1.67));return 1-t*t*(3-2*t)};
 // strongest lamps in view for the ground shader; called before the ground is drawn
 function shine(G,cam,prog){
  const gl=G.gl,u=prog.u;if(!H||u.uGN===undefined)return;const N=[0,6,10,14][G.level|0]||0,dk=dark(G);if(!S||S.G!==G){setup(G);gl.useProgram(prog)}if(!N||dk<.3){gl.uniform1i(u.uGN,0);return}
  if((S.pick++&3)===0||S.nn===0){const p=cam.p,f=cam.f,o=[];for(const q of S.big){const x=q[0]-p[0],z=q[2]-p[2],d=hy(x,z);if(d>125)continue;const c=(x*f[0]+z*f[2])/(d+4);if(c<-.1&&d>9)continue;o.push([q[3]/(d*d+140)*(.35+Math.max(0,c)),q])}
   o.sort((a,b)=>b[0]-a[0]);S.nn=Math.min(N,o.length);for(let i=0;i<S.nn;i++){const q=o[i][1];S.near.set([q[0]-G.ax,q[1],q[2]-G.az,q[3],q[4],q[5],q[6],0],i*8)}}
  gl.uniform1i(u.uGN,S.nn);gl.uniform4fv(u['uGL[0]']||u.uGL,S.near)
 }
 function draw(G,cam){
  if(!H)return;const dk=dark(G);if(!S||S.G!==G)setup(G);if(dk<.12)return;const gl=G.gl,p=S.p,x=cam.p[0],z=cam.p[2];if(!S.at||hy(S.at[0]-x,S.at[1]-z)>12||S.ax!==G.ax){S.ax=G.ax;gather(G,x,z)}
  gl.useProgram(p);const h=Math.max(2,Math.round(G.fh*G.k));gl.uniform4f(p.u.uV,h/(2*Math.tan(cam.fov/2)),Math.max(1.6,h/480),dk,Math.min(h*.55,S.max||(S.max=gl.getParameter(gl.ALIASED_POINT_SIZE_RANGE)[1])));
  gl.enable(gl.DEPTH_TEST);gl.depthMask(false);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_COLOR);gl.bindVertexArray(S.v);gl.drawArrays(gl.POINTS,0,S.n);gl.bindVertexArray(null);gl.disable(gl.BLEND);gl.depthMask(true)
 }
 return{prep,lamps,posts,walls,inst,solid,seed,tris,has:(k,near)=>!!(near&&H&&H.t[k]),shine,draw,dark,get data(){return H},get state(){return S}}
})();
