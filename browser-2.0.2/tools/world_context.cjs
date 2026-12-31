// Local VM shared by the QA pass and the LOD0 exporter.
const fs=require('fs'),path=require('path'),vm=require('vm'),zlib=require('zlib'),assert=require('assert/strict');
const {createCanvas}=require('@napi-rs/canvas');
module.exports=function world(exportModels=false){
const D=path.resolve(__dirname,'../dist'),read=f=>fs.readFileSync(path.join(D,f.split('?')[0])),json=f=>JSON.parse(read(f)),h=read('index.html').toString();
const J=JSON.parse(h.split('if(!window.__noboot)start(')[1].split('})')[0]+'}');
const env={console,TextDecoder,performance,atob,fetch:async f=>new Response(read(f)),setTimeout,window:{},document:{createElement:()=>createCanvas(1,1)}};
let source=[...h.matchAll(/<script src="(.*?)"/g)].map(m=>read(m[1]).toString()).join('\n')+'\n'+h.slice(h.indexOf('const HEAD='),h.indexOf('// North 1.2: cartographic'));
if(exportModels)source=source.replace('function model(key,near=true){','function model(key,near=true){let origin;').replace('if(args[7]!==key)continue;','if(args[7]!==key)continue;origin=name;').replace('tri=[];out.push({tri});F=buildingFrame','tri=[];out.push({tri,origin});F=buildingFrame');
const api=vm.runInNewContext(source+'\n;({clearanceMap,Parts,openPart,inGrid,inIndex,Solid,Engine,loadTrails,avenueSigns,districtSigns,OldTown,Shop,Dm,frontsFor,nettoModel,nettoFrontFrame,skateDetail,avenueObjects,frontSigns,mercedesWheels,cockpitActors,qv})',env);
function open(row,i=0){const b=read(row[i]),raw=zlib.gunzipSync(b);assert.equal(b.length,row[i+1]);assert.equal(raw.length,row[i+2]);return api.openPart(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.length))}
const G={J,models:open(J.core).models.map((o,i)=>({...o,i})),level:3,tex(){},alive(){},facades:json('fronts.json'),districts:json('districts.json'),avenue:json('prenzlauer/route.json'),ground:api.Engine.prototype.ground};
return {D,read,json,h,J,api,open,G};
};
