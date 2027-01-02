"use strict";

const assert=require("node:assert/strict");
const fs=require("node:fs"),path=require("node:path");
const geo=require("./geodata.cjs"),pack=require("./packs.cjs"),model=require("./models.cjs");
const [cache,base]=process.argv.slice(2);
const old=pack.open(base), south=pack.open(cache,true);
const osm=geo.readOsm(cache), roads=require("./network.cjs").segments(osm);
const tiles=new Map(),sample=([x,z])=>{
    const i=Math.floor(x/.6),j=Math.floor(z/.6);
    const key=(i>>8)+"_"+(j>>8)+".kd";
    if(!tiles.has(key)){
        let block;
        try{block=south(key);}catch(e){if(!e.message.startsWith("Missing BPK block"))throw e;block=old(key);}
        tiles.set(key,pack.gridUnpack(block.data,256));
    }
    return tiles.get(key)[(255-(j&255))*256+(i&255)];
};
const nav=south("south.nav").data;
const cells=new Int32Array(nav.length*8);
const bit=i=>i>=0 && i<cells.length && (nav[i>>3]&(1<<(i&7)));
const index=([x,z])=>(767-Math.floor(z/2.4))*1024+Math.floor(x/2.4)+256;
// The navigator allows diagonals only beside at least one orthogonal road cell.
let components=0;
const sizes=[0];
for(let i=0;i<cells.length;i++) if(bit(i)&&!cells[i]){
    const q=[i];
    cells[i]=++components;
    for(let k=0;k<q.length;k++) for(const j of [q[k]-1024,q[k]+1024,q[k]-1,q[k]+1]){
        if(bit(j)&&!cells[j]&&Math.abs((q[k]%1024)-(j%1024))<=1){
            cells[j]=components;q.push(j);
        }
    }
    sizes.push(q.length);
}
const main=sizes.indexOf(Math.max(...sizes));
const seams=[],missing=[],islands=new Map();
let meters=0,uncovered=0;
for(const r of roads){
    const {id,a,b,name,type,length}=r;
    if((a[1]<-614.4)!==(b[1]<-614.4)){
        const [x]=model.lerp(a,b,(-614.4-a[1])/(b[1]-a[1]));
        if(x>=-605&&x<=1500) {
            const axis=z=>[a[0]+(z-a[1])*(b[0]-a[0])/(b[1]-a[1]),z];
            const gap=[-614.7,-614.1].some(z=>{
                const [u]=axis(z);
                return ![-.6,0,.6].some(dx=>[1,2,3,4].includes(sample([u+dx,z])));
            });
            seams.push({id,way:name||type,x:+x.toFixed(2),gap});
        }
    }
    const steps=Math.ceil(length/.35);
    let miss=0,run=0;
    for(let i=0;i<steps;i++){
        const p=model.lerp(a,b,(i+.5)/steps),[x,z]=p;
        if(x< -603||x>1497||z< -1213||z>1522||x< -500&&z> -490)continue;
        meters+=length/steps;
        if([0,5].includes(sample(p))) {
            uncovered+=length/steps;
            run+=length/steps;
            miss=Math.max(miss,run);
        }else run=0;
        // Cells are 2.4 m across. Account for Snap at the vehicle clearance boundary.
        const cell=index(p);
        if(r.drive && r.name && cells[cell]!==main &&
            ![-1,1,-1024,1024].some(d=>cells[cell+d]===main)){
            const key=r.name+":"+id;
            if(!islands.has(key))islands.set(key,{name,id,p:p.map(Math.round),length:0});
            islands.get(key).length+=length/steps;
        }
    }
    if(miss>=.6) missing.push({id,name:name||type,miss:+miss.toFixed(1),a,b});
}
const tracks=south("life.track").data,counts=south("life.trackn").data;
const routes=[];
let off=0;
for(let i=0;i<counts.length;i+=4){
    const n=counts.readInt32LE(i);
    const point=k=>[0,4,8].map(j=>tracks.readFloatLE(off+12*k+j));
    let steps=0,longest=0,grade=0;
    for(let k=1;k<n;k++){
        const a=point(k-1),b=point(k);
        const delta=Math.hypot(...a.map((v,j)=>v-b[j]));
        assert(Number.isFinite(delta));
        longest=Math.max(longest,delta);
        grade=Math.max(grade,Math.abs(a[1]-b[1])/delta);
        if(Math.min(a[2],b[2])< -614.4) {
            steps++;
            assert(delta>1.95 && delta<2.05);
            assert(Math.abs(a[1]-b[1])<.08);
        }
    }
    assert(steps>300);
    routes.push({steps,longest,grade});
    off+=12*n;
}
assert.equal(off,tracks.length);
// Compare the complete hard seam, including kerb cuts, from the compressed packages.
let vertices=0;
for(let ix=-4;ix<=9;ix++){
    const a=ix+"_-4.", b=ix+"_-5.", rows=129*129;
    for(const suffix of ["hh","hf","hk"]){
        const left=old(a+suffix),right=south(b+suffix);
        const value=(e,k)=>suffix==="hh"?e.a+e.data[k]+256*e.data[rows+k]:e.data[k];
        for(let i=0;i<129;i++){
            assert.equal(value(left,rows-129+i),value(right,i));
            if(suffix==="hh")vertices++;
        }
    }
}
const disconnected=[...islands.values()].filter(w=>w.length>2);
let normals=0;
for(let ix=-4;ix<=9;ix++)for(let iz=-8;iz<=-5;iz++){
    for(const suffix of ["gv","ev"]){
        const {a:n,data}=south(ix+"_"+iz+"."+suffix);
        let y=0;
        for(let i=0;i<n;i++){
            y=(y+data[7*n+i])&255;
            assert(y>0 && y<=127,"Terrain normal flipped: "+[ix,iz,i]);
            normals++;
        }
    }
}
// Decode the actual fence colliders that continue into the older map.
// Match their heights and count against the parcel pass and check the
// clearance to public ways at intervals below a pedestrian's radius.
const yards=JSON.parse(fs.readFileSync(path.join(cache,"south-audit.json"),"utf8")).yards;
assert(yards.length>0 && yards.every(y=>y.path && y.fence===true),"Incomplete parcel or missing access");
let panels=0;
const nearEdge=roads.filter(r=>Math.min(r.a[1],r.b[1])< -588 && Math.max(r.a[1],r.b[1])> -633);
for(let ix=-4;ix<=9;ix++){
    const block=south(ix+"_-5.sg").data, n=block.length/32;
    const tmp=Buffer.alloc(4);
    function field(i,c){
        for(let b=0;b<4;b++) tmp[b]=block[(8*b+c)*n+i];
        return tmp.readFloatLE();
    }
    for(let i=0;i<n;i++){
        const a=[field(i,0)+(ix+.5)*153.6,field(i,1)-691.2];
        const b=[field(i,2)+(ix+.5)*153.6,field(i,3)-691.2];
        if(Math.max(a[1],b[1])<=-614.4)continue;
        if(Math.abs(Math.min(field(i,5),field(i,6))-field(i,4)-1.055)>.0001)continue;
        panels++;
        const steps=Math.max(1,Math.ceil(model.dist(a,b)/.15));
        for(let k=0;k<=steps;k++){
            const p=model.lerp(a,b,k/steps);
            for(const r of nearEdge){
                assert(model.dist(p,model.project(p,r.a,r.b))>=r.width*.5,
                    "Fence enters way "+r.id+" at "+p);
            }
        }
    }
}
assert.equal(panels,yards.reduce((n,y)=>n+(y.boundaryPanels||0),0));
const report={yards:yards.length,panels,normals,vertices,seams,meters:Math.round(meters),uncovered,missing,routes,connectedCells:sizes[main],disconnected};
fs.writeFileSync(path.join(cache,"network-audit.json"),JSON.stringify(report,null,2)+"\n");
console.log({yards:yards.length,panels,vertices,seams:seams.length,gaps:seams.filter(s=>s.gap),meters:report.meters,uncovered,missing:missing.slice(0,6),routes,disconnected});
assert(!seams.some(s=>s.gap));
assert(!missing.length);
assert(!disconnected.length);
