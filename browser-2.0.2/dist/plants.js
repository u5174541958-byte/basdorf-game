// New plants (2.0.6): crowns made of clumps on real branches, folded twigs, light and dark from the density of the leaves.
// Grown by tools/plants/grow.py, leaf picture by tools/plants/leaftex.py from the picture the game already had.
const Plants=(()=>{
 let D=null,pic=null;
 async function prep(map){
  if(globalThis.__oldplants||globalThis.__nofix)return;
  const d=map.dir||'',[a,b]=await Promise.all([fetch(d+'plants.bin'),fetch(d+'leaf206.webp')]);if(!a.ok||!b.ok)throw Error('Деревья и кусты');
  let u=new Uint8Array(await a.arrayBuffer());if(u[0]===31&&u[1]===139)u=new Uint8Array(await gunzip(u));
  const q=u.slice().buffer,n=new DataView(q).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(new Uint8Array(q,4,n)));
  D={...H,V:new Uint8Array(q,4+n,H.v*24),I:new Uint32Array(q,4+n+H.v*24,H.i)};pic=new Blob([await b.arrayBuffer()],{type:'image/webp'})
 }
 // joins the plants to the model set: b = vertices of 24 bytes, ix = indices; the models then point to their new shapes
 function join(b,ix,models){
  if(!D)return[b,ix];const n=b.byteLength/24,B=new ArrayBuffer(b.byteLength+D.v*24),I=new Uint32Array(ix.length+D.i);
  new Uint8Array(B).set(new Uint8Array(b));new Uint8Array(B).set(D.V,b.byteLength);I.set(ix);for(let i=0;i<D.i;i++)I[ix.length+i]=D.I[i]+n;
  D.m.forEach(([a,c,h,w,r],i)=>{const m=models[i];m.lod=[[a[0]+ix.length,a[1]],[c[0]+ix.length,c[1]]];m.h=h;m.w=w;m.r=r});
  D.V=D.I=null;return[B,I]
 }
 return{prep,join,picture:()=>pic,get on(){return!!pic}}
})();
