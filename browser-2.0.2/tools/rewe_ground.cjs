const fs=require('fs'),h=fs.readFileSync('dist/index.html','utf8'),map=JSON.parse(h.split('if(!window.__noboot)start(')[1].split('})')[0]+'}'),vm=require('vm');
const parts={H:new Float32Array(1048576),HF:new Int8Array(1048576),HK:new Uint8Array(1048576)};
const source=h.slice(h.indexOf('const PS=153.6'),h.indexOf('function detailCurbs'))+'\n const E=614.4; const g={parts,'+h.match(/ ground\(x,z\)\{const q=this.parts,.+/)[0]+'};'+
'for(const [k,raw] of Object.entries(files)){const J=openPart(raw),y=J.y,[ix,iz]=k.split(",").map(Number),p={ix,iz};'+h.match(/const place=\(p.ix%PW.+/)[0]+'\n'+h.match(/\{const a=inGrid\(J.get\(.hg.+/)[0].split('yield')[0]+'};ground=(u,v)=>g.ground(231.9+.97499*u-.22225*v,-323.94+.22225*u+.97499*v)-1.04';
const files={};for(const k of ['1,-3','1,-2','0,-2','0,-3']){const b=require('zlib').gunzipSync(fs.readFileSync('dist/'+map.chunks[k][0]));files[k]=b.buffer.slice(b.byteOffset,b.byteOffset+b.length)}
const ctx={...parts,parts,files,TextDecoder};vm.runInNewContext(source,ctx,{filename:'terrain',...{}});module.exports=ctx.ground;
