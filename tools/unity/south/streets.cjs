"use strict";

const {normal,lerp,dist,contains,strip}=require("./models.cjs");

// Photo references on Birkenstraße and Erikastraße, named by LoD2 ID.
// Frame counts and ornament are approximate. Positions and gable heights come from the walls.
const finishes={
    cmEj:"plaster",cmEl:"timber",cmEB:"plaster",cmEq:"brick",cmEF:"brick",
    cmCh:"plaster",cmC9:"light",cmD3:"plaster",cmD4:"plaster",cmCx:"plaster",cmDl:"plaster"
};
function windows(mesh,b){
    const type=finishes[b.id.slice(-4)];
    if(!type || !b.id.startsWith("DEBBAL600000"))return;
    const floor=Math.min(...b.faces.find(f=>f.kind==="GroundSurface").outer.map(p=>p[1]));
    for(const f of b.faces.filter(f=>f.kind==="WallSurface")){
        const n=normal(f.outer), a=f.outer[0];
        if(Math.abs(n[1])>.03)continue;
        const edge=p=>(p[0]-a[0])*n[2]-(p[2]-a[2])*n[0];
        const poly=f.outer.map(p=>[edge(p),p[1]]);
        const lo=Math.min(...poly.map(p=>p[0])),hi=Math.max(...poly.map(p=>p[0])),len=hi-lo;
        if(len<2)continue;
        const point=(t,out)=>[a[0]+n[2]*t+n[0]*out,a[2]-n[0]*t+n[2]*out];
        const box=(s,w,y,h,d,d2,col)=>mesh.box([point(s-w/2,d),point(s+w/2,d),point(s+w/2,d2),point(s-w/2,d2)],y,y+h,col);
        const timber=type==="timber", brick=type==="brick";
        if(brick||timber||type==="light")mesh.face(f.outer.map(p=>[p[0]+n[0]*.017,p[1],p[2]+n[2]*.017]),
            brick?[139,104,87]:timber?[131,82,57]:[208,203,191]);
        const ink=timber?[65,41,33]:brick?[189,173,149]:[73,70,61];
        for(let l=0;l<=1;l++){
            const bottom=floor+(l===0 ? .85 : 3.34), h=l===0?1.26:1.04;
            const count=l===0 ? Math.max(1,Math.floor(len/3.15)):1;
            for(let j=0;j<count;j++){
                const s=lo+(j+.5)*len/count, w=l===0?1.22:1.07;
                if(![-1,0,1].every(k=>[bottom-.1,bottom+h+.12].every(y=>contains([s+k*(w/2+.1),y],poly))))continue;
                box(s,w+.15,bottom-.08,h+.16,0,.063,ink);
                box(s,w,bottom,h,.06,.081,[56,72,78]);
                box(s,.052,bottom,h,.08,.105,ink);
                box(s,w+.24,bottom-.11,.083,.01,.21,[168,163,150]);
                if(brick)box(s,w+.18,bottom+h+.08,.13,.01,.18,[170,165,148]);
                if(timber&&l===1){
                    box(s,2.25,bottom-.15,.15,0,.76,ink);
                    box(s,2.25,bottom+.69,.08,.69,.78,ink);
                    for(let k=-8;k<=8;k++)box(s+.137*k,.081,bottom,.70,.70,.76,[113,67,48]);
                }
            }
        }
        if(len>3 && poly.filter(p=>Math.abs(p[1]-floor)<.05).length>=2)
            box((lo+hi)*.5,len,floor-.13,.39,-.02,.049,[102,95,84]);
    }
}

// Continuous, ground-following edge paint only alongside the through road.
// Interrupt it at junctions, the station entrances and pedestrian crossings.
function edges(roads,at,ground,near){
    for(const r of roads.filter(s=>s.main)){
        const [dx,dz]=[(r.b[1]-r.a[1])/r.length,(r.a[0]-r.b[0])/r.length];
        for(const sign of [-1,1]){
            const p=t=>{
                const v=lerp(r.a,r.b,t);
                const shift=sign*(r.width*.5-.19);
                return [v[0]+dx*shift,v[1]+dz*shift];
            };
            const steps=Math.ceil(r.length/.9);
            for(let i=0;i<steps;i++){
                const a=p(i/steps),b=p((i+1)/steps),mid=p((i+.5)/steps),tile=at(mid);
                if(!tile || roads.some(q=>!q.main&&near(mid,q.a,q.b)<q.width*.5+1.6))continue;
                tile.mesh.face(strip(a,b,.055).map(([x,z])=>[x,ground(x,z)+.021,z]),[204,202,190]);
            }
        }
    }
}

// Short access lanes visible in the orthophoto. Never add private drives to car routing.
function driveways(roads){
    const {local}=require("./geodata.cjs");
    for(const line of [
        [[268.5,424],[253,424.5],[234,425.5]],
        [[29.3,601.4],[32.5,628],[31.5,634],[23,634]],
        [[129.4,797],[94,797],[74,797]],
        [[128.8,781],[166,781],[181,781]],
        [[267.3,659],[254,659],[238,660]],
        [[267.8,622],[259,622]],
    ]){
        const points=line.map(([x,z])=>local(394000+x,5840000+z));
        for(let i=1;i<points.length;i++){
            const a=points[i-1],b=points[i];
            roads.push({a,b,width:2.35,kind:3,length:dist(a,b),drive:false,type:"service"});
        }
    }
}

module.exports={windows,edges,driveways};
