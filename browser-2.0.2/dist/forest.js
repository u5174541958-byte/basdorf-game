// The map is sampled in unwrapped world coordinates. Streamed surface tiles are toroidal.
async function loadTrails(G,map){
 const read=async file=>{
  const r=await fetch((map.dir||'')+file);
  if(!r.ok)throw Error('Лесные тропы · '+file);
  const a=new Uint8Array(await r.arrayBuffer());
  return a[0]===31&&a[1]===139 ? gunzip(a) : a.buffer;
 };
 const [tex,items]=await Promise.all([read('trails.bin'),read('trail-edge.bin')]);
 G.alive();
 if(tex.byteLength!==4194304||items.byteLength%9)throw Error('Данные лесных троп повреждены');
 const gl=G.gl,raw=new Uint8Array(tex);
 G.tex(22,gl.TEXTURE_2D,{clamp:1,nomip:1});
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,1024,1024,0,gl.RGBA,gl.UNSIGNED_BYTE,raw);
 const edge=Object.create(null),d=new DataView(items);
 for(let i=0;i<items.byteLength;i+=9){
  const x=d.getUint16(i,true)/25-500,z=d.getUint16(i+2,true)/25-500,y=d.getInt16(i+4,true)/200;
  const id=d.getUint8(i+6),s=d.getUint8(i+7)/160,yaw=d.getUint8(i+8)*Math.PI/128;
  const k=Math.floor(x/153.6)+','+Math.floor(z/153.6);
  if(G.level===0&&id===55)continue;
  (edge[k]||=[]).push([id,x,y,z,yaw,s,s,s]);
 }
 G.trailEdge=edge;
}
