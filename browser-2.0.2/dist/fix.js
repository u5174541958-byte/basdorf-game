// Repairs of the town mesh (audit 2.0.5): walls and roofs that close open houses, backs for one-sided surfaces,
// small shifts for panels that lay exactly in the plane of the wall behind them, and an exact depth buffer.
// Data: fix.bin, made by tools/audit/mkfix.py from the geometry the game really uploads.
const Fix=(()=>{
 let P=null,B=null;
 async function load(G,map){
  const r=await fetch((map.dir||'')+'fix.bin');if(!r.ok)throw Error('fix.bin: '+r.status);
  let u=new Uint8Array(await r.arrayBuffer());if(u[0]===31&&u[1]===139)u=new Uint8Array(await gunzip(u));
  const b=u.byteOffset%4?u.slice().buffer:u.buffer.slice(u.byteOffset,u.byteOffset+u.byteLength),n=new DataView(b).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n)));
  P=new Map();B=b;let o=4+n;
  for(const [k,close,all,nv,nc,ns,fv,fc,fs,ng,nh] of H){const q={o,close,all,n:{v:nv,c:nc,s:ns,o:0},f:{v:fv,c:fc,s:fs,o:0},g:null};o+=all*56;for(const w of [q.n,q.f]){w.o=o;o+=w.c*2+w.c*3+(w.c&1)}if(ng){q.g=new Uint16Array(B.slice(o,o+ng*6));o+=ng*6;q.go=o;for(let i=0;i<ng;i++)o+=q.g[i*3+2];o+=o&1}if(nh){q.h=new Uint32Array(B.slice(o,o+nh*8));o+=nh*8}o=o+3&~3;P.set(k,q)}
 }
 // triangles in the form Parts.mesh takes from the other modules: material, colour, normal, three corners, texture
 function tris(p,near){
  const q=P&&!globalThis.__nofix&&P.get(p.k);if(!q)return null;const n=near?q.all:q.close;if(!n)return null;
  const c=new Uint8Array(B,q.o),d=new DataView(B,q.o),tri=[];
  for(let i=0,o=0;i<n;i++,o+=56){const t=[c[o],c[o+1],c[o+2],c[o+3]];for(let j=0;j<3;j++)t.push(d.getInt8(o+4+j)/120);
   for(let j=0;j<3;j++)t.push(d.getInt32(o+8+j*12,true)/200+p.x,d.getInt32(o+12+j*12,true)/200,d.getInt32(o+16+j*12,true)/200+p.z);
   for(let j=0;j<6;j++)t.push(d.getInt16(o+44+j*2,true)/32767);tri.push(t)}
  return{id:'fix_'+p.k,tri}
 }
 // corners of the panels move a few millimetres; only if the part is still the one that was measured
 function shift(p,near,buf,count,ix){
  const q=P&&!globalThis.__nofix&&P.get(p.k),w=q&&(near?q.n:q.f);if(!q)return;
  if(near&&q.h&&(!w.v||w.v===count))for(let i=0;i<q.h.length;i+=2)for(let t=q.h[i]*3,e=t+q.h[i+1]*3;t<e;t+=3)ix[t+1]=ix[t+2]=ix[t];   // triangles that go
  if(!w.c)return;
  if(w.v!==count){console.warn('fix: part '+p.k+' has changed, shifts skipped');return}
  const di=new Uint16Array(B,w.o,w.c),dv=new Int8Array(B,w.o+w.c*2,w.c*3),V=new Int16Array(buf);let a=0,s=0;
  for(let i=0;i<w.c;i++){a+=di[i];s+=V[a*10]}
  if(((s%65521)+65521)%65521!==w.s){console.warn('fix: part '+p.k+' has moved, shifts skipped');return}
  a=0;for(let i=0;i<w.c;i++){a+=di[i];for(let j=0;j<3;j++)V[a*10+j]+=dv[i*3+j]}
 }
 // private plots have no carriageway: the ground mask of the part gets paving, gravel or natural ground there
 function ground(k,a,n2){
  const q=P&&P.get(k);if(!q||!q.g)return;let o=q.go;for(let i=0;i<q.g.length;i+=3){a.set(new Uint8Array(B,o,q.g[i+2]),q.g[i]*n2+q.g[i+1]);o+=q.g[i+2]}
 }
 // Depth from 1 at the eye to 0 far away in floating point: surfaces a few millimetres apart stay apart at any distance.
 // Used only when a small drawing test on this very device comes out right.
 function depth(gl,ms){
  let x=null;try{x=gl.getExtension('EXT_clip_control')}catch(e){}
  if(!x||typeof x.clipControlEXT!=='function')return null;
  const own=[];let ok=false;
  try{
   const S=(t,s)=>{const q=gl.createShader(t);gl.shaderSource(q,s);gl.compileShader(q);return q},p=gl.createProgram(),v=S(gl.VERTEX_SHADER,`#version 300 es
precision highp float;uniform float z;void main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,z,1.);}`),f=S(gl.FRAGMENT_SHADER,`#version 300 es
precision mediump float;uniform vec4 c;out vec4 o;void main(){o=c;}`);
   gl.attachShader(p,v);gl.attachShader(p,f);gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw 0;
   const uz=gl.getUniformLocation(p,'z'),uc=gl.getUniformLocation(p,'c'),va=gl.createVertexArray(),t=gl.createTexture(),fb=gl.createFramebuffer(),rb=gl.createRenderbuffer();
   gl.activeTexture(gl.TEXTURE15);gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA8,4,4);
   gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);
   gl.bindRenderbuffer(gl.RENDERBUFFER,rb);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT32F,4,4);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,rb);
   if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)===gl.FRAMEBUFFER_COMPLETE){
    gl.viewport(0,0,4,4);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);gl.depthFunc(gl.GEQUAL);gl.clearDepth(0);gl.clearColor(0,0,0,1);
    x.clipControlEXT(x.LOWER_LEFT_EXT,x.ZERO_TO_ONE_EXT);gl.useProgram(p);gl.bindVertexArray(va);
    const d=(z,...c)=>{gl.uniform1f(uz,z);gl.uniform4f(uc,...c);gl.drawArrays(gl.TRIANGLES,0,3)},g=new Uint8Array(4),read=()=>{gl.readPixels(1,1,1,1,gl.RGBA,gl.UNSIGNED_BYTE,g);return g[0]*65536+g[1]*256+g[2]};
    gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);d(0,0,0,1,1);const a=read();             // the sky fills what is empty
    d(1.2e-4,1,0,0,1);const b=read();d(1.2000005e-4,0,1,0,1);const c=read();                  // two walls 4 mm apart a kilometre away
    d(1.2e-4,1,0,0,1);const e=read();d(0,0,0,1,1);const h=read();d(-.4,1,1,1,1);const i=read(); // farther things stay behind, nothing below zero
    ok=a===255&&b===0xff0000&&c===0xff00&&e===0xff00&&h===0xff00&&i===0xff00;
    x.clipControlEXT(x.LOWER_LEFT_EXT,x.NEGATIVE_ONE_TO_ONE_EXT);
   }
   gl.bindVertexArray(null);gl.useProgram(null);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.bindRenderbuffer(gl.RENDERBUFFER,null);gl.bindTexture(gl.TEXTURE_2D,null);
   gl.deleteVertexArray(va);gl.deleteFramebuffer(fb);gl.deleteRenderbuffer(rb);gl.deleteTexture(t);gl.deleteProgram(p);gl.deleteShader(v);gl.deleteShader(f);gl.clearDepth(1);gl.depthFunc(gl.LESS);
   if(ok&&ms>1){const l=gl.getInternalformatParameter(gl.RENDERBUFFER,gl.DEPTH_COMPONENT32F,gl.SAMPLES);if(!l||!l.length||Math.max(...l)<ms)ok=false}
   while(gl.getError())ok=false;
  }catch(e){ok=false}
  if(!ok){try{x.clipControlEXT(x.LOWER_LEFT_EXT,x.NEGATIVE_ONE_TO_ONE_EXT);gl.clearDepth(1)}catch(e){}return null}
  return x
 }
 const persp=(fov,as,n,f)=>{const t=1/Math.tan(fov/2);return new Float32Array([t/as,0,0,0,0,t,0,0,0,0,-n/(f-n),1,0,0,f*n/(f-n),0])};
 return{load,tris,shift,ground,depth,persp,get ready(){return!!P}}
})();
