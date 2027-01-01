(()=>{
const post=async(name,parts)=>{const r=await fetch('/save?name='+name,{method:'POST',body:new Blob(parts)});if(!r.ok)throw Error('save '+name)};
// container: u32 length of the JSON, JSON {meta, a:{name:[offset,bytes,type]}}, data aligned to 8 bytes
window.save=async(name,meta,arrays)=>{const a={},P=[];let o=0;for(const[k,v]of Object.entries(arrays)){const u=new Uint8Array(v.buffer,v.byteOffset,v.byteLength);a[k]=[o,u.length,v.constructor.name];P.push(u);const e=(8-u.length%8)%8;if(e)P.push(new Uint8Array(e));o+=u.length+e}
 let h=new TextEncoder().encode(JSON.stringify({meta,a}));const n=Math.ceil((h.length+4)/8)*8-4,H=new Uint8Array(n+4);H.fill(32);H.set(h,4);new DataView(H.buffer).setUint32(0,n,true);await post(name,[H,...P])};
const loadPart=async(p,w)=>{const s=w==='n'?'sn':'sf',Q=G.parts;if(p[s]===3)return;p[s]=0;Q.fetch(p,w);for(let i=0;p[s]<2;i++){await new Promise(r=>setTimeout(r,2));if(i>20000)throw Error('part '+p.k)}while(Q.jobs.length){const j=Q.jobs.shift();if(j.p[j.s]!==2||j.p[j.k]!==j.id){Q.free(j);continue}while(!j.it.next().done);}if(p[s]!==3)throw Error('part '+p.k+' '+w)};
const cellsOf=N=>N.cells.map(c=>({b:c.b.map(v=>+v.toFixed(3)),r:c.r,g:c.g||[0,0]}));
const listOf=N=>{const o=[],F=[];let at=0;for(const c of N.L){const q={b:c.b.map(v=>+v.toFixed(2)),l:c.l.map(([m,s,n])=>[m.i,s+at,n])};o.push(q);F.push(c.D);at+=c.D.length/11}const D=new Float32Array(at*11);let k=0;for(const f of F){D.set(f,k);k+=f.length}return[o,D]};
// plots and road tiles: both versions, four passes each
const pens=(p,list,pen,draw)=>{const M=[],A=[];let n=0,k=0;for(const q of list)for(const far of[0,1]){pen.start(p.x,p.n.y,p.z);draw(pen,q,!!far);const e={far,b:[...pen.lo,...pen.hi].map(v=>+v.toFixed(3)),L:[]};for(const l of pen.L){e.L.push([n,l.n,k,l.k]);if(l.k){A.push([l.u.slice(0,l.n*20),Uint32Array.from(l.x.subarray?l.x.subarray(0,l.k):l.x.slice(0,l.k)),n,k])}n+=l.n;k+=l.k}M.push(e)}
 const V=new Uint8Array(n*20),I=new Uint32Array(k);for(const[u,x,a,b]of A){V.set(u,a*20);I.set(x,b)}return[M,V,I]};
const solids=S=>{const seg=[],cir=[],tri=[],pol=[];for(const s of S){if(s.t===0)seg.push(s.x0,s.z0,s.x1,s.z1,s.y0,s.ya,s.yb,s.carOnly?1:0);else if(s.t===1)cir.push(s.x,s.z,s.r,s.y0,s.y1);else if(s.t===3)tri.push(s.x0,s.y0,s.z0,s.x1,s.z1,s.x2,s.z2,s.gx,s.gz);else{pol.push(s.y,s.P.length);for(const q of s.P)pol.push(q[0],q[1])}}return{seg:Float32Array.from(seg),cir:Float32Array.from(cir),tri:Float32Array.from(tri),pol:Float32Array.from(pol)}};
window.harvestPart=async k=>{const Q=G.parts,p=Q.P.get(k);if(p.sn===3)Q.dropNear(p);window.__mask=null;await loadPart(p,'n');const mask=window.__mask,N=p.n,A={},M={k,ix:p.ix,iz:p.iz,x:p.x,z:p.z,y:N.y};
 const raw=await G.grab({url:Q.map.dir+p.c[0],size:p.c[1],raw:p.c[2]},()=>{},true),J=openPart(raw);A.wb=new Uint8Array(J.get('wb'));A.wr=new Uint8Array(J.get('wr'));
 if(N.g){A.gv=N.g.v.__b;A.gi=N.g.v.__i}if(N.e){A.ev=N.e.v.__b;A.ei=N.e.v.__i}M.cells=cellsOf(N);[M.L,A.D]=listOf(N);
 const yl=G.yard?.by.get(k)||[],rl=G.roads?.by.get(k)||[];const YP=new Yards.Pen(),RP=new Roads.Pen();
 {const[m,v,i]=pens(p,yl,YP,(T,q,f)=>Yards.draw(T,Yards.data.styles,q,f));M.yards=m;A.yv=v;A.yi=i}{const[m,v,i]=pens(p,rl,RP,(T,q,f)=>Roads.draw(T,q,f));M.roads=m;A.rv=v;A.ri=i}
 Object.assign(A,solids(N.s||[]));
 const pl=(p.ix%PW+PW+4)%PW,ro=((3-p.iz)%PW+PW)%PW,x0=pl*128,y0=ro*128,HH=new Float32Array(129*129),HF=new Int8Array(129*129),HK=new Uint8Array(129*129);
 for(let j=0;j<129;j++)for(let i=0;i<129;i++){const s=j*129+i,o=(y0+j&1023)*1024+(x0+i&1023);HH[s]=Q.H[o];HF[s]=Q.HF[o];HK[s]=Q.HK[o]}A.H=HH;A.HF=HF;A.HK=HK;
 const K=new Uint8Array(65536),E_=new Uint8Array(65536);for(let j=0;j<256;j++)for(let i=0;i<256;i++){const o=(ro*256+j)*2048+pl*256+i;K[j*256+i]=Q.kind[o];E_[j*256+i]=Q.edge[o]}A.kind=K;A.edge=E_;A.mk=mask[0];A.ms=mask[1];
 await loadPart(p,'f');const F=p.f;M.fcells=cellsOf(F);if(F.g){A.fgv=F.g.v.__b;A.fgi=F.g.v.__i}if(F.e){A.fev=F.e.v.__b;A.fei=F.e.v.__i}[M.FL,A.FD]=listOf(F);
 await save('part_'+p.ix+'_'+p.iz+'.bin',M,A);
 const yk=M.yards.reduce((a,e)=>{for(const l of e.L)a[e.far]+=l[3];return a},[0,0]),rk=M.roads.reduce((a,e)=>{for(const l of e.L)a[e.far]+=l[3];return a},[0,0]),yn=M.yards.reduce((a,e)=>{for(const l of e.L)a[e.far]+=l[1];return a},[0,0]),rn=M.roads.reduce((a,e)=>{for(const l of e.L)a[e.far]+=l[1];return a},[0,0]);
 const R={town_v:(A.gv?.length||0)/20,town_t:(A.gi?.length||0)/3,ground_v:(A.ev?.length||0)/12,ground_t:(A.ei?.length||0)/3,far_v:(A.fgv?.length||0)/20,far_t:(A.fgi?.length||0)/3,yards_v:yn[0],yards_t:yk[0]/3,yards_far_v:yn[1],yards_far_t:yk[1]/3,roads_v:rn[0],roads_t:rk[0]/3,roads_far_v:rn[1],roads_far_t:rk[1]/3,inst:A.D.length/11,inst_far:A.FD.length/11,seg:A.seg.length/8,cir:A.cir.length/5,tri:A.tri.length/9,cells:M.cells.length,plots:yl.length,tiles:rl.length};
 Q.dropNear(p);Q.dropFar(p);return R};
window.harvestMask=async k=>{const Q=G.parts,p=Q.P.get(k);if(p.sn===3)Q.dropNear(p);window.__mask=null;await loadPart(p,'n');await save('mask_'+p.ix+'_'+p.iz+'.bin',{k},{mk:window.__mask[0],ms:window.__mask[1]});Q.dropNear(p);return 1};
window.harvestGlobal=async()=>{const m=window.__models;await save('models.bin',m.m,{b:m.b,i:m.i});await save('city.bin',{},{p:window.__city});await save('shaders.bin',window.__src,{});
 const J=G.J,o={};for(const k in J){const s=JSON.stringify(J[k]);o[k]=s===undefined?0:s.length}await save('map.bin',J,{});return JSON.stringify(o).slice(0,1800)+' models '+m.m.length+' v '+m.b.length/24+' i '+m.i.length+' shaders '+window.__src.length};
})();
