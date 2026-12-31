// draws every plot in both versions without a browser: exceptions, broken numbers, size
const fs=require('fs'),zlib=require('zlib'),path=process.argv[2]||'/home/claude/yd/js/yards.js',bin=process.argv[3]||'/home/claude/yd/yards.bin';
globalThis.gunzip=b=>zlib.gunzipSync(b);globalThis.fetch=async()=>({ok:true,arrayBuffer:async()=>{const b=fs.readFileSync(bin);return b.buffer.slice(b.byteOffset,b.byteOffset+b.length)}});
(0,eval)(fs.readFileSync(path,'utf8')+';globalThis.Yards=Yards;');
(async()=>{const G={clearance:{},yards:{},districts:{}};await Yards.load(G,{dir:'',environment:{},environmentCollision:{}});const D=Yards.data,T=new Yards.Pen();let bad=0;const st={n:[0,0],k:[0,0],mx:[0,0]},err={},fam={},obj={};
 for(const p of D.plots)for(const far of[0,1]){T.start(p.box[0],0,p.box[1]);try{Yards.draw(T,D.styles,p,!!far)}catch(e){bad++;const k=(e.stack||'').split('\n').slice(0,3).join(' | ').slice(0,300);err[k]=(err[k]||0)+1;continue}
  const k=T.L.reduce((a,l)=>a+l.k,0)/3,n=T.L.reduce((a,l)=>a+l.n,0);st.k[far]+=k;st.n[far]+=n;if(k>st.mx[far]){st.mx[far]=k;st['p'+far]=p.k+' '+p.nr}
  if(![...T.lo,...T.hi].every(Number.isFinite)){bad++;err['nan '+p.id]=1}
  for(const l of T.L)for(let i=0;i<l.k;i++)if(l.x[i]>=l.n){bad++;err['index']=1;break}}
 // single pieces: triangles per fence panel and per thing
 const tri=()=>T.L.reduce((a,l)=>a+l.k,0)/3;for(const n in Yards.OBJ){let m=0;for(let s=0;s<12;s++){T.start(0,0,0);T.at(0,0,0,0,1);try{Yards.OBJ[n](T,(()=>{let a=s*97+13;return()=>{a=(a*16807)%2147483647;return a/2147483647}})(),s,false)}catch(e){bad++;err[n+' '+e.message]=1}m=Math.max(m,tri());if(![...T.lo,...T.hi].every(Number.isFinite)){bad++;err['nan '+n]=1}}obj[n]=Math.round(m)}
 console.log(bad?'FAIL '+bad:'PASS','plots',D.plots.length,'near tris per plot',Math.round(st.k[0]/D.plots.length),'max',Math.round(st.mx[0]),st.p0,'far',Math.round(st.k[1]/D.plots.length),'max',Math.round(st.mx[1]),st.p1,'MB all near',Math.round((st.n[0]*20+st.k[0]*3*4)/1048576),'all far',Math.round((st.n[1]*20+st.k[1]*3*4)/1048576));
 console.log(err);console.log(Object.entries(obj).sort((a,b)=>b[1]-a[1]).slice(0,26).map(e=>e.join(' ')).join(', '));process.exit(bad?1:0)})();
