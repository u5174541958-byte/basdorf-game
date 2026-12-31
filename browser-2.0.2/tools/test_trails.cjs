const fs=require('fs'),vm=require('vm'),z=require('zlib'),assert=require('assert');
const h=fs.readFileSync('dist/index.html','utf8');
for(const m of h.matchAll(/<script>([\s\S]*?)<\/script>/g))new vm.Script(m[1]);
const map=JSON.parse(h.split('if(!window.__noboot)start(')[1].split('})')[0]+'}');
const extract=(a,b)=>h.slice(h.indexOf(a),h.indexOf(b,h.indexOf(a)));
const ctx={require,console,assert,map,TextDecoder,fetch:async url=>({ok:true,arrayBuffer:async()=>Uint8Array.from(fs.readFileSync('dist/'+url)).buffer}),unzip:f=>Uint8Array.from(z.gunzipSync(fs.readFileSync('dist/'+f))).buffer};
vm.runInNewContext([fs.readFileSync('dist/forest.js','utf8'),extract('function gunzip(s)','const E=614.4'),extract('const E=614.4','function mul('),extract('const TYP=','class Parts{'),extract('class Solid{','const CAR='),'const PS=153.6,hyp=Math.hypot;',`
(async()=>{
 let raw;
 const {yards,lamps:streetLights}=JSON.parse(require('fs').readFileSync('dist/streets.json'));const G={J:map,yards,streetLights,level:3,tex(unit){assert.equal(unit,22)},alive(){},gl:{texImage2D(...params){raw=params.at(-1)}},
 parts:{H:new Float32Array(1048576),HF:new Int8Array(1048576),HK:new Uint8Array(1048576)},
 ${extract(' ground(x,z){',' deckCover(x,z){')}
 };
 await loadTrails(G,map);
 const rows=Object.values(G.trailEdge).flat();
 assert.equal(rows.length,13474);
 const buttons=[{},{},{},{}],game={},document={querySelectorAll:()=>buttons};
 let dest;function travelTo(...a){dest=a}
 ${extract(' const forestStarts='," $('#skateTravel').onclick")}
 for(let zone=0;zone<4;zone++){
  buttons[zone].onclick();
  const [x,z,yaw,[u,v]]=dest,S=new Solid(G);
  assert.equal(2*(x>=500)+(z>=500),zone);
  assert(Math.hypot(u-x,v-z)>9.9);
  const c=Math.floor((1843.2-z)/2.4)*1024+Math.floor((x+614.4)/2.4);
  assert(raw[4*c]>200&&raw[4*c+2]>0);
  const parts=[];
  for(let i=Math.floor(x/PS)-1;i<=Math.floor(x/PS)+1;i++)for(let j=Math.floor(z/PS)-1;j<=Math.floor(z/PS)+1;j++){
   const k=i+','+j,p={x:(i+.5)*PS,z:(j+.5)*PS,k},J=openPart(unzip(map.chunks[k][0]));
   const a=inGrid(J.get('hg')),f=J.get('hf'),w=J.get('hk');
   for(let b=0;b<=128;b++)for(let d=0;d<=128;d++){
    const s=b*129+d,o=(((3-j)*128+b)&1023)*1024+(((i+4)*128+d)&1023);
    G.parts.H[o]=J.y+(a[s]+J.h)/1000;G.parts.HF[o]=f[s];G.parts.HK[o]=w[s]
   }
   parts.push([J,p]);
  }
  for(const [J,p]of parts)S.add(J,p);
  for(let t=0;t<=10;t+=.25){
   const X=x+t*Math.sin(rad(yaw)),Z=z+t*Math.cos(rad(yaw)),y=G.ground(X,Z);
   assert(!S.hit(X,Z,.25,y+.24,y+1.79),'blocked walk '+zone+' '+t);
  }
  for(let t=-2.2;t<2.25;t+=.4)for(let l=-.8;l<.85;l+=.4){
   const X=u+t*Math.sin(rad(yaw))+l*Math.cos(rad(yaw)),Z=v+t*Math.cos(rad(yaw))-l*Math.sin(rad(yaw)),y=G.ground(X,Z);
   assert(!S.hit(X,Z,.25,y+.24,y+1.45),'blocked car '+zone+' '+t);
  }
  console.log('Zone',zone,'trail, player, car OK');
 }
})()`].join('\n'),ctx).catch(e=>{console.error(e);process.exitCode=1});
