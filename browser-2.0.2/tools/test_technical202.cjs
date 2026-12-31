const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),zlib=require('node:zlib'),assert=require('node:assert/strict');
const D=path.join(__dirname,'../dist'),read=f=>fs.readFileSync(path.join(D,f)),h=read('index.html').toString();
const manifest=JSON.parse(h.split('if(!window.__noboot)start(')[1].split('})')[0]+'}');
const runtime=h.slice(h.indexOf('const TYP='),h.indexOf('function detailCurbs'));assert(runtime.startsWith('const TYP='));
const api=vm.runInNewContext(read('technical202.js').toString()+'\n'+runtime+'\n;({technical202,openPart,inDelta,inIndex,inPlanes})',{TextDecoder,console});
const {technical202:T,openPart,inDelta,inIndex,inPlanes}=api;
let chunks=0,patches=0,verts=0,removed=0,extraCount=0,colliders=0;
for(const [k,c] of Object.entries(manifest.chunks))for(const i of [0,3]){
 const raw=zlib.gunzipSync(read(c[i]));assert.equal(read(c[i]).length,c[i+1]);assert.equal(raw.length,c[i+2]);chunks++;
 if(!T.patches[c[i]])continue;const J=openPart(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength)),p={k,c};assert.equal(J.c.join(','),k);const r=T.patches[c[i]];
 T.data(p,J);for(const [f,w] of [['id',11],['cs',7],['cc',5]])for(const q of r[f]){const a=J.get(f);for(let j=0;j<w;j++)assert(Math.abs(a[q[0]*w+j]-q[w+1+j])<.00015);if(f!=='id')colliders++}
 const n=J.get('sp').c/3,b=new ArrayBuffer(n*20),a=new Int16Array(b);inDelta(J.get('sp'),a,10,0);inPlanes(J.get('sn'),new Uint8Array(b),20,8);inDelta(J.get('su'),a,10,6);inPlanes(J.get('sc'),new Uint8Array(b),20,16);const ix=inIndex(J.get('si')),extra=[];
 T.mesh(p,J,b,ix,extra);for(const q of r.v){for(let j=0;j<3;j++)assert.equal(a[q[0]*10+j],q[4+j]);verts++}for(const q of r.drop){assert.equal(ix[q[0]*3],ix[q[0]*3+1]);assert.equal(ix[q[0]*3],ix[q[0]*3+2]);removed++}
 for(const row of extra)for(const t of row.tri){assert.equal(t.length,22);assert(t.every(Number.isFinite));for(let j=0;j<3;j++){const pos=t[7+j*3];assert(Math.abs(pos-(J.c[0]+.5)*153.6)<163);assert(Math.abs(t[9+j*3]-(J.c[1]+.5)*153.6)<163)}extraCount++}patches++;
}
assert.equal(chunks,512);assert.equal(patches,Object.keys(T.patches).length);assert.equal(verts,4484);assert.equal(colliders,107);assert.equal(removed,1105);assert.equal(extraCount,171);
for(const m of h.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g))if(!m[0].startsWith('<script src='))new vm.Script(m[1]);
for(const m of h.matchAll(/<script src="([^"?]+)[^"]*"/g))assert(fs.existsSync(path.join(D,m[1])));
console.log({chunks,patchedChunks:patches,shiftedVertices:verts,collisionRecords:colliders,hiddenTriangles:removed,clippedTriangles:extraCount,inlineScripts:'syntax OK'});
