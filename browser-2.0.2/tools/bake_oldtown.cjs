const fs=require('fs'),h=fs.readFileSync('dist/index.html','utf8'),map=JSON.parse(h.split('if(!window.__noboot)start(')[1].split('})')[0]+'}'),vm=require('vm');
const parts={H:new Float32Array(1048576),HF:new Int8Array(1048576),HK:new Uint8Array(1048576)};
const source=h.slice(h.indexOf('const PS=153.6'),h.indexOf('function detailCurbs'))+'\n const E=614.4; const g={parts,'+h.match(/ ground\(x,z\)\{const q=this.parts,.+/)[0]+'};'+
'for(const [k,raw] of Object.entries(files)){const J=openPart(raw),y=J.y,[ix,iz]=k.split(",").map(Number),p={ix,iz};'+h.match(/const place=\(p.ix%PW.+/)[0]+'\n'+h.match(/\{const a=inGrid\(J.get\(.hg.+/)[0].split('yield')[0]+'};ground=(u,v)=>g.ground(u,v)';
const files={};for(const k of ['-2,7','-2,8','-1,7','-1,8','-1,9','-2,9']){const b=require('zlib').gunzipSync(fs.readFileSync('dist/'+map.chunks[k][0]));files[k]=b.buffer.slice(b.byteOffset,b.byteOffset+b.length)}
const ctx={...parts,parts,files,TextDecoder};vm.runInNewContext(source,ctx,{filename:'terrain',...{}});
const result={},path='dist/oldtown.js',src=fs.readFileSync(path,'utf8');
const sampler={groundBake(id,x,y,z){const mm=Math.round(1000*(ctx.ground(x,z)-y));(result[id]??=[]).push(mm);return mm}};
vm.runInNewContext(fs.readFileSync('dist/fronts.js','utf8')+'\n'+src+'\nfor(const key of OldTown.keys)OldTown.model(key,true);',sampler);
fs.writeFileSync(path,src.replace(/^const grades=.*;$/m,'const grades='+JSON.stringify(result)+';'));
