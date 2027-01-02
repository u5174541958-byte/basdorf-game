"use strict";

const pack = require("./packs.cjs");
const model = require("./models.cjs");

const kinds = {asphalt:1,concrete:1,paving_stones:3,sett:2,cobblestone:2,compacted:4,gravel:4,
    fine_gravel:4,dirt:4,unpaved:4,ground:4,sand:4};
const widths = {primary:7.5,secondary:7.65,tertiary:6,residential:5.3,unclassified:5.1,living_street:4.7,
    service:3.2,cycleway:2,footway:1.55,path:1.1,track:2.7,steps:1.6,pedestrian:2.4,platform:1.8};
function segments(osm) {
    const roads=[];
    for(const {id,tags,points} of osm) {
        const type=tags.highway, wide=widths[type];
        if(!wide || tags.tunnel==="yes" || tags.area==="yes" || tags.construction || tags.indoor==="yes") continue;
        const value=parseFloat(tags.width);
        const width=value>=.6 && value<=15 ? value : wide;
        const kind=kinds[tags.surface] || (["track","path"].includes(type)?4:wide<3?3:1);
        const drive=wide>=3 && !["no","private"].includes(tags.access) &&
            !["no","private"].includes(tags.motor_vehicle) && tags.motorcar!=="no" && tags.service!=="driveway";
        for(let i=1;i<points.length;i++){
            const a=points[i-1], b=points[i], length=model.dist(a,b);
            if(length<.01 || Math.max(a[1],b[1])< -1240 || Math.min(a[1],b[1])>1540 ||
                Math.max(a[0],b[0])< -630 || Math.min(a[0],b[0])>1550) continue;
            roads.push({a,b,length,width,kind,id,drive,type,name:tags.name,main:tags.name==="Prenzlauer Straße"&&type==="secondary"});
        }
    }
    return roads;
}

// Raster at cell centres. Split long line segments into small bounding boxes, with round joins.
function raster(r,cell,margin,visit) {
    const n=Math.ceil(r.length/18), radius=r.width*.5+margin;
    for(let k=0;k<n;k++){
        const a=model.lerp(r.a,r.b,k/n), b=model.lerp(r.a,r.b,(k+1)/n);
        const left=Math.floor((Math.min(a[0],b[0])-radius)/cell), right=Math.floor((Math.max(a[0],b[0])+radius)/cell);
        const bottom=Math.floor((Math.min(a[1],b[1])-radius)/cell), top=Math.floor((Math.max(a[1],b[1])+radius)/cell);
        for(let j=bottom;j<=top;j++) for(let i=left;i<=right;i++){
            const p=[(i+.5)*cell,(j+.5)*cell], d=model.dist(model.project(p,a,b),p);
            if(d<=radius) visit(i,j,r.width*.5-d);
        }
    }
}

// Fill gaps in the existing game without regenerating corrected part_* meshes.
// Keep the original material on existing hard surfaces, including crossings and kerbs.
function repair(roads,lookup,put) {
    const tiles=new Map(), changed=new Set();
    function load(ix,iz) {
        const key=ix+"_"+iz+".";
        if(!tiles.has(key)) {
            const kind=pack.gridUnpack(lookup(key+"kd").data,256);
            tiles.set(key,{kind,original:Buffer.from(kind),key});
        }
        return tiles.get(key);
    }
    for(const r of roads){
        if(Math.max(r.a[1],r.b[1])< -624) continue;
        raster(r,.6,1.35,(i,j,d)=>{
            if(j< -1024 || j>=2542 || i< -1009 || i>=2500 || (i< -834 && j>= -816)) return;
            const tile=load(i>>8,j>>8), p=(255-(j&255))*256+(i&255);
            if(tile.original[p]!==0 && tile.original[p]!==5) return;
            if(!tile.channels){
                const pm=lookup(tile.key+"pm").data;
                tile.channels=[0,1,2,3].map(c=>pack.gridUnpack(pm.subarray(65536*c,65536*(c+1)),256));
            }
            const mask=tile.channels[[0,0,3,1,2][r.kind]];
            mask[p]=Math.max(mask[p],Math.min(255,Math.round((.5+d/5)*255)));
            if(d>=0) {
                if(tile.kind[p]===0 || tile.kind[p]===5 || r.kind===1)tile.kind[p]=r.kind;
                tile.modified=true;
                changed.add(r.id);
            }
        });
    }
    let count=0;
    for(const tile of tiles.values()){
        if(!tile.modified)continue;
        count++;
        const mask=Buffer.alloc(4*65536);
        for(let c=0;c<4;c++) for(let p=0;p<65536;p++)mask[p*4+c]=tile.channels[c][p];
        put(tile.key+"kd",pack.gridBytes(tile.kind,256,256));
        put(tile.key+"pm",pack.texturePlanes(4,mask));
    }
    return {tiles:count,ways:[...changed]};
}

function navigation(roads,lookup,limits,put) {
    const width=1024, height=1280, nav=Buffer.alloc(width*height/8);
    lookup("nav").data.copy(nav);
    for(const r of roads) if(r.drive) {
        // Four-connected supercover for narrow drives: Route.Search forbids corner cutting.
        raster({...r,width:Math.max(r.width,3.44)},2.4,0,(i,j)=>{
            const x=(i+.5)*2.4,z=(j+.5)*2.4;
            if(x<limits[0]+2.8||x>limits[2]-2.8||z<limits[1]+2.8||z>1522.2 || (x< -497.2 && z> -492.8)) return;
            const bit=(767-j)*width+i+256;
            nav[bit>>3]|=1<<(bit&7);
        });
    }
    put("south.nav",nav);
}

function labels(roads,lookup,limits,put) {
    const named=new Map();
    for(const r of roads){
        if(!r.name || r.name.includes(";"))continue;
        const p=model.lerp(r.a,r.b,.5);
        if(p[0]<limits[0]||p[0]>limits[2]||p[1]<limits[1]||p[1]>-510)continue;
        if((named.get(r.name)?.length??0)<r.length) named.set(r.name,r);
    }
    const labels=[];
    for(const [name,r] of named) {
        const [x,z]=model.lerp(r.a,r.b,.5);
        let turn=Math.atan2(r.b[1]-r.a[1],r.b[0]-r.a[0])*180/Math.PI;
        if(turn>90) turn-=180;
        if(turn< -90) turn+=180;
        labels.push([name,x.toFixed(1),z.toFixed(1),turn.toFixed(1)].join(";"));
    }
    put("streets",Buffer.concat([lookup("streets").data,Buffer.from("\n"+labels.join("\n"))]));
    return [...named.keys()];
}

module.exports={segments,repair,navigation,labels};
