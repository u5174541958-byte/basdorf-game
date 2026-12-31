const fs=require('fs'),vm=require('vm'),assert=require('assert'),{loadImage,createCanvas}=require('@napi-rs/canvas');
const h=fs.readFileSync('dist/index.html','utf8'),map=JSON.parse(h.split('if(!window.__noboot)start(')[1].split('})')[0]+'}');
const fetch=async path=>({ok:fs.existsSync('dist/'+path),blob:async()=>fs.readFileSync('dist/'+path),json:async()=>JSON.parse(fs.readFileSync('dist/'+path))});
const source=fs.readFileSync('dist/fronts.js','utf8');
const layers=new Set(),document={createElement:()=>createCanvas(2,2)};
const G={touch:true,J:map,alive(){},tex(u){assert.equal(u,23)},drop(){},
 async img(b,s){const im=await loadImage(b);if(!s)return im;const cv=createCanvas(s,s);cv.getContext('2d').drawImage(im,0,0,s,s);return cv},
 gl:{texStorage3D(t,l,f,w,h,n){assert.equal(n,21);assert.equal(l,10)},activeTexture(){},bindTexture(){},generateMipmap(){},texSubImage3D(t,l,x,y,z,w,h,d,f,a,im){assert.equal(im.width,w);assert.equal(im.height,h);assert(!layers.has(z));layers.add(z)}}
};
vm.runInNewContext(source+'\nloadStreetSheets(G,map)',{G,map,fetch,document}).then(()=>{
 assert.equal(layers.size,21);
 const gardens=Object.values(G.yards).flat();assert.equal(gardens.length,164);
 const rows=gardens.flatMap(a=>a.rows);
 const lamps=Object.values(G.streetLights).flat();
 const point=(x,z)=>{assert(x>500||z>500);assert(x<1500&&z<1500);assert(x>-500&&z>-500)};
 for(const r of rows)for(const [x,,z]of r)point(x,z);
 for(const [,x,,z]of lamps)point(x,z);
 for(const [k,runs] of Object.entries(G.drives)){
  const [a,b]=k.split(',').map(Number);
  for(const [n,run] of runs)for(let i=n;i<n+run.length;i++){
   assert(i>=0&&i<65536);
   point(a*153.6+((i%256)+.5)*.6,(b+1)*153.6-(Math.floor(i/256)+.5)*.6)
  }
 }
 console.log('Photo layers, gardens, fence runs, lamps',layers.size,gardens.length,rows.length,lamps.length);
}).catch(e=>{console.error(e);process.exitCode=1});
