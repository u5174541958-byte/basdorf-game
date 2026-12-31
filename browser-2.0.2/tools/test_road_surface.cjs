const fs=require("node:fs"),assert=require("node:assert/strict"),z=require("node:zlib");
const tex=z.gunzipSync(fs.readFileSync("dist/road-surface.bin"));
assert.equal(tex.length,1024*1280*4);
const zones=[0,0,0,0], marks=[new Set(),new Set(),new Set(),new Set()];
const check=(x,y)=>{const zone=2*(x>500)+(y>500);assert(zone!==0 && x>-500&&x<1500&&y>-500&&y<1500);return zone};
for(let i=0;i<1024*1024;i++){
 if(tex.readUInt32LE(4*i))zones[check((i%1024+.5)*2.4-614.4,1843.2-((i>>10)+.5)*2.4)]++;
}
for(let i=0;i<512*512;i++){
 const off=4*(1024*1024+i),type=tex[off+3];if(!type)continue;
 assert(type<=3);
 const x=(i%512)*120+tex[off]-68,y=(i>>9)*120+tex[off+1]-68;
 check(x*.04-614.4,1843.2-y*.04);marks[type].add(x+','+y);
}
assert.equal(zones[0],0);assert(zones.slice(1).every(n=>n>100));
assert(marks.slice(1).every(s=>s.size>0));
console.log("Road profiles by zone",zones,"covers, patches and drains",marks.slice(1).map(s=>s.size));
