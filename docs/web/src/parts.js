// ---------- the map comes in square parts of 153.6 m: near the player with everything, further away as a light version, beyond that not at all.
// Colour and surface pictures of the near parts share one sheet of 8 x 8 places; a new part takes the place of the one that was left behind.
const PS=153.6,PW=8;
// ---------- numbers back from their packed order (gen/chunks.py)
const TYP={f4:Float32Array,i4:Int32Array,u4:Uint32Array,i2:Int16Array,u2:Uint16Array,i1:Int8Array,u1:Uint8Array};
function openPart(raw){const dv=new DataView(raw),n=dv.getUint32(4,true),J=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,8,n))),base=(8+n+3)&~3;
 J.get=k=>{const[o,c,t,e,w]=J.a[k];if(!e)return new TYP[t](raw,base+o,c);const N=e=='d'?c*2:e=='p'||e=='g'&&t=='u1'?c:t=='u4'?c*4:c*2;return{b:new Uint8Array(raw,base+o,N),c,t,w}};return J}
// w numbers per corner, stored as differences: into the 16 bit view o, every s places, from place f
function inDelta(q,o,s,f){const{b,c,w}=q,n=c/w;for(let k=0;k<w;k++){let a=0,p=k*n,h=p+c;for(let i=0,j=f+k;i<n;i++,p++,h++,j+=s){const z=b[p]|b[h]<<8;a=a+((z>>>1)^-(z&1))|0;o[j]=a}}}
function inPlanes(q,o,s,f){const{b,c,w}=q,n=c/w;for(let k=0;k<w;k++)for(let i=0,p=k*n,j=f+k;i<n;i++,p++,j+=s)o[j]=b[p]}
function inIndex(q){const{b,c,t}=q,o=new TYP[t](c),big=t=='u4';let h=0;for(let i=0;i<c;i++){let d=b[i]|b[c+i]<<8;if(big)d+=(b[2*c+i]|b[3*c+i]<<8)*65536;o[i]=h-d;if(!d)h++}return o}
function inGrid(q){const{b,c,t,w}=q,o=new TYP[t](c),two=t=='u2';for(let i=0;i<c;i++){const d=two?b[i]|b[c+i]<<8:b[i],x=i%w,y=i>=w;o[i]=d+(x?o[i-1]:0)+(y?o[i-w]:0)-(x&&y?o[i-w-1]:0)}return o}
// ---------- the sheets and everything that is kept per place
class Parts{
 constructor(G,map){this.G=G;this.map=map;this.P=new Map();this.list=[];this.get=[];this.jobs=[];this.busy=0;this.at=null;this.err=0;const w=2048;this.kind=new Uint8Array(w*w);this.edge=new Uint8Array(w*w);this.H=new Float32Array(1024*1024);this.HF=new Int8Array(1024*1024);this.HK=new Uint8Array(1024*1024);
  for(const k in map.chunks){const[x,z]=k.split(',').map(Number),c=map.chunks[k],p={k,ix:x,iz:z,x:(x+.5)*PS,z:(z+.5)*PS,c,n:null,f:null,sn:0,sf:0};this.P.set(k,p);this.list.push(p)}
  // ENVIRONMENT_DECK_EXCLUSION
  this.deck=new Map();const mi=G.models.find(m=>m.name==='env_deck')?.i;for(const [k,rows] of Object.entries(map.environment||{})){const a=rows.filter(r=>r[0]===mi);if(a.length)this.deck.set(k,a)}
 }
 // pictures of the ground: base photo, roof photo, two masks; and one small sheet for the far parts
 sheets(){const G=this.G,gl=G.gl,q=G.q,Z=G.packer;this.bs=Math.min(G.max,q.map>2048&&!(G.touch&&!Z)?4096:2048);this.fn=q.far>1100?32:16;const mk=(u,s,tile,kind)=>{const t=G.tex(u,gl.TEXTURE_2D,{an:u==3?8:4}),pk=Z&&kind=='photo',n=Math.log2(tile)+1-(pk?2:0);gl.texStorage2D(gl.TEXTURE_2D,n,pk?0x93B0:kind=='photo'?gl.RGB565:kind,s,s);return{t,u,s,tile,n,pk}};
  this.S={b:mk(3,this.bs,this.bs/PW,'photo'),r:mk(13,2048,256,'photo'),m:mk(4,2048,256,gl.RGBA8),a:mk(5,2048,256,gl.RG8),f:mk(16,this.fn*64,64,gl.RGB565)};
  // nothing loaded yet: the mean colour instead of black
  const fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,fb);for(const[k,c]of[['b',[.44,.45,.42]],['r',[.42,.38,.36]],['f',[.42,.43,.38]],['m',[0,0,0]],['a',[0,.8,0]]]){const s=this.S[k];if(s.pk)continue;for(let l=0;l<s.n;l++){gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,s.t,l);gl.clearColor(...c,0);gl.clear(gl.COLOR_BUFFER_BIT)}}gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.deleteFramebuffer(fb);
  this.tp=G.prog(VS_CUBE,FS_TILE,{tP:15});G.fin(this.tp)}
 // how far from the player the full version is kept
 get rn(){return this.G.full?1e9:this.G.q.near}
 dist(p,x,z){return Math.hypot(Math.max(Math.abs(p.x-x)-PS/2,0),Math.max(Math.abs(p.z-z)-PS/2,0))}
 // what is needed at this place, nearest first; what lies far behind is given back
 want(x,z){this.at=[x,z];const r=this.rn,R=this.G.full?0:this.G.q.far+90,L=[];for(const p of this.list){const d=p.d=this.dist(p,x,z);if(d<r){if(!p.sn)L.push([d,p,'n'])}else if(p.sn&&d>r+50)this.dropNear(p);if(d<R){if(!p.sf)L.push([d+(d<r+60?r:0),p,'f'])}else if(p.sf&&d>R+80)this.dropFar(p)}L.sort((a,b)=>a[0]-b[0]);this.get=L}
 stream(x,z,ms){if(!this.at||Math.hypot(this.at[0]-x,this.at[1]-z)>6||this.again&&performance.now()>this.again){this.again=0;this.want(x,z)}
  while(this.busy<4&&this.get.length){const[,p,w]=this.get.shift();this.fetch(p,w)}
  const t=performance.now();while(this.jobs.length){const j=this.jobs[0];if(j.p[j.s]!=2||j.p[j.k]!=j.id){this.free(j);this.jobs.shift()}else if(j.it.next().done)this.jobs.shift();if(performance.now()-t>=ms)break}}
 async fetch(p,w){const G=this.G,s=w=='n'?'sn':'sf',c=p.c,i=w=='n'?0:3,k='i'+w,id=p[k]=(p[k]|0)+1,ok=()=>!G.dead&&p[s]==1&&p[k]==id;p[s]=1;this.busy++;
  try{const raw=await G.grab({url:this.map.dir+c[i],size:c[i+1],raw:c[i+2]},()=>{},true);if(!ok())return;const J=openPart(raw);
   if(w=='n'){const im=k=>G.img(new Blob([J.get(k)],{type:'image/webp'}),k=='wb'&&this.S.b.tile<512?this.S.b.tile:0);J.im=await Promise.all([im('wb'),im('wr')]);if(!ok()){J.im.forEach(q=>G.drop(q));return}}
   p[s]=2;const own=[];this.jobs.push({p,s,k,id,own,it:w=='n'?this.near(p,J,raw,own):this.far(p,J,raw,own)});this.err=0}
  catch(e){if(!ok())return;p[s]=0;this.err++;this.again=performance.now()+4000;console.warn('part '+p.k+': '+(e&&e.message))}finally{this.busy--}}
 // corners of 20 bytes: place 3 x 16 bit in 5 mm steps from the middle of the part, direction and material, picture place, colour
 mesh(p,J,own){const G=this.G,gl=G.gl,sp=J.get('sp'),n=sp.c/3;if(!n)return null;const b=new ArrayBuffer(n*20);inDelta(sp,new Int16Array(b),10,0);inPlanes(J.get('sn'),new Uint8Array(b),20,8);inDelta(J.get('su'),new Int16Array(b),10,6);inPlanes(J.get('sc'),new Uint8Array(b),20,16);
  // Verified index ranges for specific immutable northern mesh files only.
  const patch=this.map.roof01?.[p.c[J.a.wr?0:3]];
  if(patch){const v=new Uint8Array(b);for(const [i,mat,r,g,blue] of patch){
   const o=i*20;if(i>=n||v[o+11]!==mat+(J.a.wr?17:0))throw Error('Roof mesh mismatch '+p.k);
   v[o+11]=mat;v.set([r,g,blue],o+16)
  }}
  let ix=inIndex(J.get('si')),buf=b;const extra=this.map.surveyBuildings?.[p.k]||[];
  if(extra.length){const count=extra.reduce((a,h)=>a+h.tri.length*3,0);buf=new ArrayBuffer((n+count)*20);const u=new Uint8Array(buf);u.set(new Uint8Array(b));const dv=new DataView(buf),I=new Uint32Array(ix.length+count);I.set(ix);let at=n;J.surveyCells=[];
   for(const h of extra){const start=ix.length+at-n,box=[Infinity,Infinity,Infinity,-Infinity,-Infinity,-Infinity];for(const t of h.tri){for(let j=0;j<3;j++){const v=t.slice(7+j*3,10+j*3),o=at*20;for(let k=0;k<3;k++){box[k]=Math.min(box[k],v[k]);box[k+3]=Math.max(box[k+3],v[k]);dv.setInt16(o+k*2,Math.round((v[k]-[p.x,J.y,p.z][k])*200),true);dv.setInt8(o+8+k,Math.round(t[4+k]*120))}u[o+11]=t[0];u.set(t.slice(1,4),o+16);u[o+19]=255;I[ix.length+at-n]=at;at++}}J.surveyCells.push({b:box,r:[[start,at-n+ix.length-start],[0,0],[0,0],[0,0]],g:[0,0]})}ix=I}
  const v=this.vao(own,buf,ix,20);toss(b);if(buf!==b)toss(buf);return{v,t:ix.BYTES_PER_ELEMENT==2?gl.UNSIGNED_SHORT:gl.UNSIGNED_INT,z:ix.BYTES_PER_ELEMENT}}
 vao(own,b,ix,st){const gl=this.G.gl,v=gl.createVertexArray(),vb=gl.createBuffer(),ib=gl.createBuffer();own.push('VertexArray',v,'Buffer',vb,'Buffer',ib);gl.bindVertexArray(v);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,b,gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.SHORT,false,st,0);gl.enableVertexAttribArray(1);
  if(st==20){gl.vertexAttribIPointer(1,4,gl.BYTE,20,8);gl.enableVertexAttribArray(2);gl.vertexAttribPointer(2,2,gl.SHORT,true,20,12);gl.enableVertexAttribArray(3);gl.vertexAttribPointer(3,4,gl.UNSIGNED_BYTE,true,20,16)}else gl.vertexAttribPointer(1,4,gl.BYTE,true,12,8);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,ix,gl.STATIC_DRAW);gl.bindVertexArray(null);return v}
 // things that stand in the part, sorted by 51.2 m squares; every square knows its height
 things(p,J){const M=this.G.models,D=J.get('id').slice(),y=J.y,C=new Map();
  const runs=this.map.surfaceFixes?.[p.k];let patch=null;if(runs){patch=new Uint8Array(65536);for(const [at,v] of runs)patch.set(v,at)}
  const inSkate=(x,z)=>{if(x< -142||x> -108||z<725||z>775)return false;const a=this.map.landmarkPark||[];let c=false;for(let i=0,j=a.length-1;i<a.length;j=i++){const [u,v]=a[i],[r,t]=a[j];if((v>z)!=(t>z)&&x<(r-u)*(z-v)/(t-v)+u)c=!c}return c};
  const onPath=(x,z)=>{if(!patch)return false;const i=Math.floor((x-p.x+PS/2)/.6),j=Math.floor((p.z+PS/2-z)/.6);return i>=0&&i<256&&j>=0&&j<256&&patch[j*256+i]>128};for(const[mi,s,n]of J.inst){const m=M[mi];for(let i=s;i<s+n;i++){const o=i*11;D[o]+=p.x;D[o+1]+=y;D[o+2]+=p.z}
   const e=[];for(let i=s;i<s+n;i++)if(!(m.h*D[i*11+5]<2&&inSkate(D[i*11],D[i*11+2])&&/grass|shrub|bush|weed/i.test(m.name)))e.push([clamp(Math.floor((D[i*11]-p.x+PS/2)/CS),0,2)*3+clamp(Math.floor((D[i*11+2]-p.z+PS/2)/CS),0,2),i]);e.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const T=D.slice(s*11,(s+n)*11);e.forEach(([c,i],k)=>{D.set(T.subarray((i-s)*11,(i-s+1)*11),(s+k)*11);let l=C.get(c);if(!l)C.set(c,l=[]);const q=l[l.length-1];if(q&&q[0]===m)q[2]++;else l.push([m,s+k,1])})}
  const L=[];for(const[c,l]of C){const x=p.x-PS/2+(c/3|0)*CS,z=p.z-PS/2+c%3*CS;let a=1e9,b=-1e9;for(const[m,s,n]of l)for(let i=s;i<s+n;i++){a=Math.min(a,D[i*11+1]);b=Math.max(b,D[i*11+1]+m.h*D[i*11+5])}L.push({b:[x-6,a-1,z-6,x+CS+6,b+1,z+CS+6],l,D})}
  // ENVIRONMENT_1_5: one set per part, grouped in 51.2m cells and by reusable model.
  const env=this.map.environment?.[p.k];if(env?.length){const groups=new Map();
   for(const [mi,x,y,z,yaw,sx,sy,sz] of env){const c=clamp(Math.floor((x-p.x+PS/2)/CS),0,2)*3+clamp(Math.floor((z-p.z+PS/2)/CS),0,2);let g=groups.get(c);if(!g)groups.set(c,g=new Map());let t=g.get(mi);if(!t)g.set(mi,t=[]);t.push(x,y,z,yaw,sx,sy,sz,1,1,1,0)}
   for(const[c,g]of groups){const x=p.x-PS/2+(c/3|0)*CS,z=p.z-PS/2+c%3*CS;let a=1e9,b=-1e9,at=0;const rows=[],l=[];
    for(const[mi,t]of g){const m=M[mi];if(!m)continue;for(let i=0;i<t.length;i+=11){a=Math.min(a,t[i+1]);b=Math.max(b,t[i+1]+m.h*t[i+5])}l.push([m,at,t.length/11]);at+=t.length/11;rows.push(...t)}
    L.push({b:[x-12,a-1,z-12,x+CS+12,b+1,z+CS+12],l,D:new Float32Array(rows)})}}
  return L}
 *near(p,J,raw,own){const G=this.G,gl=G.gl,y=J.y,N={own,y};const abs=b=>[b[0]+p.x,b[1]+y,b[2]+p.z,b[3]+p.x,b[4]+y,b[5]+p.z];
  const place=(p.ix%PW+PW+4)%PW,row=((3-p.iz)%PW+PW)%PW;             // column and row in the sheets, north is up
  for(const[k,im,fl]of[['b',J.im[0],4],['r',J.im[1],4]]){yield*this.tile(this.S[k],im,place*this.S[k].tile,row*this.S[k].tile);G.drop(im)}J.im=null;
  N.g=this.mesh(p,J,own);yield;
  {const q=J.get('gp'),n=q.c/3;if(n){const b=new ArrayBuffer(n*12);inDelta(q,new Int16Array(b),6,0);inPlanes(J.get('gn'),new Uint8Array(b),12,8);const ix=inIndex(J.get('gi'));N.e={v:this.vao(own,b,ix,12),t:ix.BYTES_PER_ELEMENT==2?gl.UNSIGNED_SHORT:gl.UNSIGNED_INT,z:ix.BYTES_PER_ELEMENT};toss(b)}}yield;
  N.cells=J.cells.map(([b,r,g])=>({b:abs(b),r,g,p,N}));for(const c of J.surveyCells||[])N.cells.push({...c,p,N});N.L=this.things(p,J);yield;
  {const a=inGrid(J.get('hg')),f=J.get('hf'),k=J.get('hk'),x0=place*128,y0=row*128,h0=J.h/1000+y;for(let j=0;j<129;j++)for(let i=0;i<129;i++){const s=j*129+i,o=(y0+j&1023)*1024+(x0+i&1023);this.H[o]=h0+a[s]/1000;this.HF[o]=f[s];this.HK[o]=k[s]}}yield;
  yield*this.masks(J,place*256,row*256);
  N.s=G.phys?G.phys.add(J,p):null;const old=p.n;p.n=N;p.sn=3;N.J=G.phys?null:J;if(old)this.free(old);this.rev=(this.rev|0)+1;G.gk=null;if(!N.J)toss(raw)}
 // a picture goes into its place on a sheet with all its smaller sizes, without waiting for the graphics chip
 *tile(S,im,x,y){const G=this.G,gl=G.gl,s=S.tile,T=this.tmp||(this.tmp={}),tt=T[s]||(T[s]=G.temp(15,s,s,false));gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.activeTexture(gl.TEXTURE15);gl.bindTexture(gl.TEXTURE_2D,tt);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,im);gl.generateMipmap(gl.TEXTURE_2D);yield;
  if(S.pk){for(let l=0;l<S.n;l++){G.packer.into(S.u,tt,l,Math.max(1,s>>l),x>>l,y>>l,4);if(l<2)yield}return}
  const fb=this.fb||(this.fb=gl.createFramebuffer());gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.disable(gl.BLEND);gl.useProgram(this.tp);gl.activeTexture(gl.TEXTURE15);gl.bindTexture(gl.TEXTURE_2D,tt);gl.bindVertexArray(G.va0);
  for(let l=0;l<S.n;l++){gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,S.t,l);const w=Math.max(1,s>>l);gl.viewport(x>>l,y>>l,w,w);gl.uniform4i(this.tp.u.uL,l,x>>l,y>>l,0);gl.drawArrays(gl.TRIANGLES,0,3)}gl.bindVertexArray(null);gl.bindFramebuffer(gl.FRAMEBUFFER,null)}
 // distances to asphalt, pavers, loose ground and setts; forest and shading. The same numbers tell what the wheels roll on: 0 grass, 1 asphalt, 2 setts, 3 pavers, 4 loose, 5 forest floor
 *masks(J,x0,y0){const gl=this.G.gl,n=256,a=inGrid(J.get('mk')),s=inGrid(J.get('ms')),n2=n*n,A=new Uint8Array(n2*4),B=new Uint8Array(n2*2),K=this.kind,E_=this.edge;
  for(const [ch,at,v] of this.map.eastFixes?.[J.c.join(',')]||[])for(let i=0;i<v.length;i++)a[ch*n2+at+i]=Math.max(a[ch*n2+at+i],v[i]);
  for(const [at,values] of this.map.surfaceFixes?.[J.c.join(',')]||[])for(let i=0;i<values.length;i++)a[2*n2+at+i]=Math.max(a[2*n2+at+i],values[i]);yield;
  const park=this.map.landmarkPark||[];if(park.length&&J.c[0]===-1&&(J.c[1]===4||J.c[1]===5)){for(let j=0;j<256;j++)for(let i=0;i<256;i++){const X=J.c[0]*PS+(i+.5)*.6,Z=(J.c[1]+1)*PS-(j+.5)*.6;if(X< -142||X> -108||Z<725||Z>775)continue;let inside=false;for(let l=0,r=park.length-1;l<park.length;r=l++){const [a,b]=park[l],[c,d]=park[r];if((b>Z)!=(d>Z)&&X<(c-a)*(Z-b)/(d-b)+a)inside=!inside}if(inside)a[j*256+i]=255}}yield;
  for(let j=0;j<n;j++){const o=(y0+j)*2048+x0,v=Math.min(126,Math.max(0,(j-.5)/2|0)),fy=clamp((j-.5)/2-v,0,1);for(let i=0;i<n;i++){const k=j*n+i,u=Math.min(126,Math.max(0,(i-.5)/2|0)),fx=clamp((i-.5)/2-u,0,1),t=v*128+u,w=t+16384;const sm=q=>(s[q]*(1-fx)+s[q+1]*fx)*(1-fy)+(s[q+128]*(1-fx)+s[q+129]*fx)*fy;
    const p=a[k],q=a[k+n2],l=a[k+n2*2],c=a[k+n2*3],f=sm(t);A[k*4]=p;A[k*4+1]=q;A[k*4+2]=l;A[k*4+3]=c;B[k*2]=f+.5;B[k*2+1]=sm(w)+.5;K[o+i]=p>128?1:c>128?2:q>128?3:l>128?4:f>140?5:0;const m=Math.max(p,c,q,l)-128;E_[o+i]=m>=0?0:-m}}
  yield;gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);for(const[S,d,c,f]of[[this.S.m,A,4,gl.RGBA],[this.S.a,B,2,gl.RG]]){let D=d,w=n;gl.activeTexture(gl.TEXTURE0+S.u);gl.bindTexture(gl.TEXTURE_2D,S.t);for(let l=0;l<S.n;l++){gl.texSubImage2D(gl.TEXTURE_2D,l,x0>>l,y0>>l,w,w,f,gl.UNSIGNED_BYTE,D);if(w<2)break;const h=w>>1,e=new Uint8Array(h*h*c);for(let j=0;j<h;j++)for(let i=0;i<h;i++)for(let k=0;k<c;k++){const o=(j*2*w+i*2)*c+k;e[(j*h+i)*c+k]=D[o]+D[o+c]+D[o+w*c]+D[o+w*c+c]+2>>2}D=e;w=h}}gl.pixelStorei(gl.UNPACK_ALIGNMENT,4)}
 // light version: house shells, trees, ground in 9.6 m steps with an apron that closes the joint to its neighbours
 *far(p,J,raw,own){const G=this.G,gl=G.gl,y=J.y,N={own,y,far:1};N.g=this.mesh(p,J,own);yield;
  {const h=J.get('hg'),V=new ArrayBuffer((289+64)*12),P=new Int16Array(V),B=new Int8Array(V),I=[];const H=(i,j)=>h[clamp(j,0,16)*17+clamp(i,0,16)]/1000;const put=(k,i,j,d)=>{P[k*6]=(i*9.6-PS/2)*50;P[k*6+1]=(J.h/1000+H(i,j)-d)*500;P[k*6+2]=(PS/2-j*9.6)*50;const a=(H(i-1,j)-H(i+1,j))/(i>0&&i<16?19.2:9.6),b=(H(i,j+1)-H(i,j-1))/(j>0&&j<16?19.2:9.6),l=127/Math.hypot(a,1,b);B[k*12+8]=a*l;B[k*12+9]=l;B[k*12+10]=b*l};
   for(let j=0;j<17;j++)for(let i=0;i<17;i++)put(j*17+i,i,j,0);for(let j=0;j<16;j++)for(let i=0;i<16;i++){const a=j*17+i;I.push(a,a+1,a+17,a+1,a+18,a+17)}
   let k=289;const rim=[];for(let i=0;i<16;i++)rim.push([i,0]);for(let j=0;j<16;j++)rim.push([16,j]);for(let i=16;i>0;i--)rim.push([i,16]);for(let j=16;j>0;j--)rim.push([0,j]);rim.forEach(([i,j],n)=>{put(k+n,i,j,1.2)});for(let n=0;n<64;n++){const m=(n+1)%64,a=rim[n][1]*17+rim[n][0],b=rim[m][1]*17+rim[m][0];I.push(a,k+n,b,b,k+n,k+m)}
   N.e={v:this.vao(own,V,new Uint16Array(I),12),t:gl.UNSIGNED_SHORT,z:2};N.cells=[{b:[p.x-PS/2-9,J.box[0]+y,p.z-PS/2-9,p.x+PS/2+9,J.box[1]+y,p.z+PS/2+9],r:J.r,g:[0,I.length],p,N}];for(const c of J.surveyCells||[])N.cells.push({...c,p,N})}yield;
  N.L=this.things(p,J);
  {const S=this.S.f,b=J.get('fb'),n=this.fn,x=((p.ix%n)+n)%n*64,z=(((-1-p.iz)%n)+n)%n*64;let w=64,D=b;gl.activeTexture(gl.TEXTURE0+S.u);gl.bindTexture(gl.TEXTURE_2D,S.t);gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);for(let l=0;l<S.n;l++){gl.texSubImage2D(gl.TEXTURE_2D,l,x>>l,z>>l,w,w,gl.RGB,gl.UNSIGNED_BYTE,D);if(w<2)break;const h=w>>1,e=new Uint8Array(h*h*3);for(let j=0;j<h;j++)for(let i=0;i<h;i++)for(let k=0;k<3;k++){const o=(j*2*w+i*2)*3+k;e[(j*h+i)*3+k]=D[o]+D[o+3]+D[o+w*3]+D[o+w*3+3]+2>>2}D=e;w=h}gl.pixelStorei(gl.UNPACK_ALIGNMENT,4)}
  const old=p.f;p.f=N;p.sf=3;if(old)this.free(old);this.rev=(this.rev|0)+1;toss(raw)}
 free(N){const gl=this.G.gl;for(let i=0;i<N.own.length;i+=2)gl['delete'+N.own[i]](N.own[i+1]);N.own=[];N.L=N.cells=null}
 dropNear(p){if(p.n){this.G.phys&&this.G.phys.remove(p.n.s);this.free(p.n);p.n=null}p.sn=0;p.in=(p.in|0)+1;this.rev=(this.rev|0)+1}
 dropFar(p){if(p.f){this.free(p.f);p.f=null}p.sf=0;p.if=(p.if|0)+1;this.rev=(this.rev|0)+1}
 clear(){for(const p of this.list){if(p.n)this.free(p.n);if(p.f)this.free(p.f);p.n=p.f=null;p.sn=p.sf=0}const gl=this.G.gl;for(const k in this.tmp||{})gl.deleteTexture(this.tmp[k]);if(this.fb)gl.deleteFramebuffer(this.fb);this.tmp=this.fb=null;for(const j of this.jobs)this.free(j);this.get=[];this.jobs=[]}
 part(x,z){return this.P.get(Math.floor(x/PS)+','+Math.floor(z/PS))}
 // everything within r metres stands ready
 ready(x,z,r=14){for(const[a,b]of[[0,0],[r,0],[-r,0],[0,r],[0,-r]]){const p=this.part(x+a,z+b);if(p&&p.sn!=3)return false}return true}
 // the loading screen waits for the surroundings: full version within r metres, light version up to the horizon
 async settle(x,z,r,tick){const G=this.G;this.want(x,z);const need=this.list.filter(p=>p.d<Math.min(r,this.rn)),all=this.list.filter(p=>!G.full&&p.d<G.q.far+90),tot=need.reduce((a,p)=>a+p.c[1],0)+all.reduce((a,p)=>a+p.c[4],0);for(;;){G.alive();this.stream(x,z,20);const ok=need.reduce((a,p)=>a+(p.sn==3?p.c[1]:0),0)+all.reduce((a,p)=>a+(p.sf==3?p.c[4]:0),0);tick&&tick(ok/tot);if(need.every(p=>p.sn==3)&&all.every(p=>p.sf==3))break;if(this.err>8)throw Error('Карта не загружается. Проверь интернет');await nap(this.jobs.length?0:12)}}
}
